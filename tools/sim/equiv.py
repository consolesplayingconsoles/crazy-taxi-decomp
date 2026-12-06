#!/usr/bin/env python3
"""Behaviour check: does a C file's code do what the original does? Run in the repo.

    python3 tools/sim/equiv.py src/<file>.c [function ...]
    STACKFUZZ=<seed> python3 tools/sim/equiv.py src/<file>.c [function ...]     the same cases with distinct nonzero words at the entry stack; nothing is recorded

Compiles the file with the SDK's shc (same flags as build.sh), links it on its own at a scratch
address with every outside name it uses defined at the game's address (functions.txt,
globals.txt, symbols.txt), and runs each of its functions in tools/sim/sh4sim.py twice per case:
the original bytes at the original address, then the compiled C. The two runs must agree on
every call out (target and arguments, in order), the memory they leave behind (the final value at
every address either one wrote), the cache operations (ocbi, ocbp, ocbwb and their lines, in order), the return register (the prototype's; where int and
float are mixed up, the one the original returns in; a void whose value another file uses does not pass) and the final SR without its M, Q, S, T flags (a case may set the starting SR: "sr"). The cases
are tests/<file>/<function>.json: a list of sh4sim cases without exe/entry/end (filled in
here), or {"dev": [...], "holdout": [...]} (holdout: cases written after the C passed the dev ones,
so they were not fitted to); a case may name a RAM dump ("dump": path relative to the repo) and
say what it covers ("about"). A function with cases
that all agree is Equivalent; the result goes to tests/equivalent.txt (progress.py reads it) and
its evidence to docs/equivalent.md (one entry per function).
A function that byte-matches is Equivalent by definition and needs no cases.

The compiler's own runtime helpers (names starting with `_`: _divls, _quick_odd_mvn...) are not calls out:
they run, in the original and in the C, so a division the original does through _divls and the C inlines
agree, and a struct copy is compared by what it writes.
Calls out are compared by target and by the arguments the callee takes, read from the prototype the C
file declares for it, raised to the callee's own definition in src/ when that takes more (an int or pointer
takes the next of r4-r7, a float the next of fr4-fr11, past the fourth int the stack): registers a
call merely leaves over are not arguments. A case may name callees to run on both sides ("real": ["memcpy"]). A callee with no prototype in the file is compared on all of
r4-r7 and fr4-fr11, as before. An argument that points into the simulator's stack is compared as "the
stack": a local's address depends on the frame layout, which is the compiler's business.
What such an argument points at is compared too: the words from it on that each side's body stored since its last call, without
a gap (pushes left out), up to the shorter run, so a local buffer handed to a call (vertices for a draw call) must hold the same.
A call in a case's "calls" list may also carry "poke_arg": {"r7": "<hex bytes>"}: those bytes are written at
the address the register holds when the call is made, as if the callee had filled that output slot (a loop
that reads it can then run more than once). Where the callee's own run shows how far it writes through that
argument, the fill stops there.
After an earlier call, an argument register the original assigned again and the C did not shows as UNSET.
    python3 tools/sim/equiv.py -q src/<file>.c    prints only what is not EQUIVALENT, and a count.

Nothing is kept between checks: every check runs every case of the functions it is given, and a function passes or not
on what it does now. What to check again after a change is for the tool that made the change (the generator's targeted
regeneration, shrink.py, handcase.py): it names the functions. A whole file given checks every function in it.

Needs Docker and the dc-tools image, as build.sh does (SDK_PATH from .env).
"""
import os as _tp_os, sys as _tp_sys  # noqa: E401  every tools folder on the import path (tools/toolpath.py)
_tp_sys.path.insert(0, _tp_os.path.normpath(_tp_os.path.join(_tp_os.path.dirname(_tp_os.path.abspath(__file__)), '..')))
import toolpath  # noqa: E402,F401
import layout  # noqa: E402
import glob
import json
import os
import random
import re
import struct
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sh4sim
import shcruntime

SCRATCH = 0x0E100000        # where the compiled C is linked and run (no game code there)
FLAGS = ('-cpu=sh4 -endian=little -fpu=single -division=cpu -round=nearest -pic=0 -macsave=0 '
         '-optimize=1 -size -string=const -section=p=P,c=C,d=D,b=B -include=src')


STACK_CAP = 16        # stack words of a call that the check compares (SHC passes a struct or the arguments past the fourth there); a cap of 4 left words 5+ unchecked

def names():
    out = {}
    for path, a_col, n_col in (('functions.txt', 1, 3), ('globals.txt', 0, 1), ('symbols.txt', 0, 1)):
        if not os.path.exists(path):
            continue
        for line in open(path, errors='replace'):
            p = line.split()
            if line.startswith('#') or len(p) <= n_col or (path == 'functions.txt' and p[0] != 'F'):
                continue
            try:
                out.setdefault(p[n_col], int(p[a_col], 16))
            except ValueError:
                pass
    return out


def functions():
    out = {}
    for line in open('functions.txt'):
        p = line.split()
        if len(p) >= 4 and p[0] == 'F':
            out[p[3]] = (int(p[1], 16), int(p[2]))
    return out


def sdk_env():
    env = dict(os.environ)
    if not env.get('SDK_PATH') and os.path.exists('.env'):
        for line in open('.env'):
            m = re.match(r'\s*SDK_PATH="?([^"\n]+)"?', line)
            if m:
                env['SDK_PATH'] = m.group(1)
    sdk = env.get('SDK_PATH') or sys.exit('[ERROR] no SDK_PATH (.env or environment)')
    for root, _, files in os.walk(sdk):
        if any(f.lower() == 'shc.exe' for f in files):
            return os.path.abspath(sdk), os.path.relpath(root, sdk)
    sys.exit('[ERROR] no shc.exe under %s' % sdk)


def compiler_path(cfile):
    """the file as the compiler is handed it: its path inside the repo, with the compiler's separators. A file may live in
    src/ or under sdk/ (tools/common/layout.py)"""
    return os.path.relpath(cfile).replace(os.sep, '\\')


def compile_link(cfile, defines):
    """shc + lnk + elf2bin in the dc-tools container: (bytes, {symbol: address})."""
    sdk, rel = sdk_env()
    stem = os.path.splitext(os.path.basename(cfile))[0]
    os.makedirs('build/equiv', exist_ok=True)
    tw = 'Z:' + ('/sdk/' + rel).replace('/', '\\')
    me = '%s.%d' % (stem, os.getpid())      # the compiler's temp folder and the logs are per run: compiles may run side by side
    sub = ['elf', 'start P(%08X)' % SCRATCH, 'output build\\equiv\\%s.elf' % stem,
           'print build\\equiv\\%s.map' % stem, 'input build\\equiv\\%s.obj' % stem]
    sub += ['define %s(%08X)' % (n, a) for n, a in sorted(defines.items())] + ['exit']
    open('build/equiv/%s.sub' % stem, 'w').write('\n'.join(sub) + '\n')
    inline = '#pragma inline_asm' in open(cfile, errors='replace').read()      # C with assembly text: shc to assembly source, then asmsh
    first = ('SHC_LIB="$TW" SHC_INC="$TW" SHC_TMP="Z:\\app\\build\\tmp\\%s" wibo "/sdk/%s/shc.exe" "%s" '
             '-object="build\\equiv\\%s.obj" %s > build/equiv/%s.shc.log 2>&1 || { cat build/equiv/%s.shc.log; exit 1; }; '
             % (me, rel, compiler_path(cfile), stem, FLAGS, me, me))
    if inline:
        first = ('SHC_LIB="$TW" SHC_INC="$TW" SHC_TMP="Z:\\app\\build\\tmp\\%s" wibo "/sdk/%s/shc.exe" "%s" -code=asm '
                 '-object="build\\equiv\\%s.s" %s > build/equiv/%s.shc.log 2>&1 || { cat build/equiv/%s.shc.log; exit 1; }; '
                 'wibo "/sdk/%s/asmsh.exe" "build\\equiv\\%s.s" -object="build\\equiv\\%s.obj" -cpu=sh4 -endian=little '
                 '> build/equiv/%s.asm.log 2>&1 || { cat build/equiv/%s.asm.log; exit 1; }; '
                 % (me, rel, compiler_path(cfile), stem, FLAGS, me, me, rel, stem, stem, me, me))
    steps = ('set -e; mkdir -p build/tmp/%s; ' % me + first +
             'wibo "/sdk/%s/lnk.exe" -subcommand="build\\equiv\\%s.sub" > build/equiv/%s.lnk.log 2>&1 || true; '
             'wibo "/sdk/%s/elf2bin.exe" -s %08X "build\\equiv\\%s.elf" "build\\equiv\\%s.bin" > build/equiv/%s.elf2bin.log 2>&1 || true; '
             'rm -rf build/tmp/%s'
             % (rel, stem, me, rel, SCRATCH, stem, stem, me, me))
    r = subprocess.run(['docker', 'run', '--rm', '-v', sdk + ':/sdk:ro', '-v', os.getcwd() + ':/app', '-w', '/app',
                        '-e', 'TW=' + tw, os.environ.get('DC_TOOLS_IMAGE', 'dc-tools'), 'bash', '-c', steps],
                       stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if r.returncode:
        sys.exit('[ERROR] compile failed:\n' + r.stdout + r.stderr)
    if not os.path.exists('build/equiv/%s.lnk.log' % me):      # the container stopped before the link: say what it printed
        return None, ['(no link: %s)' % (r.stdout + r.stderr).strip()[-200:]]
    log = open('build/equiv/%s.lnk.log' % me, errors='replace').read()
    for k in ('shc', 'asm', 'lnk', 'elf2bin'):
        if k != 'lnk' and os.path.exists('build/equiv/%s.%s.log' % (me, k)):
            os.remove('build/equiv/%s.%s.log' % (me, k))
    os.remove('build/equiv/%s.lnk.log' % me)
    undefined = re.findall(r'UNDEFINED EXTERNAL SYMBOL\((?:\w+\.)?_?([^)\s]+)\)', log) or \
        re.findall(r'\(E\) UNDEFINED EXTERNAL SYMBOL\s*"?(\w+)', log)
    if undefined or not os.path.exists('build/equiv/%s.bin' % stem):
        return None, undefined or ['(link failed: %s)' % log.strip()[-200:]]
    syms = {}
    for m in re.finditer(r'(_\w+)\s*\n?\s*H\'([0-9A-Fa-f]{8})', open('build/equiv/%s.map' % stem, errors='replace').read()):
        syms.setdefault(m.group(1), int(m.group(2), 16))
    return open('build/equiv/%s.bin' % stem, 'rb').read(), syms


def outside_names(cfile, table):
    """Every identifier the file uses that the game names: the linker gets it at the game's address,
    unless the file defines it (a function body or a global with a definition here)."""
    text = re.sub(r'/\*.*?\*/|//[^\n]*', ' ', open(cfile, errors='replace').read(), flags=re.S)
    defined = set(re.findall(r'^[A-Za-z_][\w \t\*]*?\b(\w+)\s*\([^;{]*\)\s*\{', text, flags=re.M))
    defined |= set(re.findall(r'^(?!extern)[A-Za-z_][\w \t\*]*?\b(\w+)\s*(?:\[[^\]]*\])?\s*=', text, flags=re.M))
    used = set(re.findall(r'\b[A-Za-z_]\w*\b', text))
    return {'_' + n: table[n] for n in used if n in table and n not in defined}, defined


def returns(cfile):
    """The return register of each function the file defines, from its prototype: fr0 for float
    and double, nothing for void, r0 otherwise (a leftover value in the other is not a result)."""
    raw = open(cfile, errors='replace').read()
    text = re.sub(r'/\*.*?\*/|//[^\n]*', ' ', raw, flags=re.S)
    out = {}
    for m in re.finditer(r'^((?:static\s+)?[A-Za-z_][\w \t\*]*?)\b(\w+)\s*\([^;{]*\)\s*\{', text, flags=re.M):
        t = m.group(1).replace('static', '').strip()
        out[m.group(2)] = [] if t == 'void' else ['fr0'] if t in ('float', 'double') else ['r0']
    # `/* @out <fn> r9 fr0 ... */`: a register-convention routine (inline assembly whose results stay in registers other than r0 / fr0)
    # is compared on the registers it names as well
    for m in re.finditer(r'/\*\s*@out\s+(\w+)\s+((?:[rf]r?\d+\s*)+)\*/', raw):
        if m.group(1) in out:
            out[m.group(1)] = list(dict.fromkeys(out[m.group(1)] + m.group(2).split()))
    return out


def original_results(cfile, rets, funcs):
    """Where the C declares its result on the other register than the original returns in, the original's: rets is changed in place
    and {name: (register, declared type)} of those returned. The same definitions tools/8-build/retcheck.py refuses (int and float
    mixed up), read the same way; compared on the declared register, both sides held the same leftover there. A void definition
    is void_but_used's."""
    import retcheck
    raw = open(cfile, errors='replace').read()
    swapped = {}
    for m in retcheck.DEFN.finditer(raw):
        declared, stars, name = m.group(1), m.group(2), m.group(3)
        if name not in rets or name not in funcs or (declared == 'void' and not stars):
            continue
        reg = retcheck.returns_in(*funcs[name])
        mine = retcheck.cls(declared, stars)
        if reg and reg != mine:
            rets[name] = [reg] + [r for r in rets[name] if r not in (mine, reg)]      # the registers an @out names stay
            swapped[name] = (reg, declared + stars)
    return swapped


def void_but_used(cfile, rets, funcs):
    """{name: why} for the void definitions whose original returns a result that another file declares and uses: the caller reads a
    leftover, whatever the cases show, so such a definition does not pass. The condition tools/8-build/retcheck.py warns on (there a
    warning, so that a build is not stopped)."""
    import retcheck
    voids = {m.group(3) for m in retcheck.DEFN.finditer(open(cfile, errors='replace').read()) if m.group(1) == 'void' and not m.group(2)}
    voids = {n for n in voids if n in funcs and n in rets}
    if not voids:
        return {}
    texts = {f: open(f, errors='replace').read() for f in layout.c_files() if os.path.abspath(f) != os.path.abspath(cfile)}
    out = {}
    for name in sorted(voids):
        reg = retcheck.returns_in(*funcs[name])
        if not reg or reg in rets[name]:                      # nothing returned, or an @out names it: it is compared
            continue
        for f, text in sorted(texts.items()):
            if any(m.group(3) == name and (m.group(1) != 'void' or m.group(2)) for m in retcheck.PROTO.finditer(text)) \
                    and retcheck.used_value(name, text):
                out[name] = 'declared void; the original returns in %s and %s uses the value' % (reg, f.replace(os.sep, '/'))
                break
    return out


def near_floats(cfile, fn, exe, base, start, size):
    """Warnings for the float literals of fn that are one bit off a constant of the original and match none: `3.6f` written for
    `1.2f * 3.0f`, which rounds one bit higher. Cases rarely show it, so it is said and does not fail. The constants are the words
    of the function that no control flow runs and the pool words it loads from elsewhere; the sign is left out on both sides."""
    import consistency
    import shdis
    text = open(cfile, errors='replace').read()
    at = consistency.block(text, fn)
    if not at:
        return []
    code, data = shdis.code_and_data(exe, base, start, start + size)
    places = {a for a in range((start + 3) & ~3, start + size - 3, 4) if a not in code and a + 2 not in code}
    places |= {a for a in data if not a & 3 and a + 2 in data}
    words = {struct.unpack_from('<I', exe, a - base)[0] & 0x7FFFFFFF for a in places if 0 <= a - base <= len(exe) - 4}
    out = []
    body = re.sub(r'/\*.*?\*/|//[^\n]*', ' ', text[at[0]:at[1]], flags=re.S)
    for m in re.finditer(r'(?<![\w.])((?:\d+\.\d*|\.\d+)(?:[eE][+-]?\d+)?|\d+[eE][+-]?\d+)[fF]?(?![\w.])', body):
        try:
            bits = struct.unpack('<I', struct.pack('<f', float(m.group(1))))[0]
        except (OverflowError, struct.error):
            continue
        if not bits or bits in words:
            continue
        near = [w for w in (bits - 1, bits + 1) if w in words]
        said = near and 'warning: %s is one bit off %08X in the original, which no literal matches' % (m.group(0), near[0])
        if said and said not in out:
            out.append(said)
    return out


def struct_words(text):
    """{typedef name: its size in 4-byte words} for the `typedef struct { ... } Name;` in a file's text. A structure passed by value
    goes on the stack (SHC), so its words are stack arguments, not a register. Field sizes are the SH ones (char 1, short 2,
    int / float / pointer 4, double 8), each field aligned to its own size, the structure rounded up to its largest alignment
    (at most 4) and then to whole words: three shorts are 6 bytes, 2 words. A field of an earlier typedef takes that one's size."""
    prim = {'char': 1, 'short': 2, 'int': 4, 'long': 4, 'float': 4, 'double': 8, 'unsigned': 4, 'signed': 4, 'void': 4}
    out, sizes = {}, {}
    for m in re.finditer(r'typedef\s+struct\s*\w*\s*\{([^{}]*)\}\s*(\w+)\s*;', text):
        off, al = 0, 1
        for decl in m.group(1).split(';'):
            d = decl.strip()
            if not d:
                continue
            fm = re.match(r'^((?:(?:unsigned|signed|const|volatile|struct)\s+)*)([A-Za-z_]\w*)(.*)$', d, re.S)
            if not fm:
                continue
            mods, ty, rest = fm.group(1), fm.group(2), fm.group(3)
            if ty not in prim and ty not in sizes and ('unsigned' in mods or 'signed' in mods) and not rest.strip().lstrip('*').strip():
                ty, rest = 'int', fm.group(2) + rest              # `unsigned x;`: an int named x
            base, ba = sizes[ty] if ty in sizes else ((prim[ty], min(prim[ty], 4)) if ty in prim else (4, 4))    # an unknown type: a word
            for v in rest.split(','):
                if not v.strip():
                    continue
                sz, a = (4, 4) if '*' in v else (base, ba)
                k = re.search(r'\[(\d+)\]', v)
                n = int(k.group(1)) if k else 1
                off = (off + a - 1) // a * a + sz * n
                al = max(al, a)
        size = (off + al - 1) // al * al
        sizes[m.group(2)] = (size, al)
        out[m.group(2)] = (size + 3) // 4
    return out


def param_kinds(params, structs):
    """(integer and pointer arguments, float arguments, words on the stack) of a parameter list: the integers past the fourth and
    every structure passed by value go on the stack, in order."""
    ni = nf = sw = 0
    for p in params.split(','):
        p = p.strip()
        if not p or p == 'void':
            continue
        ty = p.split()[0] if p.split()[0] not in ('const', 'struct') else p.split()[1]
        if '*' not in p and ty in structs:
            sw += structs[ty]
        elif re.search(r'\b(float|double)\b', p) and '*' not in p:
            nf += 1
        else:
            ni += 1
    return ni, nf, sw + max(0, ni - 4)


def prototypes(cfile):
    """The argument registers each function this file declares or defines takes, from its prototype:
    {name: (ints and pointers, floats)}; a name starting with an underscore is a runtime helper: (0, 0)."""
    text = re.sub(r'/\*.*?\*/|//[^\n]*', ' ', open(cfile, errors='replace').read(), flags=re.S)
    structs = struct_words(text)
    out = {}
    for m in re.finditer(r'^(?:extern\s+|static\s+)?[A-Za-z_][\w \t\*]*?\b(\w+)\s*\(([^;{)]*)\)\s*[;{]', text, flags=re.M):
        name, params = m.group(1), m.group(2).strip()
        if params == '' and not re.search(r'\bstatic\b', m.group(0)):
            continue                        # declared with (): the arguments are the call site's (a cast gives them), the arity is not known here
        if '...' in params:                # variadic: every argument goes on the stack, the registers are not arguments
            out[name] = (0, 0, True)
            continue
        ni, nf, sw = param_kinds(params, structs)
        out[name] = (min(ni, 4), min(nf, 8))
    return out



def code_addresses(exe, base, start, size):
    """The addresses of the instructions of a function, in order: what control flow reaches from its entry (shdis.reachable), the
    arms of its jump tables included. Its literal pools, tables, constants, padding and the data after its last return are not
    reached. A word that only decodes as an instruction says nothing: the low half of the float 0.01 reads as a pool load, and the
    code it "loaded from" was left out of the count."""
    import shdis
    return sorted(shdis.reachable(exe, base, start, start + size))


def instruction_total(exe, base, start, size, body_start=None):
    """The instructions a function's cases can run, the total its coverage is a share of: its code (code_addresses), with the body
    laid out before its entry (functions.txt `B`, from body_start), walked from the entry as one function. Fixed for a function: it does not depend on what the cases
    ran (a `nop` was left out until a case ran it, so the total grew with the cases and the share was overstated)."""
    import shdis
    return sorted(shdis.reachable(exe, base, start, start + size, lo=body_start))


def unreached_effects(exe, base, total, seen):
    """The instructions of total (the function's) that no case ran and that do something a caller can see: a call (jsr, bsr, bsrf, a
    jump through a register), a store that is not to the function's own frame through r15, a cache operation. Asked when a check
    compared nothing: with none left, the function does nothing observable (a delay loop); with any, the cases stopped before the part
    that does the work."""
    import shdis
    out = []
    for a in total:
        if a in seen:
            continue
        text = shdis.decode(struct.unpack_from('<H', exe, a - base)[0], a)[0]
        op = text.split()[0]
        if op in ('jsr', 'bsr', 'bsrf', 'jmp', 'pref', 'ocbi', 'ocbp', 'ocbwb', 'tas.b'):
            out.append(a)
        elif ',@' in text and not op.startswith(('mac.', 'tst.')) and not re.search(r',@-?\(?(\d+,)?r15\)?$', text):
            out.append(a)
    return out


def unrun_text(total, seen, most=8):
    """'not run: 8c01000a-8c01000e (3), ...': the instructions of total (the function's, sorted) that no case ran, as ranges of
    consecutive instructions with their count, at most `most` of them; '' when every one ran. The count of instructions run does not
    say where to aim a case, and wrong C has passed in the part that never ran."""
    ranges = []
    for a in total:
        if a in seen:
            continue
        if ranges and a == ranges[-1][1] + 2:
            ranges[-1][1] = a
            ranges[-1][2] += 1
        else:
            ranges.append([a, a, 1])
    if not ranges:
        return ''
    shown = ', '.join(('%08x-%08x (%d)' % (lo, hi, n)) if n > 1 else '%08x (1)' % lo for lo, hi, n in ranges[:most])
    return 'not run: ' + shown + (' and %d more' % (len(ranges) - most) if len(ranges) > most else '')


OWN_TABLE = 'the C calls a value it reads from inside its own function (a jump table read as a table of functions)'


def own_table_call(cfile, fn, start, size):
    """Whether the C of fn calls what it reads from inside itself: it does not pass, whatever the cases show (the call is answered the
    same way on both sides)."""
    import consistency
    return consistency.calls_own_table(open(cfile, errors='replace').read(), fn, start, size)


def final(writes):
    """Memory after the writes, byte by byte: {address: byte}."""
    mem = {}
    for addr, size, value in writes:
        a, v = int(addr, 16), int(value, 16)
        for i in range(size):
            mem['%08X' % (a + i)] = '%02X' % ((v >> (8 * i)) & 0xFF)
    return mem


SHOW = 200                       # characters of each side shown for a difference; --full shows 6000


UNSET = 'UNSET'       # shown for an argument register the original assigned for a call and the C did not


def stackish(v):
    if v == '*' or v == UNSET:
        return v
    return 'STACK' if 0x0DFF0000 <= int(v, 16) < 0x0E000000 else v


STACKN = {}      # {address: integer arguments passed on the stack (past the fourth)}, from the file's prototypes


def stack_args(cfile):
    """{name: words passed on the stack (integer arguments past the fourth, structures by value), at most 4} for the functions this
    file declares."""
    text = re.sub(r'/\*.*?\*/|//[^\n]*', ' ', open(cfile, errors='replace').read(), flags=re.S)
    structs = struct_words(text)
    out = {}
    for m in re.finditer(r'^(?:extern\s+|static\s+)?[A-Za-z_][\w \t\*]*?\b(\w+)\s*\(([^;{)]*)\)\s*[;{]', text, flags=re.M):
        if '...' in m.group(2):
            continue
        out[m.group(1)] = min(param_kinds(m.group(2), structs)[2], STACK_CAP)
    return out


def definitions():
    """{name: (integer and pointer parameters, float parameters, words on the stack)} of every function defined in src/: what the
    callee as built reads. The integer count is not capped (compared_arity caps it)."""
    out = {}
    for path in sorted(layout.c_files()):
        try:
            raw = open(path, errors='replace').read()
        except OSError:
            continue                    # another tool removed or moved the file since the listing
        text = re.sub(r'/\*.*?\*/|//[^\n]*', ' ', raw, flags=re.S)
        structs = struct_words(text)
        for m in re.finditer(r'^(?:static\s+)?[A-Za-z_][\w \t\*]*?\b(\w+)\s*\(([^;{)]*)\)\s*\{', text, flags=re.M):
            if '...' in m.group(2) or not m.group(2).strip():
                continue
            out.setdefault(m.group(1), param_kinds(m.group(2), structs))
    return out


_USED = {}


_USEDREGS = {}     # {name: the integer registers (4-7) whose parameters the definition's body reads}, filled by used_definitions
_RETSTRUCT = {}    # {name: whether the definition returns a structure by value (through a hidden pointer at SP)}


def used_definitions():
    """{name: (integer, float, stack) parameters} of every definition in src/, counting a parameter only when the body reads it:
    the highest register parameter read (and every one before it) and the stack words read. A generated definition declares every
    register the generator saw; a variadic callee (printf-style) reads its arguments from the stack and none of r4-r7."""
    if _USED:
        return _USED
    for path in sorted(layout.c_files()):
        try:
            raw = open(path, errors='replace').read()
        except OSError:
            continue                    # another tool removed or moved the file since the listing
        text = re.sub(r'/\*.*?\*/|//[^\n]*', ' ', raw, flags=re.S)
        structs = struct_words(text)
        for m in re.finditer(r'^(?:static\s+)?[A-Za-z_][\w \t\*]*?\b(\w+)\s*\(([^;{)]*)\)\s*\{', text, flags=re.M):
            if '...' in m.group(2) or not m.group(2).strip():
                continue
            depth, i = 1, m.end()
            while i < len(text) and depth:
                depth += {'{': 1, '}': -1}.get(text[i], 0)
                i += 1
            body = text[m.end():i]
            ints, floats, stack = [], [], 0
            for p in m.group(2).split(','):
                p = p.strip()
                if not p or p == 'void':
                    continue
                name = re.sub(r'\[.*', '', p.split()[-1]).lstrip('*')
                used = re.search(r'(?<![\w.])%s(?![\w])' % re.escape(name), body) is not None
                ty = p.split()[0] if p.split()[0] not in ('const', 'struct') else p.split()[1]
                if '*' not in p and ty in structs:
                    stack += structs[ty] if used else 0
                elif re.search(r'\b(float|double)\b', p) and '*' not in p:
                    floats.append(used)
                else:
                    ints.append(used)
            _USEDREGS.setdefault(m.group(1), frozenset(4 + k for k, u in enumerate(ints[:4]) if u))
            rtype = m.group(0)[:m.group(0).index(m.group(1))].replace('static', '').split()
            _RETSTRUCT.setdefault(m.group(1), bool(rtype) and '*' not in ''.join(rtype) and (rtype[-1] in structs or re.match(r'Stk\d+$', rtype[-1]) is not None))
            ni = max([k + 1 for k, u in enumerate(ints[:4]) if u] + [0])
            nf = max([k + 1 for k, u in enumerate(floats[:8]) if u] + [0])
            sw = stack + sum(1 for u in ints[4:] if u)
            _USED.setdefault(m.group(1), (ni, nf, sw))
    return _USED


def _orig_stack_words(name):
    """The stack words the original code of a function reads (gen_core.callee_stack_words), or 0 when they cannot be told: its code takes the
    address of the stack (mov r15,rN: a structure copy or a pointer into the arguments reads words a direct load does not show)."""
    try:
        import gen_core
        out = subprocess.run(['python3', 'tools/sim/shdis.py', '--func', name], capture_output=True, text=True).stdout
        if re.search(r'\bmov\s+r15,r\d+', out):
            return 0
        return gen_core.callee_stack_words(name)
    except Exception:
        return 0


def runtime_addresses(table):
    """The addresses of the compiler's runtime helpers in the name table (shcruntime): the calls that run on both sides instead of being
    mocked and compared. A helper is a name on that list, not any name with a leading underscore: the C library's own functions carry
    one too, and a call to one of those is compared like any other."""
    return shcruntime.addresses(table)


def with_real(deep, case, table):
    """deep, plus the callees the case names in "real": they run on both sides instead of being mocked and compared."""
    names_ = case.get('real')
    if not names_:
        return deep
    unknown = [n for n in names_ if n not in table]
    if unknown:
        sys.exit('[ERROR] a case names "real" callees that functions.txt does not list: %s' % ', '.join(unknown))
    run = {table[n] & 0x1FFFFFFF for n in names_}
    return lambda t: (t & 0x1FFFFFFF) in run or deep(t)


def compared_arity(cfile, table):
    """What each call out is compared on: ({address: (integer, float) register arguments}, {address: arguments on the stack}).
    A callee defined in src/ is compared on the registers its definition takes (the build links every caller against that one
    definition): a call that passes fewer fails, and registers past them are leftovers, whatever the caller's file declares. A
    callee with no definition is compared on the caller's prototype, or on every register when there is none."""
    canon = lambda t: 0x0C000000 | (t & 0x1FFFFFFF) if 0x0C000000 <= (t & 0x1FFFFFFF) < 0x0D000000 else t      # callview looks a call up by this address: a game linked at 8C... (the cached mirror) keys the same
    arity = {canon(table[n]): a for n, a in prototypes(cfile).items() if n in table}
    stackn = {canon(table[n]): k for n, k in stack_args(cfile).items() if n in table and k}
    for n, (ni, nf, sw) in definitions().items():
        key = canon(table[n]) if n in table else None
        if key is None:
            continue
        if sw:                                # the stack words the callee reads are compared whatever the caller's file declares
            stackn[key] = max(stackn.get(key, 0), min(sw, STACK_CAP))
            if ni == 0:      # a callee that takes one structure (the generator pads it to four words so it goes on the stack): the words
                k = _orig_stack_words(n)                      # its original code never reads are the caller's frame leftovers, not arguments
                if 0 < k < stackn[key]:
                    stackn[key] = k
        a = arity.get(key)
        if a is None or len(a) <= 2:          # the definition says which registers the callee reads: the others are leftovers, whatever the
            arity[key] = (min(ni, 4), min(nf, 8))      # caller's file declares (more, or no prototype: Virtua Tennis effFootDust -> vecSub(Stk5),
            continue                                    # r4 a stack pointer in the original, 0 in the C); a call passing fewer still fails
        if len(a) > 2:                        # a variadic prototype in the caller's file: the definition says what the callee takes,
            ui, uf, usw = used_definitions().get(n, (ni, nf, sw))      # counting only the parameters its body reads (a printf-style
            arity[key] = (min(ui, 4), min(uf, 8))                      # function reads its stack word and none of r4-r7)
            stackn[key] = max(stackn.get(key, 0), min(usw, STACK_CAP)) if usw else stackn.get(key, 0)
    return arity, stackn


def fill_regs(table):
    """{address: the integer registers} a mocked call writes its output through (sh4sim poke_arg): for a callee defined in src/, the
    registers whose parameters its definition's body reads (used_definitions), not the ones it declares. A generated definition keeps
    placeholder registers (mtxGetWorldPos(int a4..a7, int a8) reads a7, passed on, and a8, never a4): a leftover r4 pointing into the
    caller's frame was filled on the original's side and not on the C's (Virtua Tennis playerPut)."""
    canon = lambda t: 0x0C000000 | (t & 0x1FFFFFFF) if 0x0C000000 <= (t & 0x1FFFFFFF) < 0x0D000000 else t
    used_definitions()
    return {canon(table[n]): rs for n, rs in _USEDREGS.items() if n in table}


def no_stack_fill(table):
    """Addresses of the callees defined in src/ that cannot write through the word at SP: they read no stack word and return no
    structure. A case's poke_stack for a call to one is not applied (playerPut -> angDiff(int a4, int a5), Virtua Tennis: the word at
    SP was the caller's own local, the field's address, and the fill landed in the field on the original's side only)."""
    canon = lambda t: 0x0C000000 | (t & 0x1FFFFFFF) if 0x0C000000 <= (t & 0x1FFFFFFF) < 0x0D000000 else t
    used = used_definitions()
    return {canon(table[n]) for n, (ni, nf, sw) in used.items() if n in table and not sw and not _RETSTRUCT.get(n)}


def stack_fills(table, reads=None):
    """Whether a mocked call to an address may write through the word at SP (a case's poke_stack): a callee defined in src/ when it
    reads a stack word or returns a structure (no_stack_fill); one with no definition when its code reads a stack word (a structure
    returned by value reads its hidden pointer there). reads(name): the stack words its code reads (gen_core.callee_stack_words).
    nlScale(float, float, float) has no definition and reads none: the original's word at SP was a pointer of its own, the fill went
    there on the original's side only (Virtua Tennis playerPut)."""
    canon = lambda t: 0x0C000000 | (t & 0x1FFFFFFF) if 0x0C000000 <= (t & 0x1FFFFFFF) < 0x0D000000 else t
    nostack = no_stack_fill(table)
    defined = set(used_definitions())
    byaddr = {canon(a): n for n, a in table.items()}
    if reads is None:
        def reads(n):
            try:
                import gen_core
                return gen_core.callee_stack_words(n)
            except Exception:
                return 1                          # the code cannot be read: as before, the fill is made
    seen = {}
    def ok(t):
        k = canon(t)
        if k in nostack:
            return False
        n = byaddr.get(k)
        if n is None or n in defined:
            return True
        if n not in seen:
            seen[n] = bool(reads(n))
        return seen[n]
    return ok


_TRAP = re.compile(r'^(trapa #\d+) at [0-9A-F]{8}$')


def same_trap(case, orig, mine):
    """mine, with its stop taken as the original's when the case is marked same_trap and both sides stopped on the same trap number
    (an error trap, `trapa #48`: the original's is in the game's code, the C's in the compiled copy, so the addresses differ and
    the stop messages never match as written). What each side did before the trap is still compared; the trap's address is not."""
    a, b = _TRAP.match(str(orig['error'])), _TRAP.match(str(mine['error']))
    if case.get('same_trap') and a and b and a.group(1) == b.group(1):
        return dict(mine, error=orig['error'])
    return mine


def cut_endless(orig, mine):
    """The two runs of an endless case, both cut at the step limit, reduced to what both got through: the same number of calls and of
    device accesses and cache operations, the first ones in order (writes are left out). Compiled code takes more instructions per pass of a loop, so in the
    same steps it makes fewer calls and device accesses (Virtua Tennis vmsfs_c_dispatch: "access 1053/1333: original [...] / C none").
    The result registers are not compared: the function never returned, so r0 and fr0 are what the last instruction before the cut left
    there, and the two sides are cut in different places of the loop (out_set, as for a result the original never assigned)."""
    k = min(len(orig['calls']), len(mine['calls']))
    kd = min(len(orig.get('devices', [])), len(mine.get('devices', [])))
    kc = min(len(orig.get('cache', [])), len(mine.get('cache', [])))
    return (dict(orig, calls=orig['calls'][:k], devices=orig.get('devices', [])[:kd], cache=orig.get('cache', [])[:kc], writes={}, error=None,
                 out_set={'r0': False, 'fr0': False}),
            dict(mine, calls=mine['calls'][:k], devices=mine.get('devices', [])[:kd], cache=mine.get('cache', [])[:kc], writes={}, error=None))


READS_NAME = {}     # {address: name} of the game's functions, set by main for orig_reads
_READS = {}


def orig_reads(addr):
    """The argument registers (numbers 4-7 for r4-r7, 4-11 for fr4-fr11, as two sets) that the original code at addr reads before it
    writes them (gen_core.entry_reads), or None when not known. A register the callee never reads cannot change what it does: a
    call is not compared on it, whatever a definition declares (cpuSglAimScore names fr4 and fr5 only to pass them on to
    cpuShotRange, which reads fr6-fr10; its callers were compared on their leftover fr5, Virtua Tennis cpuSglPickLv07)."""
    if addr not in _READS:
        n, res = READS_NAME.get(addr), None
        if n and not shcruntime.is_runtime(n):
            try:
                import gen_core
                rs = gen_core.entry_reads(n)
                if rs is not None:
                    res = (frozenset(int(x[1:]) for x in rs if x.startswith('r')), frozenset(int(x[2:]) for x in rs if x.startswith('fr')))
            except Exception:
                res = None
        _READS[addr] = res
    return _READS[addr]


_READS_SURE = {}


def orig_reads_sure(addr):
    """orig_reads counting only what the callee's code reads for certain (gen_core.entry_reads_sure): a call through a pointer inside it
    proves nothing. The registers a call is compared on beyond its declaration: Zombie Revenge's task runner FUN_0c0e16c0 only calls
    through a pointer, and its callers were failed for the leftovers they had in r5-r7."""
    if addr not in _READS_SURE:
        n, res = READS_NAME.get(addr), None
        if n and not shcruntime.is_runtime(n):
            try:
                import gen_core
                rs = gen_core.entry_reads_sure(n)
                if rs is not None:
                    res = frozenset(int(x[1:]) for x in rs if x.startswith('r'))
            except Exception:
                res = None
        _READS_SURE[addr] = res
    return _READS_SURE[addr]


PRINTF_NAMES = ('nlPrintf', 'mpdrv_dpf')      # callees whose first stack word is a format string: only the words it consumes are arguments
FMT_EXE = [None, 0]               # [the executable's bytes, its base], set by main: where the format strings are read


def fmt_words(ptr):
    """How many stack words after the format string a call to a printf-style function consumes, from the format at ptr in the original
    executable (a conversion takes one word, a double two, each * one more); None when the string cannot be read."""
    exe, base = FMT_EXE
    if exe is None:
        return None
    try:
        a = int(ptr, 16)
    except (TypeError, ValueError):
        return None
    o = (0x0C000000 | (a & 0x1FFFFFFF)) - (0x0C000000 | (base & 0x1FFFFFFF))
    if not 0 <= o < len(exe):
        return None
    text = exe[o:o + 512].split(b'\0')[0].decode('latin-1')
    n = 0
    for m in re.finditer(r'%([-+ #0]*)(\*|\d+)?(?:\.(\*|\d+))?(?:hh|h|ll|l|L|z|j|t)?([diouxXeEfFgGaAcspn%])', text):
        if m.group(4) == '%':
            continue
        n += (m.group(2) == '*') + (m.group(3) == '*') + (2 if m.group(4) in 'eEfFgGaA' else 1)
    return n


def pushed_words(call):
    """How many words from SP the original pushed (after its prologue) for one call: the run of pushed words at the top of the stack.
    A word it pops back into the register it pushed from after the call is a spill around the call (sh4sim `stackspill`), not an argument."""
    n = 0
    spill = call.get('stackspill') or []
    for k, v in enumerate(call.get('stackpush') or []):
        if not v or (k < len(spill) and spill[k]):
            break
        n += 1
    return n


def callview(to, r, f, arity, stack=None, chg=None, ind=None, fchg=None, indmap=None, stackw=None, stackchg=None, pushed=0, thru=None):
    """What a call must agree on: its target and the registers its callee takes (arity: {address: (ints,
    floats)}; none known: all of them), a stack address as "STACK"."""
    to = '%08X' % (0x0C000000 | (int(to, 16) & 0x1FFFFFFF)) if 0x0C000000 <= (int(to, 16) & 0x1FFFFFFF) < 0x0D000000 else to   # the cached, uncached and plain addresses of the same RAM word
    if thru is not None:                     # a thunk whose target is not known (thunk_args): the registers the original wrote for
        r = [v if ch and k in thru[0] else '*' for k, (v, ch) in enumerate(zip(r, chg or [False] * 4))]      # the call and did not
        f = [v if ch and k in thru[1] else '*' for k, (v, ch) in enumerate(zip(f, fchg or [False] * 8))]     # read back, whatever
        nstack = max(STACKN.get(int(to, 16), 0), pushed)                                                     # its definition declares
        extra = [stackish(v) if stackchg is None or (k < len(stackchg) and stackchg[k]) else '*' for k, v in enumerate((stackw or [])[:nstack])]
        return (to, [stackish(v) for v in r] + extra, f)
    a = arity.get(int(to, 16))
    if a is None and indmap and int(to, 16) in indmap:      # a call through a literal address or a cast name: its own cast says what it passes
        r, f = r[:indmap[int(to, 16)][0]], f[:indmap[int(to, 16)][1]]
    elif a is None and ind is not None:      # a call through a pointer: the C's cast says how many integer arguments it passes, the rest are leftovers,
        n = 0                                # except the run of registers from r4 that this side set for the call: a cast that names fewer must not hide them
        while chg and n < len(chg) and chg[n]:
            n += 1
        r = r[:max(ind, n)]
    if chg:                                  # only the registers the function set (since its last call, which leaves r4-r7 undefined) are
        r = [v if ch else '*' for v, ch in zip(r, chg)]       # arguments; the rest are leftovers the compiled code never relies on
        if fchg:
            f = [v if ch else '*' for v, ch in zip(f, fchg)]
    if a is not None:
        ni = a[0]
        rd0 = orig_reads_sure(int(to, 16))
        if rd0 is not None and chg and len(a) <= 2:      # a register the original set for this call and the callee's code reads is an
            for k in range(len(r)):                      # argument whatever this file's declaration says: a caller generated against
                if k >= ni and k < len(chg) and chg[k] and 4 + k in rd0:      # `f(void)` passed nothing and was compared on nothing
                    ni = k + 1                           # (Zombie Revenge FUN_0c0161aa, syRtcDateToCount: froze on the console)
        r, f = r[:ni], f[:a[1]]
        if len(a) > 2:                       # variadic: the registers are leftovers, its first argument is on top of the stack
            return (to, [stackish(stack)], [])
    rd = orig_reads(int(to, 16))
    if rd is not None:                       # registers the callee's original code never reads are leftovers, not arguments
        r = [v if 4 + k in rd[0] else '*' for k, v in enumerate(r)]
        f = [v if 4 + k in rd[1] else '*' for k, v in enumerate(f)]
    nstack = max(STACKN.get(int(to, 16), 0), pushed)      # the words the original pushed for this call are compared past the caller's prototype
    if stackw and READS_NAME.get(int(to, 16)) in PRINTF_NAMES:        # a printf: the format string and the words its conversions consume
        nf = fmt_words(stackw[0])
        if nf is not None:
            nstack = min(nstack, 1 + nf)
    extra = [stackish(v) if stackchg is None or (k < len(stackchg) and stackchg[k]) else '*'      # arguments past the fourth, on the
             for k, v in enumerate((stackw or [])[:nstack])]                 # stack: a word the caller did not
                                                                                                 # store since its last call is a leftover
    return (to, [stackish(v) for v in r] + extra, f)


THUNK_CALLER = [None]      # the name of the function being checked, set by main: thunk_args reads its original code


def thunk_args(call):
    """For a call of the original to a pass-through thunk whose target its code does not name (gen_core.unresolved_thunk): the
    positions among r4-r7 and among fr4-fr11 (two sets) that the caller wrote for the call and did not read back
    (gen_core.passed_unread). None for any other call. Compared on its C definition, `(void)`, such a call was compared on nothing."""
    name = READS_NAME.get(int(callview(call['to'], [], [], {})[0], 16))
    if not name or not THUNK_CALLER[0] or not call.get('at') or shcruntime.is_runtime(name):
        return None
    try:
        import gen_core
        if not gen_core.unresolved_thunk(name):
            return None
        regs = gen_core.passed_unread(THUNK_CALLER[0], int(call['at'], 16), name)
    except Exception:
        return None
    return ({int(x[1:]) - 4 for x in regs if x.startswith('r')}, {int(x[2:]) - 4 for x in regs if x.startswith('fr')})


def indirect_targets(cfile, fn, table=None):
    """{address: integer arguments} for the calls the C of one function makes through a cast on a literal address
    ((int (*)(int))(0xAC01193A)(x) is {0x0C01193A: 1}), or on a function's name (one declared with () because its call sites
    pass different arguments); the most when one address is called with different counts."""
    text = re.sub(r'/\*.*?\*/|//[^\n]*', ' ', open(cfile, errors='replace').read(), flags=re.S)
    m = re.search(r'\b%s\s*\([^;{)]*\)\s*\{' % re.escape(fn), text)
    if not m:
        return {}
    depth, i = 1, m.end()
    while i < len(text) and depth:
        depth += {'{': 1, '}': -1}.get(text[i], 0)
        i += 1
    out = {}
    for c in re.finditer(r'\(\s*[\w\s\*]+\(\*\)\s*\(([^)]*)\)\s*\)\s*\(\s*(?:0[xX]([0-9A-Fa-f]+)|([A-Za-z_]\w*))\s*\)', text[m.end():i]):
        ps = c.group(1).strip()
        n = 0 if ps in ('', 'void') else len([q for q in ps.split(',') if not re.search(r'\b(float|double)\b', q) or '*' in q])
        nf = 0 if ps in ('', 'void') else len(ps.split(',')) - n
        if c.group(3) is not None:
            if not table or c.group(3) not in table:
                continue                     # a pointer variable: not a known address
            a = table[c.group(3)]
        else:
            a = int(c.group(2), 16)
        a = 0x0C000000 | (a & 0x1FFFFFFF) if 0x0C000000 <= (a & 0x1FFFFFFF) < 0x0D000000 else a
        out[a] = (max(out.get(a, (0, 0))[0], n), max(out.get(a, (0, 0))[1], nf))
    return out


def indirect_arity(cfile, fn):
    """How many integer arguments the C of one function passes in calls through a pointer, from the function-pointer casts in its body
    ((int (*)(int, int))(p)(a, b) is 2): the most of them, None when it has no such call."""
    text = re.sub(r'/\*.*?\*/|//[^\n]*', ' ', open(cfile, errors='replace').read(), flags=re.S)
    m = re.search(r'\b%s\s*\([^;{)]*\)\s*\{' % re.escape(fn), text)
    if not m:
        return None
    depth, i = 1, m.end()
    while i < len(text) and depth:
        depth += {'{': 1, '}': -1}.get(text[i], 0)
        i += 1
    counts = []
    for c in re.finditer(r'\(\s*[\w\s\*]+\(\*\)\s*\(([^)]*)\)\s*\)', text[m.end():i]):
        ps = c.group(1).strip()
        counts.append(0 if ps in ('', 'void') else len([q for q in ps.split(',') if not re.search(r'\b(float|double)\b', q) or '*' in q]))
    return max(counts) if counts else None


def set_since(call, key, wkey):
    """Which argument registers a call record says the function set for the call (key: 'chg' or 'fchg'): the ones whose value
    changed, and after an earlier mocked call also the ones it assigned again with the value they held (wkey: 'wr' or 'fwr'). A
    callee may change its argument registers, so a function that loads the same 5 into r4 for two calls sets it twice; judged by
    the value alone, the second was a leftover and was not compared."""
    chg = call.get(key)
    if not chg or not call.get('later') or not call.get(wkey):
        return chg
    return [a or b for a, b in zip(chg, call[wkey])]


def dropped(call, orig, key, wkey, values):
    """values (this side's argument registers at a call) with UNSET where the original assigned the register for the call, after an
    earlier mocked call, and this side did not: what it holds there is what the earlier call was given, which a real callee does
    not keep. The two sides held the same leftover and a C that passed the argument to the first call only was Equivalent."""
    if orig is None or not orig.get('later') or not call.get('later') or not orig.get(wkey) or not call.get(wkey):
        return values
    return [UNSET if k < len(orig[wkey]) and orig[wkey][k] and not call[wkey][k] else v for k, v in enumerate(values)]


def out_compared(a, outs):
    """The result registers two runs are compared on: not r0 when the original never assigned it (out_set). A function that returns on a
    path that leaves r0 as it came in hands its caller a leftover, and the C has no way to hand back the same one (Virtua Tennis
    ballMarkCheck, menuTextIconPut: the original returns the entry r0 on the early path, the C an unset local)."""
    s = a.get('out_set') or {}
    return [r for r in outs if s.get(r, True)]


def same(a, b, outs, back, arity=None, ind=None, indmap=None):
    """The parts of two runs that must agree, and the first difference. back maps an address in
    the compiled C (one of its own functions or data) to the game's address of the same name."""
    arity = arity or {}
    fix = lambda h: '%08X' % back.get(int(h, 16), int(h, 16))
    for k in ('error', 'out', 'kept_changed', 'calls', 'writes', 'devices', 'cache', 'sr', 'seq_used', 'xf'):
        x, y = a.get(k), b.get(k)
        if k == 'kept_changed' and not a.get('error'):      # r8-r14 and r15 handed back as they came: C that writes one without saving it
            if x != y:                                     # (a pragma that drops the saves) passed, and its caller lost the pointer it kept there
                return False, 'kept registers: changed at return, original %s / C %s' % (', '.join(x or []) or 'none', ', '.join(y or []) or 'none')
            continue
        if k == 'sr' and x and y:          # the state SR keeps (interrupt mask...), not the M, Q, S, T flags
            x, y = '%08X' % (int(x, 16) & 0xFFFFFCFC), '%08X' % (int(y, 16) & 0xFFFFFCFC)
        if k == 'out':
            outs = out_compared(a, outs)
            x, y = [stackish(x[r]) for r in outs], [stackish(y[r]) for r in outs]      # a returned address in the stack is the frame layout's, as an argument's is
        if k == 'calls':
            xs = x
            thru = [thunk_args(c) for c in xs]
            x = [callview(c['to'], c['r4-r7'], c['fr4-fr11'], arity, c.get('stack'), set_since(c, 'chg', 'wr'), ind, set_since(c, 'fchg', 'fwr'), indmap, c.get('stackw'), c.get('stackchg'), pushed_words(c), thru[i]) for i, c in enumerate(xs)]
            o = lambda i: xs[i] if i < len(xs) else None
            y = [callview(fix(c['to']), dropped(c, o(i), 'chg', 'wr', [fix(v) for v in c['r4-r7']]), dropped(c, o(i), 'fchg', 'fwr', c['fr4-fr11']), arity, fix(c['stack']) if c.get('stack') else None,
                          set_since(xs[i], 'chg', 'wr') if i < len(xs) else None, ind, set_since(xs[i], 'fchg', 'fwr') if i < len(xs) else None, indmap,
                          [fix(v) for v in c.get('stackw', [])], xs[i].get('stackchg') if i < len(xs) else None,
                          pushed_words(xs[i]) if i < len(xs) else 0, thru[i] if i < len(xs) else None) for i, c in enumerate(y)]
        if k == 'writes':                 # the final value at each address: the order of plain stores
            x = final(x)                 # is the compiler's business (devices keep their order)
            y = final([[fix(w[0])] + w[1:] for w in y])
        if k == 'cache':                  # the operation and its 32-byte line; a line of the stack is the frame layout's
            line = lambda h: stackish('%08X' % (int(h, 16) & ~31))
            x, y = [[o, line(h)] for o, h in x or []], [[o, line(fix(h))] for o, h in y or []]
        if x != y:
            if k in ('calls', 'writes', 'devices', 'cache') and isinstance(x, list) and isinstance(y, list):
                # the first entry that differs, whole: each list cut at SHOW characters lost the entry that differed (cpuChasePlan)
                i = next((j for j in range(min(len(x), len(y))) if x[j] != y[j]), min(len(x), len(y)))
                word = {'calls': 'call', 'writes': 'write', 'devices': 'access', 'cache': 'operation'}[k]
                return False, '%s: %s %d/%d: original %s / C %s' % (k, word, i + 1, len(x), json.dumps(x[i]) if i < len(x) else 'none',
                                                                  json.dumps(y[i]) if i < len(y) else 'none')
            return False, '%s: original %s / C %s' % (k, json.dumps(x)[:SHOW], json.dumps(y)[:SHOW])
        if k == 'calls':
            why = same_bufs(xs, b.get('calls') or [], x, y)
            if why:
                return False, why
    return True, ''


def alias_variants(case, orig):
    """The case again with an output pointer set to an input: one of r4-r7 the case passes as an address in RAM that the original
    wrote through (within 64 bytes on), set to another it read through. Vector code is called that way, the result over an
    operand, and a C that writes one result before it has read every operand gives another answer there only: cases that each
    have their own output all agree with it. At most three a case; none from a variant itself."""
    if case.get('alias'):
        return []
    regs = case.get('regs', {})
    ram = lambda v: 0x0C000000 <= (v & 0x1FFFFFFF) < 0x0D000000 and not v & 3
    ptr = {k: int(v, 16) for k, v in regs.items() if re.match(r'r[4-7]$', k) and isinstance(v, str) and ram(int(v, 16))}
    phys = lambda v: v & 0x1FFFFFFF
    wrote = {phys(int(a, 16)) for a, _, _ in orig.get('writes', [])}
    read = {phys(a) for a in orig.get('reads', [])}
    out = []
    for d in sorted(ptr):
        if not any(0 <= w - phys(ptr[d]) < 64 for w in wrote):
            continue
        for s in sorted(ptr):
            if s == d or phys(ptr[s]) == phys(ptr[d]) or not any(0 <= r - phys(ptr[s]) < 64 for r in read):
                continue
            v = dict(case, regs=dict(regs), alias='output %s over %s' % (d, s))
            v['regs'][d] = regs[s]
            out.append(v)
    return out[:3]


def alias_unusable(case, orig):
    """An aliased variant (alias_variants) is an input the case never had. When the original stops on it (a loop that never ends
    because an output now overlaps an input it walks, a fault), the variant says nothing about the C: no verdict, as for a fuzzed
    case. Power Stone FUN_0c115fb8: `output r6 over r4` ran the original past 2,000,000 instructions and failed a correct C."""
    return bool(case.get('alias')) and bool(orig.get('error'))


def same_bufs(xs, ys, xv, yv):
    """A local buffer handed to a call: the words each side's body stored from the argument on, without a gap, since its last
    call (sh4sim bufs), compared up to the shorter run. Past it lies another local that the other side keeps elsewhere (the
    frame layout is the compiler's); the saved registers are not counted. Then the words the callee reads through the argument
    (sh4sim reach), wherever they lie, and the
    records those point on to. Only an argument the call is compared on as the stack."""
    for i, (cx, cy) in enumerate(zip(xs, ys)):
        bx, by = cx.get('bufs') or {}, cy.get('bufs') or {}
        mx, my = cx.get('bufmask') or {}, cy.get('bufmask') or {}
        for r in sorted(set(bx) & set(by)):
            k = int(r[1:]) - 4
            if k >= len(xv[i][1]) or xv[i][1][k] != 'STACK' or k >= len(yv[i][1]) or yv[i][1][k] != 'STACK':
                continue
            for o, (vx, vy) in enumerate(zip(bx[r], by[r])):
                # only the bytes either side stored: the rest of the word is what the frame held (a 9-byte buffer's third word)
                mask = (mx[r][o] | my[r][o]) if r in mx and r in my else 0xFFFFFFFF
                if (vx ^ vy) & mask and not (stackish('%08X' % vx) == 'STACK' == stackish('%08X' % vy)):    # a stack address: the frames differ
                    # (nlSetBackColorZ -> kmSetBackGroundPlane, Virtua Tennis), as for an argument
                    return 'calls: call %d (%s) buffer %s+%d: original %08X / C %08X' % (i + 1, xv[i][0], r, 4 * o, vx, vy)
        # and what the callee itself reads through it (sh4sim frame_reach: the callee run on a copy), gaps and all: a word either
        # side's body stored at some time must agree; one neither stored is what the frame held before, a leftover on both
        rx, ry = cx.get('reach') or {}, cy.get('reach') or {}
        for r in sorted(set(rx) & set(ry)):
            k = int(r.split('>')[0][1:]) - 4                     # 'r4>0': a record reached from r4's
            if k >= len(xv[i][1]) or xv[i][1][k] != 'STACK' or k >= len(yv[i][1]) or yv[i][1][k] != 'STACK':
                continue
            wx = {o: (v, s) for o, v, s in rx[r]}
            wy = {o: (v, s) for o, v, s in ry[r]}
            for o in sorted(set(wx) & set(wy)):
                (vx, sx), (vy, sy) = wx[o], wy[o]
                if (sx or sy) and vx != vy and not (stackish('%08X' % vx) == 'STACK' == stackish('%08X' % vy)):
                    return 'calls: call %d (%s) reads %s+%d: original %08X%s / C %08X%s' % (
                        i + 1, xv[i][0], r, o, vx, '' if sx else ' (not stored)', vy, '' if sy else ' (not stored)')
    return ''


def fuzz_words(seed, fn, n, count=24):
    """The words STACKFUZZ puts at the entry SP for case n of fn: nonzero, a float in [1, 2) or [8, 16) or a small integer, the same for the same seed."""
    rnd = random.Random('%s:%s:%d' % (seed, fn, n))
    return [rnd.choice((0x3F800000 | rnd.randrange(1, 0x7FFFFF), 0x41000000 | rnd.randrange(0x7FFFFF), rnd.randrange(1, 200))) for _ in range(count)]


def caller_stack(case, orig, rerun, outs, back, arity=None, ind=None, indmap=None):
    """Does the original's result on this case depend on words of its frame it read before anything stored them (sh4sim frame_unset)?
    The original runs again with those words changed, twice: a different result, or a fault, and the case depends on what the caller's
    earlier calls left on the stack. Such a case says nothing about the C (a local the original leaves unset for one input, poked by
    the case, matched only by C whose frame put that local at the same offset): it is set aside and counted, not compared."""
    words = orig.get('frame_unset') or []
    if orig['error'] or not words:
        return False
    for other in unset_reruns(case, words, rerun):
        if other['error'] or not same(orig, other, outs, back, arity, ind, indmap)[0]:
            return True
    return False


# The values the unset frame words are changed to: a float near 1.0, a small integer, and a negative float (a branch on the sign)
UNSET_FILLS = (lambda a: 0x3F800000 | (a & 0x7FFFFC) | 1, lambda a: (a >> 2) & 0xFF | 0x100, lambda a: 0xBF800000 | (a & 0x7FFFFC) | 1)


def unset_reruns(case, words, rerun):
    """The original run again once for each of UNSET_FILLS, with the frame words it read unset changed to it."""
    for fill in UNSET_FILLS:
        pk = dict(case.get('poke', {}))
        for a in words:      # lower-case keys: a case's own poke of the same address (upper case) stays, applied before these
            pk['%08x' % a] = fill(a).to_bytes(4, 'little').hex()
        yield rerun(dict(case, poke=pk))


def unset_mask(case, orig, rerun, outs):
    """For a case that depends on the caller's stack (caller_stack): what to leave out so that the rest is compared, or None to set it
    aside. The original runs again with its unset frame words changed (UNSET_FILLS); when each run takes the same path (the same
    addresses written in the same sizes, the same calls, no other change of device, cache, SR or XMTRX; a branch that only picks
    which value is written or passed is such a path), the words only flowed into values, and the values that changed are left out on
    both sides: {'bytes': written bytes, 'calls': {call:
    NO_CALL_MASK's parts: registers, stack words, buffer handed, what the callee reads)}, 'out': result registers}. None when a path
    changed or nothing is left."""
    words = orig.get('frame_unset') or []
    if orig['error'] or not words:
        return None
    return mask_of(orig, unset_reruns(case, words, rerun), outs)


# r8-r14 and fr12-fr15 hold the caller's values on entry: a function that reads one before setting it takes what its caller left
SAVED = ['r%d' % i for i in range(8, 15)] + ['fr%d' % i for i in range(12, 16)]


def saved_reruns(case, rerun):
    """The original run again once for each of UNSET_FILLS, with r8-r14 and fr12-fr15 changed to it on entry."""
    for fill in UNSET_FILLS:
        regs = dict(case.get('regs', {}))
        for k, r in enumerate(SAVED):
            regs[r] = '%08X' % fill(0x0C9E0000 + 0x100 * k)
        yield rerun(dict(case, regs=regs))


def saved_dependent(case, orig, rerun, outs, back, arity=None, ind=None, indmap=None):
    """Does the original's result on this case change with the callee-saved registers it is entered with? A function that stores one
    before anything sets it writes its caller's value: no input the game controls, and the C has an uninitialised local there.
    Asked only of a case that differs, so a function that never reads them costs nothing."""
    if orig['error']:
        return False
    for other in saved_reruns(case, rerun):
        if other['error'] or not same(orig, other, outs, back, arity, ind, indmap)[0]:
            return True
    return False


def saved_mask(case, orig, rerun, outs):
    """For a case that depends on the callee-saved registers it is entered with (saved_dependent): what to leave out so that the rest
    is compared, or None to set it aside, as unset_mask for frame words."""
    if orig['error']:
        return None
    return mask_of(orig, saved_reruns(case, rerun), outs)


# A call's part of a mask: r4-r7 indexes, fr4-fr11 indexes, stack word indexes, (register, word) of the buffer it is handed
# (sh4sim bufs), (register, offset) of what the callee reads through it (sh4sim reach)
NO_CALL_MASK = ((), (), (), (), ())


def merge_masks(a, b):
    """Both masks' values left out."""
    if not a or not b:
        return a or b
    calls = {i: tuple(set(x) | set(y) for x, y in zip(a['calls'].get(i, NO_CALL_MASK), b['calls'].get(i, NO_CALL_MASK)))
             for i in set(a['calls']) | set(b['calls'])}
    return {'bytes': a['bytes'] | b['bytes'], 'calls': calls, 'out': a['out'] | b['out']}


def mask_of(orig, others, outs):
    """The values that change between the original's run and its reruns with unset inputs changed (others), when every rerun takes the
    same path; None when a path changed or nothing is left to compare."""
    mem, calls = final(orig.get('writes') or []), orig.get('calls') or []
    shape = lambda r: ([(w[0], w[1]) for w in r.get('writes') or []], [(c['at'], c['to']) for c in r.get('calls') or []],
                       [r.get(k) for k in ('devices', 'cache', 'xf', 'kept_changed')],
                       r.get('sr') and int(r['sr'], 16) & 0xFFFFFCFC)   # as same() compares it: not the M, Q, S, T flags
    mask = {'bytes': set(), 'calls': {}, 'out': set()}
    for other in others:
        if other['error'] or shape(other) != shape(orig):
            return None
        m2 = final(other.get('writes') or [])
        changed = {a for a in mem if m2.get(a) != mem[a]}
        # a value that depends on an unset input is unknown whole: every byte of a store any of whose bytes changed (the reruns'
        # few values can leave some bytes alike, a float's top byte, the upper half of a widened short)
        for addr, size, _ in orig.get('writes') or []:
            span = ['%08X' % (int(addr, 16) + i) for i in range(size)]
            if changed.intersection(span):
                changed.update(span)
        mask['bytes'].update(changed)
        for i, (c, d) in enumerate(zip(calls, other.get('calls') or [])):
            r_, f_, s_, b_, h_ = mask['calls'].setdefault(i, tuple(set() for _ in NO_CALL_MASK))
            r_.update(k for k, (x, y) in enumerate(zip(c['r4-r7'], d['r4-r7'])) if x != y)
            f_.update(k for k, (x, y) in enumerate(zip(c['fr4-fr11'], d['fr4-fr11'])) if x != y)
            s_.update(k for k, (x, y) in enumerate(zip(c.get('stackw') or [], d.get('stackw') or [])) if x != y)
            bc, bd = c.get('bufs') or {}, d.get('bufs') or {}
            b_.update((r, o) for r in set(bc) | set(bd) for o in range(max(len(bc.get(r, [])), len(bd.get(r, []))))
                      if bc.get(r, [])[o:o + 1] != bd.get(r, [])[o:o + 1])
            hc = {(r, e[0]): e[1] for r, es in (c.get('reach') or {}).items() for e in es}
            hd = {(r, e[0]): e[1] for r, es in (d.get('reach') or {}).items() for e in es}
            h_.update(k for k in set(hc) | set(hd) if hc.get(k) != hd.get(k))
        mask['out'].update(r for r in outs if (orig.get('out') or {}).get(r) != (other.get('out') or {}).get(r))
    left = set(mem) - mask['bytes'] or calls or [r for r in out_compared(orig, outs) if r not in mask['out']]
    return mask if left else None


def apply_mask(run, mask):
    """run with the values unset_mask leaves out set to 0: the written bytes, the call arguments, the result registers."""
    if not mask:
        return run
    run = dict(run)
    writes = []
    for addr, size, value in run.get('writes') or []:
        a, v = int(addr, 16), int(value, 16)
        for i in range(size):
            if '%08X' % (a + i) in mask['bytes']:
                v &= ~(0xFF << (8 * i))
        writes.append([addr, size, '%0*X' % (2 * size, v)])
    run['writes'] = writes
    calls = []
    for i, c in enumerate(run.get('calls') or []):
        r_, f_, s_, b_, h_ = mask['calls'].get(i, NO_CALL_MASK)
        c = dict(c)
        c['r4-r7'] = ['00000000' if k in r_ else v for k, v in enumerate(c['r4-r7'])]
        c['fr4-fr11'] = ['00000000' if k in f_ else v for k, v in enumerate(c['fr4-fr11'])]
        if c.get('stackw'):
            c['stackw'] = ['00000000' if k in s_ else v for k, v in enumerate(c['stackw'])]
        if c.get('bufs'):
            c['bufs'] = {r: [0 if (r, o) in b_ else v for o, v in enumerate(ws)] for r, ws in c['bufs'].items()}
        if c.get('reach'):
            c['reach'] = {r: [[e[0], 0 if (r, e[0]) in h_ else e[1]] + list(e[2:]) for e in es] for r, es in c['reach'].items()}
        calls.append(c)
    run['calls'] = calls
    if run.get('out'):
        run['out'] = {k: ('00000000' if k in mask['out'] else v) for k, v in run['out'].items()}
    return run


def main(argv):
    global SHOW
    quiet = '-q' in argv
    if '--full' in argv: SHOW = int(os.environ.get('EQUIV_SHOW', '6000'))
    # --fresh ran every case past the proof cache; with no cache every check does, so it is taken out like the other options
    argv = [a for a in argv if a not in ('-q', '--full', '--fresh')]
    if len(argv) < 2:
        sys.exit(__doc__)
    cfile = argv[1]
    # `#pragma noregalloc` / `noregsave` change the registers the compiled function keeps for its caller and the layout of its frame: C
    # built with one saved only pr and wrote r12-r14, and its caller, which keeps its pointers there, faulted; the frame it kept also hid
    # a case that read a stack word the original never set. C meant to behave like the compiler's build of the original has neither
    pragmas = re.findall(r'^[ \t]*#[ \t]*pragma[ \t]+(noreg(?:alloc|save))\b', open(cfile, errors='replace').read(), re.M)
    if pragmas:
        sys.exit('[ERROR] %s has #pragma %s: not checked. C built like the original has no #pragma noregalloc or noregsave; '
                 'delete the line' % (cfile, ', '.join(sorted(set(pragmas)))))
    stem = os.path.splitext(os.path.basename(cfile))[0]
    fuzz = os.environ.get('STACKFUZZ')        # a diagnostic run: the cases' own stack is zeros, where a C that reads its own frame for a word the caller pushed gives the same answer; here those words are not
    table, funcs = names(), functions()
    defines, defined = outside_names(cfile, table)
    # the compiler's runtime helpers (_divls, _modls, _quick_evn_mvn...) are called by code it generates, not by name in
    # the source: every one the game names goes to the linker too
    defines.update({'_' + n: a for n, a in table.items() if n.startswith('_') and n not in defined})
    code, syms = compile_link(cfile, defines)
    if code is None:
        sys.exit('[ERROR] link: undefined %s (name them in functions.txt / globals.txt / symbols.txt)' % ', '.join(syms))
    want = argv[2:] or sorted(n for n in defined if n in funcs)
    base = int(open('BASE').read().strip(), 16)
    exe_bytes = open('1ST_READ.BIN', 'rb').read()
    FMT_EXE[:] = [exe_bytes, base]
    rets = returns(cfile)
    swapped = original_results(cfile, rets, funcs)
    unreturned = void_but_used(cfile, rets, funcs)
    back ={a: table[n[1:]] for n, a in syms.items() if n[1:] in table}    # the file's own names
    # a call into the compiled C that is not one of its game-named functions is the C's own helper
    # (a static the original inlined, not in the map): part of the C version, so it runs
    runtime_addrs = runtime_addresses(table)
    helpers = lambda t: (SCRATCH <= t < SCRATCH + len(code) and t not in back) or t in runtime_addrs
    arity, stackn = compared_arity(cfile, table)
    READS_NAME.update({(0x0C000000 | (a & 0x1FFFFFFF)) if 0x0C000000 <= (a & 0x1FFFFFFF) < 0x0D000000 else a: n for n, a in table.items()})
    STACKN.clear()
    STACKN.update(stackn)
    canon_ = lambda t: 0x0C000000 | (t & 0x1FFFFFFF) if 0x0C000000 <= (t & 0x1FFFFFFF) < 0x0D000000 else t
    runtime = runtime_addresses(table)                                  # the compiler's own helpers (_divls,
    arity.update({canon_(a): (0, 0) for a in runtime})                           # _quick_odd_mvn...): run, not compared
    helpers_orig = lambda t: t in runtime
    fills = fill_regs(table)
    stackfill = stack_fills(table)                                   # a fill through the word at SP only for a callee that can write there
    argc = lambda t: (fills[canon_(t)] if canon_(t) in fills else      # output writes of a mocked call go only through the arguments its
                      arity[canon_(t)][0] if canon_(t) in arity else None)       # definition reads (a set), else its own argument count
    results, evidence, warnings, unrun = {}, {}, {}, {}
    compared_all = (sorted(arity.items()), sorted(STACKN.items()), sorted(back.items()))

    def report(fn):
        """a function's line, printed as soon as its result is final (a long check shows its progress)"""
        ok, why = results[fn]
        said = warnings.get(fn, []) if ok is True else []
        if not quiet or ok is not True or said:
            print('%-28s %-11s %s' % (fn, {True: 'EQUIVALENT', False: 'DIFFERS', None: '-'}[ok], '; '.join([why] + said)), flush=True)
        if ok is True and not quiet and unrun.get(fn):
            print('%-28s %s' % ('', unrun[fn]), flush=True)
    for fn in want:
        case_path = os.path.join('tests', stem, fn + '.json')
        if fn not in funcs or '_' + fn not in syms:
            results[fn] = (None, 'not in functions.txt or not compiled')
            report(fn)
            continue
        if not os.path.exists(case_path):
            results[fn] = (None, 'no cases (%s)' % case_path)
            report(fn)
            continue
        start, size = funcs[fn]
        THUNK_CALLER[0] = fn
        warnings[fn] = near_floats(cfile, fn, exe_bytes, base, start, size)
        if own_table_call(cfile, fn, start, size):
            results[fn] = (False, OWN_TABLE)
            report(fn)
            continue
        if fn in unreturned:
            results[fn] = (False, unreturned[fn])
            report(fn)
            continue
        c_at = syms['_' + fn]
        c_end = min([a for a in syms.values() if a > c_at] + [SCRATCH + len(code)])
        ok, why, n = True, '', 0
        leftover = 0                                  # cases whose original result depends on the caller's stack (caller_stack): not compared
        masked = 0                                    # such cases compared with the values the unset words reach left out (unset_mask)
        regs_aside = regs_masked = 0                  # the same for r8-r14 / fr12-fr15 the original never set (saved_dependent, saved_mask)
        seen = set()
        observed = False                              # did any case have something to compare (a write, a call, a device access, a cache operation, a changing SR)?
        srs = set()
        sets = json.load(open(case_path))
        if isinstance(sets, list):                   # a plain list: all development cases
            sets = {'dev': sets}
        counts = {k: len(v) for k, v in sets.items()}
        queue = [c for k in ('dev', 'holdout') for c in sets.get(k, [])]
        for case in queue:
            case = dict(case, exe='1ST_READ.BIN', base='%08X' % base, entry='%08X' % start, end='%08X' % (start + size))
            if fuzz:
                words = fuzz_words(fuzz, fn, n)
                pk = dict(case.get('poke', {}))
                pk['0DFFFF00'] = b''.join(w.to_bytes(4, 'little') for w in words).hex()
                case['poke'] = pk
            orig = sh4sim.run(case, '.', deep=with_real(helpers_orig, case, table), argc=argc, stackfill=stackfill)
            if fuzz and orig['error']:
                continue                      # words the original takes for pointers can fault it: no verdict from such a case
            if alias_unusable(case, orig):
                continue                      # an aliased input the original cannot run on: no verdict from such a case
            mask = None
            rerun_orig = lambda c: sh4sim.run(c, '.', deep=with_real(helpers_orig, c, table), argc=argc, stackfill=stackfill)
            if not fuzz and caller_stack(case, orig, rerun_orig, rets.get(fn, ['r0', 'fr0']), back, arity, indirect_arity(cfile, fn), indirect_targets(cfile, fn, table)):
                mask = unset_mask(case, orig, rerun_orig, rets.get(fn, ['r0', 'fr0']))      # the same path whatever the words: the values they reach are left out
                if mask is None:
                    leftover += 1
                    continue
                masked += 1
            budget = max(case.get('steps', 2000000), 10 * orig.get('steps', 0) + 100000) if not orig['error'] else case.get('steps', 2000000)
            mine = sh4sim.run(dict(case, steps=budget), '.', code=(SCRATCH, code), entry=c_at, end=c_end, deep=with_real(helpers, case, table), argc=argc, stackfill=stackfill)      # compiled C may take more instructions than the original: its budget follows what the original used
            n += 1
            endless = case.get('endless') and str(orig['error']).startswith('more than') and str(mine['error']).startswith('more than')
            if endless:      # a function that never returns, cut at the step limit: the calls both sides made, in order, up to the shorter run
                orig, mine = cut_endless(orig, mine)
            stopped = same_trap(case, orig, mine)
            trapped = stopped is not mine      # both sides stopped on the same trap number: what they did before it is compared, the trap's address is not
            mine = stopped
            good, diff = same(apply_mask(orig, mask), apply_mask(mine, mask), rets.get(fn, ['r0', 'fr0']), back, arity, indirect_arity(cfile, fn), indirect_targets(cfile, fn, table))
            faults = case.get('same_fault') and orig['error'] and orig['error'] == mine['error'] and not str(orig['error']).startswith('more than')
            if faults:       # code that cannot run as written (an unaligned constant address): both sides stop with the same fault, nothing else to compare
                good, diff = True, ''
            if orig['error'] and not endless and not faults and not trapped:      # a case marked endless: a function that never returns by design (an error trap), both sides run to the step limit
                good, diff = False, 'the original stopped: ' + orig['error']
            if not good and not fuzz and not orig['error'] and saved_dependent(case, orig, rerun_orig, rets.get(fn, ['r0', 'fr0']), back, arity, indirect_arity(cfile, fn), indirect_targets(cfile, fn, table)):
                # the original's result changes with r8-r14 / fr12-fr15 it never set (the caller's values): compared without what they reach
                regmask = saved_mask(case, orig, rerun_orig, rets.get(fn, ['r0', 'fr0']))
                if regmask is None:
                    regs_aside += 1
                    n -= 1
                    continue
                both = merge_masks(mask, regmask)
                good, diff = same(apply_mask(orig, both), apply_mask(mine, both), rets.get(fn, ['r0', 'fr0']), back, arity, indirect_arity(cfile, fn), indirect_targets(cfile, fn, table))
                regs_masked += good
            seen.update(orig.get('covered', []))
            srs.add(orig.get('sr'))
            observed = observed or bool(orig.get('calls') or orig.get('writes') or orig.get('devices') or orig.get('cache') or orig.get('seq_used') or orig.get('xf_changed')) or len(srs) > 1
            if not good:
                if fn in swapped and diff.startswith('out:'):
                    diff += ' (compared in %s, where the original returns; the C declares %s)' % swapped[fn]
                ok, why = False,'case %d%s: %s' % (n, (' (%s)' % case['alias']) if case.get('alias') else '', diff)
                break
            if not fuzz and not orig['error']:
                queue.extend(alias_variants(case, orig))
        b0 = sh4sim.body_before('.').get((start & 0x1FFFFFFF) | 0x0C000000)      # a body laid out before the entry (functions.txt `B`)
        total = instruction_total(exe_bytes, base, start, size, None if b0 is None else (start & 0xE0000000) | (b0 & 0x1FFFFFFF))
        cov = len([a for a in total if a in seen])
        covtext = '%d of %d instructions' % (cov, len(total)) if total else ''
        aside = ('; %d cases depend on the caller\'s stack (the original reads a word of its frame it never set): not compared' % leftover) if leftover else ''
        if masked:
            aside += '; %d cases compared without the values the original took from frame words it never set' % masked
        if regs_aside:
            aside += '; %d cases depend on the caller\'s registers (the original reads r8-r14 or fr12-fr15 it never set): not compared' % regs_aside
        if regs_masked:
            aside += '; %d cases compared without the values the original took from r8-r14 or fr12-fr15 it never set' % regs_masked
        if ok and not n and (leftover or regs_aside):
            ok, why = False, ('every case depends on the caller\'s stack (the original reads a word of its frame it never set): nothing compared' if not regs_aside else
                              'every case depends on the caller\'s stack or registers (the original reads a frame word, r8-r14 or fr12-fr15 it never set): nothing compared')
        results[fn] = (ok, why or '%d cases (%s), %s%s' % (n, ', '.join('%d %s' % (v, k) for k, v in counts.items()), covtext, aside))
        # Coverage does not gate: a function that passes is Equivalent, whatever its cases covered. The coverage is evidence (docs/equivalent.md)
        # and the total over all of them is the quality figure the status and the badge show. One thing does: a check that compared nothing
        # while calls or stores of the function were never run (below).
        if ok and total and len(total) > 6 and not observed and not rets.get(fn, ['r0']):     # a void C and an original that does nothing observable: nothing was compared
            covtext = '0 of %d instructions (nothing compared: no case showed a write, a call, a device access, a cache operation or a change of SR, and the C returns nothing)' % len(total)
            effects = unreached_effects(exe_bytes, base, total, seen)
            if effects:                              # the cases stopped before the part that does the work: any C would have passed
                ok = False
                results[fn] = (False, 'nothing compared: no case showed a write, a call, a device access, a cache operation or a change of SR, the C returns nothing, '
                                      'and no case ran %d of its calls and stores (%s)' % (len(effects), unrun_text(effects, ())[len('not run: '):] or '%08x' % effects[0]))
            else:
                results[fn] = (True, '%d cases (%s), %s%s' % (n, ', '.join('%d %s' % (v, k) for k, v in counts.items()), covtext, aside))
        if ok:
            unrun[fn] = unrun_text(total, seen)
            evidence[fn] = (start, size, cfile, counts,
                            [c.get('about', '') for k in ('dev', 'holdout') for c in sets.get(k, [])] + ['the cases run %s' % covtext, unrun[fn], aside[2:]])
        report(fn)
    if quiet:
        print('%d EQUIVALENT, %d DIFFERS, %d without cases or not compiled' % (
            sum(1 for ok, _ in results.values() if ok is True), sum(1 for ok, _ in results.values() if ok is False),
            sum(1 for ok, _ in results.values() if ok is None)))
    if stem.startswith('zz_') or fuzz:          # a scratch file (an experiment): its results are printed, never recorded
        return
    path = os.path.join('tests', 'equivalent.txt')
    have = set(open(path).read().split()) if os.path.exists(path) else set()
    have |= {fn for fn, (ok, _) in results.items() if ok}
    have -= {fn for fn, (ok, _) in results.items() if ok is False}
    os.makedirs('tests', exist_ok=True)
    open(path, 'w').write(''.join(f + '\n' for f in sorted(have)))
    write_evidence(evidence, {fn for fn, (ok, _) in results.items() if ok is False})


def write_evidence(new, failed):
    import ledger
    """docs/equivalent.md: one entry per Equivalent function, its evidence. Kept across runs; a
    function that fails again loses its entry."""
    path = os.path.join('docs', 'equivalent.md')
    entries = {}
    if os.path.exists(path):
        for block in open(path).read().split('\n### ')[1:]:
            entries[block.split(' ', 1)[0]] = '### ' + block.rstrip('\n') + '\n'
    for fn in failed:
        entries.pop(fn, None)
    for fn, (start, size, cfile, counts, about) in new.items():
        lines = ['### %s (`%08X`, %d bytes, `%s`)' % (fn, start, size, cfile),
                 '- equivalent on %s cases, in `tests/%s/%s.json`'
                 % (' and '.join('%d %s' % (v, 'development' if k == 'dev' else k) for k, v in counts.items()),
                    os.path.splitext(os.path.basename(cfile))[0], fn)]
        lines += ['- %s' % a for a in about if a]
        entries[fn] = '\n'.join(lines) + '\n'
    os.makedirs('docs', exist_ok=True)
    head = ('# Equivalent functions\n\nFunctions whose C behaves like the original on every test case '
            '(`tools/sim/equiv.py`: same calls, same final memory, same result). Written by `tools/sim/equiv.py`; '
            'the cases are the evidence. Cases that start from a RAM dump (`"dump": "build/ram/<name>.bin"`) need '
            'your own dump there: all of RAM (16 MB from `0C000000`) at that moment, e.g. read with `tools/6-agentic/live.py`.\n')
    open(path, 'w').write(head + ''.join('\n' + entries[k] for k in sorted(entries)))


if __name__ == '__main__':
    main(sys.argv)
