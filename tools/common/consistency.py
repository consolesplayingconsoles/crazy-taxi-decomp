#!/usr/bin/env python3
"""consistency.py: every function with C in src/ has its cases where the check looks for them and a recorded outcome. Run in the repo.

    python3 tools/common/consistency.py            report what is out of step
    python3 tools/common/consistency.py --fix      repair it (takes state/.gen.lock, the generator's lock)

What it looks at, for the functions of functions.txt that src/*.c defines (matching C units, proven by the build, left out):
  defined twice      the same function in two files: the copy in the file whose cases exist stays, the other is removed
  stray cases        tests/<file>/<function>.json where <file>.c does not define the function: moved to the file that does, or
                     deleted when no file does (left behind when C moved or was regenerated)
  no recorded pass   C and cases, but the function is not in tests/equivalent.txt: the file is checked
                     again (tools/sim/equiv.py); what still fails leaves src/
  no cases           C with no case file anywhere
  stale size         generated C that calls an address inside its own function's span in functions.txt: it was proven while the
                     size was short (code past a literal pool in the middle of the body was left out), so a jump to that code was
                     written as a call; the proof stays in tests/equivalent.txt and the current checker fails it. Dropped with its
                     cases and its proof, so the generator writes it again with the right size
  args outside       C that addresses its stack-argument structure (`StkN s`) outside it: `(int)&s + K` with K below 0 or past its
                     4N bytes, or s.w[i] past N-1. Below are the registers the compiled function saved on entry, its return address
                     among them; past the end is the caller's frame (Zombie Revenge FUN_0c0a6928, a hand draft that kept the
                     original's locals at &s - 52 .. &s - 4: it overwrote its saved pr and the game ran the stack; four such
                     functions). The proof passed: writes below the entry stack pointer are not compared. Dropped with its cases
                     and its proof, so the generator writes it again
  helper call        generated C that calls one of the compiler's register helpers (_quick_odd_mvn, _divls ...) by name, as if it took
                     C arguments: they take theirs in r0-r2, so the call runs on whatever those registers hold. It was generated while
                     the helper had a FUN_ name and was renamed later (Zombie Revenge: _quick_odd_mvn's `braf r0` with a stale r0 jumped
                     into a texture as the player took control). The proof passed because its cases never reached the call. Dropped
                     with its cases and its proof, so the generator writes the copy or division again
  short call         C that calls a function without an argument the original gives it: the file's prototype of the callee names
                     fewer integer registers than the callee takes (or the file declares it nowhere, or wrongly with `...`), and the original writes the register before every such call
                     (tools/8-build/protocheck.py --lost). The callee's arity was found out after the caller was generated; the
                     proof passed, a call being compared on the caller's own prototype (Virtua Tennis uniformPreviewFree freed no
                     model and Exhibition went black on the console). Generated
                     C is dropped with its cases and its proof, so the generator writes the call again with the argument; C written
                     by hand is listed and left for its author (the prototype and the call are theirs to correct)
  short, listed      every other caller protocheck.py finds short (a stack word or a float missing, a register the original does not
                     write before the call, loads passed nowhere): printed one per line to be written again, never dropped and not
                     counted as out of step; some are harmless
  data entry         a `D` entry of functions.txt used as code (branched or jumped to, called by address, or a routine handed on):
                     printed, not counted
  low address        C that reads or writes memory through a variable just set to a constant below 0x1000, adding only constants
                     and scaled indexes: `t208 = 0x12; ... *(int *)(((t212 << 2) + (t208 + 0x14)))`. No game data lives there (the
                     boot ROM does), so the constant stands where the original had a pointer it read from its stack (Virtua Tennis
                     FUN_8c01219e: the stack word holding 0x8C287ACC came out as 0x12, each player's CPU flag was read from 0x26 + 4i,
                     and a CPU opponent paused the exhibition as player 2). The proof passed, its cases never running that path.
                     Reported, never dropped: the original's code is the reference for the right value
C that leaves src/: generated C (src/gen_*.c) is dropped with its cases, so the generator writes it again; hand-written C moves to
partial/<file>.c, where progress.py counts it as partial work. Nothing written by hand is deleted.
"""
import os as _tp_os, sys as _tp_sys  # noqa: E401  every tools folder on the import path (tools/toolpath.py)
_tp_sys.path.insert(0, _tp_os.path.normpath(_tp_os.path.join(_tp_os.path.dirname(_tp_os.path.abspath(__file__)), '..')))
import toolpath  # noqa: E402,F401
import layout  # noqa: E402
import heartbeat  # noqa: E402
import shcruntime  # noqa: E402
import fcntl
import glob
import os
import re
import subprocess
import sys

DEF = re.compile(r'^[A-Za-z_][\w \t\*]*?\b(\w+)\s*\([^;{]*\)\s*\{', re.M)


def definitions():
    """{function: [file stem, ...]} for the functions src/*.c defines (scratch files left out)."""
    out = {}
    for f in sorted(layout.c_files()):
        stem = os.path.basename(f)[:-2]
        if stem.startswith(('gen_tmp', 'zz_')):
            continue
        if '@unit' in open(f, errors='replace').read(300):          # a matching C unit: proven by the build (byte for byte), not by cases
            continue
        text = re.sub(r'/\*.*?\*/', lambda m: ' ' * len(m.group(0)), open(f, errors='replace').read(), flags=re.S)
        for n in DEF.findall(text):
            out.setdefault(n, []).append(stem)
    return out


MANUAL = re.compile(r'/\*\s*manual:[^*]*(?:\*(?!/)[^*]*)*\*/\s*$')


def manual(text, name):
    """The reason when name's definition in text is marked by hand, a comment `/* manual: <reason> */` on the lines just above it;
    None otherwise. Tools that write C (the shrink, hoist, the generator's rebuild) leave such a function alone."""
    b = block(text, name)
    if not b:
        return None
    m = MANUAL.search(text[max(0, b[0] - 600):b[0]])
    return m.group(0).split('manual:', 1)[1].rstrip(' */\n') .strip() if m else None


def manual_names():
    """{name: reason} of every function marked by hand in src/*.c: the first definition after the comment, the declarations between
    them passed over (a file that declares the functions it calls first: one it only declared was taken for its hand-written C)."""
    out = {}
    for f in layout.c_files():
        t = open(f, errors='replace').read()
        for m in re.finditer(r'/\*\s*manual:([^*]*(?:\*(?!/)[^*]*)*)\*/\s*\n((?:[A-Za-z_][^\n{;]*;\s*\n|\s*\n)*)[A-Za-z_][\w \t\*]*?\b(\w+)\s*\([^;{]*\)\s*\{', t):
            out[m.group(3)] = m.group(1).strip()
    return out


def block(text, name):
    """(start, end) of the definition of name in text, the closing brace and its newline included, or None."""
    m = re.search(r'^[A-Za-z_][\w \t\*]*?\b%s\s*\([^;{]*\)\s*\{' % re.escape(name), text, re.M)
    if not m:
        return None
    depth, i = 0, m.end() - 1
    while i < len(text):
        if text[i] == '{':
            depth += 1
        elif text[i] == '}':
            depth -= 1
            if depth == 0:
                end = i + 1
                if text[end:end + 1] == '\n':
                    end += 1
                return m.start(), end
        i += 1
    return None


def lists():
    eq = set(open('tests/equivalent.txt').read().split()) if os.path.exists('tests/equivalent.txt') else set()
    return eq


HELPERS = shcruntime.OPERAND_HELPERS   # the compiler's runtime helpers that take their operands in r0-r2
HELPER_CALL = re.compile(r'(?:\((?:%s)\)\)\(|(?<![\w])(?:%s)\s*\()' % ('|'.join(HELPERS), '|'.join(HELPERS)))


STK_PARAM = re.compile(r'\bStk(\d+)\s+s\b')
S_OFF = re.compile(r'\(int\)&s\s*\+\s*(-?\s*(?:0x[0-9A-Fa-f]+|\d+))')
S_WORD = re.compile(r'(?<![\w.])s\.w\[(\d+)\]')


def args_outside(text, name):
    """The offsets (bytes) at which the definition of name addresses its stack-argument structure `StkN s` outside its 4N bytes, [] when none."""
    b = block(text, name)
    if not b:
        return []
    body = text[b[0]:b[1]]
    k = body.index('{')
    m = STK_PARAM.search(body[:k])
    if not m:
        return []
    size = 4 * int(m.group(1))
    offs = [int(x.replace(' ', ''), 0) for x in S_OFF.findall(body[k:])] + [4 * int(x) for x in S_WORD.findall(body[k:])]
    return sorted({o for o in offs if o < 0 or o >= size})


def calls_helper(text, name):
    """True when the definition of name in text calls a register helper as a C function (its declaration lines are outside the body)."""
    b = block(text, name)
    if not b:
        return False
    body = text[b[0]:b[1]]
    return bool(HELPER_CALL.search(body[body.index('{'):]))


LOW_SET = re.compile(r'(?:^\s*|[(,]\s*)([A-Za-z_]\w*) = \(?(0x[0-9A-Fa-f]+|\d+)\)?\s*[;,)]', re.M)   # a statement or comma term
DEREF = re.compile(r'\*\((?:[\w ]+?) \*\)\s*(\((?:[^()]|\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\))*\))')
SDEREF = re.compile(r'\(\(struct \w+ \*\)\s*\(?\s*(\w+)\s*\)?\)->v')


def low_address(text, name):
    """[(variable, constant)] where the definition of name sets a variable to a constant below 0x1000 and then, before a label or a new
    value for it, reads or writes memory at that variable plus constants and scaled indexes only: an address no game data has."""
    b = block(text, name)
    if not b:
        return []
    body = text[b[0]:b[1]]
    body = body[body.index('{'):]
    out = []
    for m in LOW_SET.finditer(body):
        v, c = m.group(1), int(m.group(2), 0)
        if not 0 < c < 0x1000 or (v, c) in out:
            continue
        seg = body[m.end():]
        for pat in (r'^\s*L_\w+:', r'\b%s\s*=(?!=)' % re.escape(v)):
            mm = re.search(pat, seg, re.M)
            if mm:
                seg = seg[:mm.start()]
        hit = any(sm.group(1) == v for sm in SDEREF.finditer(seg))
        for d in DEREF.finditer(seg):
            e = d.group(1)
            if hit or not re.search(r'\b%s\b' % re.escape(v), e):
                continue
            if re.search(r'\b%s\s*<<' % re.escape(v), e):                # the constant is an index, scaled onto a base
                continue
            if any(int(k, 0) >= 0x1000 for k in re.findall(r'0x[0-9A-Fa-f]+|\b\d+\b', e)):
                continue                                                 # an offset onto a real address: 0xC2A888C + t5
            rest = re.sub(r'\b%s\b' % re.escape(v), '', e)
            rest = re.sub(r'\b[A-Za-z_]\w*\s*<<\s*\d+', '', rest)      # a scaled index: (i << 2)
            rest = re.sub(r'0x[0-9A-Fa-f]+|\b\d+\b', '', rest)
            hit = not re.search(r'[A-Za-z_]', rest)
        if hit:
            out.append((v, c))
    return out


CALL_ADDR = re.compile(r'\(\(\w[\w ]*\(\*\)\([^)]*\)\)\((0x[0-9A-Fa-f]+)\)\)')


def spans():
    """{function: (start, size)} from functions.txt."""
    out = {}
    for l in open('functions.txt'):
        p = l.split()
        if len(p) > 3 and p[0] == 'F':
            out[p[3]] = (int(p[1], 16), int(p[2]))
    return out


def calls_itself(text, name, span):
    """True when the definition of name in text calls a fixed address inside its own span."""
    b = block(text, name)
    if not b or name not in span:
        return False
    a, size = span[name]
    return any(a < int(t, 16) < a + size for t in CALL_ADDR.findall(text[b[0]:b[1]]))


def calls_own_table(text, name, start, size):
    """True when the definition of name in text calls a value it read from inside its own function [start, start + size), by any
    mirror: a jump table taken for a table of functions. Read in the order of the text: a variable holds such an address, or a value
    read through one, until it is set again."""
    b = block(text, name)
    if not b:
        return False
    body = re.sub(r'/\*.*?\*/|//[^\n]*', ' ', text[b[0]:b[1]], flags=re.S)
    lo = start & 0x1FFFFFFF
    inside = lambda e: any(lo <= (int(n, 16) & 0x1FFFFFFF) < lo + size for n in re.findall(r'0[xX]([0-9A-Fa-f]{7,8})\b', e))
    address, read = set(), set()          # variables holding an address inside the function, and a value read through one
    uses = lambda e, names: any(re.search(r'(?<![\w.>])%s(?!\w)' % v, e) for v in names)
    reads_inside = lambda e: any(inside(x) or uses(x, address) for x in re.findall(r'\*\s*\([^()]*\*\s*\)\s*(.*)', e))
    called = re.compile(r'\(\s*\*\s*\)\s*\([^()]*\)\s*\)\s*(.*?)\)\s*\(|\(\s*\*\s*\)\s*\([^()]*\)\s*\)\s*([A-Za-z_]\w*)\s*\)\s*\(')
    for statement in body.split(';'):
        for m in re.finditer(r'\(\s*\*\s*\)\s*\([^()]*\)\s*\)', statement):       # a call through a cast
            target, depth, i = '', 0, m.end()
            while i < len(statement):
                ch = statement[i]
                if ch == ')' and not depth:
                    break
                if ch == '(' and not depth and target.strip():
                    break
                depth += {'(': 1, ')': -1}.get(ch, 0)
                target += ch
                i += 1
            if uses(target, read) or reads_inside(target):
                return True
        m = re.search(r'(?<![\w.>*])([A-Za-z_]\w*)\s*=(?!=)(.*)', statement, re.S)
        if m:
            var, value = m.groups()
            address.discard(var), read.discard(var)
            if reads_inside(value) or uses(value, read) and '*' not in value:
                read.add(var)
            elif '*' not in value and (inside(value) or uses(value, address)):
                address.add(var)
    return False


def sources():
    """{file stem: path} of the C files, listed once: layout.c_path lists the folders at every call."""
    return {layout.stem(f): f for f in layout.c_files()}


def own_tables(defs):
    """[(function, file stem)]: the C that calls what it reads from inside its own function (calls_own_table)."""
    funcs = {}
    for l in open('functions.txt'):
        p = l.split()
        if len(p) > 3 and p[0] == 'F':
            funcs[p[3]] = (int(p[1], 16), int(p[2]))
    paths = sources()
    out = []
    for k, (n, stems) in enumerate(sorted(defs.items())):
        heartbeat.step(k + 1, len(defs), n)
        out += [(n, st) for st in stems
                if n in funcs and calls_own_table(open(paths[st], errors='replace').read(), n, *funcs[n])]
    return out


def short_calls(defs):
    """[(function, file stem, callee)]: the functions of defs that call a callee without an integer register the original sets before
    the same call, their file prototyping the callee with fewer than it takes (protocheck.scan_lost)."""
    import protocheck
    out = []
    for caller, f, callee, regs in sorted(protocheck.scan_lost()):
        stem = os.path.basename(f)[:-2]
        if stem in defs.get(caller, []):
            out.append((caller, stem, callee))
    return out


def listed_short(found):
    """[(function, file stem, callee)]: every other caller protocheck finds short (protocheck.short_callers): a stack word or a float
    missing, a register the original does not write, loads passed nowhere. Listed to be written again, never dropped."""
    import protocheck
    taken = {(n, callee) for n, _st, callee in found['short call']}
    return [(n, os.path.basename(f)[:-2], callee) for n, f, callee in protocheck.short_callers('src') if (n, callee) not in taken]


def data_called():
    """[(data entry, address, how)]: `D` entries of functions.txt used as code: listed code branches or jumps to them, the C calls
    them by address, or the C hands on one that decodes as a routine."""
    if not (os.path.exists('1ST_READ.BIN') and os.path.exists('BASE')):
        return []
    mir = lambda a: 0x0C000000 | (a & 0x1FFFFFFF)
    data = {}
    for l in open('functions.txt'):
        p = l.split()
        if len(p) > 1 and p[0] == 'D':
            data[mir(int(p[1], 16))] = p[-1] if len(p) > 3 else p[1]
    if not data:
        return []
    import struct
    import boundaries
    import mbuild
    import shdis
    how = {}
    heartbeat.phase('data entries: discovery')
    for t, (kind, name, at) in boundaries.discover().items():
        if mir(t) in data and at is not None and kind != 'pool value':      # a branch or a call of listed code
            how[mir(t)] = '%s from %s' % (kind, name)
    exe, base = open('1ST_READ.BIN', 'rb').read(), mir(int(open('BASE').read().strip(), 16))
    half = lambda a: struct.unpack_from('<H', exe, mir(a) - base)[0] if 0 <= mir(a) - base < len(exe) - 1 else None
    heartbeat.phase('data entries: the C')
    files = list(layout.c_files())
    for k, f in enumerate(files):
        heartbeat.step(k + 1, len(files), f)
        text = open(f, errors='replace').read()
        for m in re.finditer(r'\(\s*\*\s*\)\s*\([^()]*\)\s*\)\s*\(\s*0[xX]([0-9A-Fa-f]{7,8})', text):
            how.setdefault(mir(int(m.group(1), 16)), 'called in %s' % os.path.basename(f))
        passed = [v for v in mbuild.passed_values(text) if mir(v) in data]
        for v in mbuild.unlisted_entries(passed, half, lambda w, pc: shdis.decode(w, pc)[0]):
            how.setdefault(mir(v), 'handed on in %s' % os.path.basename(f))
    return [(data[a], a, why) for a, why in sorted(how.items()) if a in data]


def survey():
    heartbeat.phase('reading src/ and tests/')
    funcs = {l.split()[3] for l in open('functions.txt') if l.startswith('F ') and len(l.split()) > 3}
    defs = {n: s for n, s in definitions().items() if n in funcs}
    cases = {}
    for p in glob.glob('tests/*/*.json'):
        stem, fn = p.split('/')[1], os.path.basename(p)[:-5]
        if fn in funcs and not stem.startswith(('gen_tmp', 'zz_')):
            cases.setdefault(fn, []).append(stem)
    eq = lists()
    found = {'defined twice': [], 'stray cases': [], 'no recorded pass': [], 'no cases': [], 'stale size': [], 'helper call': [], 'args outside': [], 'short call': [], 'low address': []}
    span = spans()
    heartbeat.phase('own jump tables')
    own = {(n, st) for n, st in own_tables(defs)}
    paths = sources()
    heartbeat.phase('sizes, stack arguments, helper calls')
    for k, (n, stems) in enumerate(sorted(defs.items())):
        heartbeat.step(k + 1, len(defs), n)
        if len(stems) == 1 and (n, stems[0]) in own and stems[0].startswith('gen_'):
            found['stale size'].append((n, stems[0]))
        elif len(stems) == 1 and stems[0].startswith('gen_') and calls_itself(open(paths[stems[0]], errors='replace').read(), n, span):
            found['stale size'].append((n, stems[0]))
        elif len(stems) == 1 and args_outside(open(paths[stems[0]], errors='replace').read(), n):
            found['args outside'].append((n, stems[0]))
        elif len(stems) == 1 and stems[0].startswith('gen_') and calls_helper(open(paths[stems[0]], errors='replace').read(), n):
            found['helper call'].append((n, stems[0]))
    heartbeat.phase('low addresses')
    for k, (n, stems) in enumerate(sorted(defs.items())):
        heartbeat.step(k + 1, len(defs), n)
        for st in stems:
            low = low_address(open(paths[st], errors='replace').read(), n)
            if low:
                found['low address'].append((n, st, low))
    taken = {x[0] for k in ('stale size', 'args outside', 'helper call') for x in found[k]}
    seen = set()
    heartbeat.phase('short calls')
    for n, stem, callee in short_calls(defs):
        if n not in taken and n not in seen:
            seen.add(n)
            found['short call'].append((n, stem, callee))
    for n, stems in sorted(defs.items()):
        if len(stems) > 1:
            found['defined twice'].append((n, stems))
        st = next((s for s in stems if s in cases.get(n, [])), stems[0])
        if st not in cases.get(n, []):
            if not cases.get(n):
                found['no cases'].append((n, st))
        elif n not in eq:
            found['no recorded pass'].append((n, st))
    for n, stems in sorted(cases.items()):
        for st in stems:
            if st not in defs.get(n, []):
                found['stray cases'].append((n, st))
    return defs, cases, found


def remove_def(stem, name):
    path = layout.c_path(stem)
    text = open(path).read()
    b = block(text, name)
    if not b:
        return None
    open(path, 'w').write(text[:b[0]] + text[b[1]:])
    return text[b[0]:b[1]]


def leave_src(name, stem):
    """C that does not pass: generated C is dropped with its cases, hand-written C moves to partial/."""
    code = remove_def(stem, name)
    if code is None:
        return
    if not stem.startswith('gen_'):
        os.makedirs('partial', exist_ok=True)
        with open('partial/%s.c' % stem, 'a') as f:
            f.write('\n' + code)
    p = 'tests/%s/%s.json' % (stem, name)
    if os.path.exists(p):
        os.remove(p)


def say(done, msg):
    """A repair is printed as it is made (flushed: the output is a log file), and counted."""
    done.append(msg)
    print(msg, flush=True)


def fix():
    lock = open('state/.gen.lock', 'w')
    fcntl.flock(lock, fcntl.LOCK_EX)
    try:
        defs, cases, found = survey()
        done = []
        # duplicates: the copy whose file has the cases stays
        for n, stems in found['defined twice']:
            keep = next((s for s in stems if s in cases.get(n, [])), stems[0])
            for s in stems:
                if s != keep:
                    remove_def(s, n); say(done, '%s: second copy removed from src/%s.c (kept in %s.c)' % (n, s, keep))
        defs, cases, found = survey()
        # stray cases: to the file that defines the function, or away
        for n, st in found['stray cases']:
            src = 'tests/%s/%s.json' % (st, n)
            home = defs.get(n, [None])[0]
            if home and home not in cases.get(n, []):
                os.makedirs('tests/%s' % home, exist_ok=True)
                os.rename(src, 'tests/%s/%s.json' % (home, n)); say(done, '%s: cases moved from tests/%s to tests/%s' % (n, st, home))
            else:
                os.remove(src); say(done, '%s: stray cases removed from tests/%s' % (n, st))
        defs, cases, found = survey()
        # no recorded pass: check the files again; what still fails leaves src/
        stems = sorted({st for n, st in found['no recorded pass']})
        for st in stems:
            print('checking src/%s.c ...' % st, flush=True)
            subprocess.run([sys.executable, 'tools/sim/equiv.py', '-q', layout.c_path(st)] + sorted(n for n, s_ in found['no recorded pass'] if s_ == st),
                           capture_output=True, text=True)      # the functions with no recorded pass, not the rest of the file
        eq = lists()
        for n, st in found['no recorded pass']:
            if n not in eq:
                leave_src(n, st); say(done, '%s: does not pass in src/%s.c: %s' % (n, st, 'moved to partial/' if not st.startswith('gen_') else 'dropped for the generator'))
        for n, st in found['no cases']:
            leave_src(n, st); say(done, '%s: C with no cases in src/%s.c: %s' % (n, st, 'moved to partial/' if not st.startswith('gen_') else 'dropped for the generator'))
        defs, cases, found = survey()
        stale = [(n, st) for n, st in found['stale size']]
        for n, st in stale:
            leave_src(n, st); say(done, '%s: calls an address inside itself in src/%s.c (the size was short when it was proven): dropped for the generator' % (n, st))
        outside = [(n, st) for n, st in found['args outside']]
        for n, st in outside:
            leave_src(n, st); say(done, '%s: addresses its stack arguments outside them in src/%s.c: %s' % (n, st, 'moved to partial/' if not st.startswith('gen_') else 'dropped for the generator'))
        stale = stale + outside
        helper = [(n, st) for n, st in found['helper call']]
        for n, st in helper:
            leave_src(n, st); say(done, '%s: calls a register helper as a C function in src/%s.c: dropped for the generator' % (n, st))
        stale = stale + helper
        short = [(n, st) for n, st, callee in found['short call'] if st.startswith('gen_')]
        for n, st, callee in found['short call']:
            if st.startswith('gen_'):
                leave_src(n, st); say(done, '%s: calls %s with fewer arguments than it takes in src/%s.c: dropped for the generator' % (n, callee, st))
            else:
                print('%s: calls %s with fewer arguments than it takes in src/%s.c: written by hand, left as it is' % (n, callee, st), flush=True)
        stale = stale + short
        for n, st, low in found['low address']:
            print('%s: reads memory at a constant below 0x1000 in src/%s.c (%s): left as it is, compare it with the original' %
                  (n, st, ', '.join('%s = 0x%X' % vc for vc in low)), flush=True)
        if stale and os.path.exists('tests/equivalent.txt'):
            gone = {n for n, st in stale}
            lines = open('tests/equivalent.txt').read().split('\n')
            open('tests/equivalent.txt', 'w').write('\n'.join(l for l in lines if l.strip() not in gone))
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN)
    print('%d repairs' % len(done), flush=True)


def main():
    heartbeat.start()
    if '--fix' in sys.argv:
        fix()
    _, _, found = survey()
    total = 0
    for k, v in found.items():
        total += len(v)
        print('%-18s %4d  %s' % (k, len(v), ', '.join(str(x[0]) for x in v[:6])))
    heartbeat.phase('short, listed')
    for n, stem, callee in listed_short(found):          # not counted below: nothing here is repaired, and some are harmless
        print('short, listed: %s calls %s in src/%s.c with fewer arguments than it takes' % (n, callee, stem))
    heartbeat.phase('own tables')
    for name, stem in own_tables(definitions()):          # generated C of these is under `stale size`; C written by hand is its author's
        print('own table: %s calls what it reads from inside itself, in src/%s.c' % (name, stem))
    for name, a, why in data_called():          # not counted: the entry's kind is for a person to correct
        print('data entry: %s %08X is used as code (%s)' % (name, a, why))
    print('consistent' if not total else '%d out of step' % total)


if __name__ == '__main__':
    main()
