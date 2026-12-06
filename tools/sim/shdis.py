#!/usr/bin/env python3
"""SH-4 disassembly of part of the executable, FPU included, with names. Stdlib only.

    python3 tools/sim/shdis.py <start hex> <end hex>        (run in the repo)
    python3 tools/sim/shdis.py --func <name or address>     one function of functions.txt

Reads 1ST_READ.BIN and BASE, and names from functions.txt, symbols.txt and globals.txt (when they
exist). Prints one instruction per line; pc-relative loads show the pool value (as a name when it
is one, else as a number and, for a 32-bit value, as a float), branches and calls their target.
FPU moves are decoded as single precision (the games are built with -fpu=single).
"""
import os as _tp_os, sys as _tp_sys  # noqa: E401  every tools folder on the import path (tools/toolpath.py)
_tp_sys.path.insert(0, _tp_os.path.normpath(_tp_os.path.join(_tp_os.path.dirname(_tp_os.path.abspath(__file__)), '..')))
import toolpath  # noqa: E402,F401
import os
import re
import struct
import sys


_NAMES = {}


def load_names():
    """{address: name}, read again only when one of the files changes (a caller listing many functions asks for each)."""
    key = (os.getcwd(),) + tuple(os.path.getmtime(p) if os.path.exists(p) else 0 for p in ('functions.txt', 'symbols.txt', 'globals.txt'))
    if key not in _NAMES:
        _NAMES.clear()
        _NAMES[key] = _read_names()
    return _NAMES[key]


def _read_names():
    names = {}
    for path, col in (('functions.txt', 3), ('symbols.txt', 1), ('globals.txt', 1)):
        if not os.path.exists(path):
            continue
        for line in open(path, errors='replace'):
            p = line.split()
            if line.startswith('#') or len(p) <= col:
                continue
            try:
                a = int(p[1] if path == 'functions.txt' else p[0], 16)
            except ValueError:
                continue
            names.setdefault(a, p[col])
    return names


def s8(x):
    return x - 256 if x & 0x80 else x


def s12(x):
    return x - 4096 if x & 0x800 else x


R = 'r%d'
OP0 = {0x0009: 'nop', 0x000b: 'rts', 0x002b: 'rte', 0x0008: 'clrt', 0x0018: 'sett', 0x0028: 'clrmac',
       0x0048: 'clrs', 0x0058: 'sets', 0x0019: 'div0u', 0x001b: 'sleep', 0x0038: 'ldtlb', 0xf3fd: 'fschg',
       0xfbfd: 'frchg'}
N_ONLY_0 = {0x02: 'stc sr,%s', 0x12: 'stc gbr,%s', 0x22: 'stc vbr,%s', 0x32: 'stc ssr,%s', 0x42: 'stc spc,%s',
            0xfa: 'stc dbr,%s', 0x3a: 'stc sgr,%s', 0x0a: 'sts mach,%s', 0x1a: 'sts macl,%s', 0x2a: 'sts pr,%s',
            0x5a: 'sts fpul,%s', 0x6a: 'sts fpscr,%s', 0x03: 'bsrf %s', 0x23: 'braf %s', 0x83: 'pref @%s',
            0x93: 'ocbi @%s', 0xa3: 'ocbp @%s', 0xb3: 'ocbwb @%s', 0xc3: 'movca.l r0,@%s', 0x29: 'movt %s'}
N_ONLY_4 = {0x00: 'shll %s', 0x01: 'shlr %s', 0x02: 'sts.l mach,@-%s', 0x03: 'stc.l sr,@-%s', 0x04: 'rotl %s',
            0x05: 'rotr %s', 0x06: 'lds.l @%s+,mach', 0x07: 'ldc.l @%s+,sr', 0x08: 'shll2 %s', 0x09: 'shlr2 %s',
            0x0a: 'lds %s,mach', 0x0b: 'jsr @%s', 0x0e: 'ldc %s,sr', 0x10: 'dt %s', 0x11: 'cmp/pz %s',
            0x12: 'sts.l macl,@-%s', 0x13: 'stc.l gbr,@-%s', 0x15: 'cmp/pl %s', 0x16: 'lds.l @%s+,macl',
            0x17: 'ldc.l @%s+,gbr', 0x18: 'shll8 %s', 0x19: 'shlr8 %s', 0x1a: 'lds %s,macl', 0x1b: 'tas.b @%s',
            0x1e: 'ldc %s,gbr', 0x20: 'shal %s', 0x21: 'shar %s', 0x22: 'sts.l pr,@-%s', 0x23: 'stc.l vbr,@-%s',
            0x24: 'rotcl %s', 0x25: 'rotcr %s', 0x26: 'lds.l @%s+,pr', 0x27: 'ldc.l @%s+,vbr', 0x28: 'shll16 %s',
            0x29: 'shlr16 %s', 0x2a: 'lds %s,pr', 0x2b: 'jmp @%s', 0x2e: 'ldc %s,vbr', 0x32: 'stc.l sgr,@-%s',
            0x33: 'stc.l ssr,@-%s', 0x37: 'ldc.l @%s+,ssr', 0x3e: 'ldc %s,ssr', 0x43: 'stc.l spc,@-%s',
            0x47: 'ldc.l @%s+,spc', 0x4e: 'ldc %s,spc', 0x52: 'sts.l fpul,@-%s', 0x56: 'lds.l @%s+,fpul',
            0x5a: 'lds %s,fpul', 0x62: 'sts.l fpscr,@-%s', 0x66: 'lds.l @%s+,fpscr', 0x6a: 'lds %s,fpscr',
            0xf2: 'stc.l dbr,@-%s', 0xf6: 'ldc.l @%s+,dbr', 0xfa: 'ldc %s,dbr'}
NM_2 = ['mov.b %s,@%s', 'mov.w %s,@%s', 'mov.l %s,@%s', None, 'mov.b %s,@-%s', 'mov.w %s,@-%s',
        'mov.l %s,@-%s', 'div0s %s,%s', 'tst %s,%s', 'and %s,%s', 'xor %s,%s', 'or %s,%s', 'cmp/str %s,%s',
        'xtrct %s,%s', 'mulu.w %s,%s', 'muls.w %s,%s']
NM_3 = ['cmp/eq %s,%s', None, 'cmp/hs %s,%s', 'cmp/ge %s,%s', 'div1 %s,%s', 'dmulu.l %s,%s', 'cmp/hi %s,%s',
        'cmp/gt %s,%s', 'sub %s,%s', None, 'subc %s,%s', 'subv %s,%s', 'add %s,%s', 'dmuls.l %s,%s',
        'addc %s,%s', 'addv %s,%s']
NM_6 = ['mov.b @%s,%s', 'mov.w @%s,%s', 'mov.l @%s,%s', 'mov %s,%s', 'mov.b @%s+,%s', 'mov.w @%s+,%s',
        'mov.l @%s+,%s', 'not %s,%s', 'swap.b %s,%s', 'swap.w %s,%s', 'negc %s,%s', 'neg %s,%s', 'extu.b %s,%s',
        'extu.w %s,%s', 'exts.b %s,%s', 'exts.w %s,%s']
FPU = {0: 'fadd fr%d,fr%d', 1: 'fsub fr%d,fr%d', 2: 'fmul fr%d,fr%d', 3: 'fdiv fr%d,fr%d', 4: 'fcmp/eq fr%d,fr%d',
       5: 'fcmp/gt fr%d,fr%d', 6: 'fmov.s @(r0,r%d),fr%d', 7: 'fmov.s fr%d,@(r0,r%d)', 8: 'fmov.s @r%d,fr%d',
       9: 'fmov.s @r%d+,fr%d', 0xa: 'fmov.s fr%d,@r%d', 0xb: 'fmov.s fr%d,@-r%d', 0xc: 'fmov fr%d,fr%d',
       0xe: 'fmac fr0,fr%d,fr%d'}
FPU_D = {0: 'fsts fpul,fr%d', 1: 'flds fr%d,fpul', 2: 'float fpul,fr%d', 3: 'ftrc fr%d,fpul', 4: 'fneg fr%d',
         5: 'fabs fr%d', 6: 'fsqrt fr%d', 8: 'fldi0 fr%d', 9: 'fldi1 fr%d', 0xa: 'fcnvsd fpul,dr%d',
         0xb: 'fcnvds dr%d,fpul'}


def decode(w, pc):
    """(text, pool address or None, pool size, branch target or None)"""
    t, n, m, lo = w >> 12, (w >> 8) & 15, (w >> 4) & 15, w & 15
    if w in OP0:
        return OP0[w], None, 0, None
    if t == 0:
        if (w & 0xff) in N_ONLY_0:
            return N_ONLY_0[w & 0xff] % (R % n), None, 0, None
        if lo == 2 and m & 8:
            return 'stc r%d_bank,r%d' % (m & 7, n), None, 0, None
        if lo in (4, 5, 6):
            return 'mov.%s r%d,@(r0,r%d)' % ('bwl'[lo - 4], m, n), None, 0, None
        if lo == 7:
            return 'mul.l r%d,r%d' % (m, n), None, 0, None
        if lo in (0xc, 0xd, 0xe):
            return 'mov.%s @(r0,r%d),r%d' % ('bwl'[lo - 0xc], m, n), None, 0, None
        if lo == 0xf:
            return 'mac.l @r%d+,@r%d+' % (m, n), None, 0, None
    elif t == 1:
        return 'mov.l r%d,@(%d,r%d)' % (m, lo * 4, n), None, 0, None
    elif t == 2 and NM_2[lo]:
        return NM_2[lo] % (R % m, R % n), None, 0, None
    elif t == 3 and NM_3[lo]:
        return NM_3[lo] % (R % m, R % n), None, 0, None
    elif t == 4:
        if (w & 0xff) in N_ONLY_4:
            return N_ONLY_4[w & 0xff] % (R % n), None, 0, None
        if m & 8 and lo in (3, 7, 0xe):
            return ({3: 'stc.l r%d_bank,@-r%d', 7: 'ldc.l @r%d+,r%d_bank', 0xe: 'ldc r%d,r%d_bank'}[lo]
                    % ((m & 7, n) if lo == 3 else (n, m & 7))), None, 0, None
        if lo == 0xc:
            return 'shad r%d,r%d' % (m, n), None, 0, None
        if lo == 0xd:
            return 'shld r%d,r%d' % (m, n), None, 0, None
        if lo == 0xf:
            return 'mac.w @r%d+,@r%d+' % (m, n), None, 0, None
    elif t == 5:
        return 'mov.l @(%d,r%d),r%d' % (lo * 4, m, n), None, 0, None
    elif t == 6:
        return NM_6[lo] % (R % m, R % n), None, 0, None
    elif t == 7:
        return 'add #%d,r%d' % (s8(w & 0xff), n), None, 0, None
    elif t == 8:
        d = w & 0xff
        if n == 0:
            return 'mov.b r0,@(%d,r%d)' % (lo, m), None, 0, None
        if n == 1:
            return 'mov.w r0,@(%d,r%d)' % (lo * 2, m), None, 0, None
        if n == 4:
            return 'mov.b @(%d,r%d),r0' % (lo, m), None, 0, None
        if n == 5:
            return 'mov.w @(%d,r%d),r0' % (lo * 2, m), None, 0, None
        if n == 8:
            return 'cmp/eq #%d,r0' % s8(d), None, 0, None
        if n in (9, 0xb, 0xd, 0xf):
            return ({9: 'bt', 0xb: 'bf', 0xd: 'bt/s', 0xf: 'bf/s'}[n]), None, 0, pc + 4 + s8(d) * 2
    elif t == 9:
        a = pc + 4 + (w & 0xff) * 2
        return 'mov.w @(0x%x,pc),r%d' % (a, n), a, 2, None
    elif t in (0xa, 0xb):
        return ('bra' if t == 0xa else 'bsr'), None, 0, pc + 4 + s12(w & 0xfff) * 2
    elif t == 0xc:
        d = w & 0xff
        k = n
        if k <= 2:
            return 'mov.%s r0,@(%d,gbr)' % ('bwl'[k], d << k), None, 0, None
        if k == 3:
            return 'trapa #%d' % d, None, 0, None
        if 4 <= k <= 6:
            return 'mov.%s @(%d,gbr),r0' % ('bwl'[k - 4], d << (k - 4)), None, 0, None
        if k == 7:
            a = (pc & ~3) + 4 + d * 4
            return 'mova @(0x%x,pc),r0' % a, None, 0, a
        return ['tst #%d,r0', 'and #%d,r0', 'xor #%d,r0', 'or #%d,r0', 'tst.b #%d,@(r0,gbr)',
                'and.b #%d,@(r0,gbr)', 'xor.b #%d,@(r0,gbr)', 'or.b #%d,@(r0,gbr)'][k - 8] % d, None, 0, None
    elif t == 0xd:
        a = (pc & ~3) + 4 + (w & 0xff) * 4
        return 'mov.l @(0x%x,pc),r%d' % (a, n), a, 4, None
    elif t == 0xe:
        return 'mov #%d,r%d' % (s8(w & 0xff), n), None, 0, None
    elif t == 0xf:
        if lo in FPU:
            return FPU[lo] % (m, n), None, 0, None
        if lo == 0xd:
            if m in FPU_D:
                return FPU_D[m] % n, None, 0, None
            if m == 0xe:
                return 'fipr fv%d,fv%d' % ((n & 3) * 4, (n >> 2) * 4), None, 0, None
            if m == 0xf and n & 3 == 1:
                return 'ftrv xmtrx,fv%d' % ((n >> 2) * 4), None, 0, None
            if m == 0xf and n & 1 == 0:
                return 'fsca fpul,dr%d' % n, None, 0, None
            if m == 7:
                return 'fsrra fr%d' % n, None, 0, None
    return '.word 0x%04x' % w, None, 0, None


def _inside(v, start, end):
    """The address v as one of [start, end), or None: the same word of RAM has a cached, an uncached and a plain address (8C, AC,
    0C), and code names its own function by any of them."""
    a = (start & 0xE0000000) | (v & 0x1FFFFFFF)
    return a if start <= a < end and not a & 1 else None


def _limit(exe, base, start, before, index):
    """The number of values below the upper bounds check of register `index` found before `before` (`cmp/hi rL,index` against a
    constant: rL + 1; `cmp/hs`: rL), or None."""
    text = lambda a: decode(struct.unpack_from('<H', exe, a - base)[0], a)[0]
    for a in range(before - 2, max(start, before - 40) - 2, -2):
        if a < start:
            break
        m = re.match(r'cmp/(hs|hi) (r\d+),%s$' % index, text(a))
        if not m:
            continue
        for b in range(a - 2, max(start, a - 30) - 2, -2):
            if b < start:
                break
            set_ = re.match(r'mov #(-?\d+),%s$' % m.group(2), text(b))
            if set_:
                return int(set_.group(1)) + (m.group(1) == 'hi')
        return None
    return None


def switch_at(exe, base, pc, start, end):
    """The jump table the `braf rN` or `jmp @rN` at pc goes through, in a function at [start, end), or None when it is no table jump.

        mova table,r0 / mov.w @(r0,rX),rN / braf rN      16-bit offsets from the braf + 4; rX holds twice the index
        mova table,r0 / mov.l @(r0,rX),rN / jmp @rN      32-bit addresses (of any mirror); rX holds four times the index

    rN is any register. The entries are counted by the bounds check before the mova (`mov #n,rL` or a pool word, then `cmp/hs rL,rI`:
    n entries; `cmp/hi rL,rI`: n + 1), and end in any case at the first word that names no instruction of the function or where the
    first arm begins (a table does not run into its own arms).

    {'table': its address, 'width': 2 or 4, 'index': 'rX', 'targets': [address, ...] in table order, 'count': the bounds check's count
    or None, 'mova': the address of the mova, 'end': the address after the last entry}. Every tool that needs to know what is code
    reads tables here."""
    word = lambda a: struct.unpack_from('<H', exe, a - base)[0]
    text = lambda a: decode(word(a), a)[0]
    if not (start <= pc < end and base <= pc < base + len(exe) - 1):
        return None
    m = re.match(r'braf r(\d+)$|jmp @r(\d+)$', text(pc))
    if not m:
        return None
    width, jr = (2, m.group(1)) if m.group(1) is not None else (4, m.group(2))
    index = tab = mova = None
    a = pc - 2
    for _ in range(8):                                   # the load of the entry, then the mova before it
        if a < start:
            return None
        t = text(a)
        if index is None:
            ml = re.match(r'mov\.([wl]) @\(r0,(r\d+)\),r(\d+)$', t)
            if ml and ml.group(3) == jr:
                if ml.group(1) != 'wl'[width == 4]:
                    return None
                index = ml.group(2)
            elif re.search(r',r%s$' % jr, t):
                return None                              # the jump register comes from somewhere else: a pool constant, a computed address
        else:
            mm = re.match(r'mova @\((0x[0-9a-f]+),pc\),r0$', t)
            if mm:
                tab, mova = int(mm.group(1), 16), a
                break
            if re.search(r',r0$', t):
                return None                              # r0 is not a table's address
        a -= 2
    if tab is None or not base <= tab < base + len(exe):
        return None
    count = None
    a = mova - 2
    for _ in range(16):                                  # the bounds check: cmp/hs or cmp/hi against a register set to a constant
        if a < start:
            break
        mc = re.match(r'cmp/(hs|hi) (r\d+),r\d+$', text(a))
        if mc:
            b = a - 2
            for _ in range(14):
                if b < start:
                    break
                tb, pool, psize, _t = decode(word(b), b)
                m1 = re.match(r'mov #(-?\d+),%s$' % mc.group(2), tb)
                if m1:
                    count = int(m1.group(1))
                elif pool is not None and tb.endswith(',' + mc.group(2)) and base <= pool <= base + len(exe) - psize:
                    count = struct.unpack_from('<h' if psize == 2 else '<i', exe, pool - base)[0]
                elif tb.endswith(',' + mc.group(2)):
                    break                                # the limit register is computed: no count
                if count is not None:
                    break
                b -= 2
            if count is not None:
                count += mc.group(1) == 'hi'
                if count <= 0:
                    count = None
            # a value both bounded and rebased (`cmp/hs rL,rI` / `bf default` / `sub rL,rX`): rL is where the cases begin, not how
            # many there are; the count is up to the check before it, from there
            if count is not None and text(a + 2).startswith('bf') and any(
                    re.match(r'sub %s,r\d+$' % mc.group(2), text(x)) for x in range(a + 4, mova, 2)):
                low, count = count, None
                top = _limit(exe, base, start, a, text(a).rsplit(',', 1)[1])
                if top is not None and top > low:
                    count = top - low
            break
        a -= 2
    targets, k, stop = [], 0, end
    while k < (count if count is not None else 256):
        e = tab + width * k
        if e + width > min(stop, base + len(exe)):
            break
        if width == 2:
            t = pc + 4 + struct.unpack_from('<h', exe, e - base)[0]
            t = t if start <= t < end and not t & 1 else None
        else:
            t = _inside(struct.unpack_from('<I', exe, e - base)[0], start, end)
        if t is None:
            break
        targets.append(t)
        if t > tab:
            stop = min(stop, t)
        k += 1
    if not targets:
        return None
    return {'table': tab, 'width': width, 'index': index, 'targets': targets, 'count': count, 'mova': mova, 'end': tab + width * len(targets)}


def track(regval, text, pool, target, exe, base):
    """Keeps regval, {register number: the address it holds}, up to date over one decoded instruction (text, pool and target as
    decode gives them): a pool constant, a mova, a copy, two of them ORed (a function's own label with the uncached-mirror bits: the
    rest of it runs through its other address). Any other write to a register forgets what it held. What a `jmp @rN` goes to, as far
    as the code says it."""
    op = text.split()[0] if text else ''
    mload = re.match(r'mov\.l\s+@\([^)]*,pc\),r(\d+)$', text)
    mcopy = re.match(r'(mov|or) r(\d+),r(\d+)$', text)
    mdest = re.search(r',r(\d+)$', text)
    if mload and pool is not None and base <= pool < base + len(exe) - 3:
        regval[int(mload.group(1))] = struct.unpack_from('<I', exe, pool - base)[0]
    elif op == 'mova':
        regval[0] = target
    elif mcopy and mcopy.group(1) == 'mov':
        regval[int(mcopy.group(3))] = regval.get(int(mcopy.group(2)))
    elif mcopy:
        a, b = regval.get(int(mcopy.group(2))), regval.get(int(mcopy.group(3)))
        regval[int(mcopy.group(3))] = a | b if a is not None and b is not None else None
    elif mdest and not op.startswith(('cmp', 'tst')):
        regval[int(mdest.group(1))] = None


def data_spans(exe, base, start, end, lo=None):
    """(code, {address: 2 or 4}): code_and_data with each data item at its address and size: a pool word or long, a table entry."""
    return _walk(exe, base, start, end, lo)[:2]


def code_and_data(exe, base, start, end, lo=None):
    """(code, data) of a function: the addresses control flow reaches from the entry (delay slots included), and the addresses of the
    words that code reads as data: the literal-pool words its pc-relative loads name and the entries of its jump tables.

    Branches are followed inside the function, jump tables through their entries (switch_at), and a `jmp @rN` to the address the
    register holds (track) when that is in the function, by any of its mirrors. Literal pools, tables, constants and padding are
    never reached: only this says what is code, and only a load that is itself code says what is a pool word; a word that merely
    decodes as an instruction says neither. lo: where the function's bytes begin when that is below its entry (a body laid out
    before it, functions.txt `B`): the walk starts at the entry and covers [lo, end)."""
    reach, spans, _ = _walk(exe, base, start, end, lo)
    return reach, {a + k for a, z in spans.items() for k in range(0, z, 2)}


def _walk(exe, base, start, end, lo=None):
    reach, spans, flags, work = set(), {}, set(), [start & ~1]
    walked = set()                                     # walked from, not only reached: a delay slot is reached with its branch, and a
    start = start if lo is None else lo                # branch that lands on one goes on from there (a `bt/s` to the slot of a `jmp @r0`,
    while work:                                        # the code after it being the rest of the function)
        pc = work.pop()
        regval = {}
        while start <= pc < end and pc not in walked:
            walked.add(pc)
            reach.add(pc)
            t, ppool, psize, tgt = decode(struct.unpack_from('<H', exe, pc - base)[0], pc)
            op = t.split()[0]
            if ppool is not None:
                spans[ppool] = max(psize, 2, spans.get(ppool, 0))
            track(regval, t, ppool, tgt, exe, base)
            if op in ('braf', 'jmp'):
                sw = switch_at(exe, base, pc, start, end)
                if sw:
                    work.extend(sw['targets'])
                    spans.update({e: sw['width'] for e in range(sw['table'], sw['end'], sw['width'])})
                else:
                    mj = re.match(r'jmp\s+@r(\d+)', t)
                    v = regval.get(int(mj.group(1))) if mj else None
                    if v is not None and _inside(v, start, end) is not None:
                        work.append(_inside(v, start, end))
                    elif v is None:
                        flags.add('unknown')           # through a register nothing explains: where it goes is not known
            delay = op in ('bra', 'bsr', 'bt/s', 'bf/s', 'jsr', 'jmp', 'rts', 'rte', 'braf', 'bsrf')
            if delay and pc + 2 < end:
                reach.add(pc + 2)
            if op in ('bt', 'bf', 'bt/s', 'bf/s', 'bra', 'bsr') and tgt is not None and start <= tgt < end:
                work.append(tgt)
            if op in ('rts', 'rte', 'jmp', 'braf', 'bra'):
                break
            pc += 4 if delay else 2
        else:
            if pc >= end:
                flags.add('off')                       # ran past the end in a straight line, with no exit
    # what the walk reaches is code whatever a load says: a pc-relative load whose address lands on an instruction the function runs
    # does not turn that instruction into data
    return reach, {a: z for a, z in spans.items() if not any(a + k in reach for k in range(0, z, 2))}, flags


def runs_off(exe, base, start, end):
    """Does the code of [start, end) run past its end without an exit: True when a path from the entry, the arms of its jump tables
    included, reaches the end in a straight line (the function is longer than listed, or goes on into the next entry); None when it
    does not and a jump goes through a register nothing explains (its paths are not all known); else False. A branch or a jump out
    of the range is an exit."""
    flags = _walk(exe, base, start, end)[2]
    return True if 'off' in flags else None if 'unknown' in flags else False


def reachable(exe, base, start, end, lo=None):
    """The addresses control flow reaches from the entry (delay slots included): which words of [start, end) are code
    (code_and_data, the one walk every tool uses)."""
    return code_and_data(exe, base, start, end, lo)[0]


def main(args=None):
    args = sys.argv[1:] if args is None else list(args)
    if len(args) != 2:
        sys.exit(__doc__)
    exe = open('1ST_READ.BIN', 'rb').read()
    base = int(open('BASE').read().strip(), 16)
    names = load_names()
    if args[0] == '--func':                           # a function of functions.txt, by name or address
        want = args[1].lower()
        for line in open('functions.txt'):
            p = line.split()
            if len(p) >= 4 and p[0] == 'F' and (p[3].lower() == want or p[1].lower().lstrip('0x') == want.lstrip('0x')):
                start, end = int(p[1], 16), int(p[1], 16) + int(p[2])
                print('; %s %08x, %s bytes (functions.txt)' % (p[3], start, p[2]))
                break
        else:
            sys.exit('[ERROR] %s is not in functions.txt' % args[1])
    else:
        start, end = int(args[0], 16), int(args[1], 16)

    def name(v):
        return names.get(v) or names.get((v & 0x1fffffff) | (base & 0xe0000000))

    # Data is what the function's code reads as data (data_spans): the pool words its reached loads name and the entries of its jump
    # tables. A word that only decodes as a load, in a table or a constant after a branch (the low half of the float 0.01 is
    # `mov.l @(disp,pc),r7`), names no pool word.
    _, pools = data_spans(exe, base, start, end)
    skip = 0
    for pc in range(start & ~1, end, 2):
        if skip:
            skip -= 1
            continue
        if pc in pools and base <= pc < base + len(exe) - pools[pc] + 1:
            if pools[pc] == 4:
                v = struct.unpack_from('<I', exe, pc - base)[0]
                print('%08x %08x  .long 0x%08x%s' % (pc, v, v, ('  ; ' + name(v)) if name(v) else ''))
                skip = 1
            else:
                v = struct.unpack_from('<h', exe, pc - base)[0]
                print('%08x %04x  .word %d' % (pc, v & 0xffff, v))
            continue
        if pc in names:
            print('\n%s:' % names[pc])
        w = struct.unpack_from('<H', exe, pc - base)[0]
        text, pool, size, target = decode(w, pc)
        note = ''
        if pool is not None and base <= pool < base + len(exe) - size + 1:
            if size == 2:
                v16 = struct.unpack_from('<h', exe, pool - base)[0]
                note = '  ; =%d (0x%x)' % (v16, v16 & 0xffff)
            else:
                v = struct.unpack_from('<I', exe, pool - base)[0]
                f = struct.unpack_from('<f', exe, pool - base)[0]
                note = '  ; =%08x %s' % (v, name(v) or ('(%g)' % f if 1e-6 < abs(f) < 1e7 else ''))
        elif target is not None:
            text += ' 0x%08x' % target if not text.startswith('mova') else ''
            if name(target):
                note = '  ; %s' % name(target)
        print('%08x %04x  %s%s' % (pc, w, text, note.rstrip()))


if __name__ == '__main__':
    main()
