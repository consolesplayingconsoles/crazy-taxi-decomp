#!/usr/bin/env python3
"""classify.py: which functions can have Equivalent C written for them (tools/sim/equiv.py), and which not. Run in the repo.

    python3 tools/5-generated/classify.py [name ...]     (no names: every function of at most 128 bytes, as a table)

Reads each function's disassembly and says "ok" or "blocked: <why>" before anyone writes C:
  FPU register banks, matrix and vector instructions (frchg, fschg, ftrv, fipr, XMTRX), prefetch, trapa, sleep, tas: SHC's own intrinsics
  (umachine.h / smachine.h in the SDK: ftrv, fipr, mtrx4mul, ld_ext, st_ext, add4, sub4, get_fpscr, set_fpscr, prefetch, tas, trapa, sleep): not blocked
  fsrra, fsca: the simulator has no such instruction
  system registers and cache (ldc, stc, ocbi, pref, movca, trapa, sleep, GBR/VBR moves): not C; moving SR to or
  from a register is fine (SHC's get_imask/set_imask, get_cr/set_cr; the simulator keeps SR)
  fipr, fmac: ok, but the cases use values that are exact in float (fipr sums with one rounding)
No C form: a control register this compiler has no intrinsic for (a banked register, DBR, SSR, SPC, SGR: not in smachine.h or
umachine.h, which hold the intrinsics for SR, VBR, GBR, sleep, trapa, tas and prefetch). no_c_form() names the instruction, and
only instructions control flow reaches are read (data inside a function, such as a jump table, decodes as instructions otherwise). progress.py counts these functions as done: no C form.
No C form, by register convention: a function that reads r0-r3 or r8-r14 it never writes, or whose first use of the T flag is a read
(bt, bf, movt, rotcl, rotcr, addc, subc, negc, div1 before anything sets it), takes that register or flag from its caller or from a helper
it calls. Assembly routines did this; SHC reaches them from C through #pragma inline_asm and #pragma regsave/noregsave (see the messages in
shc/bin/shcerr.msg), and C itself has no way to take a flag as an argument or return one.
A function that takes a variable argument list, or passes the address of its own stack area on, cannot
be told from the disassembly: the first case that differs shows it.
"""
import os as _tp_os, sys as _tp_sys  # noqa: E401  every tools folder on the import path (tools/toolpath.py)
_tp_sys.path.insert(0, _tp_os.path.normpath(_tp_os.path.join(_tp_os.path.dirname(_tp_os.path.abspath(__file__)), '..')))
import toolpath  # noqa: E402,F401
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shdis
import shcruntime

BLOCK = (('ldtlb', 'MMU'),)           # everything else has an intrinsic or an inline assembly wrapper (gen_equiv)
NOTE = (('fipr', 'fipr: exact-in-float values'), ('fmac', 'fmac: exact-in-float values'))


NO_C_FORM = ('bank', 'dbr', 'ssr', 'spc', 'sgr')      # GBR and VBR have intrinsics (get_gbr, set_vbr...) when smachine.h / umachine.h are included


def reachable(exe, base, a, sz):
    """The addresses of the instructions control flow reaches from the entry, delay slots included: the one walk every tool uses
    (shdis.reachable), which follows branches inside the function and jump tables through their entries. Data inside a function (a
    jump table, constants after a branch) decodes as instructions if it is read in a straight line, so a decoder must only look at
    these."""
    return shdis.reachable(exe, base, a, a + sz)


INPLACE = ('shll', 'shlr', 'shal', 'shar', 'shll2', 'shlr2', 'shll8', 'shlr8', 'shll16', 'shlr16', 'rotl', 'rotr', 'rotcl', 'rotcr', 'dt')
INPLACE2 = ('add', 'addc', 'addv', 'sub', 'subc', 'subv', 'and', 'or', 'xor', 'shad', 'shld')     # the destination is read too


def register_inputs(exe, base, a, sz):
    """Registers r0-r3 and r8-r14 that the function reads and never writes anywhere (stack saves and restores aside): their value
    is whatever the caller left there, an input of a custom calling convention. C has no way to say it, so the function has no C
    form. Only the instructions control flow reaches are looked at, so data decoded as code does not count."""
    import re
    defs, uses = set(), set()
    pure = ('mov', 'mov.b', 'mov.w', 'mov.l', 'mova', 'movt', 'sts', 'stc', 'neg', 'not', 'extu.b', 'extu.w', 'exts.b', 'exts.w', 'swap.b', 'swap.w', 'float')
    for pc in sorted(reachable(exe, base, a, sz)):
        t = shdis.decode(struct.unpack_from('<H', exe, pc - base)[0], pc)[0]
        mn, _, ops = t.partition(' ')
        ops = ops.split(';')[0].strip()
        if mn in ('bsr', 'jsr', 'bsrf'):
            defs.add(0)                                          # the callee leaves its return value in r0
        if not ops or '@-r15' in ops or '@r15+' in ops:
            continue
        parts = [x.strip() for x in re.split(r',(?![^(]*\))', ops)]
        last = parts[-1]
        dest = last if re.fullmatch(r'r\d+', last) and not mn.startswith(('cmp', 'tst', 'lds', 'ldc', 'jmp', 'jsr', 'bsr', 'bra')) else None
        zeroing = mn in ('xor', 'sub', 'subc') and len(parts) == 2 and parts[0] == parts[1]        # xor r1,r1: sets it, reads nothing
        if dest and (zeroing or not (mn in INPLACE or (mn in INPLACE2 and len(parts) == 2))):
            defs.add(int(dest[1:]))                              # changed in place (add #28,r12; shll r1) is a use, not a definition: the
                                                                 # incoming value goes on (Zombie Revenge FUN_0c0f1ef4 keeps a buffer in r12)
        for x in parts:
            if len(parts) == 2 and x == parts[0] and re.fullmatch(r'r\d+', x) and re.search(r'@\(?[^,]*r15', parts[1]) and mn.startswith('mov'):
                continue                                         # a store to the stack frame: a spill, not a use
            for r in re.findall(r'\br(\d+)\b', x):
                if zeroing:
                    continue
                if dest and x == dest and mn in pure:
                    continue
                uses.add(int(r))
    return sorted(r for r in uses if r not in defs and (r <= 3 or 8 <= r <= 14))


T_READERS = ('bt', 'bf', 'bt/s', 'bf/s', 'movt', 'rotcl', 'rotcr', 'addc', 'subc', 'negc', 'div1')
T_WRITERS = ('cmp/eq', 'cmp/ge', 'cmp/gt', 'cmp/hi', 'cmp/hs', 'cmp/pl', 'cmp/pz', 'cmp/str', 'tst', 'dt', 'shll', 'shlr', 'shal', 'shar',
             'rotl', 'rotr', 'sett', 'clrt', 'div0s', 'div0u', 'addv', 'subv', 'tas.b', 'fcmp/eq', 'fcmp/gt')


def t_input(exe, base, a, sz):
    """True when the first instruction from the entry that touches the T flag reads it (a flag the caller or a helper it calls left)."""
    pc = a
    while pc < a + sz:
        t = shdis.decode(struct.unpack_from('<H', exe, pc - base)[0], pc)[0]
        op = t.split()[0]
        if op in T_READERS:
            return True
        if op in T_WRITERS:
            return False
        if op in ('rts', 'rte', 'jmp', 'bra', 'braf'):
            return False                                     # control left before any use of T
        pc += 2
    return False


def entry_input(exe, base, a, sz):
    """True when, going from the entry to the first branch, an instruction reads r0-r3, fr0-fr3 or fr12-fr15 before anything has written
    it: the register holds a value the caller put there (a custom convention; r4-r7 and fr4-fr11 are the arguments, and fr12-fr15 are the
    callee's to save, which compiled C only does with a push: Virtua Tennis nl_objput_mv_send_p2 reads them from the routine before it)."""
    import re
    defs = set()
    fdefs = set()
    fstop = False
    fpure = ('fmov', 'fmov.s', 'fldi0', 'fldi1', 'float', 'fsca', 'fsts')
    pc = a
    stop_after = None
    pure = ('mov', 'mov.b', 'mov.w', 'mov.l', 'mova', 'movt', 'sts', 'stc', 'neg', 'not', 'extu.b', 'extu.w', 'exts.b', 'exts.w', 'swap.b', 'swap.w', 'float')
    while pc < a + sz:
        t = shdis.decode(struct.unpack_from('<H', exe, pc - base)[0], pc)[0]
        mn, _, ops = t.partition(' ')
        ops = ops.split(';')[0].strip()
        if mn in ('frchg', 'fschg'):
            fstop = True                                             # the float register names change meaning from here on: stop looking at them
        if mn in ('bsr', 'jsr', 'bsrf'):
            defs.add(0)
        if ops and '@-r15' not in ops and '@r15+' not in ops:
            parts = [x.strip() for x in re.split(r',(?![^(]*\))', ops)]
            last = parts[-1]
            dest = last if re.fullmatch(r'r\d+', last) and not mn.startswith(('cmp', 'tst', 'lds', 'ldc', 'jmp', 'jsr', 'bsr', 'bra')) else None
            for k, x in enumerate(parts):
                if len(parts) == 2 and x == parts[0] and re.fullmatch(r'r\d+', x) and re.search(r'@\(?[^,]*r15', parts[1]) and mn.startswith('mov'):
                    continue                                         # a store to the stack frame: a spill
                for r in re.findall(r'\br(\d+)\b', x):
                    if dest and x == dest and k == len(parts) - 1 and mn in pure:
                        continue                                     # the destination only: `exts.w r0,r0` reads r0 as its source
                    if int(r) <= 3 and int(r) not in defs:
                        return True
            if re.fullmatch(r'dr\d+', last) and mn in fpure:        # a pair written at once (fsca fpul,drN; fmov in pair mode)
                fdefs.update((int(last[2:]), int(last[2:]) + 1))
            fdest = last if re.fullmatch(r'fr\d+', last) and mn.startswith(('f', 'float')) and mn not in ('fcmp/eq', 'fcmp/gt', 'flds') else None
            for x in ([] if fstop else parts):
                for r in re.findall(r'\bfr(\d+)\b', x):
                    if fdest and x == fdest and mn in fpure:
                        continue
                    if (int(r) <= 3 or 12 <= int(r) <= 15) and int(r) not in fdefs:
                        return True
            if fdest:
                fdefs.add(int(fdest[2:]))
            if dest:
                defs.add(int(dest[1:]))
        op = mn
        if stop_after is not None:
            return False
        if op in ('bt', 'bf', 'bra', 'bsr', 'jsr', 'jmp', 'rts', 'rte', 'braf', 'bsrf'):
            return False                                             # control leaves before any such read
        if op in ('bt/s', 'bf/s'):
            stop_after = pc + 2
        pc += 2
    return False


def address_table(exe, base, a, sz):
    """True when the function starts with two 32-bit words that are addresses inside the executable: a table of pointers (a jump table, a
    list of handlers) the function list took for code."""
    inside = lambda w: base <= w < base + len(exe)
    if sz == 4:
        # a single address: its high half, read as an instruction, is no instruction (Zombie Revenge 0x0c01a988 is `bra` and 0x0c01)
        w0 = struct.unpack_from('<I', exe, a - base)[0]
        return inside(w0) and shdis.decode(w0 >> 16, a + 2)[0].startswith('.word')
    if sz < 8:
        return False
    w0, w1 = struct.unpack_from('<II', exe, a - base)
    return inside(w0) and inside(w1)


def fr_inputs(exe, base, a, sz):
    """fr12-fr15 that the function reads and never writes anywhere: the caller left them (C passes floats in fr4-fr11, and fr12-fr15 are
    the callee's to save). entry_input() sees only the reads before the first branch; this one the whole function. A function that
    switches banks (frchg), names them by pair or vector (dr12, dr14, fv12) or as xd/xf, or moves fr12-fr15 in pair mode (fschg) is left alone."""
    import re
    reads, writes = set(), set()
    pcs = sorted(reachable(exe, base, a, sz))
    decoded = [shdis.decode(struct.unpack_from('<H', exe, pc - base)[0], pc)[0] for pc in pcs]
    pairmode = any(t.startswith('fschg') for t in decoded)      # fmov moves pairs there (fr12 is dr12): a move of fr12-fr15 says nothing
    for t in decoded:
        mn, _, ops = t.partition(' ')
        ops = ops.split(';')[0].strip()
        if mn == 'frchg' or re.search(r'\b(dr1[2-5]|fv12|xd\d+|xf\d+)\b', ops):
            return []
        if pairmode and mn.startswith('fmov') and re.search(r'\bfr1[2-5]\b', ops):
            return []
        if not ops or '@-r15' in ops or '@r15+' in ops:
            continue
        parts = [x.strip() for x in re.split(r',(?![^(]*\))', ops)]
        last = parts[-1]
        dest = last if re.fullmatch(r'fr\d+', last) and mn.startswith(('f', 'float')) and mn not in ('fcmp/eq', 'fcmp/gt', 'flds', 'ftst') else None
        inplace = mn in ('fadd', 'fsub', 'fmul', 'fdiv', 'fmac', 'fneg', 'fabs', 'fsqrt', 'fsrra')      # changed in place: a read too
        for x in parts:
            for r in re.findall(r'\bfr(\d+)\b', x):
                r = int(r)
                if 12 <= r <= 15:
                    if x == dest and not inplace and mn in ('fmov', 'fmov.s', 'fldi0', 'fldi1', 'float', 'fsts'):
                        writes.add(r)
                    elif x == dest:
                        reads.add(r)
                        writes.add(r)
                    else:
                        reads.add(r)
    return sorted(reads - writes)


def sp_from_memory(exe, base, a, sz):
    """True when the function loads the stack pointer from memory (`mov.l @(4,r0),r15`): it returns on a stack it takes from a saved
    context, which C cannot do. A pop (`@r15+`) and `mov r14,r15` (the frame pointer) are ordinary."""
    import re
    for pc in sorted(reachable(exe, base, a, sz)):
        t = shdis.decode(struct.unpack_from('<H', exe, pc - base)[0], pc)[0]
        mn, _, ops = t.partition(' ')
        ops = ops.split(';')[0].strip()
        m = re.fullmatch(r'(@.+),r15', ops)
        if mn in ('mov.l', 'mov.w', 'mov.b') and m and m.group(1) != '@r15+':
            return True
    return False


def _uses_defs(mn, ops):
    """(registers r0-r15 the instruction reads, the register it writes or None) for one decoded instruction."""
    import re
    ops = ops.split(';')[0].strip()
    if not ops:
        return set(), None
    parts = [x.strip() for x in re.split(r',(?![^(]*\))', ops)]
    last = parts[-1]
    if last.endswith('@-r15') or '@-r15' in last:                   # a push: the value saved is not a use that matters here
        return set(), None
    pure = ('mov', 'mov.b', 'mov.w', 'mov.l', 'mova', 'movt', 'sts', 'stc', 'neg', 'not', 'extu.b', 'extu.w', 'exts.b', 'exts.w', 'swap.b', 'swap.w', 'float')
    dest = last if re.fullmatch(r'r\d+', last) and not mn.startswith(('cmp', 'tst', 'lds', 'ldc', 'jmp', 'jsr', 'bsr', 'bra')) else None
    uses = set()
    for x in parts:
        for r in re.findall(r'\br(\d+)\b', x):
            if dest and x == dest and mn in pure:
                continue
            uses.add(int(r))
    return uses, (int(dest[1:]) if dest else None)


_NAMES = None
def _name_at(addr):
    global _NAMES
    if _NAMES is None:
        _NAMES = {}
        if os.path.exists('functions.txt'):
            for l in open('functions.txt'):
                p = l.split()
                if len(p) >= 4 and p[0] == 'F':
                    _NAMES[int(p[1], 16)] = p[3]
    return _NAMES.get(addr) or _NAMES.get((addr & 0x1FFFFFFF) | (min(_NAMES) & 0xE0000000) if _NAMES else addr)


def _call_target(exe, base, a, pc, mn, ops, tgt, reach=None):
    """The address a call at pc goes to, when the code says it (bsr, or jsr/bsrf through a register loaded from the pool just before).
    reach: the function's reached instructions (reachable): a word outside them is data, and is not read as the load."""
    import re
    if mn == 'bsr':
        return tgt
    m = re.match(r'@?r(\d+)', ops.strip())
    if not m:
        return None
    rn = m.group(1)
    for k in range(pc - 2, max(a, pc - 128) - 2, -2):
        if reach is not None and k not in reach:
            continue
        t = shdis.decode(struct.unpack_from('<H', exe, k - base)[0], k)
        mm = re.match(r'mov\.l\s+@\(0x[0-9a-f]+,pc\),r%s\b' % rn, t[0])
        if mm and t[1] is not None:
            v = struct.unpack_from('<I', exe, t[1] - base)[0]
            return v if mn == 'jsr' else (pc + 4 + v) & 0xFFFFFFFF
        if re.search(r',r%s\b' % rn, t[0].split(';')[0]):
            return None
    return None


_SPANS = None
def _custom_callee(exe, base, addr):
    """True for a callee that takes registers or the T flag on entry (an assembly routine with its own convention)."""
    global _SPANS
    if _SPANS is None:
        _SPANS = {}
        if os.path.exists('functions.txt'):
            for l in open('functions.txt'):
                p = l.split()
                if len(p) >= 4 and p[0] == 'F':
                    _SPANS[int(p[1], 16)] = int(p[2])
    sz = _SPANS.get(addr) or (_SPANS.get((addr & 0x1FFFFFFF) | (min(_SPANS) & 0xE0000000)) if _SPANS else None)
    if sz and addr not in _SPANS:
        addr = (addr & 0x1FFFFFFF) | (min(_SPANS) & 0xE0000000)
    if not sz:
        return False
    return bool(register_inputs(exe, base, addr, sz) or entry_input(exe, base, addr, sz) or t_input(exe, base, addr, sz))


def callee_keeps(exe, base, a, sz):
    """A register r1-r7 the function reads after a call to an assembly routine with its own convention, on some path, without having
    written it since: it relies on that routine keeping a register the calling convention lets a callee change. None when there is none.
    A call to an ordinary function does not count: SHC can be told which registers a library routine keeps (#pragma regsave), so
    compiled C may rely on it."""
    word = lambda pc: struct.unpack_from('<H', exe, pc - base)[0]
    end = a + sz
    seen = {}
    reach = reachable(exe, base, a, sz)
    work = [(a, frozenset())]
    while work:
        pc, clob = work.pop()
        while a <= pc < end and pc in reach:
            if pc in seen and clob <= seen[pc]:
                break
            seen[pc] = clob | seen.get(pc, frozenset())
            t, _, _, tgt = shdis.decode(word(pc), pc)
            mn, _, ops = t.partition(' ')
            delay = mn in ('bra', 'bsr', 'bt/s', 'bf/s', 'jsr', 'jmp', 'rts', 'rte', 'braf', 'bsrf')
            steps = [(mn, ops)]
            if delay and pc + 2 < end:
                t2 = shdis.decode(word(pc + 2), pc + 2)[0]; m2, _, o2 = t2.partition(' ')
                steps = [(m2, o2), (mn, ops)]                       # the delay slot runs before the branch takes effect
            for m_, o_ in steps:
                u, d = _uses_defs(m_, o_)
                hit = sorted(r for r in u if r in clob)
                if hit:
                    return hit[0]
                if d is not None:
                    clob = clob - {d}
                if '@r15+' in o_:                                   # a pop restores the register it names
                    import re
                    mm = re.search(r'@r15\+,r(\d+)', o_)
                    if mm: clob = clob - {int(mm.group(1))}
            if mn in ('bsr', 'jsr', 'bsrf'):
                ta = _call_target(exe, base, a, pc, mn, ops, tgt, reach) or 0
                nm = _name_at(ta) or ''
                # only an assembly routine with its own convention counts (the compiler's runtime helpers keep r2-r7 by theirs)
                if not shcruntime.is_runtime(nm) and _custom_callee(exe, base, ta):
                    clob = clob | frozenset(range(1, 8))
                else:
                    clob = frozenset()
            if mn in ('bt', 'bf', 'bt/s', 'bf/s') and tgt is not None and a <= tgt < end:
                work.append((tgt, clob))
            if mn in ('bra',) and tgt is not None:
                if a <= tgt < end: work.append((tgt, clob))
                break
            if mn in ('rts', 'rte', 'jmp', 'braf'):
                break
            pc += 4 if delay else 2
    return None


def double_precision(exe, base, a, sz, depth=0):
    """True when the function runs double-precision code: it uses fcnvsd / fcnvds, ORs FPSCR.PR (0x00080000) into FPSCR, or calls a
    routine that does (it then passes and takes doubles). This project compiles C with -fpu=single (build.sh, equiv.py), where double is
    single precision: such code has no C form here."""
    import re
    pr = set()
    for pc in sorted(reachable(exe, base, a, sz)):
        t, pool, ps, _ = shdis.decode(struct.unpack_from('<H', exe, pc - base)[0], pc)
        mn, _, ops = t.partition(' ')
        ops = ops.split(';')[0].strip()
        if mn in ('fcnvsd', 'fcnvds'):
            return True
        m = re.match(r'@\(0x[0-9a-f]+,pc\),r(\d+)$', ops)
        if mn == 'mov.l' and m and pool is not None and struct.unpack_from('<I', exe, pool - base)[0] & 0x00080000 and \
                not struct.unpack_from('<I', exe, pool - base)[0] & 0xFFF00000:
            pr.add(int(m.group(1))); continue
        m = re.match(r'r(\d+),r(\d+)$', ops)
        if mn == 'or' and m and int(m.group(1)) in pr:
            pr.add(int(m.group(2))); continue
        m = re.match(r'r(\d+),fpscr$', ops)
        if mn == 'lds' and m and int(m.group(1)) in pr:
            return True
        if mn in ('bsr', 'jsr', 'bsrf') and depth == 0:
            ta = _call_target(exe, base, a, pc, mn, ops, _, reachable(exe, base, a, sz))
            if ta:
                _custom_callee(exe, base, ta)                       # loads the function sizes
                sp = _SPANS.get(ta) or _SPANS.get((ta & 0x1FFFFFFF) | (min(_SPANS) & 0xE0000000) if _SPANS else 0)
                if sp and double_precision(exe, base, ta if ta in _SPANS else (ta & 0x1FFFFFFF) | (min(_SPANS) & 0xE0000000), sp, 1):
                    return True
    return False


def runs_off(exe, base, a, sz):
    """True when control flow from the entry runs to the end of the range without a return, jump or branch away: padding and address
    constants the function list took for code (real code ends in rts, rte, jmp or bra)."""
    seen = reachable(exe, base, a, sz)
    if not seen or max(seen) < a + sz - 4:
        return False
    for pc in seen:
        if shdis.decode(struct.unpack_from('<H', exe, pc - base)[0], pc)[0].split()[0] in ('rts', 'rte', 'jmp', 'braf', 'bra'):
            return False
    return True


_STARTS = None


def jumps_into(exe, base, a, sz):
    """The address inside another function that this one branches to with `bra` (not a call, not that function's start), or None:
    the code is a piece of that function (it returns through its epilogue), not a function of its own."""
    global _STARTS
    if _STARTS is None:
        _STARTS = sorted((int(l.split()[1], 16), int(l.split()[2])) for l in open('functions.txt') if l.startswith('F '))
    pcs = sorted(reachable(exe, base, a, sz))
    if any(struct.unpack_from('<H', exe, pc - base)[0] == 0x000B for pc in pcs):
        return None                                          # it returns by itself: a branch into another function is a tail call
    for pc in pcs:
        w = struct.unpack_from('<H', exe, pc - base)[0]
        if w >> 12 != 0xA:                                   # bra disp12
            continue
        d = w & 0xFFF
        t = pc + 4 + 2 * (d - 0x1000 if d & 0x800 else d)
        if a <= t < a + sz:
            continue
        for s0, n0 in _STARTS:
            if s0 < t < s0 + n0:
                pushed = sum(1 for q in pcs if (struct.unpack_from('<H', exe, q - base)[0] & 0xF00F) == 0x2006
                             and (struct.unpack_from('<H', exe, q - base)[0] >> 8) & 15 == 15
                             or struct.unpack_from('<H', exe, q - base)[0] & 0xF0FF == 0x4022)
                pops, q = 0, t
                while q < t + 64:                            # the target's way out: pops before its return
                    w2 = struct.unpack_from('<H', exe, q - base)[0]
                    if (w2 & 0xF00F) == 0x6006 and (w2 >> 4) & 15 == 15 or w2 & 0xF0FF == 0x4026:
                        pops += 1
                    if w2 == 0x000B:
                        nx = struct.unpack_from('<H', exe, q + 2 - base)[0]
                        pops += (nx & 0xF00F) == 0x6006 and (nx >> 4) & 15 == 15
                        break
                    q += 2
                if pops > pushed:                            # it returns through that function's epilogue: registers it never saved
                    return t
    return None


def pops_unsaved(exe, base, a, sz):
    """The callee-saved registers (r8-r14, pr) this code pops from the stack and never pushes, sorted: it returns through a frame
    another function built (an entry past that function's prologue), so it is a piece of that function, not one of its own."""
    pushed, popped = set(), set()
    for pc in reachable(exe, base, a, sz):
        w = struct.unpack_from('<H', exe, pc - base)[0]
        for x, at in ((w, pc),) + (((struct.unpack_from('<H', exe, pc + 2 - base)[0], pc + 2),) if w == 0x000B else ()):
            if (x & 0xF00F) == 0x2006 and (x >> 8) & 15 == 15:
                pushed.add((x >> 4) & 15)
            elif x == 0x4F22:
                pushed.add(16)
            elif (x & 0xF00F) == 0x6006 and (x >> 4) & 15 == 15:
                popped.add((x >> 8) & 15)
            elif x == 0x4F26:
                popped.add(16)
    return sorted(r for r in popped - pushed if r >= 8)


def self_mirror_jump(exe, base, a, sz):
    """The address a function jumps to when that is its own code seen through another mirror (A0000000: uncached, P2), or None.

    The SDK's cache flush (Zombie Revenge FUN_0c22b324) raises the interrupt mask, then `mova` takes the address of its own next block,
    ORs it with A0000000 and `jmp`s there: the rest of the function runs uncached, as the SH4 requires of code that rewrites the cache
    arrays, on the same stack frame. C has no form for moving the running code to another mirror of itself."""
    reg = {}
    word = lambda x: struct.unpack_from('<H', exe, x - base)[0]
    long_ = lambda x: struct.unpack_from('<I', exe, x - base)[0] if 0 <= x - base <= len(exe) - 4 else None
    canon = lambda v: v & 0x1FFFFFFF
    for pc in sorted(reachable(exe, base, a, sz)):
        w = word(pc)
        d = shdis.decode(w, pc)
        t = d[0]
        n, m = (w >> 8) & 15, (w >> 4) & 15
        if t.startswith('mova'):
            reg[0] = d[3]
        elif t.startswith('mov.l @(') and ',pc)' in t:
            reg[n] = long_(d[1])
        elif (w & 0xF00F) == 0x6003:                       # mov rm,rn
            reg[n] = reg.get(m)
        elif (w & 0xF00F) == 0x200B:                       # or rm,rn
            reg[n] = (reg[n] | reg[m]) if reg.get(n) is not None and reg.get(m) is not None else None
        elif (w & 0xF0FF) == 0x402B:                       # jmp @rn
            v = reg.get(n)
            if v is not None and (v & 0xE0000000) != (a & 0xE0000000) and canon(a) < canon(v) < canon(a) + sz:      # inside itself: a jump to another function through a mirror (syHwCacheFinish -> p2_cache_set) is a call C can make
                return v
        elif (w & 0xF000) in (0xE000, 0x9000, 0xD000) or (w & 0xF00F) in (0x6002, 0x6006):
            reg[n] = None                                  # another write to rn: no longer the computed address
    return None


def takes_stack_address(exe, base, a, end):
    """True when the code at [a, end) makes a pointer into the stack words its caller pushed (`mov r15,rN` / `add #8,rN`, past its own
    frame): a variadic print walks its arguments through it, so it reads more words than its code loads. Read in a straight line up
    to the first return, as gen_core.callee_takes_stack_address did (it asks here)."""
    import re
    delta, ptr = 0, {}
    for pc in range(a, min(end, base + len(exe) - 1), 2):
        text = shdis.decode(struct.unpack_from('<H', exe, pc - base)[0], pc)[0] or ''
        mn, _, ops = text.partition(' ')
        ops = ops.split(';')[0].strip()
        if mn in ('rts', 'rte'):
            break
        p = [x.strip() for x in re.split(r',(?![^(]*\))', ops)] if ops else []
        if len(p) == 2 and p[1] == '@-r15' and mn in ('mov.l', 'sts.l', 'fmov.s', 'stc.l'):
            delta += 4
        elif mn == 'add' and len(p) == 2 and p[1] == 'r15' and p[0].startswith('#'):
            delta -= int(p[0][1:], 0)
        elif mn == 'mov' and len(p) == 2 and p[0] == 'r15' and re.fullmatch(r'r\d+', p[1]):
            ptr[p[1]] = -delta
        elif mn == 'add' and len(p) == 2 and p[0].startswith('#') and p[1] in ptr:
            ptr[p[1]] += int(p[0][1:], 0)
            if ptr[p[1]] >= 0:
                return True
        elif len(p) == 2 and p[1] in ptr:
            del ptr[p[1]]                      # the register holds something else now
    return False


def variadic_trampoline(exe, base, a, sz, spans):
    """The address a trampoline at a jumps to when that routine takes the address of its stack words, else None. A trampoline: at
    most four instructions that end in `bra` to another listed function, or in `jmp @rN` with rN a pool constant naming one, and
    neither call, return nor move the stack. spans: {address: size} of the listed functions. C cannot hand on a variable list of
    stack words: written as a call with the registers it found, the words its callers pushed stopped there."""
    import re
    ins = []
    for pc in sorted(reachable(exe, base, a, sz)):
        ins.append((pc, shdis.decode(struct.unpack_from('<H', exe, pc - base)[0], pc)))
    if not ins or len(ins) > 4:
        return None
    target, loads = None, {}
    for pc, (text, pool, psize, t) in ins:
        mn = (text or '').split(' ')[0]
        if mn in ('jsr', 'bsr', 'bsrf', 'rts', 'rte', 'bt', 'bf', 'bt/s', 'bf/s', 'braf') or 'r15' in (text or ''):
            return None
        m = re.match(r'mov\.l @\(0x[0-9a-f]+,pc\),(r\d+)$', text or '')
        if m and pool is not None and 0 <= pool - base <= len(exe) - 4:
            loads[m.group(1)] = struct.unpack_from('<I', exe, pool - base)[0]
        if mn == 'bra' and t is not None:
            target = t
        m = re.match(r'jmp @(r\d+)$', text or '')
        if m and m.group(1) in loads:
            target = loads[m.group(1)]
    if target is None:
        return None
    target = (target & 0x1FFFFFFF) | (base & 0xE0000000)
    if target == a or target not in spans:
        return None
    return target if takes_stack_address(exe, base, target, target + spans[target]) else None


_SPANS = {}


def _listed(base):
    """{address: size} of the functions functions.txt lists, in the executable's own mirror; read once."""
    if not _SPANS and os.path.exists('functions.txt'):
        for line in open('functions.txt'):
            p = line.split()
            if len(p) >= 4 and p[0] == 'F':
                _SPANS[(int(p[1], 16) & 0x1FFFFFFF) | (base & 0xE0000000)] = int(p[2])
    return _SPANS


def stores_own_pool(exe, base, a, sz):
    """True when a store goes through r0 while it still holds the address a mova gave: the function writes its own code or pool
    (an exception stub keeps the interrupted r0 there)."""
    import re
    live = False
    for pc in sorted(reachable(exe, base, a, sz)):
        t = shdis.decode(struct.unpack_from('<H', exe, pc - base)[0], pc)[0]
        mn, _, ops = t.partition(' ')
        ops = ops.split(';')[0].strip()
        if mn == 'mova':
            live = True
            continue
        if not live:
            continue
        parts = [x.strip() for x in re.split(r',(?![^(]*\))', ops)] if ops else []
        if mn.startswith(('mov', 'fmov')) and len(parts) == 2 and re.fullmatch(r'@r0|@\(\d+,r0\)', parts[1]):
            return True
        if parts and parts[-1] == 'r0' and not parts[-1].startswith('@'):
            live = False                         # r0 written: no longer the mova address
        if mn in ('jsr', 'bsr', 'bsrf'):
            live = False
    return False


def no_c_form(exe, base, a, sz):
    """The instructions of one function that have no C form with this compiler (see above): ['ldc r3,r0_bank', ...], pools skipped."""
    out = []
    for pc in sorted(reachable(exe, base, a, sz)):
        t = shdis.decode(struct.unpack_from('<H', exe, pc - base)[0], pc)[0]
        if t.startswith(('stc', 'ldc')) and any(k in t for k in NO_C_FORM) and t not in out:
            out.append(t)
    ji = jumps_into(exe, base, a, sz)
    if ji is not None:
        out.append('branches into the middle of another function (%08X): a piece of that function, not one of its own' % ji)
    pu = pops_unsaved(exe, base, a, sz)
    if pu and ji is None:
        out.append('pops %s, which it never pushed: it returns through a frame another function built (a piece of that function)'
                   % ', '.join('pr' if r == 16 else 'r%d' % r for r in pu))
    mj = self_mirror_jump(exe, base, a, sz)
    if mj is not None:
        out.append('jumps to its own code through another mirror (%08X): the rest of it runs uncached, which C cannot ask for' % mj)
    if double_precision(exe, base, a, sz):
        out.append('runs double-precision code (FPSCR.PR = 1); this project compiles C with -fpu=single')
    if address_table(exe, base, a, sz):
        out.append('is data: a table of addresses inside the executable, not code')
    ck = callee_keeps(exe, base, a, sz)
    if ck is not None:
        out.append('reads r%d after a call without writing it: it relies on the callee keeping it (a custom convention)' % ck)
    if entry_input(exe, base, a, sz):
        out.append('reads a register on entry before anything writes it (r0-r3, fr0-fr3 or fr12-fr15): a value its caller left (a custom convention)')
    fi = fr_inputs(exe, base, a, sz)
    if fi and not entry_input(exe, base, a, sz):
        out.append('reads fr%s, which it never writes: values its caller left (a custom convention)' % ', fr'.join(str(r) for r in fi))
    if sp_from_memory(exe, base, a, sz):
        out.append('loads the stack pointer from memory: it returns on a stack taken from a saved context, not C')
    if t_input(exe, base, a, sz):
        out.append('reads the T flag before anything sets it: a flag its caller or a helper it calls left (a custom convention)')
    vt = variadic_trampoline(exe, base, a, sz, _listed(base))
    if vt is not None:
        out.append('passes its arguments on to %08X, which reads a variable number of stack words: C cannot hand those on' % vt)
    if stores_own_pool(exe, base, a, sz):
        out.append('stores into its own code or literal pool (through the address mova gives): C cannot write its own code')
    ri = register_inputs(exe, base, a, sz)
    if ri and not out:
        out.append('reads r%s, which it never writes (a custom register convention)' % ', r'.join(str(r) for r in ri))
    return out


def likely_not_function(exe, base, a, sz, spans):
    """Why the bytes at a are likely no function, or None: their code branches (bra, bsr, bt, bf) to a place where no function is.
    spans: [(address, size)] of every listed function, sorted. Data that decodes "branches" anywhere; code goes to a function's
    start, into another listed function (a shared tail) or on into the gap after itself (its size is listed short, which
    tools/1-2-baseline/checksizes.py reports). Asked only of an entry that has no C form: a table of pointers reads as code with a
    register convention of its own, and was counted with those."""
    import bisect
    starts = [s for s, _ in spans]
    i = bisect.bisect_right(starts, a)
    nxt = starts[i] if i < len(starts) else base + len(exe)
    for pc in sorted(reachable(exe, base, a, sz)):
        t, _, _, target = shdis.decode(struct.unpack_from('<H', exe, pc - base)[0], pc)
        if target is None or t.split()[0] not in ('bra', 'bsr', 'bt', 'bf', 'bt/s', 'bf/s') or a <= target < max(nxt, a + sz):
            continue
        k = bisect.bisect_right(starts, target) - 1
        if k >= 0 and spans[k][0] <= target < spans[k][0] + spans[k][1]:
            continue
        return 'its `%s` at %08x goes to %08x, where no function is' % (t.split()[0], pc, target)
    return None


def not_functions(exe, base, funcs, skip=lambda x: False, reasons=None):
    """{name: why} of the entries of funcs [(address, size, name)] that have no C form and are likely no function (skip(entry): the
    ones not asked, those with C or proven). reasons, a dict, takes {name: no_c_form's list} of every entry asked."""
    import shcruntime
    spans = sorted((x[0], x[1]) for x in funcs)
    out = {}
    for x in funcs:
        if skip(x) or x[0] + x[1] - base > len(exe):
            continue
        why = no_c_form(exe, base, x[0], x[1])
        if reasons is not None:
            reasons[x[2]] = why
        if why and not shcruntime.is_runtime(x[2]):
            said = likely_not_function(exe, base, x[0], x[1], spans)
            if said:
                out[x[2]] = said
    return out


def main():
    exe = open('1ST_READ.BIN', 'rb').read()
    base = int(open('BASE').read().strip(), 16)
    funcs = []
    for line in open('functions.txt'):
        p = line.split()
        if len(p) >= 4 and p[0] == 'F':
            funcs.append((int(p[1], 16), int(p[2]), p[3]))
    only = set(sys.argv[1:])
    for a, sz, n in funcs:
        if (only and n not in only) or (not only and sz > 128):
            continue
        text = []
        for pc in sorted(reachable(exe, base, a, sz)):       # data inside the function (jump tables...) is not code
            w = struct.unpack_from('<H', exe, pc - base)[0]
            t, _, _, _ = shdis.decode(w, pc)
            if w == 0xFBFD: t = 'frchg'                      # the decoder may print these as .word
            elif w == 0xF3FD: t = 'fschg'
            elif w & 0xF0FF == 0xF07D: t = 'fsrra'
            elif w & 0xF1FF == 0xF0FD: t = 'fsca'
            elif w & 0xF0FF == 0xF0ED: t = 'fipr'
            elif w & 0xF3FF == 0xF1FD: t = 'ftrv'
            text.append(t)
        sr = lambda t: t.startswith('stc sr,') or (t.startswith('ldc r') and t.endswith(',sr'))   # SR moves: simulated
        why = sorted({r for t in text for k, r in BLOCK if t.startswith(k) and not sr(t)})
        note = sorted({r for t in text for k, r in NOTE if t.startswith(k)})
        print('%08x %4d %-32s %s%s' % (a, sz, n, ('blocked: ' + ', '.join(why)) if why else 'ok',
                                       ('  (' + ', '.join(note) + ')') if note else ''))


if __name__ == '__main__':
    main()
