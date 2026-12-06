#!/usr/bin/env python3
"""List code the analysis did not make into functions. Stdlib only.

    missed_funcs.py [--targets] <1ST_READ.BIN> <base hex> <functions.txt>

--targets lists only the addresses listed code calls, branches or tail-jumps to (a pool word loaded into the register of a jsr/jmp
counts) where no entry starts: short, and each one is reached for certain. Review each like the others before adding it.

Every function in functions.txt owns its bytes up to the next entry, but its analysed size (column
3) usually ends earlier: the rest is its literal pool and padding. Sometimes it is another function
the analysis never reached (a callback only reached through a table, a getter only called through a
literal pool). Those break C units, which must start and end on function boundaries. Candidates, in
the gap after a function's analysed end:
  - an address some pointer-sized word in the executable points at (callbacks, tables, pools),
    unless that word sits in the same function's own bytes (its switch jump table);
  - a typical function start (saving r8-r14 or pr, or making stack room);
  - a tiny leaf: a literal-pool load straight followed by rts (getters, setters);
  - an address a word elsewhere points at INSIDE a function's analysed body, where code starts
    right after an rts or looks like a function start: two functions the analysis merged into one
    (typical for entries of a function-pointer table in the data area, reached only through data).
Patterns are searched only in small gaps (pools and padding, under 2 KB); in a big gap (data, or a
whole function the analysis never reached: a 21 KB one has been seen) only a pointed-to address
that looks like an entry counts.
Review each before adding it to functions.txt as "F <addr> <size> FUN_<addr>"; then re-run
split_asm.py and build.sh (still MATCH).
"""
import os as _tp_os, sys as _tp_sys  # noqa: E401  every tools folder on the import path (tools/toolpath.py)
_tp_sys.path.insert(0, _tp_os.path.normpath(_tp_os.path.join(_tp_os.path.dirname(_tp_os.path.abspath(__file__)), '..')))
import toolpath  # noqa: E402,F401
import layout  # noqa: E402
import os, struct, sys

TARGETS = '--targets' in sys.argv
if TARGETS:
    sys.argv.remove('--targets')
if len(sys.argv) != 4:
    sys.exit(__doc__)
exe = open(sys.argv[1], 'rb').read()
base = int(sys.argv[2], 16)
funcs = sorted((int(l.split()[1], 16), int(l.split()[2]), l.split()[3]) for l in open(sys.argv[3]) if l.startswith('F '))
end = base + len(exe)
gaps = []                                      # every gap; small ones (under 2 KB) are pools and
for i, (a, size, name) in enumerate(funcs):     # padding, a big one is data or whole missed functions
    nxt = funcs[i + 1][0] if i + 1 < len(funcs) else end
    if a + size < nxt:
        gaps.append((a + size, nxt, name))
small = lambda g: g[1] - g[0] < 0x800

def in_gap(x):
    lo, hi = 0, len(gaps)
    while lo < hi:
        mid = (lo + hi) // 2
        if gaps[mid][1] <= x: lo = mid + 1
        else: hi = mid
    return gaps[lo] if lo < len(gaps) and gaps[lo][0] <= x < gaps[lo][1] else None

starts = [a for a, s, n in funcs]
if TARGETS:
    # --targets: only the addresses listed code calls, branches or tail-jumps to (bsr, bra, bt, bf, or jsr/jmp through a pool word loaded
    # just before) where no entry starts: a function the analysis never listed but listed code plainly reaches
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sim'))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import shdis
    import classify
    entry = set(starts)
    CODE = layout.region('code') or (0, 0)
    reach = {}
    for a, size, name in funcs:
        if a + size > end:
            continue
        loads = {}                                 # register -> the pool word a mov.l @(disp,pc) just put there
        for pc in sorted(classify.reachable(exe, base, a, size)):      # only the code control flow reaches: pool words are not branches
            w = struct.unpack_from('<H', exe, pc - base)[0]
            text, pool, psize, target = shdis.decode(w, pc)
            op = text.split()[0] if text else ''
            if pool is not None and psize == 4 and op == 'mov.l' and base <= pool < end - 3:
                loads[w >> 8 & 15] = (struct.unpack_from('<I', exe, pool - base)[0] & 0x1fffffff) | (base & 0xe0000000)
            elif op in ('jsr', 'jmp') and (w >> 8 & 15) in loads:
                target = loads[w >> 8 & 15]
            elif w >> 12 not in (0x8, 0x9, 0xa, 0xb, 0xc, 0xd, 0xf):      # any other use of the register in the Rn field may change it (an
                loads.pop(w >> 8 & 15, None)                                    # index or offset added to a table's base): what was loaded is gone
            if op in ('bsr', 'bra', 'bt', 'bf', 'bt/s', 'bf/s', 'jsr', 'jmp') and target is not None and base <= target < end \
                    and target not in entry and not (a <= target < a + size) and in_gap(target) \
                    and (not CODE[1] or CODE[0] <= (0x0C000000 | (target & 0x1FFFFFFF)) < CODE[1]):      # into code no entry owns
                reach.setdefault(target, set()).add('%s from %s' % (op, name))
    for t in sorted(reach):
        print('%08x  %s' % (t, '; '.join(sorted(reach[t]))[:110]))
    print('%d targets with no entry' % len(reach), file=sys.stderr)
    sys.exit(0)
import boundaries  # noqa: E402  the search rules live there
found = boundaries._from_bytes(exe, base, funcs)
for x in sorted(found, key=lambda x: (not any(r.startswith('pointed') for r in found[x][1]), x)):
    print('%08x  after %-24s %s' % (x, found[x][0], '; '.join(sorted(found[x][1]))[:100]))
print('%d candidates' % len(found), file=sys.stderr)
