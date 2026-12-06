#!/usr/bin/env python3
"""serial_debug.py: talk to a game built with the debug payload (tools/9-runtime/payload) over the console's serial port.
Run in the repo. Stdlib only.

    python3 tools/9-runtime/serial_debug.py [--port DEVICE] [--baud 57600] COMMAND

    hello                      start it, then switch the console on: waits up to two minutes for the payload's boot message
    ping                       is it there, is the game stopped, how many frames the payload has seen
    where                      stop, print the registers and the calls on the stack by name, and let the game go on
    stop | cont
    regs
    read ADDR LEN              memory, as hex
    write ADDR HEXBYTES
    dump ADDR LEN FILE         memory to a file (about 5 KB a second at 57600)
    crc ADDR LEN               the CRC-32 of a stretch of memory, without moving it

Addresses and lengths are hex. Only RAM can be read or written. The payload answers once per frame: a game that no longer
reaches the function it is polled from (build option) does not answer.

The protocol is the payload's own (payload.c has the frame), not a debugger's: nothing is sent that was not asked for.
"""
import argparse
import bisect
import glob
import os
import re
import select
import struct
import sys
import time

VERSION = 1
DATA = 1024
REGS = ['r%d' % i for i in range(16)] + ['pc', 'pr', 'gbr', 'vbr', 'mach', 'macl', 'sr']
PING, READ, WRITE, CRC, STOP, CONT, GETREGS = 1, 2, 3, 4, 5, 6, 7
HELLO = 0x7F
WHY = {1: 'address outside RAM', 2: 'unknown command', 3: 'bad length'}


class TargetError(Exception):
    pass


def crc16(data):
    crc = 0xFFFF
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021 if crc & 0x8000 else crc << 1) & 0xFFFF
    return crc


class Link:
    def __init__(self, fd):
        self.fd = fd
        self.buf = b''

    def send(self, data):
        view = memoryview(data)
        while view:
            view = view[os.write(self.fd, view):]

    def byte(self, deadline):
        while not self.buf:
            left = deadline - time.time()
            if left <= 0 or not select.select([self.fd], [], [], left)[0]:
                return None
            self.buf = os.read(self.fd, 4096)
            if not self.buf:
                raise TargetError('the serial link closed')
        b, self.buf = self.buf[0], self.buf[1:]
        return b

    def bytes(self, n, deadline):
        out = bytearray()
        for _ in range(n):
            b = self.byte(deadline)
            if b is None:
                return None
            out.append(b)
        return bytes(out)


def open_serial(path, baud):
    import termios
    fd = os.open(path, os.O_RDWR | os.O_NOCTTY)
    speed = getattr(termios, 'B%d' % baud, None)
    if speed is None:
        sys.exit('[ERROR] %d is not a standard baud rate' % baud)
    a = termios.tcgetattr(fd)
    a[0] = a[1] = a[3] = 0
    a[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
    a[4] = a[5] = speed
    termios.tcsetattr(fd, termios.TCSANOW, a)
    dtr_off(fd)
    time.sleep(0.1)
    termios.tcflush(fd, termios.TCIOFLUSH)
    return Link(fd)


def dtr_off(fd):
    """Opening a port switches DTR on, and with it on the console's replies arrive corrupted."""
    import fcntl
    import termios
    clear = getattr(termios, 'TIOCMBIC', 0x8004746B if sys.platform == 'darwin' else 0x5417)
    fcntl.ioctl(fd, clear, struct.pack('I', 0x002))                    # TIOCM_DTR


class Debugger:
    def __init__(self, link, timeout=2.0):
        self.link = link
        self.timeout = timeout
        self.seq = 0

    def _reply(self, cmd, seq, deadline):
        while True:
            b = self.link.byte(deadline)
            if b is None:
                return None
            if b != 0xDC or self.link.byte(deadline) != 0x5D:
                continue
            head = self.link.bytes(4, deadline)
            if head is None:
                return None
            n = head[2] | head[3] << 8
            if n > DATA + 8:
                continue
            rest = self.link.bytes(n + 2, deadline)
            if rest is None:
                return None
            if crc16(head + rest[:n]) == struct.unpack('<H', rest[n:])[0] and head[0] == cmd | 0x80 and head[1] == seq and n:
                return rest[:n]

    def ask(self, cmd, payload=b''):
        """The reply's payload after its status. Sent up to three times: every command is safe to repeat."""
        self.seq = (self.seq + 1) & 0xFF
        body = struct.pack('<BBH', cmd, self.seq, len(payload)) + payload
        for _ in range(3):
            self.link.send(b'\xdc\x5d' + body + struct.pack('<H', crc16(body)))
            got = self._reply(cmd, self.seq, time.time() + self.timeout)
            if got is not None:
                if got[0]:
                    raise TargetError(WHY.get(got[0], 'status %d' % got[0]))
                return got[1:]
        raise TargetError('no answer from the console')

    def ping(self):
        version, stopped, frames = struct.unpack('<HBI', self.ask(PING))
        if version != VERSION:
            raise TargetError('the payload speaks version %d, this tool %d' % (version, VERSION))
        return {'version': version, 'stopped': bool(stopped), 'frames': frames}

    def stop(self):
        self.ask(STOP)

    def cont(self):
        self.ask(CONT)

    def regs(self):
        raw = self.ask(GETREGS)
        return dict(zip(REGS, struct.unpack('<%dI' % len(REGS), raw)))

    def read(self, addr, length, progress=None):
        out = bytearray()
        while len(out) < length:
            n = min(DATA, length - len(out))
            out += self.ask(READ, struct.pack('<IH', addr + len(out), n))
            if progress:
                progress(len(out), length)
        return bytes(out)

    def write(self, addr, data):
        """The console's receive FIFO holds 16 bytes and a running game looks at it once per frame: a write is longer, so the
        game is stopped around it."""
        was = self.ping()['stopped']
        if not was:
            self.stop()
        try:
            for off in range(0, len(data), DATA):
                self.ask(WRITE, struct.pack('<I', addr + off) + data[off:off + DATA])
        finally:
            if not was:
                self.cont()

    def hello(self, wait):
        """The version in the frame the payload sends once at boot, waited for."""
        got = self._reply(HELLO, 0, time.time() + wait)
        if got is None:
            raise TargetError('no hello from the console')
        return struct.unpack('<H', got[1:3])[0]

    def crc(self, addr, length):
        return struct.unpack('<I', self.ask(CRC, struct.pack('<II', addr, length)))[0]


class Names:
    """Addresses by name from the build's link map. ENT is compiled C, DAT is the original code, moved."""

    def __init__(self, path):
        found = {}
        if os.path.exists(path):
            with open(path, errors='replace') as f:
                for line in f:
                    m = re.match(r"\s*_(\S+)\s+H'([0-9A-Fa-f]{8})\s+(ENT|DAT)\b", line)
                    if m:
                        found[int(m.group(2), 16)] = (m.group(1), 'C' if m.group(3) == 'ENT' else 'original')
        self.at = sorted(found)
        self.found = found

    def name(self, addr):
        i = bisect.bisect_right(self.at, addr) - 1
        if i < 0 or addr - self.at[i] > 0x10000:
            return '%08X' % addr
        start = self.at[i]
        n, kind = self.found[start]
        return '%s%s [%s]' % (n, '+0x%X' % (addr - start) if addr != start else '', kind)


def return_addresses(stack, code, base):
    """The words of a stack that are where a call returns to: the instruction two before them (the delay slot is between) is a
    jsr, bsr or bsrf in the code. A guess by design: a stale word on the stack that once was a return address shows too."""
    out = []
    for (w,) in struct.iter_unpack('<I', stack[:len(stack) & ~3]):
        o = (w & 0x1FFFFFFF) - (base & 0x1FFFFFFF)
        if w & 1 or not 4 <= o <= len(code):
            continue
        op = code[o - 4] | code[o - 3] << 8
        if op & 0xF0FF == 0x400B or op & 0xF000 == 0xB000 or op & 0xF0FF == 0x0003:
            out.append(w)
    return out


def code_addresses(stack, code, base):
    """The even words of a stack that point into the executable."""
    out = []
    for (w,) in struct.iter_unpack('<I', stack[:len(stack) & ~3]):
        o = (w & 0x1FFFFFFF) - (base & 0x1FFFFFFF)
        if not w & 1 and 0 <= o < len(code) and w >> 24 in (0x8C, 0xAC, 0x0C):
            out.append(w)
    return out


def find_port():
    ports = sorted(glob.glob('/dev/cu.usbserial*') + glob.glob('/dev/ttyUSB*'))
    if len(ports) != 1:
        sys.exit('[ERROR] %s: name it with --port' % ('no USB serial adapter' if not ports else 'more than one: ' + ' '.join(ports)))
    return ports[0]


def print_regs(regs, names):
    for i in range(0, len(REGS), 4):
        print('  '.join('%-4s %08X' % (n, regs[n]) for n in REGS[i:i + 4]))
    print('pc   %s' % names.name(regs['pc']))
    print('pr   %s' % names.name(regs['pr']))


def where(dbg, names, code, base, words=256):
    was = dbg.ping()['stopped']
    dbg.stop()
    try:
        regs = dbg.regs()
        print_regs(regs, names)
        sp = regs['r15']
        n = min(words * 4, 0x01000000 - (sp & 0x00FFFFFF))
        print('calls on the stack, newest first (read from the stack words, so stale ones can show):')
        stack = dbg.read(sp, n)
        calls = return_addresses(stack, code, base)
        for a in calls:
            print('  %s' % names.name(a))
        # stopped from the vertical blank, the place that was interrupted is on the stack as a plain address, after no call
        other = [w for w in code_addresses(stack, code, base) if w not in calls]
        print('other code addresses on the stack (an interrupted place shows here):')
        for a in other[:40]:
            print('  %s' % names.name(a))
    finally:
        if not was:
            dbg.cont()


def main(argv=None):
    ap = argparse.ArgumentParser(description='Talk to the debug payload over the serial port.')
    ap.add_argument('--port')
    ap.add_argument('--baud', type=int, default=57600)
    ap.add_argument('command', choices=['hello', 'ping', 'where', 'stop', 'cont', 'regs', 'read', 'write', 'dump', 'crc'])
    ap.add_argument('args', nargs='*')
    a = ap.parse_args(argv)
    wants = {'read': 2, 'write': 2, 'dump': 3, 'crc': 2}.get(a.command, 0)
    if len(a.args) != wants:
        ap.error('%s takes %d argument(s)' % (a.command, wants))
    dbg = Debugger(open_serial(a.port or find_port(), a.baud))
    names = Names('build/mbuild/game.map')
    try:
        if a.command == 'hello':
            print('waiting for the console...', flush=True)
            print('payload version %d started' % dbg.hello(120.0))
        elif a.command == 'ping':
            p = dbg.ping()
            print('payload version %(version)d, game %(s)s, %(frames)d frames seen' % dict(p, s='stopped' if p['stopped'] else 'running'))
        elif a.command == 'where':
            if not os.path.exists('build/mbuild/game.bin'):
                sys.exit('[ERROR] build/mbuild/game.bin is missing: it tells which stack words follow a call')
            with open('build/mbuild/game.bin', 'rb') as f:
                where(dbg, names, f.read(), int(open('BASE').read().strip(), 16))
        elif a.command in ('stop', 'cont'):
            getattr(dbg, a.command)()
        elif a.command == 'regs':
            print_regs(dbg.regs(), names)
        elif a.command == 'read':
            data = dbg.read(int(a.args[0], 16), int(a.args[1], 16))
            for i in range(0, len(data), 16):
                print('%08X  %s' % (int(a.args[0], 16) + i, ' '.join('%02x' % b for b in data[i:i + 16])))
        elif a.command == 'write':
            dbg.write(int(a.args[0], 16), bytes.fromhex(a.args[1]))
        elif a.command == 'crc':
            print('%08X' % dbg.crc(int(a.args[0], 16), int(a.args[1], 16)))
        elif a.command == 'dump':
            def progress(done, total):
                if done == total or done % (64 * DATA) == 0:
                    print('%d of %d bytes' % (done, total), flush=True)
            data = dbg.read(int(a.args[0], 16), int(a.args[1], 16), progress)
            with open(a.args[2], 'wb') as f:
                f.write(data)
    except TargetError as e:
        sys.exit('[ERROR] %s' % e)


if __name__ == '__main__':
    main()
