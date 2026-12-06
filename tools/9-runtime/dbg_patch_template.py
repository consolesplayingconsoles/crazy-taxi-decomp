#!/usr/bin/env python3
"""dbg_patch_template.py: the debug payload (serial_payload/) put into the executable the build wrote. Stdlib only.

THIS FILE IS A TEMPLATE and is never edited in a game's repo. The game's copy is gen_dbg_patch.py beside it: this file with the two
values under GAME filled in for the game. PROMPT_serial_debug.md writes it; `--gen` rewrites everything but its GAME block from this
file, after the skill's tools are copied in, so the game keeps its values and the tool stays the skill's. The skill ships no gen_ file.
While there is no copy, or its values are empty, SERIAL_DEBUG=1 stops the build and names what is missing.

SERIAL_DEBUG=1 in .env (or the environment) makes the build from C (the end of tools/8-build/mbuild.py) put the payload into
build/mbuild/game.bin; 0 or no line builds without it. serial_debug.py talks to the result over the console's serial port.

    python3 tools/9-runtime/dbg_patch_template.py --gen [FILE]   write gen_dbg_patch.py: this file with the GAME block of the copy
                                                                 there now (or of FILE, or the empty one)
    python3 tools/9-runtime/gen_dbg_patch.py                     compile and link the payload alone, to check it
    python3 tools/9-runtime/gen_dbg_patch.py --room              what in the executable names an address inside the payload's room

The payload is polled from two functions, so a game that stops drawing can still be looked into: one every drawing loop reaches, and
one the vertical blank reaches. A break there runs the payload with the registers of whatever was interrupted. If the vertical
blank's chain runs its function with interrupts blocked, that second point never fires; the first one still does.

The patch: the executable's first 12 bytes (six nops) become a jump to the payload, which is appended after the executable. At boot the
payload copies itself to its room, sets up the serial port and the break controller, and jumps back to the executable's 13th byte.
"""
import os
import re
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import toolpath  # noqa: E402,F401

# ---- GAME: the two values below are this game's. PROMPT_serial_debug.md says how each is found and checked. ----
BASE = None             # where the payload runs: 8 KB of RAM nothing in the game uses, as an uncached address (0xAC......)
POLLED = None           # (the function every drawing loop reaches, the function the vertical blank reaches), names in the link map
# ---- end of GAME ----

PAYLOAD = os.path.join(HERE, 'serial_payload')
MAGIC = 0x44424731
ROOM = 0x2000
SPARE = 0x0E00                      # of the room, left for the payload's variables (about 2 KB) and its stack
OUT = 'build/dbg'
EXE = 'build/mbuild/game.bin'
MAP = 'build/mbuild/game.map'
TEMPLATE = os.path.join(HERE, 'dbg_patch_template.py')
GEN = os.path.join(HERE, 'gen_dbg_patch.py')
GAME_BLOCK = re.compile(r'^# ---- GAME:.*?^# ---- end of GAME ----\n', re.M | re.S)
GEN_LINE = ('# GENERATED: dbg_patch_template.py with this game\'s GAME block. Edit only that block; '
            'python3 tools/9-runtime/dbg_patch_template.py --gen rewrites the rest.\n')


def need_game():
    """Stop with what is missing while the GAME values are empty."""
    missing = [n for n, v in (('BASE', BASE), ('POLLED', POLLED)) if not v]
    if missing:
        sys.exit('[ERROR] %s under GAME is empty: this game has no tools/9-runtime/gen_dbg_patch.py, or its values are not filled. Run '
                 'tools/9-runtime/PROMPT_serial_debug.md for this game, or set SERIAL_DEBUG=0 in .env.' % ' and '.join(missing))


def gen(source=None, template=TEMPLATE, out=GEN):
    """Write the game's copy: the template with the GAME block of `source`, by default the copy there now, else the empty one."""
    with open(template) as f:
        text = f.read()
    block = GAME_BLOCK.search(text).group(0)
    source = source or (out if os.path.exists(out) else None)
    if source:
        with open(source) as f:
            m = GAME_BLOCK.search(f.read())
        if not m:
            sys.exit('[ERROR] %s has no GAME block' % source)
        block = m.group(0)
    first, rest = text.split('\n', 1)
    with open(out, 'w') as f:
        f.write(first + '\n' + GEN_LINE + GAME_BLOCK.sub(lambda _: block, rest, 1))
    return out


def exe_base(path='BASE'):
    """Where the executable is linked, as a cached address, from the repo's BASE file."""
    with open(path) as f:
        return 0x80000000 | (int(f.read().strip(), 16) & 0x1FFFFFFF)


def patch(game, image, poll, poll2=0, base=None):
    """The executable with the image appended and a jump to it over its first 12 bytes."""
    base = exe_base() if base is None else base
    if game[:12] != b'\x09\x00' * 6:
        sys.exit('[ERROR] the executable does not start with six nops: the jump would overwrite code')
    if len(image) < 20 or struct.unpack_from('<I', image, 4)[0] != MAGIC:
        sys.exit('[ERROR] the payload image has no header (entry.src must be linked first)')
    image = bytearray(image + b'\0' * (-len(image) % 4))
    if len(image) > ROOM - SPARE:
        sys.exit('[ERROR] the payload is %d bytes: its room holds %d' % (len(image), ROOM - SPARE))
    struct.pack_into('<III', image, 8, poll, len(image), poll2)
    body = bytearray(game + b'\0' * (-len(game) % 4))
    at = base + len(body)
    body[:12] = struct.pack('<4HI', 0xD001, 0x402B, 0x0009, 0x0009, at)       # mov.l @(8,pc),r0 / jmp @r0 / nop / nop / .long at
    return bytes(body + image)


def address(name, map_path):
    if re.match(r'(0x)?[0-9A-Fa-f]{8}$', name) or name == '0':
        return int(name, 16)
    if os.path.exists(map_path):
        with open(map_path, errors='replace') as f:
            for line in f:
                m = re.match(r"\s*_(\S+)\s+H'([0-9A-Fa-f]{8})\s+(ENT|DAT)\b", line)
                if m and m.group(1) == name:
                    return int(m.group(2), 16)
    sys.exit('[ERROR] %s is not in %s' % (name, map_path))


def fill(text, base, resume):
    """entry.src with the game's three words in it."""
    for token, value in (('@BASE@', base), ('@TOP@', base + ROOM), ('@RESUME@', resume)):
        text = text.replace(token, '%08X' % value)
    return text


def before_patch(code, load):
    """The executable without the payload, when it already has it: the jump at its start says where the payload begins."""
    if code[:4] == struct.pack('<2H', 0xD001, 0x402B):
        return code[:struct.unpack_from('<I', code, 8)[0] - load]
    return code


def room_users(code, load, base):
    """The offsets in `code` (linked at `load`) holding a word that points into the payload's room: something there would meet it."""
    lo, hi = base & 0x1FFFFFFF, (base & 0x1FFFFFFF) + ROOM
    return [o for o in range(0, len(code) - 3, 2) if lo <= struct.unpack_from('<I', code, o)[0] & 0x1FFFFFFF < hi
            and struct.unpack_from('<I', code, o)[0] >> 24 in (0x0C, 0x8C, 0xAC)]


def build_payload():
    need_game()
    import equiv
    sdk, rel = equiv.sdk_env()
    os.makedirs(OUT + '/payload', exist_ok=True)
    resume = exe_base() + 12
    for f in ('entry.src', 'payload.c', 'sh4.c', 'payload.h'):
        with open(os.path.join(PAYLOAD, f)) as src, open('%s/payload/%s' % (OUT, f), 'w') as dst:
            dst.write(fill(src.read(), BASE, resume))
    objs = ['entry', 'payload', 'sh4']          # entry first: the image starts with its header
    # the linker reads a number only when it starts with a digit: 0AC00A000
    sub = ['elf', 'start P,C,D,B(0%08X)' % BASE, 'output payload.elf', 'print payload.map']
    sub += ['input %s.obj' % o for o in objs] + ['exit']
    with open(OUT + '/payload/payload.sub', 'w') as f:
        f.write('\n'.join(sub) + '\n')
    tool = 'wibo "/sdk/%s/%%s.exe"' % rel
    steps = ['set -e', 'rm -f *.obj payload.elf payload.bin', 'export SHC_LIB="$TW" SHC_INC="$TW" SHC_TMP="Z:\\\\tmp"',
             tool % 'asmsh' + ' entry.src -object=entry.obj -cpu=sh4 -endian=little > entry.log 2>&1 || { cat entry.log; exit 1; }']
    for c in ('payload', 'sh4'):
        steps.append(tool % 'shc' + ' %s.c -object=%s.obj -cpu=sh4 -endian=little -optimize=1 > %s.log 2>&1 || { cat %s.log; exit 1; }'
                     % (c, c, c, c))
    steps += [tool % 'lnk' + ' -subcommand=payload.sub > lnk.log 2>&1 || true',
              tool % 'elf2bin' + ' -s 0%08X payload.elf payload.bin > elf2bin.log 2>&1 || true' % BASE]
    r = subprocess.run(['docker', 'run', '--rm', '-v', sdk + ':/sdk:ro', '-v', os.path.abspath(OUT + '/payload') + ':/app', '-w', '/app',
                        '-e', 'TW=Z:' + ('/sdk/' + rel).replace('/', '\\'), os.environ.get('DC_TOOLS_IMAGE', 'dc-tools'),
                        'bash', '-c', '\n'.join(steps)], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if r.returncode:
        sys.exit('[ERROR] the payload does not compile:\n' + r.stdout + r.stderr)
    log = open(OUT + '/payload/lnk.log', errors='replace').read()
    if 'UNDEFINED' in log or not os.path.exists(OUT + '/payload/payload.bin'):
        sys.exit('[ERROR] the payload does not link:\n' + log)
    with open(OUT + '/payload/payload.bin', 'rb') as f:
        return f.read()


def wanted(env_file='.env'):
    """SERIAL_DEBUG: from the environment, else the .env line. 0 or none is off, 1 is on, anything else stops the build."""
    value = os.environ.get('SERIAL_DEBUG')
    if value is None and os.path.exists(env_file):
        with open(env_file) as f:
            for line in f:
                m = re.match(r'\s*SERIAL_DEBUG=\s*"?([^"\n#]*)', line)
                if m:
                    value = m.group(1).strip()
    if value in (None, '', '0'):
        return False
    if value != '1':
        sys.exit('[ERROR] SERIAL_DEBUG is %r: 0 or 1' % value)
    return True


def apply(exe, map_path):
    """The payload into the executable the build just wrote, in place: it keeps its name, so what takes it needs to know nothing."""
    need_game()
    polled = [address(n, map_path) for n in POLLED]
    image = build_payload()
    with open(exe, 'rb') as f:
        game = f.read()
    out = patch(game, image, polled[0], polled[1])
    with open(exe, 'wb') as f:
        f.write(out)
    return 'SERIAL_DEBUG: the payload is in %s (%d bytes more), polled from %08X and %08X' % (exe, len(out) - len(game), polled[0], polled[1])


if __name__ == '__main__':
    if sys.argv[1:2] == ['--gen'] and len(sys.argv) <= 3:
        print('wrote ' + gen(sys.argv[2] if len(sys.argv) == 3 else None))
    elif sys.argv[1:] == ['--room']:
        need_game()
        path = EXE if os.path.exists(EXE) else '1ST_READ.BIN'
        with open(path, 'rb') as f:
            data = f.read()
        data = before_patch(data, exe_base())
        users = room_users(data, exe_base(), BASE)
        print('%s: %d word(s) point into %08X-%08X' % (path, len(users), BASE, BASE + ROOM))
        for o in users[:40]:
            print('  %08X  %08X' % (exe_base() + o, struct.unpack_from('<I', data, o)[0]))
    else:
        print('payload: %d bytes' % len(build_payload()))
