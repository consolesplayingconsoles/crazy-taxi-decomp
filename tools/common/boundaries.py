#!/usr/bin/env python3
"""Function boundaries from reachability: which code addresses are functions of their own. Run in the repo. Stdlib only.

    python3 tools/common/boundaries.py candidates.txt            report the plan
    python3 tools/common/boundaries.py candidates.txt --apply    write functions.txt (a copy is kept in build/functions.before-boundaries)
    python3 tools/common/boundaries.py --discover --apply
                                                                the two steps above, again and again until a round adds nothing
    python3 tools/common/boundaries.py --discover    print the candidates the listed code points at: one line per address
                                                                (a candidates file; `> candidates.txt` and run the two lines above)

--discover names the addresses to ask about, all of them with no option (discover): what listed code jumps, calls or hands on (Power
Stone 2 0C0B819E, a 42-byte routine two `bra` of its neighbour jump to: unlisted, so the generator wrote the four functions it jumps to
inline), and what only the bytes show (a data table's pointer, a prologue or a leaf after the end of a function, an address the C
names). The part from the bytes is the noisier one: the checks below refuse data, and the plan is read.

candidates.txt: one address per line (hex), optionally followed by a name; # starts a comment. For each address the tool checks
that it begins a function, by what the code can do rather than by how it looks:

  - the function that holds it (the entry whose listed range, or whose gap up to the next entry, contains the address) cannot
    reach it by its own branches: an address that function branches to is a label inside it, not a function;
  - the code from the address reaches a return (rts and its delay slot) without running into another entry or off the end
    of the executable; its size is the end of the last instruction it reaches (a literal pool in the middle does not end it);
  - a jump table of the code does not lead to it (a case of a switch), unless it saves pr: a table of routines leads to routines;
  - a function that jumps through a table (jmp, braf) or calls through a register to an unknown place is reported: its true
    extent needs the table, so the size is only the straight-line part.

The function that holds a new one is cut to what it reaches itself. New entries are named FUN_<address> unless the line
gives a name. The size of an entry is the byte count the C proof runs to (tools/sim/equiv.py), so a changed size is a changed
proof range: re-prove the files of the entries that were cut.
"""
import os as _tp_os, sys as _tp_sys  # noqa: E401  every tools folder on the import path (tools/toolpath.py)
_tp_sys.path.insert(0, _tp_os.path.normpath(_tp_os.path.join(_tp_os.path.dirname(_tp_os.path.abspath(__file__)), '..')))
import toolpath  # noqa: E402,F401
import os
import re
import struct
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shdis
import layout  # noqa: E402
import heartbeat  # noqa: E402

def mirror(a):
    """The address in the 0C mirror of the same RAM (layout.mirror): the build tools work in 0C, a game linked at 8C lists 8c."""
    return (a & 0x1FFFFFFF) | 0x0C000000


# read from the repo this runs in; missed_funcs.py imports _from_bytes and gives it the bytes itself, from anywhere
BASE = mirror(int(open('BASE').read().strip(), 16)) if os.path.exists('BASE') else 0
BIN = open('1ST_READ.BIN', 'rb').read() if os.path.exists('1ST_READ.BIN') else b''


def word(a):
    return struct.unpack_from('<H', BIN, mirror(a) - BASE)[0]


def entries():
    out = []
    for l in open('functions.txt'):
        p = l.split()
        if len(p) >= 4 and p[0] == 'F':
            out.append([mirror(int(p[1], 16)), int(p[2]), p[3]])
    return sorted(out)


_held = {}


def reach(start, stop_at=None, tails=(), funcs=None, bra_tails=()):
    """(end, flags): the end of the code reachable from start by its own branches (calls are not followed), the set of reached
    addresses, and what was seen: 'table' (a jump through a register that is neither a jump table nor an address of this function's
    own code: its arms are followed, shdis.switch_at), 'off' (ran past stop_at or the executable).
    tails: entry addresses a `bra` to is a tail jump into that function, not more of this one (Zombie Revenge 0C04179C ends with
    `bra FUN_0c041f2a`, a function after it: followed, it ran into that entry and seven functions the C calls stayed unlisted).
    bra_tails: the same for an unconditional `bra` only (a conditional branch to it stays a branch of this function): the entries and the
    candidates of the run, when the function walked is a holder (a candidate reached by the holder's `bra` is a tail jump to another
    routine, not a label of the holder)."""
    seen, todo, flags, end = set(), [start], set(), start
    top = BASE + len(BIN)
    # where this function can reach at most: its listed end, else the next entry a jump to which is a tail jump (a jump table's
    # entries and a jump to its own label are read inside this range: shdis.switch_at, shdis.track)
    later = [t for t in set(tails) | set(bra_tails) if t > start]
    hi = stop_at if stop_at is not None else min(later) if later else top
    while todo:
        a = todo.pop()
        regval = {}
        while True:
            if a in seen:
                break
            if a >= top or (stop_at is not None and a >= stop_at):
                flags.add('off')
                break
            seen.add(a)
            w = word(a)
            text, pool, psize, target = shdis.decode(w, a)
            m = text.split()[0] if text else ''
            end = max(end, a + 2)
            shdis.track(regval, text or '', pool, target, BIN, BASE)
            if funcs is not None:
                # data that happens to decode (a table of floats, a model: Zombie Revenge 0C0F4310 and nine more were listed as functions
                # because the walk reached something like a return; the build then rewrote their bytes as branches and pool loads and
                # the game stopped with "memory allocation error"): code calls functions, data "calls" anywhere
                lim = stop_at if stop_at is not None else top
                if not m or m.startswith('.'):
                    flags.add('wild')
                    break
                if m == 'bsr' and target is not None and target not in funcs and not start <= target < lim:
                    flags.add('wild')
                if m == 'bra' and target is not None and target not in funcs and not start <= target < lim:
                    flags.add('wild')
            if m in ('bt', 'bf'):
                if target is not None:
                    if target in tails:                # to another listed function's entry: a conditional tail jump, not more of
                        pass                           # this one (Zombie Revenge 0C086A44 ends a path with `bt FUN_0c08696c`, before it)
                    elif target < start:               # a conditional branch out of the start backwards: no function does that
                        flags.add('back')              # (Crazy Taxi FUN_0c089f4c, a table of words whose first word decodes as bt)
                    else:
                        todo.append(target)
                a += 2
                continue
            if m in ('bt/s', 'bf/s'):
                seen.add(a + 2)
                end = max(end, a + 4)
                if target is not None:
                    if target < start:
                        flags.add('back')
                    else:
                        todo.append(target)
                a += 4
                continue
            if m == 'bra':
                seen.add(a + 2)
                end = max(end, a + 4)
                if target is not None and target >= start and target not in tails and target not in bra_tails:      # a bra before the start, or to another
                    todo.append(target)                                                  # entry, is a tail jump into that function
                break
            if m in ('rts', 'rte'):
                seen.add(a + 2)
                end = max(end, a + 4)
                break
            if m in ('jmp', 'braf'):
                seen.add(a + 2)
                end = max(end, a + 4)
                sw = shdis.switch_at(BIN, BASE, a, start, min(hi, top))
                mj = re.match(r'jmp @r(\d+)$', text)
                v = regval.get(int(mj.group(1))) if mj else None
                if sw:                                 # a jump table: its arms are more of this function
                    todo.extend(sw['targets'])
                elif v is not None and start <= mirror(v) < min(hi, top) and not v & 1:
                    todo.append(mirror(v))             # a jump to its own code, by this or another of its addresses
                else:
                    flags.add('table')                 # through a register nothing explains: the extent is not known
                break
            if m in ('jsr', 'bsr', 'bsrf'):
                seen.add(a + 2)
                end = max(end, a + 4)
                a += 4
                continue
            a += 2
    return end, seen, flags


_LOAD = re.compile(r'^mov\.l @\(0x[0-9a-f]+,pc\),(r\d+)$')
_REGJUMP = re.compile(r'^(?:jsr|jmp) @(r\d+)$')


def discover():
    """{address: (kind, function name, where)}: every address that may start a routine no entry lists, the one search for them.
    From what listed code does: the addresses in a gap (inside no listed range, F entries) that it jumps or calls to (a `bra` or `bsr`,
    or a `jsr` / `jmp` through a register that a `mov.l` from a pool word loaded within the last 16 bytes; a target the entry's own
    branches reach is more of that entry, a `bra` back before its start is a tail jump), and the address in a pool word it loads and
    does not read through (no @rN, @(k,rN) or @(r0,rN) on that register before it is written again), inside a gap or inside another
    entry's range: a routine the game hands on (a callback passed to a call, or stored), which nothing jumps to (830 such on Jet Set
    Radio). From the bytes alone (_from_bytes), for what no listed code names: a data table's pointer, a prologue or a leaf after the
    end of a function, a number the C names; there kind is the reasons and where is None. The checks below refuse what is data."""
    import bisect
    ents = entries()
    known = {e[0] for e in ents}
    ranges = sorted((e[0], e[0] + e[1]) for e in ents)
    first = [r[0] for r in ranges]
    top = BASE + len(BIN)

    def covered(a):
        i = bisect.bisect_right(first, a) - 1
        return i >= 0 and a < ranges[i][1]
    found = {}
    for e in ents:
        end, seen, flags = reach(e[0], tails=known - {e[0]})
        loads = {}
        for a in sorted(seen):
            text, pool, psize, target = shdis.decode(word(a), a)
            if not text:
                continue
            kind, t = None, None
            m = text.split()[0]
            if m in ('bra', 'bsr') and target is not None:
                kind, t = m, mirror(target)
            else:
                ld = _LOAD.match(text)
                if ld and pool is not None and 0 <= mirror(pool) - BASE <= len(BIN) - 4:
                    loads[ld.group(1)] = (a, struct.unpack_from('<I', BIN, mirror(pool) - BASE)[0])
                    continue
                rj = _REGJUMP.match(text)
                if rj and rj.group(1) in loads and a - loads[rj.group(1)][0] <= 16:
                    kind, t = 'pool ' + m, mirror(loads[rj.group(1)][1])
            if t is None or t in seen or t % 2 or not BASE <= t < top or covered(t) or t in found:
                continue
            found[t] = (kind, e[2], a)
        order = sorted(seen)
        for i, a in enumerate(order):
            text, pool, psize, target = shdis.decode(word(a), a)
            ld = _LOAD.match(text or '')
            if not ld or pool is None or not 0 <= mirror(pool) - BASE <= len(BIN) - 4:
                continue
            r = ld.group(1)
            t = mirror(struct.unpack_from('<I', BIN, mirror(pool) - BASE)[0])
            if t in known or t in seen or t % 2 or not BASE <= t < top or t in found:
                continue
            through = False
            for b in order[i + 1:i + 9]:
                tx = shdis.decode(word(b), b)[0] or ''
                ops = tx.split(None, 1)[1] if ' ' in tx else ''
                if re.search(r'@\(?(?:[^,()]*,)?%s\)?(?![0-9])' % r, ops) and not re.match(r'(?:jsr|jmp) @', tx):
                    through = True
                    break
                if re.search(r',%s$' % r, ops):          # written again: the value is gone
                    break
            if not through:
                found[t] = ('pool value', e[2], a)
    for x, (near, why) in sorted(_from_bytes(BIN, BASE, [tuple(e) for e in ents]).items()):
        if mirror(x) not in found:
            found[mirror(x)] = ('; '.join(sorted(why))[:100], near, None)
    return found


def _from_bytes(exe, base, funcs):
    """{address: (the entry it follows or is inside, {reasons})}: where code no entry owns may start a routine, from the bytes and the
    entries funcs [(address, size, name)] sorted: words pointing into a gap, a prologue or a tiny leaf right after something that ends
    a function, a word pointing inside a listed body, an address the C names. Candidates only: the plan checks each one
    (main), and missed_funcs.py prints the same ones."""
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
    import bisect
    sizes_all = {a: s_ for a, s_, n in funcs}
    def owner(x):
        i = bisect.bisect_right(starts, x) - 1
        return starts[i] if i >= 0 else None

    def in_body(x, f):                             # x inside f's analysed bytes (its own switch tables live there)
        return f is not None and f <= x < f + sizes_all.get(f, 0)


    def hw(x):                                     # outside the executable (an odd length, a gap at either end): no instruction
        return struct.unpack_from('<H', exe, x - base)[0] if 0 <= x - base <= len(exe) - 2 else 0xFFFF

    PUSH = {0x4f22} | {0x2f06 | (r << 4) for r in range(8, 15)} | {0xff0b | (r << 4) for r in range(12, 16)}
    # sts.l pr,@-r15 / mov.l rN,@-r15 / fmov.s frN,@-r15 (fr12-fr15: Virtua Tennis 8c0c4c84 saves fr15 first)
    def ends(op):                                  # rts, a tail jump (jmp @rN, braf rN) or bra: a delay slot follows
        return op == 0x000b or op & 0xf0ff in (0x402b, 0x0023) or op >> 12 == 0xa


    def looks_like_entry(x):                       # right after an ending branch and its delay slot, or a prologue
        return (x >= base + 4 and ends(hw(x - 4))) or hw(x) in PUSH or (hw(x) >> 8 == 0x7f and hw(x) & 0x80)
    found = {}
    # 1. pointers into gaps (any 4-byte-aligned word, with the cached/uncached mirrors folded)
    for o in range(0, len(exe) - 3, 4):
        v = struct.unpack_from('<I', exe, o)[0]
        t = (v & 0x1fffffff) | (base & 0xe0000000)
        if base <= t < end and not t & 1:
            g = in_gap(t)
            if g and hw(t) not in (0x0009, 0xeeee, 0x0000) and not in_body(base + o, owner(t)) and \
                    (small(g) or looks_like_entry(t)):       # in a big gap only what looks like an entry
                found.setdefault(t, set()).add('pointed to from %08x' % (base + o))
    # 2. a function start or a tiny leaf, right after something that ends a function: an rts and its
    #    delay slot, nop/0xEEEE padding, or a literal-pool word holding an address
    def after_end(x):
        if x >= base + 4 and ends(hw(x - 4)):
            return True
        if hw(x - 2) in (0x0009, 0xeeee, 0x0000):     # nop, 0xEEEE or zero padding
            return True
        if not x & 3:
            w = struct.unpack_from('<I', exe, x - 4 - base)[0]
            return base <= ((w & 0x1fffffff) | (base & 0xe0000000)) < base + 0x1000000
        return False
    for lo, hi, name in filter(small, gaps):
        for x in range(lo, hi - 2, 2):
            if not after_end(x):
                continue
            if hw(x) in PUSH or (hw(x) >> 8 == 0x7f and hw(x) & 0x80):     # add #-n,r15
                found.setdefault(x, set()).add('function start')
            elif hw(x) >> 12 == 0xd and hw(x + 2) == 0x000b:
                found.setdefault(x, set()).add('leaf: pool load + rts')
    # 3. pointers into an analysed body (not its start): a merged function, if it looks like an entry
    sizes = {a: s_ for a, s_, n in funcs}
    names = {a: n for a, s_, n in funcs}
    for o in range(0, len(exe) - 3, 4):
        v = struct.unpack_from('<I', exe, o)[0]
        t = (v & 0x1fffffff) | (base & 0xe0000000)
        if not (base <= t < end) or t & 1 or t in sizes:
            continue
        f = owner(t)
        if f is None or not (f < t < f + sizes[f]) or owner(base + o) == f:
            continue
        if looks_like_entry(t):
            found.setdefault(t, set()).add('pointed to from %08x, inside %s (merged?)' % (base + o, names[f]))
    # 4. numbers the C names (src/*.c, once there is C): a call or a table through an address no word holds (Virtua Tennis: a call to
    #    8c0c4c84, floats read at 8c089f00 with the function 8c089f20 behind them; the build copied each up to the next entry as data).
    #    A number at a pool word also gives the first function start after it in the same gap.
    LIT = re.compile(r'(?<![\w.])0[xX]([0-9A-Fa-f]{7,8})\b(?![.\w])')
    for f in sorted(layout.c_files()):
        for i, line in enumerate(open(f, errors='replace'), 1):
            if line.lstrip().startswith(('/*', '*', '//')):
                continue
            for m in LIT.finditer(line):
                v = int(m.group(1), 16)
                t = (v & 0x1fffffff) | (base & 0xe0000000)
                g = in_gap(t) if base <= t < end and not t & 1 and (v >> 24) in (0x0c, 0x8c, 0xac) else None
                if not g or not small(g):          # a big gap is data the C reads by address (Virtua Tennis: 50 such after _mvsto2b)
                    continue
                why = 'named in %s:%d' % (os.path.basename(f), i)
                if looks_like_entry(t):
                    found.setdefault(t, set()).add(why)
                    continue
                for x in range(t + 2, g[1] - 2, 2):
                    if hw(x) in PUSH or (hw(x) >> 8 == 0x7f and hw(x) & 0x80):
                        found.setdefault(x, set()).add('after a pool %s' % why)
                        break
    out = {}
    for x in found:
        g = in_gap(x)
        out[x] = (g[2] if g else names.get(owner(x), '?'), found[x])
    return out


def table_cases():
    """{address: the jump}: every case a jump table of the code leads to (shdis.switch_at at each `jmp @rN` and `braf rN`), whether or
    not its function is listed yet. A switch's table is a row of addresses in the code, so the search of the bytes names each case; a case
    listed before its function is found cuts that function down to the part before it."""
    top, out = BASE + len(BIN), {}
    for o in range(0, len(BIN) - 1, 2):
        w = BIN[o] | BIN[o + 1] << 8
        if w & 0xF0FF not in (0x402B, 0x0023):
            continue
        pc = BASE + o
        sw = shdis.switch_at(BIN, BASE, pc, max(BASE, pc - 0x400), min(top, pc + 0x4000))
        for t in sw['targets'] if sw else ():
            out.setdefault(mirror(t), pc)
    return out


def saves_pr(a):
    """The code at a opens a frame that saves pr (`sts.l pr,@-r15` among its first pushes): a routine of its own, wherever its address
    was found. A case of a switch runs in its function's frame and saves none, so a table of addresses that leads here is a table of
    routines."""
    a = mirror(a)
    for k in range(8):
        if not BASE <= a + 2 * k <= BASE + len(BIN) - 2:
            return False
        op = word(a + 2 * k)
        if op == 0x4F22:
            return True
        if not ((op & 0xFF0F) == 0x2F06 or (op & 0xFF0F) == 0xFF0B or ((op & 0xFF00) == 0x7F00 and op & 0x80)):
            return False                    # past the pushes
    return False


def not_an_entry(a, size):
    """Why code at a, reached by its own branches up to size bytes, is a piece of a function that starts earlier, or None (the three
    wrong Virtua Tennis entries of 2026-10-31): an undecodable word before its first branch (8c0886cc, the low half of a pointer word
    read as add #-12,r15), a register popped it never pushed (8c0b5cca pops the pr its fileLoad wrapper pushed), a register read before
    anything writes it, outside the arguments (8c0d2b02 reads r2, set by the mov.l just before it). The last two are classify.py's rules."""
    import classify
    x = a
    while x < a + size:
        text = shdis.decode(word(x), x)[0]
        if not text or text.startswith('.'):
            return 'no instruction at %08x: data' % x
        if text.split()[0] in ('bt', 'bf', 'bt/s', 'bf/s', 'bra', 'braf', 'jmp', 'jsr', 'bsr', 'bsrf', 'rts', 'rte'):
            break
        x += 2
    if 16 in classify.pops_unsaved(BIN, BASE, a, size):     # pr only: r8-r14 popped unpushed was also seen in proven functions
        return 'pops pr, which it never pushed'             # (Virtua Tennis FUN_8c07f038, Crazy Taxi bootSelectDevice)
    if classify.entry_input(BIN, BASE, a, size):
        return 'reads a register before anything writes it (not an argument)'
    return None


def not_code(a, seen, data):
    """Why the words reached from a are no function, or None: a return or jump whose delay slot holds no instruction (a table of
    numbers whose `000B` reads as rts), or, for an address listed as data (`D`), a stub that jumps away with registers it pushed
    still pushed."""
    pushed = 0
    for x in sorted(seen):
        text = shdis.decode(word(x), x)[0]
        if not text or text.startswith('.'):
            return 'no instruction at %08x: data' % x
        pushed += bool(re.search(r',@-r15$', text)) - bool(re.search(r'@r15\+,', text))
    if data and pushed > 0 and any(re.match(r'jmp @r\d+$', shdis.decode(word(x), x)[0]) for x in seen):
        return 'listed as data, and jumps away with a register left pushed: a stub kept as words'
    return None


def name_given(n):
    """A name the candidates file gave (not the FUN_<address> placeholder, which follows the mirror functions.txt uses)."""
    return not n.startswith('FUN_')


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    if argv[1] == '--discover' and '--apply' in argv:      # rounds: a new entry's code names further routines
        os.makedirs('build', exist_ok=True)
        path = os.path.join('build', 'candidates.txt')
        count = lambda text: sum(1 for l in text.split('\n') if l.startswith('F '))
        for n in range(1, 51):
            before = open('functions.txt').read()
            print('round %d: %d functions listed, discovering' % (n, count(before)), flush=True)
            with open(path, 'w') as f:
                subprocess.run([sys.executable, os.path.abspath(__file__)] + [a for a in argv[1:] if a != '--apply'], stdout=f, check=True)
            with open(path) as f:
                print('round %d: judging %d candidates' % (n, sum(1 for l in f if l.split('#')[0].strip())), flush=True)
            subprocess.run([sys.executable, os.path.abspath(__file__), path, '--apply'], check=True)
            after = open('functions.txt').read()
            print('round %d: %d function(s) added' % (n, count(after) - count(before)), flush=True)
            if after == before:
                print('%d rounds, the last added nothing' % n)
                return
        sys.exit('[ERROR] still adding entries after 50 rounds: read build/candidates.txt')
    if argv[1] == '--discover':
        for t, (kind, name, a) in sorted(discover().items()):
            print('%08x  # %s' % (t, '%s from %s at %08x' % (kind, name, a) if a is not None else '%s (near %s)' % (kind, name)))
        return
    import bisect
    apply = '--apply' in argv
    cands = []
    for l in open(argv[1]):
        l = l.split('#')[0].strip()
        if l:
            p = l.split()
            cands.append((mirror(int(p[0], 16)), p[1] if len(p) > 1 else None))
    ents = entries()
    starts = [e[0] for e in ents]
    known = {e[0] for e in ents}
    plan, cuts, rows = [], {}, []
    heartbeat.start()
    heartbeat.phase('judging candidates')
    cases = {t: pc for t, pc in table_cases().items() if not saves_pr(t)}      # a routine behind a table of routines is no case
    for a, name in sorted(set(cands)):
        if a in cases and a not in known and not name:
            rows.append((a, 'not a function', '-', 'a case of the jump at %08x' % cases[a]))
    cands = [(a, name) for a, name in cands if a not in cases or a in known or name]
    asked, listed = known | set(c for c, _ in cands), set(starts)
    data = {mirror(int(l.split()[1], 16)) for l in open('functions.txt') if l.startswith('D ')}
    for k, (a, name) in enumerate(sorted(set(cands))):
        heartbeat.step(k + 1, len(cands), '%08x' % a)
        if a in known:
            rows.append((a, 'already an entry', '', ''))
            continue
        i = bisect.bisect_left(starts, a) - 1        # the last entry before a (a is no entry): found by search
        holder = ents[bisect.bisect_left(starts, starts[i])] if i >= 0 and a < BASE + len(BIN) else None
        why = []
        if holder:
            if holder[0] not in _held:            # one walk a holding function: a whole-game list asks about the same one many times
                _held[holder[0]] = reach(holder[0], stop_at=None, bra_tails=asked - {holder[0]})
            hend, hseen, hflags = _held[holder[0]]
            if a in hseen:
                rows.append((a, 'label inside %s' % holder[2], '', 'reached by its own branches'))
                continue
        j = bisect.bisect_right(starts, a)
        nxt_entry = starts[j] if j < len(starts) else BASE + len(BIN)
        end, seen, flags = reach(a, stop_at=nxt_entry, tails=listed - {a}, funcs=asked)
        size = end - a
        if 'off' in flags:
            rows.append((a, 'not a function', holder[2] if holder else '-', 'runs into the next entry'))
            continue
        if 'wild' in flags:
            rows.append((a, 'not a function', holder[2] if holder else '-', 'calls or jumps to a place that is no function, or holds a word that is no instruction: data'))
            continue
        if 'back' in flags:
            rows.append((a, 'not a function', holder[2] if holder else '-', 'a conditional branch leaves it backwards'))
            continue
        if size < 4:
            rows.append((a, 'too small', '', ''))
            continue
        # a candidate given a name keeps it: hand-written asm has its own conventions
        why = None if name else not_code(a, seen, a in data) or not_an_entry(a, size)
        if why:
            rows.append((a, 'not a function', holder[2] if holder else '-', why if 'data' in why else why + ': the function starts earlier'))
            continue
        note = 'jump table: size is the straight-line part' if 'table' in flags else ''
        plan.append((a, size, name or 'FUN_%08x' % a))
        rows.append((a, 'function', holder[2] if holder else '(gap)', 'size %d %s' % (size, note)))
        if holder and a < holder[0] + holder[1]:      # only a start inside its listed size cuts it: one in the gap after it leaves the
            hend, hseen, hflags = reach(holder[0], bra_tails=asked - {holder[0]})    # size alone (Virtua Tennis cpuSglAimTable, 18,398 bytes of jump-table code,
            cuts[holder[0]] = hend - holder[0]        # would have been cut to the 8,762 its own branches reach)
    kept, inner = [], set()            # a new start inside another new function's reach is a label of it, not a function (Virtua Tennis:
    for a, s, n in sorted(plan):       # state handlers behind one jump table that branch into each other)
        if kept and a < kept[-1][0] + kept[-1][1]:
            inner.add(a)
            continue
        kept.append((a, s, n))
    plan = kept
    rows = [(a, 'label inside a new function', '', '') if a in inner else r for r in rows for a in [r[0]]]
    for a, kind, holder, note in rows:
        print('%08x  %-24s %-24s %s' % (a, kind, holder, note))
    print('%d new functions, %d entries cut' % (len(plan), len(cuts)))
    if not apply:
        return
    os.makedirs('build', exist_ok=True)
    src = open('functions.txt').read().split('\n')
    open('build/functions.before-boundaries', 'w').write('\n'.join(src))
    out = []
    # functions.txt keeps the game's own mirror (8c for a game linked at 8C010000); the analysis above works in 0C
    top = next((int(l.split()[1], 16) & 0xE0000000 for l in src if l.startswith('F ')), 0x0C000000)
    own = lambda a: (a & 0x1FFFFFFF) | top
    newl = {a: 'F %08x %d %s' % (own(a), s, n if name_given(n) else 'FUN_%08x' % own(a)) for a, s, n in plan}
    for l in src:
        p = l.split()
        if len(p) >= 4 and p[0] == 'F' and mirror(int(p[1], 16)) in cuts:
            e = next(e for e in ents if e[0] == mirror(int(p[1], 16)))
            if cuts[e[0]] < e[1]:
                l = 'F %s %d %s' % (p[1], cuts[e[0]], p[3])
        out.append(l)
    allf = [(mirror(int(l.split()[1], 16)), 0 if l.startswith('D ') else 1, l) for l in out if l.startswith(('F ', 'D '))]
    allf += [(a, 1, l) for a, l in newl.items()]
    other = [l for l in out if l.strip() and not l.startswith(('F ', 'D '))]      # comments and anything else stay at the top
    open('functions.txt', 'w').write(''.join(l + '\n' for l in other) + ''.join(l + '\n' for _, _, l in sorted(allf)))
    print('functions.txt written')


if __name__ == '__main__':
    main(sys.argv)
