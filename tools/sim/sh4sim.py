#!/usr/bin/env python3
"""A small SH-4 interpreter for behaviour checks: run one function from a known state and record
what it does. Stdlib only.

    python3 sh4sim.py run <case.json> [--bytes <file> --at <hex>] [--deep]

Memory is sparse 4 KB pages over the 29-bit physical space (P1/P2 mirrors fold together): the
case loads a RAM dump (16 MB at 0x0C000000) and/or the executable, then patches bytes on top.
The function runs from `entry` with the case's registers until it returns to a sentinel return
address. What it does is the result:
  - calls: every call or tail jump out of [entry, end): target, r4-r7, fr4-fr11. By default a call
    is not run: its return values come from the case, in order. --deep runs
    the callee instead (its own calls and writes then count as the function's).
  - writes: every store (address, size, value) outside the stack the run started with;
  - devices: reads and writes outside RAM (hardware registers, store queues);
  - cache: the operand-cache operations (ocbi, ocbp, ocbwb) and their addresses;
  - out: r0, r1, fr0, fr1 at the return.
Compiled C runs with FPSCR.PR = 0 (single precision); double precision is not implemented and
stops the run. fipr, ftrv, fsrra and fsca give the hardware's own bits (sh4fpu.py, a bit-exact model of
the SH-4's approximating datapath); with FPSCR.DN = 1 a denormal operand is a zero, as on the hardware.

The case (JSON): {"exe": path, "base": hex, "dump": path, "entry": hex, "end": hex,
"regs": {"r4": hex, "fr4": float, ...}, "sr": hex (optional, the starting SR), "poke": {hex addr: hex bytes}, "calls": [{"r0": hex,
"fr0": float, "t": 0|1, "poke_arg": {"r7": hexbytes}}, ...], "steps": max}. Paths are relative to the case file.
A call's "t" sets the T flag on return (a hand-written callee that answers in T); without it T is left as it was.
A call's "poke_arg" writes those bytes at the address the named register holds when the call is made.
"""
import os as _tp_os, sys as _tp_sys  # noqa: E401  every tools folder on the import path (tools/toolpath.py)
_tp_sys.path.insert(0, _tp_os.path.normpath(_tp_os.path.join(_tp_os.path.dirname(_tp_os.path.abspath(__file__)), '..')))
import toolpath  # noqa: E402,F401
import sh4fpu  # noqa: E402  the hardware's fipr / ftrv / fsrra / fsca
import json
import math
import os
import re
import struct
from fractions import Fraction
import sys

M32 = 0xFFFFFFFF
SENTINEL = 0x0EADBEE0          # return address the run ends on (outside RAM, never executed)
ROM_HI = 0x00220000           # 0x00000000-0x0021FFFF: boot ROM and flash, read-only
STACK_TOP = 0x0E000000         # a fresh stack page, so its writes are not effects
RAM_LO, RAM_HI = 0x0C000000, 0x0D000000


def s8(x):
    return x - 0x100 if x & 0x80 else x


def s12(x):
    return x - 0x1000 if x & 0x800 else x


def s16(x):
    return x - 0x10000 if x & 0x8000 else x


def s32(x):
    return x - 0x100000000 if x & 0x80000000 else x


def bits_f(b):
    return struct.unpack('<f', struct.pack('<I', b & M32))[0]


def _isqrt(n):
    """floor(sqrt(n)) for an integer n >= 0 (math.isqrt is Python 3.8+)."""
    if n < 2:
        return n
    x = 1 << ((n.bit_length() + 1) // 2)
    while True:
        y = (x + n // x) // 2
        if y >= x:
            return x
        x = y


def round_single(q, rz, root=False):
    """The float32 bits of the exact value q (a non-zero Fraction; root: of its square root), rounded as FPSCR.RM says:
    to nearest-even, or toward zero (RM = 1, the mode games run in). Below the normal range: a signed zero (DN = 1);
    above it: infinity, or the largest finite value when rounding toward zero."""
    sign = 1 if q < 0 else 0
    mag = -q if sign else q
    e = mag.numerator.bit_length() - mag.denominator.bit_length()      # 2^e <= mag < 2^(e+2)
    if root:
        e //= 2
    while True:                                                         # find e with 2^23 <= the scaled value < 2^24
        if root:
            scaled = mag * Fraction(2) ** (2 * (23 - e))
            whole = _isqrt(scaled.numerator // scaled.denominator)
        else:
            scaled = mag * Fraction(2) ** (23 - e)
            whole = scaled.numerator // scaled.denominator
        if whole >= 1 << 24:
            e += 1
        elif whole < 1 << 23:
            e -= 1
        else:
            break
    if not rz:
        half_up = (scaled > (Fraction(whole) + Fraction(1, 2)) ** 2) if root else (scaled - whole > Fraction(1, 2))
        tie = (not root) and scaled - whole == Fraction(1, 2)
        if half_up or (tie and whole & 1):
            whole += 1
            if whole >> 24:
                whole >>= 1
                e += 1
    biased = e + 127
    if biased >= 255:
        return (sign << 31) | (0x7F7FFFFF if rz else 0x7F800000)
    if biased < 1:
        return sign << 31
    return (sign << 31) | (biased << 23) | (whole & 0x7FFFFF)


def f_bits(f):
    """float -> float32 bits, round to nearest, denormals flushed to zero (FPSCR.DN = 1)."""
    if f != f:
        return 0x7FBFFFFF
    try:
        b = struct.unpack('<I', struct.pack('<f', f))[0]
    except OverflowError:
        b = 0x7F800000 if f > 0 else 0xFF800000
    if (b & 0x7F800000) == 0 and b & 0x007FFFFF:
        b &= 0x80000000
    return b


class Stop(Exception):
    pass


class Memory:
    def __init__(self):
        self.stack_written = set()
        self.arg_pushed = set()     # the words PUSHED (@-r15) since the last call, after the prologue: the call's pushed arguments, whatever the callee's prototype
        self.push_src = {}          # of those, the register each word was pushed from ('r', n) / ('fr', n)
        self.spill_watch = {}       # the last call's pushed words: {word: (register, call record, index)}; one popped back into its register is a spill
        self.saved = set()          # the stack words holding a register the prologue saved (pr, r8-r14, fr12-fr15): a callee never writes there
        self.body_written = set()   # the stack words the function's body stored since the last call (pushes left out): what a frame buffer passed to a call holds
        self.pages = {}
        self.writes = []          # (addr, size, value), stack excluded
        self.devices = []         # ('r'/'w', addr, size, value)
        self.cache = []           # (operation, address) of every ocbi, ocbp and ocbwb: no cache is modelled, that it was done is the effect
        self.reads = []           # the address of every data read, in order (capped)
        self.stack = (STACK_TOP - 0x10000, STACK_TOP)
        self.device_reads = {}    # addr -> list of values to hand back, in order
        self.device_latched = {}  # addr -> the last value written to a device register: what a read gives back when the case scripts
                                  # nothing (sys_init writes 8201 to the DMAC's DMAOR and retries until it reads it back)
        self.hw_model = False     # True: the display and the timer move on their own (hw_default), so a boot that waits for them goes on
        self.hw_reads = 0
        self.seq_reads = {}       # RAM addr -> what each read returns, in order (the last value stays): a word an interrupt changes
        self.seq_used = {}        # RAM addr -> how many reads took one of those values
        self.ever_written = set() # the stack words the function's body stored at any time (pushes left out): set by it, not a leftover
        self.ever_bytes = set()   # the same by byte: which bytes of a word of ever_written were stored
        self.watch = None         # (lo, hi): the callee probe's range, the caller's frame (frame_reach)
        self.watched = set()      # the words of it the probe read before writing them
        self.frame_top = None     # the entry SP: the words below it are the function's own frame
        self.any_stored = set()   # the stack words anything stored in this run, pushes included
        self.frame_unset = set()  # the words of the frame read before anything stored them: what the caller's earlier calls left there
        self.watch_wrote = set()  # the words of it the probe wrote

    @staticmethod
    def phys(a):
        return a & 0x1FFFFFFF

    def load(self, addr, data):
        a = self.phys(addr)
        o = 0
        while o < len(data):
            pa = a + o
            page = self.pages.setdefault(pa >> 12, bytearray(4096))
            k = min(4096 - (pa & 4095), len(data) - o)
            page[pa & 4095:(pa & 4095) + k] = data[o:o + k]
            o += k

    def mapped(self, a):
        return (a >> 12) in self.pages

    def read(self, addr, size, fetch=False):
        a = self.phys(addr)
        if self.watch and not fetch and self.watch[0] <= a < self.watch[1] and (a & ~3) not in self.watch_wrote:
            self.watched.add(a & ~3)
        if not fetch and len(self.reads) < 4000:
            self.reads.append(a)
        if not fetch and self.frame_top and self.stack[0] <= a < self.frame_top and (a & ~3) not in self.any_stored:
            self.frame_unset.add(a & ~3)
        sq = self.seq_reads.get(a) if not fetch else None
        if sq:                                   # a word that changes between reads (an interrupt, a counter): the case lists what each read returns
            self.seq_used['%08X' % a] = self.seq_used.get('%08X' % a, 0) + 1
            return (sq.pop(0) if len(sq) > 1 else sq[0]) & ((1 << (8 * size)) - 1)
        if a & (size - 1):
            raise Stop('unaligned %d-byte read at %08X' % (size, addr))
        page = self.pages.get(a >> 12)
        if page is None:
            if a < ROM_HI and not fetch and a not in self.device_reads:
                return 0                         # the boot ROM and flash: a read has no side effect, so its order is not an effect (a null pointer's fields)
            if not (RAM_LO <= a < RAM_HI) and not fetch and not (self.stack[0] <= a < self.stack[1]):
                vals = self.device_reads.get(a)
                v = vals.pop(0) if vals else self.device_latched.get(a, self.hw_default(a))
                self.devices.append(('r', a, size, v))
                return v
            page = self.pages.setdefault(a >> 12, bytearray(4096))
        o = a & 4095
        return int.from_bytes(page[o:o + size], 'little')

    def hw_default(self, a):
        """What a hardware register reads before anything was written to it. With hw_model: SPG_STATUS (0x005F810C) the beam, 480 lines
        a frame with the vertical blank (bit 13) for the last 40, 16 reads a line; TMU0's counter (0x1FD8000C) counting down. Else 0."""
        if not self.hw_model:
            return 0
        if a == 0x005F810C:
            self.hw_reads += 1
            line = (self.hw_reads // 16) % 525
            return line | (0x2000 if line >= 480 else 0) | (0x1000 if line & 1 else 0)
        if a == 0x1FD8000C:
            self.hw_reads += 1
            return (0xFFFFFFFF - self.hw_reads * 0x400) & 0xFFFFFFFF
        if a == 0x005F8000:                  # PVR2 core ID: the SDK start-up (kmyInitializeHardware) tells the core type by it, and spins in a trap on any other
            return 0x17FD11DB
        if a == 0x005F8004:                  # PVR2 revision of a retail console (a value of 17 or more is core type 6 in the SDK)
            return 0x00000011
        return 0

    def write(self, addr, size, value):
        a = self.phys(addr)
        if a & (size - 1):
            raise Stop('unaligned %d-byte write at %08X' % (size, addr))
        value &= (1 << (8 * size)) - 1
        if self.watch and self.watch[0] <= a < self.watch[1]:
            self.watch_wrote.add(a & ~3)
        page = self.pages.get(a >> 12)
        in_stack = self.stack[0] <= a < self.stack[1]
        if page is None and not (RAM_LO <= a < RAM_HI) and not in_stack:
            self.devices.append(('w', a, size, value))
            self.device_latched[a] = value
            return
        if page is None:
            page = self.pages.setdefault(a >> 12, bytearray(4096))
        o = a & 4095
        page[o:o + size] = value.to_bytes(size, 'little')
        if not in_stack:
            self.writes.append((a, size, value))
        else:
            self.any_stored.add(a & ~3)
            self.stack_written.add(a & ~3)      # the words of the stack written since the last call: what a call passes there
            self.saved.discard(a & ~3)          # a plain store there: a local now, no saved register
            self.arg_pushed.discard(a & ~3)     # a plain store over a word is not a push (pushed() adds it back)
            self.push_src.pop(a & ~3, None)
            self.spill_watch.pop(a & ~3, None)  # nor a spill once stored over: what is popped is no longer the register's value
            self.body_written.add(a & ~3)
            self.ever_written.add(a & ~3)
            self.ever_bytes.update(range(a, a + size))

    def pushed(self, addr, size, save=False, src=None):
        """A push (@-r15): the prologue's saved registers and a call's pushed arguments, not the contents of a frame buffer.
        src: the register pushed, ('r', n) or ('fr', n), for a one-word push."""
        for k in range(0, size, 4):
            if not save:
                self.arg_pushed.add(self.phys(addr + k) & ~3)
                if src is not None and size == 4:
                    self.push_src[self.phys(addr) & ~3] = src
                else:
                    self.push_src.pop(self.phys(addr + k) & ~3, None)
                self.saved.discard(self.phys(addr + k) & ~3)
            else:
                self.saved.add(self.phys(addr + k) & ~3)
            self.body_written.discard(self.phys(addr + k) & ~3)
            self.ever_written.discard(self.phys(addr + k) & ~3)
            self.ever_bytes.difference_update(range(self.phys(addr + k) & ~3, (self.phys(addr + k) & ~3) + 4))

    def popped(self, addr, dst):
        """A pop (@r15+) of one word into dst, ('r', n) or ('fr', n). A word the last call's caller pushed from that same register,
        not stored over since: a register kept across the call (a spill), not one of the call's stack arguments: the callee never
        reads it, and C that keeps the value in a callee-saved register pushes nothing there."""
        hit = self.spill_watch.pop(self.phys(addr) & ~3, None)
        if hit is not None and hit[0] == dst:
            hit[1]['stackspill'][hit[2]] = True

    def byte_mask(self, addr):
        """0xFF for each byte of the stack word at addr that was stored at some time (little-endian)."""
        a = self.phys(addr) & ~3
        return sum(0xFF << (8 * k) for k in range(4) if a + k in self.ever_bytes)


class _CowPages(dict):
    """A memory's pages for a probe run (frame_reach): read from the run's own memory, copied before the first change, so what
    the probe does never reaches the run"""
    def __init__(s, parent):
        dict.__init__(s)
        s.parent = parent

    def get(s, k, d=None):
        v = dict.get(s, k)
        if v is None:
            pv = s.parent.get(k)
            if pv is None:
                return d
            v = bytearray(pv)
            dict.__setitem__(s, k, v)
        return v

    def setdefault(s, k, d=None):
        v = s.get(k)
        if v is None:
            dict.__setitem__(s, k, d)
            v = d
        return v

    def __contains__(s, k):
        return dict.__contains__(s, k) or k in s.parent


def shared_epilogue(read16, a):
    """Is the code at `a` an epilogue only: register pops, a frame add to r15, constants and pool loads into r0-r7, then rts or a jmp
    with its slot? The compiler lets a function end by branching into another function's epilogue (a shared tail: Zombie Revenge
    FUN_0c0b8bcc -> 0C0B965A, the pops of FUN_0c0b954e and a jmp to nlPopMatrix). Such a branch is the function's own ending, not a
    tail call. The address of the instruction after the slot, or None."""
    pops = 0
    for k in range(48):
        op = read16(a + 2 * k)
        n = (op >> 8) & 15
        last = op == 0x000B or (op & 0xF0FF) == 0x402B       # rts / jmp @rn
        if not last and k and _epi_op(op) is None:
            return None
        if last:
            return a + 2 * k + 4 if pops and _epi_op(read16(a + 2 * k + 2)) is not None else None
        if _epi_op(op) is None:
            return None
        pops += _epi_op(op)
    return None


def _epi_op(op):
    """1 for a pop of a saved register, 0 for another instruction an epilogue holds, None for anything else."""
    n = (op >> 8) & 15
    if op == 0x4F26 or ((op & 0xF0FF) == 0x60F6 and n >= 8) or ((op & 0xF0FF) == 0xF0F9 and n >= 12):
        return 1                                           # lds.l @r15+,pr / mov.l @r15+,r8-r14 / fmov.s @r15+,fr12-fr15
    if op == 0x0009 or (op & 0xFF00) == 0x7F00 or (op & 0xF000) in (0xE000, 0xD000, 0x9000) and n < 8:
        return 0                                           # nop / add #imm,r15 / mov #imm, mov.l and mov.w pool loads into r0-r7
    return None


class _Regs(list):
    """The integer registers, remembering which were assigned since `written` was last cleared (a bit per register). A mocked call's
    argument register is set for the call when the function wrote it since the last call, whatever value it holds: a pointer reloaded
    with the same value for every call counts (ballMove -> nlAddVector). A change of value did not tell, and skipped the fill."""
    __slots__ = ('written', 'ever')       # ever: the registers assigned at any time since the run began, never cleared (a result register nothing assigned is the caller's leftover)

    def __init__(s, *a):
        list.__init__(s, *a)
        s.written = 0
        s.ever = 0

    def __setitem__(s, i, v):
        list.__setitem__(s, i, v)
        if isinstance(i, int):
            bits = 1 << i
        else:                                    # a slice (a vector result): its own registers
            bits = sum(1 << k for k in range(*i.indices(len(s))))
        s.written |= bits
        s.ever |= bits


class CPU:
    def __init__(self, mem):
        self.m = mem
        self.r = _Regs([0] * 16)
        self.t = self.s = self.q = self.mq = 0
        self.srx = 0x40000000         # SR's other bits (MD = 1, interrupt mask 0): read by stc sr, written by ldc sr
        self.gbr = self.mach = self.macl = self.pr = self.pc = 0
        self.spc = self.ssr = 0       # rte returns to SPC and loads SR from SSR (run() sets them to the return address and the entry SR)
        self.vbr = 0
        self.fpul = 0
        self.fr = _Regs([0] * 16)        # float32 bits, current bank (which were assigned since the last call: _Regs)
        self.held = ()                   # (r.written, fr.written) as they were when a callee that runs for real was entered
        self.xf = _Regs([0] * 16)        # the other bank
        self.sz = self.prec = self.frbit = 0
        self.fpscr_rest = 0x00040001   # DN = 1, RM = 01: round to zero (what games run with)
        self.steps = 0
        self.covered = set()                  # the address of every instruction that ran
        self.trace = None                     # with case['trace']: (pc, opcode, r0-r15, fr0-fr15) of every instruction, before it runs
        self.on_call = None       # callback(cpu, target, kind) -> True when the call was handled
        self.lo = self.hi = 0     # the function's own bytes: branches inside stay inside
        self.inside = []          # return addresses of the callees running now (deep calls)
        self.tails = set()        # instructions of another function's epilogue this one branched into (shared_epilogue)

    # FPSCR as a word
    def get_fpscr(self):
        return self.fpscr_rest | (self.prec << 19) | (self.sz << 20) | (self.frbit << 21)

    def set_fpscr(self, v):
        fr = (v >> 21) & 1
        if fr != self.frbit:
            self.fr, self.xf = self.xf, self.fr
        self.frbit, self.sz, self.prec = fr, (v >> 20) & 1, (v >> 19) & 1
        self.fpscr_rest = v & ~(7 << 19) & M32
        if self.prec:
            raise Stop('double precision (FPSCR.PR = 1) is not implemented')

    def f(self, n):
        b = self.fr[n]
        if not b & 0x7F800000 and self.fpscr_rest & (1 << 18):
            b &= 0x80000000                  # FPSCR.DN = 1: a denormal operand is a zero (0 * inf is NaN, not inf)
        return bits_f(b)

    def rz(self):
        return (self.fpscr_rest & 3) == 1   # FPSCR.RM = 1: round to zero

    def dn(self):
        return bool(self.fpscr_rest & (1 << 18))

    def setf(self, n, x):
        self.fr[n] = f_bits(x)

    def setq(self, n, f, exact, root=False):
        """FRn = an arithmetic result: f is it in double precision (it gives the specials: NaN, infinity, the sign of a
        zero); exact() its exact value, rounded once as FPSCR.RM says (round_single)."""
        if f != f or f in (float('inf'), float('-inf')) or f == 0:
            self.fr[n] = f_bits(f)
        else:
            self.fr[n] = round_single(exact(), self.rz(), root)

    def sr(self):
        return self.srx | (self.mq << 9) | (self.q << 8) | (self.s << 1) | self.t

    def set_sr(self, x):
        if (x ^ self.srx) & 0x20000000:                 # RB: a second bank of r0-r7 the simulator does not have
            raise Stop('ldc sr changes the register bank (not modelled)')
        # BL (bit 28, block exceptions) is kept as a bit: there are no exceptions or interrupts here to block, and stc sr reads it back
        # (Virtua Tennis FUN_8c0f8100 sets it around the interrupt setup)
        self.t, self.s, self.q, self.mq = x & 1, (x >> 1) & 1, (x >> 8) & 1, (x >> 9) & 1
        self.srx = x & 0xFFFFFCFC

    # one instruction; returns a pending branch target (delayed) or None
    def step(self, in_slot=False):
        pc = self.pc
        if not in_slot and not self.inside and getattr(self, 'hi', None) and pc == self.hi and self.on_call:
            # execution ran on past the function's last instruction (no return: it falls into the next function): a jump out, like a tail call
            if self.on_call(self, pc, 'jump', pc):
                return
        op = self.m.read(pc, 2, fetch=True)
        self.steps += 1
        self.covered.add(pc)
        if self.trace is not None:
            self.trace.append((pc, op, tuple(self.r), tuple(self.fr)))
        self.pc = (pc + 2) & M32
        n, m_, lo4, lo8 = (op >> 8) & 15, (op >> 4) & 15, op & 15, op & 255
        r = self.r
        rd = self.m.read
        wr = self.m.write
        hi = op >> 12

        def branch_slot(target, call=None):
            if in_slot:
                raise Stop('branch in a delay slot at %08X' % pc)
            self.step(in_slot=True)       # the delay slot runs first
            self.go(target, call, pc)
            return True

        if hi == 0:
            if lo4 == 3 and m_ == 8 and 0xE0000000 <= (self.r[n] & M32) < 0xE4000000:
                # pref on a store-queue address: the queue's 32 bytes go out (a flush), an effect like a device write. Taken
                # for a no-op, a C that leaves the flush out (an empty body for a pref @r4; rts helper) passed as Equivalent
                self.m.devices.append(('f', (self.r[n] & M32) & ~31, 32, 0))
                return
            if op == 0x0009 or lo4 == 3 and m_ == 8:                      # nop, pref (of RAM: a hint)
                return
            if lo4 == 3 and m_ in (9, 0xa, 0xb):
                self.m.cache.append(({9: 'ocbi', 0xa: 'ocbp', 0xb: 'ocbwb'}[m_], self.r[n] & M32))
                return
            if op == 0x000b:                                              # rts
                return branch_slot(self.pr, 'rts')
            if op == 0x002b:                                              # rte: the delay slot runs, SR = SSR, the return goes to SPC
                if in_slot:                                               # (an exception handler: SPC and SSR start as the run's return
                    raise Stop('branch in a delay slot at %08X' % pc)     # address and SR, so rte ends the run like rts and gives SR back)
                self.step(in_slot=True)
                self.set_sr(self.ssr)
                self.go(self.spc, 'rts', pc)
                return True
            if op == 0x0008: self.t = 0; return
            if op == 0x0018: self.t = 1; return
            if op == 0x0028: self.mach = self.macl = 0; return
            if op == 0x0048: self.s = 0; return
            if op == 0x0058: self.s = 1; return
            if op == 0x0019: self.mq = self.q = self.t = 0; return
            if lo8 == 0x02: r[n] = self.sr(); return
            if lo8 == 0x12: r[n] = self.gbr; return
            if lo8 == 0x22: r[n] = self.vbr; return                          # stc vbr,rn
            if lo8 == 0x0a: r[n] = self.mach; return
            if lo8 == 0x1a: r[n] = self.macl; return
            if lo8 == 0x2a: r[n] = self.pr; return
            if lo8 == 0x5a: r[n] = self.fpul; return
            if lo8 == 0x6a: r[n] = self.get_fpscr(); return
            if lo8 == 0x29: r[n] = self.t; return
            if lo8 == 0x03:                                               # bsrf
                self.pr = (pc + 4) & M32
                return branch_slot((pc + 4 + r[n]) & M32, 'call')
            if lo8 == 0x23:                                               # braf
                return branch_slot((pc + 4 + r[n]) & M32, 'jump')
            if lo8 == 0xc3: wr(r[n], 4, r[0]); return                     # movca.l
            if lo4 == 4: wr(r[n] + r[0], 1, r[m_]); return
            if lo4 == 5: wr(r[n] + r[0], 2, r[m_]); return
            if lo4 == 6: wr(r[n] + r[0], 4, r[m_]); return
            if lo4 == 7: self.macl = (r[n] * r[m_]) & M32; return
            if lo4 == 0xc: r[n] = s8(rd(r[m_] + r[0], 1)) & M32; return
            if lo4 == 0xd: r[n] = s16(rd(r[m_] + r[0], 2)) & M32; return
            if lo4 == 0xe: r[n] = rd(r[m_] + r[0], 4); return
            if lo4 == 0xf:                                                # mac.l
                a = s32(rd(r[n], 4)); r[n] = (r[n] + 4) & M32
                b = s32(rd(r[m_], 4)); r[m_] = (r[m_] + 4) & M32
                acc = s32(self.mach) << 32 | self.macl
                acc = (acc + a * b) & ((1 << 64) - 1)
                self.mach, self.macl = acc >> 32, acc & M32
                return
        elif hi == 1:
            wr(r[n] + lo4 * 4, 4, r[m_]); return
        elif hi == 2:
            if lo4 == 0: wr(r[n], 1, r[m_]); return
            if lo4 == 1: wr(r[n], 2, r[m_]); return
            if lo4 == 2: wr(r[n], 4, r[m_]); return
            if lo4 in (4, 5, 6):
                size = (1, 2, 4)[lo4 - 4]
                v = r[m_]
                r[n] = (r[n] - size) & M32
                wr(r[n], size, v)
                if n == 15: self.m.pushed(r[n], size, save=size == 4 and 8 <= m_ <= 14 and not (r.ever >> m_) & 1, src=('r', m_))      # a callee-saved register not assigned yet is the prologue's save, not an argument
                return
            if lo4 == 7:
                self.q, self.mq = r[n] >> 31, r[m_] >> 31; self.t = self.q ^ self.mq; return
            if lo4 == 8: self.t = int((r[n] & r[m_]) == 0); return
            if lo4 == 9: r[n] &= r[m_]; return
            if lo4 == 0xa: r[n] ^= r[m_]; return
            if lo4 == 0xb: r[n] |= r[m_]; return
            if lo4 == 0xc:
                x = r[n] ^ r[m_]
                self.t = int(any(((x >> s) & 255) == 0 for s in (0, 8, 16, 24))); return
            if lo4 == 0xd: r[n] = ((r[m_] << 16) | (r[n] >> 16)) & M32; return
            if lo4 == 0xe: self.macl = ((r[n] & 0xFFFF) * (r[m_] & 0xFFFF)) & M32; return
            if lo4 == 0xf: self.macl = (s16(r[n] & 0xFFFF) * s16(r[m_] & 0xFFFF)) & M32; return
        elif hi == 3:
            a, b = r[n], r[m_]
            if lo4 == 0: self.t = int(a == b); return
            if lo4 == 2: self.t = int(a >= b); return
            if lo4 == 3: self.t = int(s32(a) >= s32(b)); return
            if lo4 == 4: self.div1(n, m_); return
            if lo4 == 5:
                p = a * b; self.mach, self.macl = (p >> 32) & M32, p & M32; return
            if lo4 == 6: self.t = int(a > b); return
            if lo4 == 7: self.t = int(s32(a) > s32(b)); return
            if lo4 == 8: r[n] = (a - b) & M32; return
            if lo4 == 0xa:
                v = a - b - self.t; r[n] = v & M32; self.t = int(v < 0); return
            if lo4 == 0xb:
                v = s32(a) - s32(b); r[n] = v & M32; self.t = int(v < -0x80000000 or v > 0x7FFFFFFF); return
            if lo4 == 0xc: r[n] = (a + b) & M32; return
            if lo4 == 0xd:
                p = (s32(a) * s32(b)) & ((1 << 64) - 1); self.mach, self.macl = p >> 32, p & M32; return
            if lo4 == 0xe:
                v = a + b + self.t; r[n] = v & M32; self.t = int(v > M32); return
            if lo4 == 0xf:
                v = s32(a) + s32(b); r[n] = v & M32; self.t = int(v < -0x80000000 or v > 0x7FFFFFFF); return
        elif hi == 4:
            if lo4 == 0xc:                                                # shad
                sh = s32(r[m_])
                r[n] = (s32(r[n]) << (sh & 31)) & M32 if sh >= 0 else \
                    ((s32(r[n]) >> ((-sh) & 31)) & M32 if (sh & 31) else (M32 if r[n] >> 31 else 0))
                return
            if lo4 == 0xd:                                                # shld
                sh = s32(r[m_])
                r[n] = (r[n] << (sh & 31)) & M32 if sh >= 0 else \
                    (r[n] >> ((-sh) & 31) if (sh & 31) else 0)
                return
            if lo4 == 0xf:                                                # mac.w
                a = s16(rd(r[n], 2)); r[n] = (r[n] + 2) & M32
                b = s16(rd(r[m_], 2)); r[m_] = (r[m_] + 2) & M32
                acc = (s32(self.mach) << 32 | self.macl) + a * b
                acc &= (1 << 64) - 1
                self.mach, self.macl = acc >> 32, acc & M32
                return
            x = r[n]
            if lo8 == 0x00: self.t = x >> 31; r[n] = (x << 1) & M32; return
            if lo8 == 0x01: self.t = x & 1; r[n] = x >> 1; return
            if lo8 == 0x20: self.t = x >> 31; r[n] = (x << 1) & M32; return
            if lo8 == 0x21: self.t = x & 1; r[n] = (s32(x) >> 1) & M32; return
            if lo8 == 0x04: self.t = x >> 31; r[n] = ((x << 1) | self.t) & M32; return
            if lo8 == 0x05: self.t = x & 1; r[n] = (x >> 1) | (self.t << 31); return
            if lo8 == 0x24:
                t = x >> 31; r[n] = ((x << 1) | self.t) & M32; self.t = t; return
            if lo8 == 0x25:
                t = x & 1; r[n] = (x >> 1) | (self.t << 31); self.t = t; return
            if lo8 == 0x08: r[n] = (x << 2) & M32; return
            if lo8 == 0x09: r[n] = x >> 2; return
            if lo8 == 0x18: r[n] = (x << 8) & M32; return
            if lo8 == 0x19: r[n] = x >> 8; return
            if lo8 == 0x28: r[n] = (x << 16) & M32; return
            if lo8 == 0x29: r[n] = x >> 16; return
            if lo8 == 0x10: r[n] = (x - 1) & M32; self.t = int(r[n] == 0); return
            if lo8 == 0x11: self.t = int(s32(x) >= 0); return
            if lo8 == 0x15: self.t = int(s32(x) > 0); return
            if lo8 == 0x1b:                                               # tas.b
                v = rd(x, 1); self.t = int(v == 0); wr(x, 1, v | 0x80); return
            if lo8 == 0x0b:                                               # jsr
                self.pr = (pc + 4) & M32
                return branch_slot(x, 'call')
            if lo8 == 0x2b:                                               # jmp
                return branch_slot(x, 'jump')
            if lo8 == 0x0a: self.mach = x; return
            if lo8 == 0x1a: self.macl = x; return
            if lo8 == 0x2a: self.pr = x; return
            if lo8 == 0x5a: self.fpul = x; return
            if lo8 == 0x6a: self.set_fpscr(x); return
            if lo8 == 0x1e: self.gbr = x; return
            if lo8 == 0x2e: self.vbr = x; return                             # ldc rm,vbr
            if lo8 == 0x0e: self.set_sr(x); return                         # ldc rm,sr
            if lo8 in (0x02, 0x12, 0x22, 0x52, 0x62, 0x13, 0x23):         # sts.l / stc.l gbr, vbr
                v = {0x02: self.mach, 0x12: self.macl, 0x22: self.pr, 0x52: self.fpul,
                     0x62: self.get_fpscr(), 0x13: self.gbr, 0x23: self.vbr}[lo8]
                r[n] = (x - 4) & M32; wr(r[n], 4, v)
                if n == 15: self.m.pushed(r[n], 4, save=True)
                if lo8 == 0x22 and n == 15:                                 # the prologue's save of the return address: never a call's
                    self.m.stack_written.discard(Memory.phys(r[n]) & ~3)    # argument, though it sits where a fifth one would (cpuDblThink)
                return
            if lo8 in (0x06, 0x16, 0x26, 0x56, 0x66, 0x17, 0x27):         # lds.l / ldc.l gbr, vbr
                v = rd(x, 4); r[n] = (x + 4) & M32
                if lo8 == 0x06: self.mach = v
                elif lo8 == 0x16: self.macl = v
                elif lo8 == 0x26: self.pr = v
                elif lo8 == 0x56: self.fpul = v
                elif lo8 == 0x66: self.set_fpscr(v)
                elif lo8 == 0x27: self.vbr = v
                else: self.gbr = v
                return
        elif hi == 5:
            r[n] = rd(r[m_] + lo4 * 4, 4); return
        elif hi == 6:
            v = r[m_]
            if lo4 == 0: r[n] = s8(rd(v, 1)) & M32; return
            if lo4 == 1: r[n] = s16(rd(v, 2)) & M32; return
            if lo4 == 2: r[n] = rd(v, 4); return
            if lo4 == 3: r[n] = v; return
            if lo4 in (4, 5, 6):
                size = (1, 2, 4)[lo4 - 4]
                x = rd(v, size)
                if m_ == 15 and size == 4 and n != 15: self.m.popped(v, ('r', n))
                if n != m_:
                    r[m_] = (v + size) & M32
                r[n] = (s8(x) if size == 1 else s16(x) if size == 2 else x) & M32
                return
            if lo4 == 7: r[n] = ~v & M32; return
            if lo4 == 8: r[n] = (v & 0xFFFF0000) | ((v & 0xFF) << 8) | ((v >> 8) & 0xFF); return
            if lo4 == 9: r[n] = ((v << 16) | (v >> 16)) & M32; return
            if lo4 == 0xa:
                t = int(v != 0 or self.t != 0); r[n] = (-v - self.t) & M32; self.t = t; return
            if lo4 == 0xb: r[n] = (-v) & M32; return
            if lo4 == 0xc: r[n] = v & 0xFF; return
            if lo4 == 0xd: r[n] = v & 0xFFFF; return
            if lo4 == 0xe: r[n] = s8(v & 0xFF) & M32; return
            if lo4 == 0xf: r[n] = s16(v & 0xFFFF) & M32; return
        elif hi == 7:
            r[n] = (r[n] + s8(lo8)) & M32; return
        elif hi == 8:
            d = lo4
            if n == 0: wr(r[m_] + d, 1, r[0]); return
            if n == 1: wr(r[m_] + d * 2, 2, r[0]); return
            if n == 4: r[0] = s8(rd(r[m_] + d, 1)) & M32; return
            if n == 5: r[0] = s16(rd(r[m_] + d * 2, 2)) & M32; return
            if n == 8: self.t = int(r[0] == (s8(lo8) & M32)); return
            if n in (9, 0xb, 0xd, 0xf):
                take = self.t == (1 if n in (9, 0xd) else 0)
                target = (pc + 4 + s8(lo8) * 2) & M32
                if n in (9, 0xb):                                         # bt, bf: no delay slot
                    if in_slot:
                        raise Stop('branch in a delay slot at %08X' % pc)
                    if take:
                        self.go(target, None, pc)
                    return
                if in_slot:
                    raise Stop('branch in a delay slot at %08X' % pc)
                self.step(in_slot=True)
                if take:
                    self.go(target, None, pc)
                return
        elif hi == 9:
            r[n] = s16(rd(pc + 4 + lo8 * 2, 2)) & M32; return
        elif hi == 0xa:
            return branch_slot((pc + 4 + s12(op & 0xFFF) * 2) & M32, None)
        elif hi == 0xb:
            self.pr = (pc + 4) & M32
            return branch_slot((pc + 4 + s12(op & 0xFFF) * 2) & M32, 'call')
        elif hi == 0xc:
            g = self.gbr
            if n == 0: wr(g + lo8, 1, r[0]); return
            if n == 1: wr(g + lo8 * 2, 2, r[0]); return
            if n == 2: wr(g + lo8 * 4, 4, r[0]); return
            if n == 3: raise Stop('trapa #%d at %08X' % (lo8, pc))
            if n == 4: r[0] = s8(rd(g + lo8, 1)) & M32; return
            if n == 5: r[0] = s16(rd(g + lo8 * 2, 2)) & M32; return
            if n == 6: r[0] = rd(g + lo8 * 4, 4); return
            if n == 7: r[0] = ((pc & ~3) + 4 + lo8 * 4) & M32; return
            if n == 8: self.t = int((r[0] & lo8) == 0); return
            if n == 9: r[0] &= lo8; return
            if n == 0xa: r[0] ^= lo8; return
            if n == 0xb: r[0] |= lo8; return
            a = (g + r[0]) & M32
            v = rd(a, 1)
            if n == 0xc: self.t = int((v & lo8) == 0); return
            if n == 0xd: wr(a, 1, v & lo8); return
            if n == 0xe: wr(a, 1, v ^ lo8); return
            if n == 0xf: wr(a, 1, v | lo8); return
        elif hi == 0xd:
            r[n] = rd(((pc & ~3) + 4 + lo8 * 4) & M32, 4); return
        elif hi == 0xe:
            r[n] = s8(lo8) & M32; return
        elif hi == 0xf:
            return self.fpu(op, n, m_, lo4)
        raise Stop('unknown instruction %04X at %08X' % (op, pc))

    def go(self, target, call, at):
        """A taken branch: inside the function, or out of it (a call, a tail jump, the return)."""
        if call == 'rts' or target == SENTINEL:
            if self.inside and target == self.inside[-1]:
                self.inside.pop()                 # a deep callee returned
                self.m.saved = {a for a in self.m.saved if a >= Memory.phys(self.r[15])}      # what it saved lay below: gone with it
                self.r.written = 0                # and left r4-r7 undefined: what the caller set before it no longer counts
                self.fr.written = self.xf.written = 0
            self.pc = target
            return
        if self.inside and call != 'call':        # inside a deep callee: its branches are its own
            self.pc = target
            return
        if call != 'call' and not (self.lo <= target < self.hi):
            same = (self.lo & 0xE0000000) | (target & 0x1FFFFFFF)      # the function's own code by another mirror of the RAM (a label
            if self.lo <= same < self.hi:                               # ORed with A0000000: the rest of a cache routine runs
                target = same                                           # uncached) is a branch inside it
        if call != 'call' and not (self.lo <= target < self.hi) and target not in self.tails:
            e = shared_epilogue(lambda x: self.m.read(x, 2, fetch=True), target)
            if e:
                self.tails.update(range(target, e, 2))            # another function's epilogue, shared: this function's own ending, run in place
        if call != 'call' and target in self.tails:
            self.pc = target
            return
        if call == 'call' or not (self.lo <= target < self.hi):      # a braf / jmp to an address inside the function is a branch (a jump table, a long goto)
            if self.on_call and self.on_call(self, target, call or 'jump', at):
                return
        self.pc = target

    def div1(self, n, m_):
        r = self.r
        oldq = self.q
        self.q = r[n] >> 31
        tmp2 = r[m_]
        r[n] = ((r[n] << 1) | self.t) & M32
        tmp0 = r[n]
        if oldq == 0:
            if self.mq == 0:
                r[n] = (r[n] - tmp2) & M32; tmp1 = int(r[n] > tmp0)
                self.q = tmp1 if self.q == 0 else int(tmp1 == 0)
            else:
                r[n] = (r[n] + tmp2) & M32; tmp1 = int(r[n] < tmp0)
                self.q = int(tmp1 == 0) if self.q == 0 else tmp1
        else:
            if self.mq == 0:
                r[n] = (r[n] + tmp2) & M32; tmp1 = int(r[n] < tmp0)
                self.q = tmp1 if self.q == 0 else int(tmp1 == 0)
            else:
                r[n] = (r[n] - tmp2) & M32; tmp1 = int(r[n] > tmp0)
                self.q = int(tmp1 == 0) if self.q == 0 else tmp1
        self.t = int(self.q == self.mq)

    def fpu(self, op, n, m_, lo4):
        r, rd, wr = self.r, self.m.read, self.m.write
        if op == 0xF3FD:                                                  # fschg
            self.sz ^= 1; return
        if op == 0xFBFD:                                                  # frchg
            self.fr, self.xf = self.xf, self.fr; self.frbit ^= 1; return
        if lo4 == 0xd:
            k = m_
            if k == 0: self.fr[n] = self.fpul; return                    # fsts
            if k == 1: self.fpul = self.fr[n]; return                    # flds
            if k == 2: self.setq(n, float(s32(self.fpul)), lambda: Fraction(s32(self.fpul))); return   # float
            if k == 3:                                                    # ftrc
                x = self.f(n)
                if x != x: v = 0x80000000
                elif x >= 2147483648.0: v = 0x7FFFFFFF
                elif x <= -2147483648.0: v = 0x80000000
                else: v = int(x) & M32
                self.fpul = v; return
            if k == 4: self.fr[n] ^= 0x80000000; return                  # fneg
            if k == 5: self.fr[n] &= 0x7FFFFFFF; return                  # fabs
            if k == 6:                                                    # fsqrt
                x = self.f(n)
                self.setq(n, math.sqrt(x) if x >= 0 else float('nan'), lambda: Fraction(x), root=True); return
            if k == 8: self.fr[n] = 0; return                            # fldi0
            if k == 9: self.fr[n] = 0x3F800000; return                   # fldi1
            if k == 7:                                                    # fsrra frn: the hardware's 1/sqrt (sh4fpu)
                self.fr[n] = sh4fpu.fsrra(self.fr[n], self.rz()); return
            if k == 0xf and (n & 1) == 0:                                 # fsca fpul,drn: sine and cosine of an angle in 1/65536 turns
                self.fr[n], self.fr[n + 1] = sh4fpu.fsca(self.fpul, self.rz()); return
            if k == 0xe:                                                  # fipr fvm,fvn
                vn, vm = (n >> 2) * 4, (n & 3) * 4
                self.fr[vn + 3] = sh4fpu.fipr(self.fr[vm:vm + 4], self.fr[vn:vn + 4], self.rz(), self.dn()); return
            if k == 0xf and (n & 3) == 1:                                 # ftrv xmtrx,fvn
                vn = (n >> 2) * 4
                self.fr[vn:vn + 4] = sh4fpu.ftrv(self.xf, self.fr[vn:vn + 4], self.rz(), self.dn())
                return
            raise Stop('FPU instruction %04X not implemented (k=%d)' % (op, k))
        if lo4 in (6, 7, 8, 9, 0xa, 0xb, 0xc):
            return self.fmov(op, n, m_, lo4)
        a, b = self.f(n), self.f(m_)
        if lo4 == 0: self.setq(n, a + b, lambda: Fraction(a) + Fraction(b)); return
        if lo4 == 1: self.setq(n, a - b, lambda: Fraction(a) - Fraction(b)); return
        if lo4 == 2: self.setq(n, a * b, lambda: Fraction(a) * Fraction(b)); return
        if lo4 == 3:
            if b == 0:
                self.setf(n, float('nan') if a == 0 or a != a else math.copysign(float('inf'), a) * math.copysign(1, b))
            else:
                self.setq(n, a / b, lambda: Fraction(a) / Fraction(b))
            return
        if lo4 == 4: self.t = int(a == b); return
        if lo4 == 5: self.t = int(a > b); return
        if lo4 == 0xe:                                                     # fmac fr0,frm,frn
            c = self.f(0)
            self.setq(n, c * b + a, lambda: Fraction(c) * Fraction(b) + Fraction(a)); return
        raise Stop('FPU instruction %04X not implemented' % op)

    def fmov(self, op, n, m_, lo4):
        """fmov in both sizes: SZ = 1 moves register pairs (DRn; an odd number names XDn)."""
        r, rd, wr = self.r, self.m.read, self.m.write
        if not self.sz:
            if lo4 == 0xc: self.fr[n] = self.fr[m_]; return
            if lo4 == 8: self.fr[n] = rd(r[m_], 4); return
            if lo4 == 6: self.fr[n] = rd(r[m_] + r[0], 4); return
            if lo4 == 9:
                if m_ == 15: self.m.popped(r[m_], ('fr', n))
                self.fr[n] = rd(r[m_], 4); r[m_] = (r[m_] + 4) & M32; return
            if lo4 == 0xa: wr(r[n], 4, self.fr[m_]); return
            if lo4 == 7: wr(r[n] + r[0], 4, self.fr[m_]); return
            if lo4 == 0xb:
                r[n] = (r[n] - 4) & M32; wr(r[n], 4, self.fr[m_])
                if n == 15: self.m.pushed(r[n], 4, save=m_ >= 12, src=('fr', m_))      # fr12-fr15 are callee-saved: the prologue's
                return

        def get(k):                      # pair k: (high word, low word)
            bank = self.xf if k & 1 else self.fr
            return bank[k & 14], bank[(k & 14) + 1]

        def put(k, hi, lo):
            bank = self.xf if k & 1 else self.fr
            bank[k & 14], bank[(k & 14) + 1] = hi, lo

        # a pair move keeps the singles' order: FR(2n) (or XF(2n)) goes to and from the lower address, as two fmov.s
        # would, in either endianness (hardware and Flycast; KallistiOS loads a natural float[4][4] into XMTRX this way).
        # Only a double's value has FR(2n) as its high word, and this code, built -fpu=single, moves pairs only as data.
        def load(a):
            return rd(a, 4), rd(a + 4, 4)

        def store(a, first, second):
            wr(a, 4, first); wr(a + 4, 4, second)
        if lo4 == 0xc: put(n, *get(m_)); return
        if lo4 == 8: put(n, *load(r[m_])); return
        if lo4 == 6: put(n, *load(r[m_] + r[0])); return
        if lo4 == 9:
            put(n, *load(r[m_])); r[m_] = (r[m_] + 8) & M32; return
        if lo4 == 0xa: store(r[n], *get(m_)); return
        if lo4 == 7: store(r[n] + r[0], *get(m_)); return
        if lo4 == 0xb:
            r[n] = (r[n] - 8) & M32; store(r[n], *get(m_))
            if n == 15: self.m.pushed(r[n], 8)
            return


_ALSO = None


def also():
    """Code that is in memory on every run, from the JSON file SH4SIM_ALSO names ({hex address: hex bytes}); nothing when the variable is
    not set. An overlay's calls into the compiler's runtime helpers, which live in the main executable (tools/overlay/in.sh sets it)."""
    global _ALSO
    if _ALSO is None:
        p = os.environ.get('SH4SIM_ALSO')
        _ALSO = [(int(a, 16), bytes.fromhex(b)) for a, b in json.load(open(p)).items()] if p else []
    return _ALSO


_BODY = {}


def body_before(case_dir='.'):
    """{entry: start} for the functions whose code begins before their entry: `B <start> <size> <name>` lines in functions.txt, the
    `F` line of the same name giving the entry. SHC can lay a loop's body out above the function's address and enter at the loop test
    (Zombie Revenge FUN_0c016d20: the body at 0C016CE0, the entry at 0C016D20, `bt` back up): a branch there is the function's own code,
    not a jump out of it."""
    p = os.path.join(case_dir, 'functions.txt')
    try:
        key = (p, os.path.getmtime(p))
    except OSError:
        return {}
    if key not in _BODY:
        ents, body = {}, {}
        for line in open(p):
            f = line.split()
            if len(f) >= 4 and f[0] == 'F':
                ents[f[3]] = int(f[1], 16)
            elif len(f) >= 4 and f[0] == 'B':
                body[f[3]] = int(f[1], 16)
        _BODY.clear()
        _BODY[key] = {(ents[n] & 0x1FFFFFFF) | 0x0C000000: s for n, s in body.items() if n in ents}      # by the 0C mirror (an 8c list too)
    return _BODY[key]


def run(case, case_dir='.', code=None, deep=False, entry=None, end=None, argc=None, stackfill=None):
    """Run one case. code = (address, bytes) puts other code (a compiled C unit) at its address;
    entry/end then name the function inside it (default: all of it). deep: True runs every call;
    a function of the target address runs the calls it accepts (the rest return the case's values).
    argc: the callee's integer argument count or register set, for its fills through r4-r7; stackfill: whether a callee can write
    through the word at SP (a structure it returns, a stack argument), for the case's poke_stack."""
    mem = Memory()
    mem.hw_model = bool(case.get('hw_model'))             # the display and the timer move (Memory.hw_default)
    path = lambda p: p if os.path.isabs(p) else os.path.join(case_dir, p)
    if case.get('dump'):
        mem.load(RAM_LO, open(path(case['dump']), 'rb').read())
    for a, data in also():
        mem.load(a, data)
    if case.get('exe'):
        mem.load(int(case['base'], 16), open(path(case['exe']), 'rb').read())
    if code:
        mem.load(code[0], code[1])
    entry_, end_ = entry, end
    entry = entry_ if entry_ is not None else (code[0] if code else int(case['entry'], 16))
    end = end_ if end_ is not None else (code[0] + len(code[1]) if code else int(case['end'], 16))
    for a, hexbytes in case.get('poke', {}).items():
        mem.load(int(a, 16), bytes.fromhex(hexbytes))
    for a, vals in case.get('seq_reads', {}).items():
        mem.seq_reads[Memory.phys(int(a, 16))] = [int(v, 16) for v in vals]
    for a, vals in case.get('device_reads', {}).items():
        mem.device_reads[Memory.phys(int(a, 16))] = [int(v, 16) for v in vals]
    mem.writes.clear()
    cpu = CPU(mem)
    bb = {} if code or case.get('lo') else body_before(case_dir)       # the original's own code below its entry (functions.txt `B`)
    k = (entry & 0x1FFFFFFF) | 0x0C000000
    lo = int(case['lo'], 16) if case.get('lo') else ((entry & 0xE0000000) | (bb[k] & 0x1FFFFFFF) if k in bb else entry)
    cpu.lo, cpu.hi = lo, end
    cpu.r[15] = STACK_TOP - 0x100
    if 'sr' in case:                                     # the starting SR (interrupt mask and the rest)
        cpu.set_sr(int(case['sr'], 16))
    for k, v in case.get('regs', {}).items():
        if k.startswith('fr'):
            cpu.fr[int(k[2:])] = f_bits(float(v)) if not isinstance(v, str) else int(v, 16)
        elif k == 'gbr':
            cpu.gbr = int(v, 16)
        elif k == 'vbr':
            cpu.vbr = int(v, 16)
        elif k.startswith('xf'):                          # the back bank (XMTRX) the function starts with
            cpu.xf[int(k[2:])] = f_bits(float(v)) if not isinstance(v, str) else int(v, 16)
        else:
            cpu.r[int(k[1:])] = int(v, 16) & M32
    cpu.pr = SENTINEL
    cpu.spc, cpu.ssr = SENTINEL, cpu.sr()
    if case.get('gbr'):                          # the global base register the function's @(disp,gbr) accesses use
        cpu.gbr = int(case['gbr'], 16) & M32
    cpu.pc = entry
    if case.get('trace'):
        cpu.trace = []
    calls = []
    returns = list(case.get('calls', []))
    entry_r15 = cpu.r[15]
    kept_entry = [cpu.r[i] for i in range(8, 16)]           # r8-r14 and r15: the calling convention hands them back as they came
    mem.frame_top = Memory.phys(cpu.r[15])
    xf_entry = list(cpu.xf)
    given_args = {int(k[1:]) for k in case.get('regs', {}) if re.match(r'r[4-7]$', k)}   # the arguments the case passes in are the function's own
    entry_fargs = [cpu.fr[i] for i in range(4, 12)]   # fr4-fr11 as the case gave them: a float argument register that still holds this was not set by the function
    given_fargs = {int(k[2:]) for k in case.get('regs', {}) if re.match(r'fr(4|5|6|7|8|9|10|11)$', k)}
    after_call = []
    entry_args = [cpu.r[i] for i in range(4, 8)]      # r4-r7 as the case gave them: a call's argument register that still holds this was not set by the function
    post_args = list(entry_args); post_fargs = list(entry_fargs)   # r4-r7 / fr4-fr11 right after the last call
    cpu.r.written = 0                                  # registers written from here on are the function's
    cpu.fr.written = cpu.xf.written = 0
    cpu.r.ever = 0

    def frame_bufs(c):
        """{argument register: [word, ...]} for each of r4-r7 that points into this function's frame: the words from it that the
        body stored since its last call, without a gap (at most 64, below the caller's stack): what it filled for the callee."""
        out = {}
        for i in range(4, 8):
            p = c.r[i] & M32
            if not (c.r[15] & M32) <= p < (entry_r15 & M32) or p & 3:
                continue
            run = []
            while len(run) < 64 and p + 4 * len(run) < (entry_r15 & M32) and Memory.phys(p + 4 * len(run)) in mem.body_written:
                run.append(mem.read(p + 4 * len(run), 4, True))
            out['r%d' % i] = run
        return out

    def frame_masks(bufs, c):
        """For each word of frame_bufs, the bytes of it stored at some time."""
        return {r: [mem.byte_mask((c.r[int(r[1:])] & M32) + 4 * k) for k in range(len(run))] for r, run in bufs.items()}

    took = {}

    def frame_reach(c, target):
        """{argument register: [[offset, word, stored], ...]} for each of r4-r7 that points into this function's frame: the words the
        callee itself reads through it before writing them, found by running the callee (its code in the run's memory, every call it
        makes run too) on a copy of the memory, from this call's registers. offset from the argument; word as the caller left it;
        stored: the caller's body stored it at some time (else it holds what the frame held before: a leftover on both sides).
        A record the callee takes from the frame is compared on what the callee reads of it, gaps and all: the words stored
        right from the argument since the last call miss fields stored after a call that filled the record's start (a C that
        kept those fields in locals passed the record unfilled and was not caught)"""
        lo, hi = c.r[15] & M32, entry_r15 & M32
        took.clear()                     # {register: bytes from it the callee writes}, when its run returns: how far a fill may go
        ptrs = sorted((c.r[i] & M32, i) for i in range(4, 8) if lo <= (c.r[i] & M32) < hi)
        if not ptrs:
            return {}
        m2 = Memory()
        m2.pages = _CowPages(mem.pages)
        m2.stack, m2.hw_model = mem.stack, mem.hw_model
        m2.device_reads = {k: list(v) for k, v in mem.device_reads.items()}
        m2.device_latched = dict(mem.device_latched)
        m2.seq_reads = {k: list(v) for k, v in mem.seq_reads.items()}
        m2.watch = (Memory.phys(lo), Memory.phys(hi))        # the whole frame: a record it points on to may lie below every argument
        c2 = CPU(m2)
        c2.r = _Regs(list(c.r))
        c2.fr, c2.xf = _Regs(list(c.fr)), _Regs(list(c.xf))
        c2.frbit, c2.sz, c2.prec, c2.fpscr_rest = c.frbit, c.sz, c.prec, c.fpscr_rest
        c2.t, c2.s, c2.q, c2.mq, c2.srx = c.t, c.s, c.q, c.mq, c.srx
        c2.gbr, c2.mach, c2.macl, c2.vbr, c2.fpul = c.gbr, c.mach, c.macl, c.vbr, c.fpul
        c2.pr, c2.pc = SENTINEL, target & M32
        try:
            while c2.pc != SENTINEL and c2.steps < 200000:
                c2.step()
        except Stop:
            pass                                 # what it read until it stopped
        if c2.pc == SENTINEL:
            for n, (p, i) in enumerate(ptrs):
                top = ptrs[n + 1][0] if n + 1 < len(ptrs) and ptrs[n + 1][0] != p else hi
                wrote = [a for a in m2.watch_wrote if Memory.phys(p) <= a < Memory.phys(top)]
                if wrote:
                    took['r%d' % i] = max(wrote) - Memory.phys(p) + 4
        out = {}
        for n, (p, i) in enumerate(ptrs):
            top = ptrs[n + 1][0] if n + 1 < len(ptrs) and ptrs[n + 1][0] != p else hi
            words = sorted(a for a in m2.watched if Memory.phys(p) <= a < Memory.phys(top))
            if words:
                out['r%d' % i] = [[a - Memory.phys(p), mem.read(a, 4, True), a in mem.ever_written] for a in words]
        # the records those point on to: a word the callee reads that is itself an address in the frame, and what the callee reads
        # there before the next record starts. Named by the way to it ('r4>0': through offset 0 of r4's record), which does not
        # depend on where each side's compiler put them; at most four pointers deep, a record once
        frame = lambda v: lo <= v < hi and not v & 3
        starts = sorted({p for p, _ in ptrs} | {v for v in (mem.read(a, 4, True) for a in m2.watched) if frame(v)})
        done = {p for p, _ in ptrs}
        todo = [(r, p, rows, 1) for p, i in ptrs for r, rows in [('r%d' % i, out.get('r%d' % i))] if rows]
        while todo:
            name, p, rows, depth = todo.pop(0)
            for off, v, _ in rows:
                if not frame(v) or v in done or depth > 4:
                    continue
                done.add(v)
                top = min([s for s in starts if s > v] or [hi])
                words = sorted(a for a in m2.watched if Memory.phys(v) <= a < Memory.phys(top))
                if words:
                    key = '%s>%d' % (name, off)
                    out[key] = [[a - Memory.phys(v), mem.read(a, 4, True), a in mem.ever_written] for a in words]
                    todo.append((key, v, out[key], depth + 1))
        return out

    def on_call(c, target, kind, at):
        if deep is True or (callable(deep) and deep(target)):   # True: every call; a test: those it accepts
            if kind in ('call', 'jump'):
                c.inside.append(c.pr)            # runs until it returns here (a tail jump: to our caller); not a call out
                if not c.held:                   # what the function had assigned before it: a runtime helper keeps r4-r7 (the call record's 'wr')
                    c.held = (c.r.written, c.fr.written)
            return False
        wrote = c.r.written                      # the registers the function wrote since the last call
        held_r, held_f = c.held or (0, 0)        # and those it wrote before a callee that ran for real since then
        bufs = frame_bufs(c)
        calls.append({'to': '%08X' % (target & M32), 'kind': kind, 'at': '%08X' % (at & M32),
                      'r4-r7': ['%08X' % c.r[i] for i in range(4, 8)],
                      'fr4-fr11': ['%08X' % c.fr[i] for i in range(4, 12)],
                      'chg': [(i in given_args and not after_call) or (c.r[i] != entry_args[i - 4] and c.r[i] != post_args[i - 4]) for i in range(4, 8)],
                      'fchg': [(i in given_fargs and not after_call) or (c.fr[i] != entry_fargs[i - 4] and c.fr[i] != post_fargs[i - 4]) for i in range(4, 12)],
                      # after an earlier mocked call ('later'), the argument registers the function assigned since it ('wr', 'fwr'),
                      # whatever value they hold: a real callee may change r4-r7 and fr4-fr11, so one the function did not assign
                      # again holds nothing it can pass. The register values are left as they are (equiv.set_since)
                      'later': bool(after_call),
                      'wr': [bool((wrote | held_r) >> i & 1) for i in range(4, 8)],
                      'fwr': [bool((c.fr.written | held_f) >> i & 1) for i in range(4, 12)],
                      'stack': '%08X' % mem.read(c.r[15] & M32, 4, True),
                      'stackw': ['%08X' % mem.read((c.r[15] + 4 * k) & M32, 4, True) for k in range(16)],
                      # which of those words this function stored since its last call: the others are leftovers, not arguments
                      'stackchg': [Memory.phys((c.r[15] + 4 * k) & M32) & ~3 in mem.stack_written for k in range(16)],
                      'stackpush': [Memory.phys((c.r[15] + 4 * k) & M32) & ~3 in mem.arg_pushed for k in range(16)],
                      # which of the pushed words the function pops back into the register it pushed from after the call (Memory.popped)
                      'stackspill': [False] * 16,
                      'bufs': bufs, 'bufmask': frame_masks(bufs, c), 'reach': frame_reach(c, target)})
        words = [Memory.phys((c.r[15] + 4 * k) & M32) & ~3 for k in range(16)]
        mem.spill_watch = {w: (mem.push_src[w], calls[-1], k) for k, w in enumerate(words) if w in mem.arg_pushed and w in mem.push_src}
        mem.body_written.clear()
        mem.arg_pushed.clear()
        mem.push_src.clear()
        mem.stack_written.clear()   # words passed on the stack (a 5th argument on)   # the word on top of the stack: the first argument of a variadic call
        if not returns:
            c.r[0] = 0                           # a call the case gives no answer for returns 0 (r0 and fr0): a leftover register is not a result, on the original or on the compiled C
            c.fr[0] = 0
        ret = returns.pop(0) if returns else {}
        if 'r0' not in ret:
            c.r[0] = 0                           # an answer that gives no r0 / fr0: the callee's result is 0, not a leftover register
        if 'fr0' not in ret:
            c.fr[0] = 0
        if 't' in ret:
            c.t = int(ret['t']) & 1              # a hand-written callee that answers in the T flag
        n_args = argc(target & M32) if argc else None             # the callee's integer argument count, or the set of registers it reads
        set_for = [bool(wrote >> i & 1) or (i in given_args and not after_call) for i in range(4, 8)]      # which of r4-r7 were set for this call: the others are leftovers
        for k, v in ret.get('poke_arg', {}).items():             # the callee filled an output slot
            if not set_for[int(k[1:]) - 4]:
                continue                                         # a leftover, not an argument: no fill (circuitDrawMatchInfo -> sprSheetPut,
                                                                 # Virtua Tennis: the original's leftover r5 was an object pointer, the C's was not)
            if n_args is not None and (int(k[1:]) not in n_args if isinstance(n_args, (set, frozenset)) else int(k[1:]) - 4 >= n_args):
                continue                                         # not one of its arguments: the register only holds a leftover
            if not 0x0C000000 <= (c.r[int(k[1:])] & 0x1FFFFFFF) < 0x0E000000:
                continue                                         # a value, not an address in RAM or the stack (angDiff(0, ...): the fill went to
                                                                 # address 0 on one side of a check only, Virtua Tennis playerPut)
            # no further than the callee writes through this argument, where its run showed that: the fill's length is the case's,
            # not the object's, and ran on into the caller's neighbouring locals
            # nor into a register the function saved on entry, when the pointer is into its own frame: where the compiled C keeps a
            # smaller local under its saved return address, the fill overwrote that address on the C's side only
            p = c.r[int(k[1:])] & M32
            room = None
            if (c.r[15] & M32) <= p < (entry_r15 & M32):
                above = [a for a in mem.saved if Memory.phys(p) <= a < Memory.phys(entry_r15)]
                room = min(above) - Memory.phys(p) if above else None
            data = bytes.fromhex(v)[:took.get(k)]
            mem.load(p, data if room is None else data[:room])
        sp_word = mem.read(c.r[15] & M32, 4, True) & M32
        sp_set = calls[-1]['stackchg'][0] if calls else True     # the caller stored the word at SP for this call: else a leftover (endingSceneDraw,
                                                                 # Virtua Tennis: a leftover 8C125E09 got a fill one byte into the game's own table)
        if (ret.get('poke_stack') and (stackfill is None or stackfill(target & M32)) and sp_set and not sp_word & 3
                and 0x0C000000 <= (sp_word & 0x1FFFFFFF) < 0x0E000000):
            # a structure returned by value: the callee fills the buffer the stack word names (not a callee that takes no stack word and
            # returns no structure, and not a word that is a value: the fill went to page 0 on one side only, playerPut case 4)
            mem.load(sp_word, bytes.fromhex(ret['poke_stack']))
        for k, v in ret.items():
            if k in ('poke_arg', 'poke_stack', 't'):
                continue
            if k.startswith('fr'):
                c.fr[int(k[2:])] = f_bits(float(v)) if not isinstance(v, str) else int(v, 16)
            else:
                c.r[int(k[1:])] = int(v, 16) & M32
        c.r.written = 0                                        # the mock's own writes (the answer) are not the function's
        c.fr.written = c.xf.written = 0
        c.held = ()
        post_args[:] = [c.r[i] for i in range(4, 8)]           # a real callee leaves r4-r7 and fr4-fr11 undefined: what still holds these values
        post_fargs[:] = [c.fr[i] for i in range(4, 12)]        # at the next call was not set for it (a leftover, not an argument)
        after_call.append(1)
        if kind == 'jump':                       # a tail jump: the callee returns for us
            c.pc = c.pr
        else:
            c.pc = c.pr                          # the mocked callee returns at once
        return True
    cpu.on_call = on_call
    limit = case.get('steps', 2000000)
    error = None
    try:
        while cpu.pc != SENTINEL:
            if cpu.steps > limit:
                raise Stop('more than %d instructions' % limit)
            cpu.step()
    except Stop as e:
        error = str(e)
    return {'error': error, 'steps': cpu.steps, 'calls': calls, 'sr': '%08X' % cpu.sr(),
            'writes': [['%08X' % a, s, '%0*X' % (s * 2, v)] for a, s, v in mem.writes],
            'devices': [[k, '%08X' % a, s, '%0*X' % (s * 2, v)] for k, a, s, v in mem.devices],
            'cache': [[k, '%08X' % a] for k, a in mem.cache],
            'out': dict({'r%d' % i: '%08X' % cpu.r[i] for i in range(16)},
                        **{'fr%d' % i: '%08X' % cpu.fr[i] for i in range(16)}),     # every register: a routine with @out in its C is compared on the ones it names
            'out_set': {'r0': bool(cpu.r.ever & 1)},               # False: the function never assigned r0 (a call's result counts), it returns what it was given
            'r15_balanced': cpu.r[15] == entry_r15,
            'kept_changed': ['r%d' % i for i in range(8, 16) if cpu.r[i] != kept_entry[i - 8]],      # equiv.same compares them: C that writes one
                                                                                                       # without saving it breaks its caller
            'frame_unset': sorted(mem.frame_unset),      # equiv.caller_stack: a result that changes with them depends on the caller's stack
            'xf': ['%08X' % v for v in cpu.xf], 'xf_changed': cpu.xf != xf_entry,
            'covered': sorted(a for a in cpu.covered if cpu.lo <= a < end),      # from a body laid out before the entry too (functions.txt `B`)
            'reads': mem.reads, 'seq_used': dict(mem.seq_used), 'trace': cpu.trace}


def main(argv):
    if len(argv) < 3 or argv[1] != 'run':
        sys.exit(__doc__)
    case_path = argv[2]
    case = json.load(open(case_path))
    code = None
    if '--bytes' in argv:
        code = (int(argv[argv.index('--at') + 1], 16), open(argv[argv.index('--bytes') + 1], 'rb').read())
    res = run(case, os.path.dirname(os.path.abspath(case_path)), code, '--deep' in argv)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main(sys.argv)
