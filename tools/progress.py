#!/usr/bin/env python3
"""progress.py: the decomp's state, in several measures. Run from the repo root after setup.sh.

  Buckets, each game function in one: done (equivalent C: behaves like the original, by
  tools/sim/equiv.py into tests/equivalent.txt; matching C, rebuilt byte for byte, is part of it),
  named only (a label, not done work), unnamed (FUN_<address> or thunk_FUN_<address>). A name never counts as done, and a
  missing name never counts against it: a proven FUN_ function is done.
  named        functions with a real name (functions.txt), globals with a name (globals.txt)
  documented   functions that a docs/*.md file mentions by name
  with partial C   done plus the functions with C in partial/*.c that is not proven equivalent yet: its own row, done stays apart
A last section, GAME ASSETS (EXTRA), counts what the model map (model-map/game.dcgs) identifies: models, characters,
sounds and tables with a name. It is separate from the decomp measures and never feeds them: a name is identification,
not done work. A row with nothing named is left out, and so is the section while all its rows are.
Everything on the disc that is code is part of the game, the bundled library included (the Katana libraries,
the compiler runtime, the boot block): one total, fixed from the start, and a function is in the same bucket
whether it is done or not. sdk.txt only marks which functions are library, to show their share of the total.

MODE: status.txt may have a line "MODE: equivalent" (the default, also when there is no MODE line) or "MODE: matching" (any other
word is an error). "matching" is a matching project: a function is done only when its C
rebuilds byte for byte (an @unit file in src/, or the SDK's own source reproducing it). tests/equivalent.txt is not read, and there is no
test coverage, no "no C form" class and no equivalent-pipeline state rows. The main row reads "done: matching C" and the badge
says MATCHED. "equivalent": the project described above, unchanged.

The project's main metric ("done: equivalent C", "done: matching C" in a matching project) is the FIRST row of the first section, and its label
stays as is: Pluto's Homebrew tab finds it by that label (pluto/src/components/homebrew/decompMetric.ts,
MAIN_METRICS) and prints and formats this report. Renaming or reordering it means updating Pluto too.

It also writes badges/progress.svg (the main metric as a bar and a number) for the top of the README; the pre-commit
hook stages it with the Progress block. The badge also lists the statuses of status.txt that have a Flycast, a Dreamcast and a Native mark, ticked, crossed or unknown
(BUILDS FROM C, BOOTS TO MENU, PLAYABLE, STABLE), in the columns whose BUILDS FROM C is ticked.
"""
import os as _tp_os, sys as _tp_sys  # noqa: E401  every tools folder on the import path (tools/toolpath.py)
_tp_sys.path.insert(0, _tp_os.path.normpath(_tp_os.path.join(_tp_os.path.dirname(_tp_os.path.abspath(__file__)), '.')))
import toolpath  # noqa: E402,F401
import layout  # noqa: E402
import os, re, subprocess, sys

MODE = 'equivalent'                    # status.txt may say "MODE: matching" on a line of its own; none: equivalent
if os.path.exists('status.txt'):
    for _l in open('status.txt'):
        _m = re.match(r'^MODE:\s*(\S+)\s*(#.*)?$', _l)
        if _m:
            MODE = _m.group(1)
if MODE not in ('equivalent', 'matching'):
    sys.exit('[ERROR] status.txt: "MODE: %s" must be "MODE: equivalent" or "MODE: matching" (no MODE line means equivalent)' % MODE)
MATCHING = MODE == 'matching'

here = os.path.dirname(os.path.abspath(__file__))
units = [l.split() for l in subprocess.run([sys.executable, os.path.join(here, '1-2-baseline', 'units.py'), '--units'],
                                           capture_output=True, text=True).stdout.splitlines() if l.strip()]
funcs = [(int(l.split()[1], 16), int(l.split()[2]), l.split()[3]) for l in open('functions.txt') if l.startswith('F ')]
total = os.path.getsize('1ST_READ.BIN')
nf = len(funcs)

ranges, sdk_funcs = [], set()
if os.path.exists('sdk.txt'):
    for l in open('sdk.txt'):
        p = l.split()
        if p and p[0] == 'range': ranges.append((int(p[1], 16), int(p[2], 16)))
        if p and p[0] == 'func': sdk_funcs.add(int(p[1], 16))
def in_c(a):
    return any(int(s, 16) <= a < int(e, 16) for _, s, e, *o in units)

equivalent = set(open('tests/equivalent.txt').read().split()) if os.path.exists('tests/equivalent.txt') and not MATCHING else set()
# functions whose bytes the SDK's own source reproduces (tools/5-generated/sdk_source.py, from the source the user supplied)
verified = set(l.strip() for l in open('sdk-verified.txt') if l.strip() and not l.startswith('#')) if os.path.exists('sdk-verified.txt') else set()
# functions whose bytes are verbatim in the SDK's compiled library code (tools/1-2-baseline/sdk_identical.py): the library's own code, not C
identical = set(l.split()[0] for l in open('sdk-identical.txt') if l.strip() and not l.startswith('#')) if os.path.exists('sdk-identical.txt') else set()
verified_src = set(verified)
verified |= identical
name_at = {a: n for a, sz, n in funcs}
def is_lib(a):
    return a in sdk_funcs or any(s <= a < e for s, e in ranges)
# not built from C: the SDK's own source or object code stands for them (the library stays original in the build). They are neither done
# nor left: out of the 100%, like the no C form functions. Only proven ones (sdk-verified.txt, sdk-identical.txt): a function merely listed
# in sdk.txt is still to do (ZR, 2026-11-11: two listed by hand, with no proof, hid behind 100%)
# A matching project delivers the SDK: its source (or the library's own code) is built into the game, so there they are done work and nothing is left out.
unbuilt = set() if MATCHING else set(n for a, sz, n in funcs if n in verified and not (in_c(a) or n in equivalent))
lib_done = verified if MATCHING else set()

# entries that are likely no functions (tools/5-generated/classify.py likely_not_function: a table of pointers that decodes) are in no row of
# the report: they are neither done, left, nor functions with no C form. tools/5-generated/remaining.py lists them, to be removed or made `D`
_ncf = {}
if not MATCHING:
    import classify
    _exe = open('1ST_READ.BIN', 'rb').read()
    _base = int(open('BASE').read().strip(), 16)
    _not = classify.not_functions(_exe, _base, funcs, lambda x: in_c(x[0]) or x[2] in equivalent or x[2] in verified, _ncf)
    if _not:
        funcs = [x for x in funcs if x[2] not in _not]
        nf = len(funcs)
        name_at = {a: n for a, sz, n in funcs}
        print('%d entries are likely no functions and are left out: %s (tools/5-generated/remaining.py lists them)'
              % (len(_not), ', '.join(sorted(_not)[:8]) + (' ...' if len(_not) > 8 else '')), file=sys.stderr)


def nameless(n):
    """FUN_<address> or thunk_FUN_<address>: no name yet."""
    return re.match(r'(thunk_)*FUN_[0-9A-Fa-f]+$', n) is not None


def stats(sel):
    fs = [x for x in funcs if sel(x[0])]
    code = sum(sz for a, sz, n in fs)
    cb = sum(sz for a, sz, n in fs if in_c(a))
    cf = sum(1 for a, sz, n in fs if in_c(a))
    nm = [x for x in fs if not nameless(x[2])]
    nb = sum(sz for a, sz, n in nm)
    dc = sum(1 for a, sz, n in nm if n in words)
    eq = [x for x in fs if in_c(x[0]) or x[2] in equivalent or x[2] in lib_done]
    vs = [x for x in fs if x[2] in verified_src and not (in_c(x[0]) or x[2] in equivalent)]
    vi = [x for x in fs if x[2] in identical and x[2] not in verified_src and not (in_c(x[0]) or x[2] in equivalent)]
    return len(fs), code, cb, cf, len(nm), nb, dc, len(eq), sum(sz for a, sz, n in eq), len(vs), sum(sz for a, sz, n in vs), len(vi), sum(sz for a, sz, n in vi)

globals_named = sum(1 for l in open('globals.txt') if l.strip() and not l.startswith('#')) if os.path.exists('globals.txt') else 0
import glob
doc = ''.join(open(p, errors='replace').read() for p in glob.glob('docs/*.md'))
words = set(re.findall(r'[A-Za-z_][A-Za-z0-9_]*', doc))

def pct(a, b):
    return '%5.1f%%' % (100.0 * a / b) if b else '  -  '

g = stats(lambda a: True)
k = stats(is_lib)
# library code that drives hardware a host does not have (sdk.txt's `hardware` lines, tools/common/layout.py): a port replaces that
# library from above and never runs it. A row of its own beside the C states, not one of them: a hardware function may have C
hw = [x for x in funcs if is_lib(x[0]) and layout.is_hardware(x[0])]
is_done = lambda x: in_c(x[0]) or x[2] in equivalent or x[2] in lib_done
# partial C: functions with C written in partial/*.c that is not proven equivalent yet. Its own row (the total with them),
# done stays apart; the row exists only when partial/ holds some C
partial = set()
for pf in glob.glob('partial/*.c'):
    text = re.sub(r'/\*.*?\*/|//[^\n]*', ' ', open(pf, errors='replace').read(), flags=re.S)
    partial |= set(re.findall(r'^[A-Za-z_][\w \t\*]*?\b(\w+)\s*\([^;{]*\)\s*\{', text, flags=re.M))
partial = set(x[2] for x in funcs if x[2] in partial and not is_done(x))
# no C form: functions with an instruction this compiler has no C for (tools/5-generated/classify.py); done by the proof that the instruction
# exists, not by C. Its own row; the main number stays equivalent C
if MATCHING:
    nocform = set()   # a matching project has no function exempt from matching
else:
    sys.path.insert(0, here)
    import classify
    import shcruntime
    _exe = open('1ST_READ.BIN', 'rb').read()
    _base = int(open('BASE').read().strip(), 16)
    nocform = set(x[2] for x in funcs if not (in_c(x[0]) or x[2] in equivalent or x[2] in lib_done) and x[2] not in unbuilt
                  and (shcruntime.is_runtime(x[2]) or (_ncf[x[2]] if x[2] in _ncf else classify.no_c_form(_exe, _base, x[0], x[1]))))      # a runtime routine's name takes no C definition
# the count the report shows is the game's own: a library function with no C form is the SDK's, in the SDK rows
nocform_game = set(x[2] for x in funcs if x[2] in nocform and not is_lib(x[0]))
# the SDK's functions with no C form, as the game's: a row of their own, and the rows above it are of what can be C
sdk_nf = [x for x in funcs if x[2] in nocform and is_lib(x[0])]
sdk_nf_obj = sum(1 for x in sdk_nf if x[2] in identical and x[2] not in verified_src)
sdk_can = k[0] - len(sdk_nf)
named_only = sum(1 for x in funcs if not is_done(x) and x[2] not in nocform and x[2] not in unbuilt and not nameless(x[2]))   # each function in one bucket
unnamed = sum(1 for x in funcs if not is_done(x) and x[2] not in nocform and x[2] not in unbuilt and nameless(x[2]))
doable = g[0] - len(nocform) - len(unbuilt)                       # what can be C: the functions with no C form are not part of the equivalent C measure
doable_bytes = g[1] - sum(x[1] for x in funcs if x[2] in nocform or x[2] in unbuilt)
def med(v):
    v = sorted(v)
    return v[len(v) // 2] if v else 0


def coverage_all(proven, unproven_sizes):
    """TOTAL TEST COVERAGE in percent: the instructions the cases ran, of all instructions, over every function that can be C. proven is
    [(instructions run, instructions in all), ...] for the functions that reached the check; unproven_sizes the byte sizes of the others,
    which ran nothing and count with half their bytes as instructions. What has not been done counts as 0."""
    run = sum(r for r, a in proven)
    total = sum(a for r, a in proven) + sum(sz // 2 for sz in unproven_sizes)
    return 100.0 * run / total if total else 0.0


if MATCHING:
    wavg = 0.0   # no test coverage in a matching project: a function is matched or it is not
    state_rows = []
else:
    # the quality figure: the instructions the cases ran, of all the instructions, over every function that can be C (what has no cases counts as 0)
    _run = _all = _nfn = 0
    _proven = []
    if os.path.exists('docs/equivalent.md'):
        for _b in open('docs/equivalent.md').read().split('\n### ')[1:]:
            _fn = _b.split(' ', 1)[0]
            _m = re.search(r'the cases run (\d+) of (\d+) instructions', _b)
            if _fn in equivalent and _m and int(_m.group(2)):
                _run += int(_m.group(1)); _all += int(_m.group(2)); _nfn += 1; _proven.append((int(_m.group(1)), int(_m.group(2))))
    _unproven = [x[1] for x in funcs if not is_done(x) and x[2] not in nocform and x[2] not in unbuilt]
    wavg = coverage_all(_proven, _unproven)
    state_rows = []                                   # where the functions that are not done stand, from tools/5-generated/remaining.py --table (it reads nothing)
    try:
        _t = subprocess.run([sys.executable, os.path.join(here, '5-generated', 'remaining.py'), '--table'], capture_output=True, text=True, timeout=600).stdout.splitlines()
        for _l in _t:
            _m = re.match(r'^(\S.*?)\s+(\d+)\s+(\d+)$', _l)
            if _m and _m.group(1) != 'State':
                state_rows.append(('  ' + _m.group(1), _m.group(2), '%s bytes' % _m.group(3)))
    except Exception:
        state_rows = []
unnamed_all = sum(1 for x in funcs if nameless(x[2]))              # every function still called FUN_..., done or not
if MATCHING:
    _done_rows = [
        ('  done: matching C', pct(g[7], doable), '%d of %d functions, %d bytes (%s): C that rebuilds byte for byte'
         % (g[7], doable, g[8], pct(g[8], doable_bytes).strip())),
        ('    of which source files', pct(g[3], doable), '%d functions, %d bytes, %d units (src/*.c with an @unit header)'
         % (g[3], g[2], len(units))),
    ]
else:
    _done_rows = [
        ('  done: equivalent C', pct(g[7], doable), '%d of %d functions, %d bytes (%s): C that behaves like the original%s'
         % (g[7], doable, g[8], pct(g[8], doable_bytes).strip(), (' (the %d with no C form are counted apart)' % len(nocform_game)) if nocform_game else '')),
        ('    of which matching C', pct(g[3], doable), '%d functions, %d bytes, %d units: rebuilt byte for byte'
         % (g[3], g[2], len(units))),
    ]
rows = ([] if MATCHING else [
    ('TOTAL TEST COVERAGE', '%.1f%%' % wavg, 'the instructions the cases ran, of all instructions, over the %d functions that can be C; the %d functions that reached the check are measured, the others count 0' % (doable, _nfn)),
    ]) + [
    ('COUNTDOWN', '', 'what is left, counting down to zero; the percentages below say the same the other way round'),
    ('  functions left', '%d' % (doable - g[7]), ('of the %d functions' % doable) if MATCHING else 'of the %d functions that can be C (%d with no C form are counted apart)' % (doable, len(nocform_game))),
    ('  bytes left', '%d' % (doable_bytes - g[8]), ('of %d bytes of code' % doable_bytes) if MATCHING else 'of %d bytes of code that can be C' % doable_bytes),
    ('  unnamed', '%d' % unnamed_all, 'functions still called FUN_... (%d of %d)' % (unnamed_all, g[0])),
    ] + state_rows + [
    ('THE GAME', '', '%d functions, %d bytes of code; each function in one bucket' % (g[0], g[1])),
    ] + _done_rows + [
    ('    of which SDK source' if MATCHING else '  not built: SDK source', pct(g[9], doable if MATCHING else g[0]), '%d functions, %d bytes: reproduced by the SDK\'s own source; excluded from the 100%%'
     % (g[9], g[10])),
    ('    of which SDK object code' if MATCHING else '  not built: SDK object code', pct(g[11], doable if MATCHING else g[0]), '%d functions, %d bytes: byte-identical to the library\'s compiled code; excluded from the 100%%'
     % (g[11], g[12])),
    ] + ([('  done: no C form', pct(len(nocform_game), g[0]), '%d functions of the %d: an instruction or a register convention with no C form; the rows above are of the %d that can be C' % (len(nocform_game), g[0], doable))] if nocform_game else []) + [
    ('  size of what is done', '', 'median %d bytes; what is left: median %d bytes, %d functions of 1000 bytes or more holding %d bytes (%s of all code)'
     % (med([x[1] for x in funcs if is_done(x)]), med([x[1] for x in funcs if not is_done(x)]),
        sum(1 for x in funcs if not is_done(x) and x[1] >= 1000), sum(x[1] for x in funcs if not is_done(x) and x[1] >= 1000),
        pct(sum(x[1] for x in funcs if not is_done(x) and x[1] >= 1000), g[1]).strip())),
    ('  named only', pct(named_only, doable), '%d functions: a name, no C yet (not done work)' % named_only),
    ('  unnamed', pct(unnamed, doable), '%d functions (FUN_...), no C yet' % unnamed),
    ] + ([('  with partial C', pct(g[7] + len(partial), doable), ('%d functions: %d done + %d partial (C written in partial/, not matching yet)' if MATCHING else '%d functions: %d done + %d partial (C written in partial/, not yet proven equivalent)')
           % (g[7] + len(partial), g[7], len(partial)))] if partial else []) + [
    ('  documented', pct(g[6], g[0]), '%d named functions in docs/*.md' % g[6]),
    ('  named globals', '', '%d' % globals_named),
    ('  of which library', '', '%d functions, %d bytes of code: the Sega SDK, the NAOMI library and the C runtime bundled in the game' % (k[0], k[1])),
    ('    done', pct(k[7], k[0]), '%d of %d library functions, %d bytes (%s)' % (k[7], k[0], k[8], pct(k[8], k[1]).strip())),
    ('    named', pct(k[4], k[0]), '%d of %d (the library\'s own names, from SDK tables)' % (k[4], k[0])),
] + ([] if MATCHING else [
    ('SDK', '', ''),
    ('  with C', pct(k[7] + k[9], sdk_can), '%d of %d' % (k[7] + k[9], sdk_can)),
    ('  object code only', pct(k[11] - sdk_nf_obj, sdk_can), '%d of %d' % (k[11] - sdk_nf_obj, sdk_can)),
    ('  not done', pct(sdk_can - k[7] - k[9] - (k[11] - sdk_nf_obj), sdk_can), '%d of %d' % (sdk_can - k[7] - k[9] - (k[11] - sdk_nf_obj), sdk_can)),
] + ([('  no C form', pct(len(sdk_nf), k[0]), 'an instruction or a register convention with no C form')] if sdk_nf else []) + ([('  hardware (from total)', pct(len(hw), k[0]), '%d of %d' % (len(hw), k[0]))] if layout.hardware() else []))

def map_sections(path):
    """{section: [row dicts]} of a game.dcgs file."""
    out, sec, head = {}, None, None
    for line in open(path, errors='replace'):
        line = line.rstrip('\n')
        if line.startswith('#') or not line:
            continue
        if line.startswith('['):
            sec, head = line[1:-1], None
            out[sec] = []
        elif head is None:
            head = line.split('\t')
        else:
            out[sec].append(dict(zip(head, line.split('\t'))))
    return out

if os.path.exists('model-map/game.dcgs'):
    m = map_sections('model-map/game.dcgs')
    rules = [l.split('#', 1)[0].split() for l in open('models.txt')] if os.path.exists('models.txt') else []
    models = m.get('models', [])
    mn = sum(1 for r in models if r.get('name') or r.get('sublabel'))
    chars = set((r['group'], r['sub']) for r in models if r.get('sub', '').startswith('0x'))
    cn = set((r['group'], r['sub']) for r in models if r.get('sub', '').startswith('0x') and r.get('sublabel'))
    sounds = [r for r in m.get('audio', []) if r.get('format') != 'unknown']
    sn = sum(1 for r in sounds if r.get('name'))
    tables = set(r['table'] for r in models if r.get('table'))
    tn = tables & set('%08X' % (int(r[1], 16) & 0x1FFFFFFF) for r in rules if len(r) > 1 and r[0] == 'table')
    re_rows = [(n, row) for n, row in [
        (mn, ('  models named', pct(mn, len(models)), '%d of %d models: a name, or a named table or collection' % (mn, len(models)))),
        (len(cn), ('  characters named', pct(len(cn), len(chars)), '%d of %d characters (note rules)' % (len(cn), len(chars)))),
        (sn, ('  sounds named', pct(sn, len(sounds)), '%d of %d sounds (sound rules)' % (sn, len(sounds)))),
        (len(tn), ('  tables named', pct(len(tn), len(tables)), '%d of %d model tables (table rules)' % (len(tn), len(tables)))),
    ] if n]
    if re_rows:
        rows += [('GAME ASSETS (EXTRA)', '', 'reverse engineering: what the model map identifies; it does not affect the measures above and is not done work')]
        rows += [row for n, row in re_rows]
def write_badge(rows, label, path='badges/progress.svg', extra=()):
    """badge.svg beside the README, in Pluto's colours. The main metrics, large: covered functions (a bar filled to the main metric
    and its percentage) and covered bytes (the game's code laid out by bytes, data left out, one column per slice, dark where most of
    the slice is done, light where it is not, and the share of code bytes done). The same two colours mean done and not yet in both
    rows, and the numbers are always printed. The secondary metrics, small: test coverage and the matching percentage. Below them,
    the statuses that have a Flycast, a Dreamcast and a Native column, as grid_columns() gives them (extra: (the shown columns'
    headings, [(name, [their marks])])), one check per status in each shown column."""
    done = float(pct(g[7], doable).strip().rstrip('%')) if doable else 0.0      # the same number the 'done: equivalent C' row used to carry, straight from the counts
    bar = 100
    wd = int(round(bar * min(done, 100.0) / 100.0))
    if done > 0 and wd < 2:
        wd = 2
    code_total = sum(sz for _, sz, n in funcs if n not in nocform and n not in unbuilt) or 1
    dark = [0] * bar
    pos = done_bytes = 0
    for fa, fsz, fn in sorted(x for x in funcs if x[2] not in nocform and x[2] not in unbuilt):
        if in_c(fa) or fn in equivalent or fn in lib_done:
            done_bytes += fsz
            for b in range(pos, pos + fsz):
                dark[min(bar - 1, b * bar // code_total)] += 1
        pos += fsz
    # the card: four equal margins (M), the labels on the left edge, the figures on the right edge, the bars between them
    W, M = 320, 12
    Y1 = M + 10                                    # the first row's baseline: its bar (10 high) starts at the top margin
    Y2 = Y1 + 32                                   # the second row's baseline
    X = 156                                        # the bars start here: after the widest label, and 9 before the figure at the right edge
    per = float(code_total) / bar
    runs, c = [], 0
    while c < bar:
        on = dark[c] * 2 > per
        e = c
        while e < bar and (dark[e] * 2 > per) == on:
            e += 1
        if on:
            runs.append('<rect x="%d" y="%d" width="%d" height="10" fill="#c87053"/>' % (X + c, Y2 - 10, e - c))
        c = e
    strip = '<rect x="%d" y="%d" width="%d" height="10" fill="#ecc9b9"/>%s' % (X, Y2 - 10, bar, ''.join(runs))
    ftext = '%.1f%%' % done
    btext = '%.1f%%' % (100.0 * done_bytes / code_total)
    gtext = '%.1f%%' % wavg
    mtext = pct(g[3], doable).strip()
    if MATCHING:
        _w = 'MATCHED'
        title = '%s: %s of functions, %s of code bytes matched' % (label, ftext, btext)
    else:
        _w = 'COVERED'
        title = '%s: %s of functions, %s of code bytes covered; test coverage %s, matching %s' % (label, ftext, btext, gtext, mtext)
    Y3 = Y2 + 26                                   # the secondary metrics' baseline
    last = Y2 if MATCHING else Y3                  # the baseline of the last line so far; the bottom edge is 15 below it (3 of descender, then M)
    sec = '' if MATCHING else ('<g font-size="10" fill="#b8c4d9"><text x="%d" y="%d" text-anchor="start">TEST COVERAGE %%s</text>'
                               '<text x="%d" y="%d" text-anchor="end">MATCHING %%s</text></g>' % (M, Y3, W - M, Y3) % (gtext, mtext))
    cols = ''
    heads, grid = extra if extra else ((), [])
    if heads and grid:
        # the shown columns' centres, kept to the right: the last one leaves half of its own heading and M
        last_centre = W - M - {'FLYCAST': 26, 'DREAMCAST': 31, 'NATIVE': 19}.get(str(heads[-1]).upper(), 31)
        xs = [last_centre - 60 * (len(heads) - 1 - i) for i in range(len(heads))]
        yh = last + 28                                  # the columns' headings
        cols = ('<g font-size="10" fill="#b8c4d9">%s</g>' % ''.join('<text x="%d" y="%d">%s</text>' % (x, yh, h) for x, h in zip(xs, heads))
                ) + ''.join('<text x="%d" y="%d" text-anchor="start">%s</text>' % (M, yh + 20 + 18 * k, n) +
                            ''.join('<text x="%d" y="%d">%s</text>' % (x, yh + 20 + 18 * k, mk) for x, mk in zip(xs, marks))
                            for k, (n, marks) in enumerate(grid))
        last = yh + 20 + 18 * (len(grid) - 1)
    H = last + M + 3
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" role="img" aria-label="%%s">' % (W, H) +
           '<title>%%s</title><clipPath id="r"><rect width="%d" height="%d" rx="3"/></clipPath>' % (W, H) +
           '<g clip-path="url(#r)"><rect width="%d" height="%d" fill="#1a2233"/>' % (W, H) +
           '<rect x="%d" y="%d" width="%d" height="10" rx="2" fill="#ecc9b9"/>'
           '<rect x="%d" y="%d" width="%d" height="10" rx="2" fill="#c87053"/>%s'
           '</g>'
           '<g fill="#fff" font-family="Verdana,DejaVu Sans,sans-serif" font-size="11" text-anchor="middle">'
           '<g font-size="12"><text x="%d" y="%d" text-anchor="start">%s FUNCTIONS</text><text x="%d" y="%d" text-anchor="start">%s BYTES</text></g><g font-size="11">'
           '<text x="%d" y="%d" text-anchor="end">%s</text><text x="%d" y="%d" text-anchor="end">%s</text></g>%s%s</g></svg>\n'
           ) % (title, title, X, Y1 - 10, bar, X, Y1 - 10, wd, strip, M, Y1, _w, M, Y2, _w, W - M, Y1, ftext, W - M, Y2, btext, sec, cols)
    import os as _os
    _os.makedirs(_os.path.dirname(path) or '.', exist_ok=True)
    try:
        open(path, 'w').write(svg)
    except OSError:
        pass
    # the README's badge link carries both numbers (badge.svg?p=71.9&b=34.0): a new number is a new address, so GitHub's image cache
    # never shows an old badge
    try:
        readme = open('README.md').read()
        # the README's badge (an older name too: badge.svg, badges/regular, buildable or playable) becomes this one, with its numbers
        fresh = re.sub(r'\((badges/(?:regular|buildable|playable|progress)|badge)\.svg(\?[^)\s]*)?\)',
                       lambda m: '(badges/progress.svg?p=%.1f&b=%s&a=%d&s=%d)' % (done, btext.rstrip('%'), int(round(wavg)), len(reached)),
                       readme, count=1)
        if fresh != readme:
            open('README.md', 'w').write(fresh)
    except (IOError, OSError):
        pass


def statuses(path='status.txt'):
    """[(status, state)] or [(status, Flycast, Dreamcast, Native)] from status.txt, in its order: one status a line, "[x] NAME"
    reached (state True), "[ ] NAME" not reached (False), "[?] NAME" unknown, not tested yet (None); a line with three marks,
    "[x] [x] [ ] NAME", gives the Flycast, the Dreamcast and the Native state (the badge's grid); one with two marks, the form
    before Flycast had a column, the Dreamcast and the Native state, Flycast not tested; # starts a comment. Each status needs
    the ones above it in its own column (the grid's columns, and the lines with one mark among themselves), so a ticked line
    under an unticked or unknown one stops the report. No file: no statuses."""
    if not os.path.exists(path):
        return []
    out = []
    for i, l in enumerate(open(path), 1):
        l = l.split('#')[0].strip()
        if not l or re.match(r'^MODE:', l):      # the mode line is not a status (it is read at the top of this file)
            continue
        m = re.match(r'^((?:\[[ xX?]\]\s+){1,3})(\S.*)$', l)
        if not m:
            sys.exit('[ERROR] %s line %d: expected "[x] NAME" or "[x] [x] [ ] NAME" ([ ] or [?] for each mark), found: %s' % (path, i, l))
        state = lambda c: None if c == '?' else c != ' '
        s = [state(c) for c in re.findall(r'\[([ xX?])\]', m.group(1))]
        name = m.group(2).strip()
        out.append((name, s[0]) if len(s) == 1 else (name, None, s[0], s[1]) if len(s) == 2 else (name, s[0], s[1], s[2]))
    for group, col in ((2, 1), (4, 1), (4, 2), (4, 3)):       # the one-mark lines; the grid's Flycast, Dreamcast, Native columns
        seen = [e for e in out if len(e) == group]
        for k, e in enumerate(seen):
            if e[col] and not all(o[col] for o in seen[:k]):
                sys.exit('[ERROR] %s: "%s" is ticked but %s above it is not' % (path, e[0], ', '.join('"%s"' % o[0] for o in seen[:k] if not o[col])))
    return out


def grid_columns(status, mark):
    """the badge's grid from statuses(): (the shown columns' headings, [(status, [its mark in each shown column])]). The lines with
    three marks, columns Flycast, Dreamcast, Native; a column shows only when its first line (BUILDS FROM C) is ticked: a target the
    game does not build for yet has no column. None shown: no grid"""
    grid = [e for e in status if len(e) == 4]
    shown = [c for c in (1, 2, 3) if grid and grid[0][c] is True]
    heads = [('FLYCAST', 'DREAMCAST', 'NATIVE')[c - 1] for c in shown]
    return heads, [(e[0], [mark(e[c]) for c in shown]) for e in grid] if shown else []


def mark(on):
    """a status as the badge shows it: a tick, a cross, or a question mark for not tested yet"""
    return '\u2753' if on is None else '\u2705' if on else '\u274c'


status = statuses()
reached = [e[0] for e in status for on in e[1:] if on]
# a column of the grid shows once its BUILDS FROM C is ticked
write_badge(rows, 'decomp', extra=grid_columns(status, mark))      # the grid: Flycast, Dreamcast, Native, the columns that build from C
# what the status shows (the badge above was written from every row): the layout the README uses, one group per kind of measure
_drop = ('THE GAME', 'done: equivalent C', 'of which matching C', 'done: matching C', 'of which source files', 'not built: SDK source', 'not built: SDK object code', 'of which SDK source', 'of which SDK object code', 'size of what is done',
         'named only', 'with partial C', 'named globals', 'of which library', 'done', 'named')
_shown = []
_top = []
for _r in rows:
    _n = _r[0].strip()
    if _n in _drop or (_n == 'unnamed' and not _r[2].startswith('functions still called')):
        continue
    if _n in ('functions left', 'bytes left'):               # the two countdown numbers sit under the threshold, each with its share complete
        _share = pct(g[7], doable).strip() if _n == 'functions left' else pct(g[8], doable_bytes).strip()
        _top.append((_n.upper(), _r[1], _r[2], '(%s complete)' % _share))
        continue
    if _n == 'COUNTDOWN':
        _r = ('FUNCTIONS', '', '')
    elif _n == 'done: no C form':
        _r = ('  No C form', _r[1], re.sub(r'; the rows above are of the \d+ that can be C', '', re.sub(r'^\d+ functions of the \d+: ', '', _r[2])))
    if _n == 'GAME ASSETS (EXTRA)':
        _r = (_r[0], _r[1], '')                                  # the title already says it is outside the measures
    _shown.append(_r)
rows = _shown[:1] + _top + _shown[1:]
w = max(len(r[0]) for r in rows)
w = max([w] + [len(r[0]) + 2 + len(r[3] + ' ' + r[1]) - 9 for r in rows if len(r) > 3])      # room for "(92.8% complete) 230" between a name and its description
for row in rows:
    name, p, detail = row[:3]
    if len(row) > 3:                                           # "(86.4% complete) 435": the share and the number end where the numbers of the other rows end
        cell = row[3] + ' ' + p
        print('%s%s  %s' % (name, cell.rjust(w + 2 + 7 - len(name)), detail))
    else:
        print('%-*s  %7s  %s' % (w, name, p, detail))

if os.path.exists('overlays.tsv'):      # a game with code overlays (docs: docs/overlays.md): their own total, after this report
    sys.stdout.flush()
    subprocess.run([sys.executable, os.path.join(here, 'overlay', 'progress.py')])
