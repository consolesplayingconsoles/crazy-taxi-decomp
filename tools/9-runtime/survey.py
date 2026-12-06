#!/usr/bin/env python3
"""survey.py: what today's generator would write differently from the project's generated C. Run in the repo. Stdlib only.

    python3 tools/9-runtime/survey.py [--jobs N] [--timeout SECONDS] [name ...]      no name: every function with C

A generator fix reaches no function already written. For each function of a generated file (gen_*) the generator writes its C in memory,
as if the function had none, in each form it has (its return kinds, flat or structured, ...). Nothing is drawn or proven.

    differs: calls        the new C calls other functions, or passes another number of arguments
    differs: code         anything else the compiler does not turn into the same bytes
    same compiled code    other text, the same compiled bytes
    same                  the same text, temporaries renamed apart
    not surveyed          the generator did not write it: the reason is given
    hand-written, manual  left out

`differs` means the generator writes it otherwise, not that the C in the project is wrong; a size pass or an edit of generated C shows
the same way. `same` means it would be written again, not that it is right.

Read-only: it changes no source, case, evidence or state file. Everything it writes is under build/survey/: report.txt and the
compiler's temporary files (kept). With names, the new C of each is printed and put in the report. Lowest instruction coverage first.
The compiled comparison needs the compiler (SDK_PATH, as tools/sim/equiv.py); where it cannot run, a text difference stays `differs`
and says so."""
import os
import sys

sys.dont_write_bytecode = True
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')))
import toolpath  # noqa: E402,F401
import collections  # noqa: E402
import multiprocessing  # noqa: E402
import re  # noqa: E402
import signal  # noqa: E402

import consistency  # noqa: E402
import layout  # noqa: E402

OUT = os.path.join('build', 'survey')
REPORT = os.path.join(OUT, 'report.txt')
WORK = os.path.join(OUT, 'work')
BUCKETS = ('differs: calls', 'differs: code', 'same compiled code', 'same', 'not surveyed', 'hand-written', 'manual')
# the forms the generator has beside its first choice, tried only where that one does not give the project's text
FORMS = ({}, {'GEN_FORM': 'flat'}, {'GEN_FORM': 'structured'}, {'GEN_COALESCE': '0'}, {'GEN_FRAME': '1'})
_DEF = re.compile(r'^[A-Za-z_][\w \t\*]*?\b(\w+)\s*\([^;{}]*\)\s*\{', re.M)
_NOT_CALLS = {'if', 'while', 'for', 'switch', 'return', 'sizeof'}


class Timeout(BaseException):        # not an Exception: the tools' own `except Exception` would swallow the alarm
    pass


def setup():
    """The generator, reading the project and writing nothing: no arity cache is read or saved, and the definitions it takes from the
    project's C are loaded once, before the workers start."""
    global gen_core, gen_drv, gen_pipe, rewrites
    import gen_core
    import gen_drv
    import gen_pipe
    import rewrites
    gen_core._SCAN_SAVE = False
    gen_core._SCAN = {'__scan': gen_core._SCAN_VER, '__code': gen_core._SCAN_KEY}
    gen_core._ARITY.clear()
    gen_core.def_used_arity('')
    gen_core.def_arity('')
    gen_core.def_struct_ret('')
    gen_core.def_stack_words('')
    gen_core.def_stack_total('')
    gen_core.def_stack_kinds('')
    rewrites.narrow_unit('')


def hide(name):
    """The generator does not see the definition the function has now: it is written as a function with no C is."""
    for table in (gen_core._USED, gen_core._DEFS, gen_core._DEFSR, gen_core._DEFSW, gen_core._DEFTOT, gen_core._DEFSK,
                  gen_core._ARITY, gen_core._SCAN) + tuple(rewrites._DEFS[:1]):
        if table is not None:
            table.pop(name, None)


def candidates(name):
    """(text, prototypes) of the function in every form and return kind the generator has, its first choice first. Raises what the
    first try raised when none can be written."""
    first, any_, base = None, False, dict(os.environ)
    for form in FORMS:
        os.environ.update({'GEN_FRAME': '0'} if base.get('GEN_FRAME') == 'gate' else {})      # the gate compiles into src/
        os.environ.update(form)
        try:
            passthru = False
            try:
                kinds = gen_pipe.variants(name, passthru)
            except gen_core.Skip as e:
                if 'arg gap' not in str(e):
                    raise
                passthru = True
                kinds = gen_pipe.variants(name, passthru)
            for kind in kinds + [k for k in gen_pipe.retry_kinds(name) if k not in kinds]:
                try:
                    text, c = gen_drv.build(name, kind, passthru)
                except Exception as e:
                    first = first or e
                    continue
                c.protos.pop(name, None)
                any_ = True
                yield text, c.protos
        except Exception as e:
            first = first or e
        finally:
            os.environ.clear()
            os.environ.update(base)
    if not any_:
        raise first or ValueError('no form')


def unit(items):
    """A file's text for [(name, text, cases, prototypes)], as the generator writes a batch."""
    return rewrites.narrow_unit(gen_drv.head_protos(items) + '\n\n' + '\n'.join(i[1] for i in items) + '\n')


def definition(text, name):
    at = consistency.block(text, name)
    return text[at[0]:at[1]] if at else None


def normal(text):
    """The tokens of a definition, comments out, temporaries numbered in the order they appear."""
    seen = {}
    out = []
    for t in re.findall(r'\w+|\S', re.sub(r'/\*.*?\*/|//[^\n]*', ' ', text, flags=re.S)):
        if re.match(r'[tu]\d+$', t):
            t = seen.setdefault(t, '%s#%d' % (t[0], len(seen)))
        out.append(t)
    return out


def _count(text, at):
    """The number of arguments in the parentheses opening at text[at]."""
    depth, commas, i = 0, 0, at
    while i < len(text):
        if text[i] in '([':
            depth += 1
        elif text[i] in ')]':
            depth -= 1
            if not depth:
                break
        elif text[i] == ',' and depth == 1:
            commas += 1
        i += 1
    inside = text[at + 1:i].strip()
    return 0 if inside in ('', 'void') else commas + 1


def calls(text):
    """Counter of (callee, arguments); a call through a cast is ('(cast)', arguments its type names)."""
    body = re.sub(r'/\*.*?\*/|//[^\n]*', ' ', text, flags=re.S)
    body = body[body.index('{'):]
    out = collections.Counter()
    for m in re.finditer(r'\b([A-Za-z_]\w*)\s*\(', body):
        if m.group(1) not in _NOT_CALLS and not re.match(r'\s*\(?\s*\*', body[m.end():]):
            if m.group(1) not in ('int', 'void', 'float', 'char', 'short', 'double', 'unsigned'):
                out[(m.group(1), _count(body, m.end() - 1))] += 1
    for m in re.finditer(r'\(\s*\*\s*\)\s*\(', body):
        out[('(cast)', _count(body, m.end() - 1))] += 1
    return out


def call_note(old, new):
    show = lambda c: ', '.join('%s/%d' % k + (' x%d' % n if n > 1 else '') for k, n in sorted(c.items())) or 'none'
    a, b = calls(old), calls(new)
    return '' if a == b else 'calls (name/arguments) %s -> %s' % (show(a - b), show(b - a))


def compiled(tag, name, head, body, table):
    """The compiled bytes of one definition under head, from a file in build/survey/work (which is where the compiler runs)."""
    import equiv
    here = os.getcwd()
    os.makedirs(os.path.join(WORK, 'src'), exist_ok=True)
    os.chdir(WORK)
    try:
        f = os.path.join('src', '%s_%08x.c' % (tag, table[name]))
        with open(f, 'w') as out:
            out.write('/* survey %s */\n%s\n\n%s' % (name, head, body))
        defines, defined = equiv.outside_names(f, table)
        defines.update({'_' + k: a for k, a in table.items() if k.startswith('_') and k not in defined})
        code, syms = equiv.compile_link(f, defines)
        if code is None or '_' + name not in syms:
            raise ValueError('undefined %s' % ', '.join(syms))
        return code
    finally:
        os.chdir(here)


def look(job):
    """(name, bucket, note, new text) of one function."""
    name, path, table, seconds = job
    from importlib import import_module
    sizes = import_module('sizes')
    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(seconds)
    try:
        hide(name)
        with open(path, errors='replace') as f:
            text = f.read()
        old = definition(text, name)
        want = normal(old)
        header = lambda t: normal(t[:t.index('{')])
        best = None
        for new, protos in candidates(name):
            whole = unit([(name, new, None, protos)])
            body = definition(whole, name)
            if body is None:
                continue
            if normal(body) == want:
                return name, 'same', '', None
            if best is None or header(body) == header(old) != header(best[1]):
                best = (whole[:consistency.block(whole, name)[0]], body)
        if best is None:
            return name, 'not surveyed', 'the generator wrote no definition', None
        head, body = best
        note = call_note(old, body)
        try:
            if compiled('old', name, sizes.unit_head(text), old, table) == compiled('new', name, head, body, table):
                return name, 'same compiled code', '', body
        except (Exception, SystemExit) as e:
            note = '; '.join(x for x in (note, 'compiled code not compared: %s' % ' '.join(str(e).split())[:200]) if x)
        return name, 'differs: calls' if call_note(old, body) else 'differs: code', note, body
    except Timeout:
        return name, 'not surveyed', 'more than %d s' % seconds, None
    except (Exception, SystemExit) as e:
        return name, 'not surveyed', '%s: %s' % (type(e).__name__, ' '.join(str(e).split())[:200]), None
    finally:
        signal.alarm(0)


def _alarm(sig, frame):
    raise Timeout()


def coverage():
    """{name: share of its instructions its cases ran}, from docs/equivalent.md."""
    out = {}
    path = os.path.join('docs', 'equivalent.md')
    if os.path.exists(path):
        with open(path, errors='replace') as f:
            for entry in f.read().split('\n### ')[1:]:
                m = re.search(r'the cases run (\d+) of (\d+) instructions', entry)
                if m and int(m.group(2)):
                    out[entry.split(' ', 1)[0]] = int(m.group(1)) / int(m.group(2))
    return out


def project(names, listed):
    """({name: bucket} of the functions left out, {name: file} of the generated ones) for names (all when empty)."""
    manual = consistency.manual_names()
    out, mine = {}, {}
    for path in layout.c_files():
        stem = os.path.splitext(os.path.basename(path))[0]
        if stem.startswith(('gen_tmp', 'zz_')):
            continue
        with open(path, errors='replace') as f:
            blank = re.sub(r'/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m.group()), f.read(), flags=re.S)
        for m in _DEF.finditer(blank):
            name = m.group(1)
            if name not in listed or (names and name not in names):
                continue
            if name in manual:
                out[name] = 'manual'
            elif stem.startswith('gen_'):
                mine[name] = path
            else:
                out[name] = 'hand-written'
    return out, mine


def main(argv):
    jobs, seconds, names = max(1, (os.cpu_count() or 2) - 2), 60, []
    args = iter(argv)
    for a in args:
        if a == '--jobs':
            jobs = max(1, int(next(args)))
        elif a == '--timeout':
            seconds = max(1, int(next(args)))
        elif a.startswith('-'):
            sys.exit(__doc__)
        else:
            names.append(a)
    import equiv
    setup()
    table = equiv.names()
    left, mine = project(set(names), set(gen_core.SPANS))
    absent = [n for n in names if n not in left and n not in mine]
    try:                                       # the compiler is found from the repo, before a worker moves to its work folder
        os.environ['SDK_PATH'] = equiv.sdk_env()[0]
    except SystemExit:
        pass
    cover = coverage()
    order = sorted(mine, key=lambda n: (cover.get(n, -1.0), n))
    results = [(n, 'not surveyed', 'no C in the project', None) for n in absent]
    share = lambda n: '%d%%' % (100 * cover[n]) if n in cover else '?'
    line = lambda r: '%-32s coverage %-5s %s' % (r[0], share(r[0]), r[2])
    print('survey: %d generated functions to read, %d workers' % (len(order), jobs), flush=True)
    if order:
        # a process of its own for each function: what the generator keeps from one reading cannot reach the next
        pool = multiprocessing.get_context('fork').Pool(jobs, maxtasksperchild=1)
        try:
            for k, r in enumerate(pool.imap(look, [(n, os.path.abspath(mine[n]), table, seconds) for n in order], 1), 1):
                results.append(r)
                if r[1].startswith('differs'):
                    print('%-16s %s' % (r[1], line(r)), flush=True)
                if k % 100 == 0:
                    print('survey: %d of %d' % (k, len(order)), flush=True)
        finally:
            pool.terminate()
            pool.join()
    results += [(n, b, '', None) for n, b in sorted(left.items())]
    count = collections.Counter(r[1] for r in results)
    lines = ['survey: functions with C written otherwise by today\'s generator',
             '`differs` is not "wrong" (a size pass or an edit shows the same way); `same` is not "right".', '',
             '  functions with C %d' % len(results)] + ['  %s %d' % (b, count[b]) for b in BUCKETS]
    for bucket in BUCKETS:
        rows = [r for r in results if r[1] == bucket]
        if rows:
            lines += ['', '## %s (%d)' % (bucket, len(rows))] + [line(r).rstrip() for r in rows]
    if names:
        for r in results:
            if r[3]:
                lines += ['', '--- %s: today\'s generator writes' % r[0], r[3].rstrip()]
    os.makedirs(OUT, exist_ok=True)
    with open(REPORT, 'w') as f:
        f.write('\n'.join(lines) + '\n')
    at = lines.index('')
    print('\n'.join(lines[at + 1:] if names else lines[at + 1:at + 2 + len(BUCKETS)]))
    print('report: %s' % REPORT.replace(os.sep, '/'))


if __name__ == '__main__':
    main(sys.argv[1:])
