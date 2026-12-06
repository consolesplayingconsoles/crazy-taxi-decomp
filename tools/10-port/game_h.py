"""game_h.py [--write [--boot FILE]]: the game's addresses port/runtime/game.h needs, read from its code. Run in the repo.

--boot FILE (with --write) sets GAME_BOOT, the disc file the runner loads as the game's executable, when it is not the disc's
boot file (1ST_READ.BIN only a loader of the file the project decompiled); without it, game.h keeps the name it has.

Prints each #define with the instruction it was read from; with --write, fills them into port/runtime/game.h, uncomments an
optional one it found, and removes the #error once every required one is in. One it cannot find stays 0 and is named with the
reason: never a guess. Exit 0 when every required value was found, 1 otherwise.

    GAME_START            the start code: the function that calls _INITSCT (the entry may jump through code it copies first,
                          so it is not followed); one functions.txt does not list is the bsr to _INITSCT, from the nearest
                          address before it that a literal of the executable holds
    GAME_INITSCT          the start code's call to _INITSCT
    GAME_INITLIBH         the start code's next call (_INITLIBH, the library modules' entries; often unnamed)
    GAME_MAIN             the call after that: main, or what the start code calls in its place
    GAME_ERRNO            the address a division helper (_div*, _mod*) stores a constant to: its division by 0
    GAME_INTEVT_COPY      the address the word read from INTEVT (0xFF000028) is stored to, the address a literal or built
                          from immediates (mov #-1, shll16, shll8, add #40)
    GAME_SYINTINIT_ARG1/2 the words syHwInit loads into r4 and r5 for its call to syIntInit
    GAME_DEFAULT_HANDLER  the constant syIntInit stores into the interrupt table, at an address from `stc vbr`: the library's
                          default handler (missing from functions.txt when nothing calls it)
    GAME_KAMUI_HANDLER    kmiInterruptHandlerSH, by name
    GAME_NL_LIST_PTRS     0 without the NAOMI library (no nl function); with it, left for the hand (port/README.md)

The code is read without running it: each function's instructions in order, the registers' values followed through literal
loads, immediates, shifts and adds; any other instruction forgets the registers it may write. An address in RAM is given in
the cached mirror (0x8C...) whatever mirror the code used. Stdlib only."""
import os
import re
import struct
import sys

REQUIRED = ('GAME_START', 'GAME_INITSCT', 'GAME_INITLIBH', 'GAME_MAIN', 'GAME_ERRNO', 'GAME_INTEVT_COPY',
            'GAME_SYINTINIT_ARG1', 'GAME_SYINTINIT_ARG2', 'GAME_NL_LIST_PTRS')
OPTIONAL = ('GAME_DEFAULT_HANDLER', 'GAME_KAMUI_HANDLER')
INTEVT = 0xFF000028


def read(path):
    with open(path) as f:
        return f.read()


def s8(x):
    return x - 0x100 if x & 0x80 else x


class Code:
    """the executable and functions.txt: {name: (address, size)}, words by address"""

    def __init__(self, root):
        self.base = int(read(os.path.join(root, 'BASE')).strip(), 16)
        with open(os.path.join(root, '1ST_READ.BIN'), 'rb') as f:
            self.raw = f.read()
        self.fns = {}
        for line in read(os.path.join(root, 'functions.txt')).splitlines():
            p = line.split()
            if len(p) >= 4 and p[0] == 'F':
                self.fns.setdefault(p[3], (int(p[1], 16), int(p[2])))
        self.names = {(a & 0x1FFFFFFF): n for n, (a, _) in self.fns.items()}

    def off(self, a):
        o = (a & 0x1FFFFFFF) - (self.base & 0x1FFFFFFF)
        return o if 0 <= o and o + 2 <= len(self.raw) else None

    def u16(self, a):
        o = self.off(a)
        return None if o is None else struct.unpack_from('<H', self.raw, o)[0]

    def u32(self, a):
        o = self.off(a)
        return None if o is None or o + 4 > len(self.raw) else struct.unpack_from('<I', self.raw, o)[0]

    def name(self, a):
        return self.names.get(a & 0x1FFFFFFF)


def steps(code, start, size):
    """[(pc, event, registers after the instruction)] for a function's instructions in order. event is ('call', target),
    ('jump', target), ('store', address, value), ('rts',) or None; a value is an int, ('mem', address) (the word loaded from
    a known address), ('vbr', offset or None), or absent (unknown)."""
    r, out = {}, []
    for pc in range(start, start + size, 2):
        w = code.u16(pc)
        if w is None:
            break
        n, m, top, low = (w >> 8) & 15, (w >> 4) & 15, w >> 12, w & 15
        ev = None
        if top == 0xD:                                                  # mov.l @(disp,pc),Rn
            v = code.u32((pc & ~3) + 4 + (w & 0xFF) * 4)
            set_(r, n, v)
        elif top == 0x9:                                                # mov.w @(disp,pc),Rn
            v = code.u16(pc + 4 + (w & 0xFF) * 2)
            set_(r, n, None if v is None else (v - 0x10000 if v & 0x8000 else v) & 0xFFFFFFFF)
        elif top == 0xE:                                                # mov #imm,Rn
            r[n] = s8(w & 0xFF) & 0xFFFFFFFF
        elif top == 0x7:                                                # add #imm,Rn
            set_(r, n, plus(r.get(n), s8(w & 0xFF)))
        elif top == 0x3 and low == 0xC:                                 # add Rm,Rn
            a, b = r.get(n), r.get(m)
            set_(r, n, plus(a, b) if isinstance(b, int) else plus(b, a) if isinstance(a, int) else None)
        elif top == 0x6 and low == 0x3:                                 # mov Rm,Rn
            set_(r, n, r.get(m))
        elif top == 0x6 and low == 0x2:                                 # mov.l @Rm,Rn
            a = r.get(m)
            set_(r, n, ('mem', a) if isinstance(a, int) else None)
        elif top == 0x2 and low == 0x2:                                 # mov.l Rm,@Rn
            if n in r and m in r:
                ev = ('store', r[n], r[m])
        elif top == 0x4 and (w & 0xFF) in SHIFTS:
            v = r.get(n)
            set_(r, n, SHIFTS[w & 0xFF](v) & 0xFFFFFFFF if isinstance(v, int) else None)
        elif top == 0x0 and (w & 0xFF) == 0x22:                         # stc vbr,Rn
            r[n] = ('vbr', 0)
        elif top == 0x4 and (w & 0xFF) in (0x0B, 0x2B):                 # jsr / jmp @Rn
            ev = ('call' if (w & 0xFF) == 0x0B else 'jump', r.get(n))
        elif top == 0xB:                                                # bsr
            d = w & 0xFFF
            ev = ('call', pc + 4 + 2 * (d - 0x1000 if d & 0x800 else d))
        elif w == 0x000B:
            ev = ('rts',)
        else:                                                           # any other: forget what it may write
            for k in (n, m, 0):
                r.pop(k, None)
        out.append((pc, ev, dict(r)))
    return out


SHIFTS = {0x00: lambda v: v << 1, 0x08: lambda v: v << 2, 0x18: lambda v: v << 8, 0x28: lambda v: v << 16,
          0x01: lambda v: v >> 1, 0x09: lambda v: v >> 2, 0x19: lambda v: v >> 8, 0x29: lambda v: v >> 16,
          0x21: lambda v: (v - (1 << 32) if v >> 31 else v) >> 1}


def set_(r, n, v):
    if v is None:
        r.pop(n, None)
    else:
        r[n] = v


def plus(v, k):
    """v + k for a known k: an int, or an offset from VBR (unknown when k is not known)"""
    if isinstance(v, int) and isinstance(k, int):
        return (v + k) & 0xFFFFFFFF
    if isinstance(v, tuple) and v[0] == 'vbr':
        return ('vbr', v[1] + k if isinstance(k, int) and v[1] is not None else None)
    return None


def calls(code, start, size):
    """[(pc, kind, target, registers at the call: after its delay slot)] in order"""
    st = steps(code, start, size)
    return [(pc, ev[0], ev[1], st[i + 1][2] if i + 1 < len(st) else regs)
            for i, (pc, ev, regs) in enumerate(st) if ev and ev[0] in ('call', 'jump')]


def h(a):
    return '%08X' % (a & 0xFFFFFFFF)


def start_chain(code, out):
    names = ('GAME_START', 'GAME_INITSCT', 'GAME_INITLIBH', 'GAME_MAIN')
    if '_INITSCT' not in code.fns:
        for n in names:
            out[n] = (None, 'no _INITSCT in functions.txt: the start code and its calls are not guessed')
        return
    initsct = code.fns['_INITSCT'][0] & 0x1FFFFFFF
    for name, (a, s) in sorted(code.fns.items(), key=lambda x: x[1][0]):
        cs = [(pc, t) for pc, kind, t, _ in calls(code, a, s) if kind == 'call' and isinstance(t, int)]
        k = next((i for i, (_, t) in enumerate(cs) if t & 0x1FFFFFFF == initsct), None)
        if k is None:
            continue
        out['GAME_START'] = (a, 'the start code: %s calls _INITSCT at %s' % (name, h(cs[k][0])))
        for j, n in enumerate(names[1:]):
            if k + j < len(cs):
                pc, t = cs[k + j]
                out[n] = (t, 'call %d of the start code %s, at %s (%s)' % (k + j + 1, name, h(pc), code.name(t) or 'unnamed'))
            else:
                out[n] = (None, 'the start code %s makes no call %d' % (name, k + j + 1))
        return
    found = unlisted_start(code, initsct)
    if found:
        a, s, why = found
        cs = [(pc, t) for pc, kind, t, _ in calls(code, a, s) if kind == 'call' and isinstance(t, int)]
        k = next((i for i, (_, t) in enumerate(cs) if t & 0x1FFFFFFF == initsct), None)
        if k is not None:
            out['GAME_START'] = (a, 'the start code (%s)' % why)
            for j, n in enumerate(names[1:]):
                pc, t = cs[k + j] if k + j < len(cs) else (None, None)
                out[n] = (t, 'call %d of the start code %s, at %s (%s)' % (k + j + 1, h(a), h(pc), code.name(t) or 'unnamed')) \
                    if t is not None else (None, 'the start code %s makes no call %d' % (h(a), k + j + 1))
            return
    for n in names:
        out[n] = (None, 'no function in functions.txt calls _INITSCT, and no bsr to it in the executable follows an address a '
                        'literal holds')


def unlisted_start(code, initsct):
    """(start, size, why) of a start code functions.txt does not list: a bsr to _INITSCT anywhere in the executable, the
    start the nearest address before it (at most 0x100 bytes) that a literal word of the executable holds, the end its rts
    and delay slot"""
    held = {struct.unpack_from('<I', code.raw, o)[0] & 0x1FFFFFFF for o in range(0, len(code.raw) - 3, 4)}
    base = code.base & 0x1FFFFFFF
    for o in range(0, len(code.raw) - 1, 2):
        w = struct.unpack_from('<H', code.raw, o)[0]
        if w >> 12 != 0xB:
            continue
        d = w & 0xFFF
        pc = base + o
        if pc + 4 + 2 * (d - 0x1000 if d & 0x800 else d) != initsct:
            continue
        start = next((a for a in range(pc, max(base, pc - 0x100) - 2, -2) if a in held), None)
        if start is None:
            continue
        end = next((a + 4 for a in range(pc, pc + 0x100, 2) if code.u16(a) == 0x000B), pc + 0x40)
        return code.base & 0xE0000000 | start, end - start, 'a literal points at it; its bsr to _INITSCT at %s' % h(pc)
    return None


def errno(code, out):
    for name in sorted(n for n in code.fns if re.match(r'_(div|mod)', n)):
        a, s = code.fns[name]
        for pc, ev, _ in steps(code, a, s):
            if ev and ev[0] == 'store' and isinstance(ev[1], int) and isinstance(ev[2], int):
                out['GAME_ERRNO'] = (ev[1], '%s stores %#x there, at %s' % (name, ev[2], h(pc)))
                return
    out['GAME_ERRNO'] = (None, 'no division helper (_div*, _mod*) stores a constant to a constant address')


def syintinit_args(code, out):
    if 'syHwInit' not in code.fns or 'syIntInit' not in code.fns:
        for n in ('GAME_SYINTINIT_ARG1', 'GAME_SYINTINIT_ARG2'):
            out[n] = (None, 'syHwInit or syIntInit not in functions.txt')
        return
    a, s = code.fns['syHwInit']
    target = code.fns['syIntInit'][0] & 0x1FFFFFFF
    at, regs = next(((pc, rg) for pc, kind, t, rg in calls(code, a, s) if isinstance(t, int) and t & 0x1FFFFFFF == target),
                    (None, {}))
    for n, reg in (('GAME_SYINTINIT_ARG1', 4), ('GAME_SYINTINIT_ARG2', 5)):
        v = regs.get(reg)
        if at is None:
            out[n] = (None, 'syHwInit does not call syIntInit')
        elif isinstance(v, tuple) and v[0] == 'mem':
            out[n] = (v[1], 'syHwInit loads r%d from it for syIntInit, the call at %s' % (reg, h(at)))
        else:
            out[n] = (None, 'syHwInit\'s call to syIntInit at %s does not load r%d from a known address' % (h(at), reg))


def intevt_copy(code, out):
    for name, (a, s) in sorted(code.fns.items(), key=lambda x: x[1][0]):
        for pc, ev, _ in steps(code, a, s):
            if ev and ev[0] == 'store' and isinstance(ev[1], int) and ev[2] == ('mem', INTEVT):
                out['GAME_INTEVT_COPY'] = (ev[1], '%s stores the word read from INTEVT there, at %s' % (name, h(pc)))
                return
    out['GAME_INTEVT_COPY'] = (None, 'no function stores the word read from 0xFF000028 to a constant address')


def default_handler(code, out):
    if 'syIntInit' not in code.fns:
        out['GAME_DEFAULT_HANDLER'] = (None, 'syIntInit not in functions.txt')
        return
    a, s = code.fns['syIntInit']
    for pc, ev, _ in steps(code, a, s):
        if ev and ev[0] == 'store' and isinstance(ev[1], tuple) and ev[1][0] == 'vbr' and isinstance(ev[2], int) \
                and ev[2] >> 24 in (0x8C, 0x0C, 0xAC):
            out['GAME_DEFAULT_HANDLER'] = (ev[2], 'syIntInit stores it into the interrupt table (at VBR + an offset), at %s (%s)'
                                           % (h(pc), code.name(ev[2]) or 'not in functions.txt'))
            return
    out['GAME_DEFAULT_HANDLER'] = (None, 'syIntInit stores no constant code address at VBR + an offset')


def cached(v):
    """a RAM address in the cached mirror, 0x8C...; any other value as it is"""
    return 0x80000000 | v & 0x1FFFFFFF if isinstance(v, int) and v & 0x1F000000 == 0x0C000000 else v


def find(root='.'):
    """{name: (value or None, where it came from or why not)}"""
    code = Code(root)
    out = {}
    start_chain(code, out)
    errno(code, out)
    intevt_copy(code, out)
    syintinit_args(code, out)
    default_handler(code, out)
    k = code.fns.get('kmiInterruptHandlerSH')
    out['GAME_KAMUI_HANDLER'] = (k[0], 'kmiInterruptHandlerSH in functions.txt') if k else (None, 'no kmiInterruptHandlerSH in functions.txt')
    nl = sorted(n for n in code.fns if re.match(r'nl[A-Z]', n))
    out['GAME_NL_LIST_PTRS'] = (0, 'no NAOMI library function in functions.txt') if not nl else \
        (None, 'the NAOMI library is in (%s ...): its list pointers are found by hand (port/README.md)' % nl[0])
    return {n: (cached(v), why) for n, (v, why) in out.items()}


def write(path, got):
    text = read(path)
    for name, (v, _) in got.items():
        if v is None:
            continue
        text = re.sub(r'(^|\n)(/\* )?#define %s(\s+)0x[0-9A-Fa-f]+u( \*/)?' % name,
                      lambda m: '%s#define %s%s0x%08Xu' % (m.group(1), name, m.group(3), v), text)
    if all(got[n][0] is not None for n in REQUIRED):
        text = re.sub(r'\n#error [^\n]*\n\n?', '\n', text, count=1)
    with open(path, 'w') as f:
        f.write(text)


def write_boot(path, name):
    """GAME_BOOT set to name: in place, or before the closing #endif of a game.h written before it existed"""
    text = read(path)
    line = '#define GAME_BOOT       "%s"' % name
    if re.search(r'(^|\n)#define GAME_BOOT\s', text):
        text = re.sub(r'(^|\n)#define GAME_BOOT\s+"[^"\n]*"', lambda m: m.group(1) + line, text)
    else:
        i = text.rindex('#endif')
        text = text[:i] + line + '\n\n' + text[i:]
    with open(path, 'w') as f:
        f.write(text)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    boot = argv[argv.index('--boot') + 1] if '--boot' in argv and argv.index('--boot') + 1 < len(argv) else None
    got = find('.')
    for name in REQUIRED + OPTIONAL:
        v, why = got[name]
        print('#define %-22s %s   /* %s */' % (name, '0x%08Xu' % v if v is not None else 'not found ', why))
    if '--write' in argv:
        path = os.path.join('port', 'runtime', 'game.h')
        write(path, got)
        if boot:
            write_boot(path, boot)
            print('#define GAME_BOOT              "%s"   /* given with --boot */' % boot)
        print('written: port/runtime/game.h')
    missing = [n for n in REQUIRED if got[n][0] is None]
    if missing:
        print('not found: %s' % ' '.join(missing))
    return 1 if missing else 0


if __name__ == '__main__':
    sys.exit(main())
