#!/usr/bin/env python3
"""sdk_identical.py: open functions whose bytes are verbatim in the SDK's own compiled library code. Run in the repo. Stdlib only.

    python3 tools/1-2-baseline/sdk_identical.py <SDK dir> [<SDK dir> ...]

Scans every library and object file (*.lib, *.a, *.obj, *.o, *.elf) under the directories you give and looks for each function of
16 bytes or more that is not done yet (padding nops at its end ignored). A function whose bytes appear in a library are the library's
own code: nothing to decompile, a decomp links the library. Writes sdk-identical.txt (name, size, file, offset in the file); progress.py
counts the names as done, in a row of their own (they are not C). Hand-written assembly the SDK ships only as object code (a maths
library, startup code) is the usual case. Compiled game code never matches: its literal pools hold addresses of the game.
A second pass takes what is still open and allows the linker's own changes: a call it relaxed (jsr @rN in the library, bsrf rN in the
game), a pool load whose displacement moved, and literal-pool words (addresses the linker filled in), any of them alone or together.
Those lines end in "relaxed".
"""
import os as _tp_os, sys as _tp_sys  # noqa: E401  every tools folder on the import path (tools/toolpath.py)
_tp_sys.path.insert(0, _tp_os.path.normpath(_tp_os.path.join(_tp_os.path.dirname(_tp_os.path.abspath(__file__)), '..')))
import toolpath  # noqa: E402,F401
import os
import sys

if len(sys.argv) < 2:
    sys.exit(__doc__)
exe = open('1ST_READ.BIN', 'rb').read()
base = int(open('BASE').read().strip(), 16)
equivalent = set(open('tests/equivalent.txt').read().split()) if os.path.exists('tests/equivalent.txt') else set()
verified = set(l.strip() for l in open('sdk-verified.txt') if l.strip() and not l.startswith('#')) if os.path.exists('sdk-verified.txt') else set()
funcs = [(l.split()[3], int(l.split()[1], 16), int(l.split()[2])) for l in open('functions.txt') if l.startswith('F ')]
todo = [(n, a, s) for n, a, s in funcs if n not in equivalent and n not in verified]
files = []
for root in sys.argv[1:]:
    for dp, _, fs in os.walk(os.path.expanduser(root)):
        for f in fs:
            if f.lower().endswith(('.lib', '.a', '.obj', '.o', '.elf')):
                p = os.path.join(dp, f)
                if os.path.getsize(p) < 150_000_000:
                    files.append(p)
buf = bytearray(); starts = []
import hashlib
seen_files = set()
for p in sorted(files):
    data = open(p, 'rb').read()
    h = hashlib.sha1(data).digest()
    if h in seen_files:          # the same library in another SDK release or copy: scanned once
        continue
    seen_files.add(h)
    starts.append((len(buf), p)); buf += data + b'\xff' * 16
buf = bytes(buf)
import bisect
offs = [s for s, _ in starts]
out = []
found = {}
def find(b):
    at = buf.find(b)             # at any offset: a library archive does not align its members (_quick_odd_mvn at 23471 in sh4plfzz.lib)
    if at < 0:
        return None
    i = bisect.bisect_right(offs, at) - 1
    return os.path.basename(starts[i][1]), at - starts[i][0]
def trimmed(a, s):
    b = exe[a - base:a - base + s]
    while len(b) >= 2 and b[-2:] == b'\x09\x00':
        b = b[:-2]
    return b
for n, a, s in todo:
    b = trimmed(a, s)
    if len(b) < 24:
        continue
    hit = find(b)
    if hit:
        found[n] = (s,) + hit
# a routine the function list cut in two (or more): consecutive functions where one runs on into the next (it does not end in a
# return or a jump). Windows of up to 4 of them are searched as one piece, and every member of a matching window is the library's code.
def ends_in_flow_stop(a, s):
    w = [int.from_bytes(exe[a - base + s - 2 * k - 2:a - base + s - 2 * k], 'little') for k in range(3)]       # the last three words
    stops = lambda x: x in (0x000B, 0x002B) or (x & 0xF0FF) == 0x402B or (x & 0xF0FF) == 0x0023 or (x & 0xF000) == 0xA000
    return any(stops(x) for x in w)
allf = sorted(funcs, key=lambda f: f[1])
todo_names = set(n for n, a, s in todo)
i = 0
while i < len(allf):
    j = i
    while j + 1 < len(allf) and allf[j][1] + allf[j][2] == allf[j + 1][1] and not ends_in_flow_stop(allf[j][1], allf[j][2]):
        j += 1
    chain = allf[i:j + 1]
    if len(chain) > 1:
        for x in range(len(chain)):
            for y in range(x + 1, min(len(chain), x + 4)):
                members = chain[x:y + 1]
                if not any(m[0] in todo_names and m[0] not in found for m in members):
                    continue
                b = trimmed(members[0][1], sum(m[2] for m in members))
                if len(b) >= 24:
                    hit = find(b)
                    if hit:
                        for m in members:
                            if m[0] in todo_names and m[0] not in found:
                                found[m[0]] = (m[2],) + hit
    i = j + 1
# the linker's relaxation: the library's jsr @rN became bsrf rN, pool loads moved, pool words hold the linked addresses
import struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shdis
def pool_words(a, b):
    """The addresses of the literal-pool halfwords the function at a (bytes b) loads from: words the linker fills in. Only an
    instruction control flow reaches names one: a constant after the return that decodes as a load (the low half of the float 0.01)
    named two more words, and those were left out of the comparison."""
    pools = set()
    for pc in sorted(shdis.reachable(exe, base, a, a + len(b))):
        _, pool, ps, _ = shdis.decode(struct.unpack_from('<H', exe, pc - base)[0], pc)
        if pool is not None and a <= pool < a + len(b):
            pools.update(range(pool, pool + ps, 2))
    return pools
def relaxed_same(a, b, lib, pools):
    """b: the game's bytes at a; lib: the library's bytes of the same length. True when every difference is one the linker makes:
    a pool word it filled in, a call it relaxed, a pool load whose displacement moved. A function that differs only in its pool
    words is the library's code too (Zombie Revenge FUN_0c0ef250 and FUN_0c0efd04 in sh4plfzz.elf: no call of theirs relaxed, and
    the pass that asked for one left them out). The exact pass runs first, so b and lib always differ somewhere here."""
    addr = lambda v: v == 0 or (v >> 24) in (0x0C, 0x8C, 0xAC)
    for k in range(0, len(b), 2):
        x = struct.unpack_from('<H', b, k)[0]; y = struct.unpack_from('<H', lib, k)[0]
        if x == y:
            continue
        if (a + k) in pools:
            continue
        w = ((a + k) & ~3) - a              # a pool word no reachable load reads (the compiler left it), holding an address in the game and
        if 0 <= w <= len(b) - 4:            # an address or 0 in the library: the linker filled it in (Zombie Revenge syTmrGenMicroToCount: _divls, _modls)
            gv, lv = struct.unpack_from('<I', b, w)[0], struct.unpack_from('<I', lib, w)[0]
            if gv and addr(gv) and addr(lv):
                continue
        if (x & 0xF0FF) == 0x0003 and (y & 0xF0FF) == 0x400B and (x >> 8) & 15 == (y >> 8) & 15:
            continue
        if (x & 0xF000) == 0xD000 and (y & 0xF000) == 0xD000 and (x & 0x0F00) == (y & 0x0F00):
            continue
        return False
    return True
relaxed_found = {}
for n, a, s in todo:
    if n in found:
        continue
    b = trimmed(a, s)
    if len(b) < 24:
        continue
    pools = pool_words(a, b)
    at = buf.find(b[:8])
    while at >= 0:               # every place that starts the same way: a cap made the result depend on how many SDK directories were given
        if relaxed_same(a, b, buf[at:at + len(b)], pools):
            i = bisect.bisect_right(offs, at) - 1
            relaxed_found[n] = (s, os.path.basename(starts[i][1]), at - starts[i][0])
            break
        at = buf.find(b[:8], at + 1)
for n, (s, f, o) in found.items():
    out.append((n, s, f, o))
# an earlier run may have been given other SDK directories: its lines stay while their function is still open (Virtua Tennis lost
# _quick_evn_mvn, setjmp and two more, found in sh4plfzz.lib and sh4nlfzz.lib, when a later run was given the NAOMI and r10.1 trees only)
open_names = set(n for n, a, s in todo)
this_run = set(o[0] for o in out) | set(relaxed_found)
kept = [l for l in (open('sdk-identical.txt').read().splitlines() if os.path.exists('sdk-identical.txt') else [])
        if l.strip() and not l.startswith('#') and l.split()[0] in open_names and l.split()[0] not in this_run]
open('sdk-identical.txt', 'w').write('# functions whose bytes are verbatim in the SDK\'s compiled library code (tools/1-2-baseline/sdk_identical.py): name size file offset\n'
                                     + ''.join('%s %d %s %d\n' % o for o in out)
                                     + ''.join('%s %d %s %d relaxed\n' % ((n,) + v) for n, v in sorted(relaxed_found.items()))
                                     + ''.join(l + '\n' for l in kept))
print('%d of %d open functions (24 bytes or more) are the SDK library\'s own code: %d bytes (sdk-identical.txt); %d more after the linker\'s relaxation (%d bytes)'
      % (len(out), len(todo), sum(o[1] for o in out), len(relaxed_found), sum(v[0] for v in relaxed_found.values())))
