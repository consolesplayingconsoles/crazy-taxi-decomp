#!/usr/bin/env python3
"""Prove a function on cases written by hand, with the C the generator writes. Run in the repo.

    python3 tools/6-agentic/handcase.py <function> <cases.json>

For a function whose random draw never finishes (a loop over a linked list finds a cycle in the random memory: a list freed node by
node, a search that waits for a flag), a few hand-made cases show it: memory words set with "poke", registers with "regs", answers of
calls with "calls". <cases.json>: {"dev": [case, ...], "holdout": [case, ...]} or a plain list (all development), each case
{"about": "...", "poke": {"0C26EBCC": "<hex bytes, little endian>"}, "regs": {"r4": "<hex>"}}. The generator writes the function's C for
each return variant in turn; the first variant tools/sim/equiv.py calls Equivalent stays: the C goes to a new gen_*.c, in src/ for
the game's function and in sdk/<library>/ for a library's (tools/5-generated/sdk_place.py where()), and the cases to
tests/gen_*/<function>.json, with the usual evidence. Nothing is kept when none passes.
"""
import os as _tp_os, sys as _tp_sys  # noqa: E401  every tools folder on the import path (tools/toolpath.py)
_tp_sys.path.insert(0, _tp_os.path.normpath(_tp_os.path.join(_tp_os.path.dirname(_tp_os.path.abspath(__file__)), '..')))
import toolpath  # noqa: E402,F401
import layout  # noqa: E402
import contextlib
import fcntl
import glob
import itertools
import json
import os
import shutil
import string
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_equiv'))
import gen_drv
import gen_pipe
import sdk_place  # noqa: E402  (tools/5-generated)


@contextlib.contextmanager
def gen_lock():
    """The generator's lock (state/.gen.lock, as gen_equiv takes it for the steps that write shared files): held while a gen_* name
    is picked, the file written and checked. Without it a gen_equiv run writing a batch could take the same name."""
    os.makedirs('state', exist_ok=True)
    with open('state/.gen.lock', 'w') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def free_name():
    for k in range(1, 4):
        for t in itertools.product(string.ascii_lowercase, repeat=k):
            n = 'gen_' + ''.join(t)
            if not os.path.exists(layout.c_path(n)) and not os.path.exists('tests/%s' % n):
                return n


def verdict(report, fn):
    """equiv.py's verdict on fn (its line naming fn: EQUIVALENT, DIFFERS or -) and the "not run: ..." line after it, if any. The last
    line alone is not the verdict: equiv prints the instructions no case ran after it. With no verdict line, the report's last line
    (an error) and no "not run"."""
    lines = report.strip().splitlines()
    for i, l in enumerate(lines):
        p = l.split()
        if len(p) > 1 and p[0] == fn and p[1] in ('EQUIVALENT', 'DIFFERS', '-'):
            after = lines[i + 1].strip() if i + 1 < len(lines) else ''
            return l.strip(), after if after.startswith('not run:') else ''
    return (lines[-1].strip() if lines else ''), ''


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    fn = argv[1]
    cases = json.load(open(argv[2]))
    if isinstance(cases, list):
        cases = {'dev': cases}
    for variant in gen_pipe.variants(fn, False):
        try:
            src, c = gen_drv.build(fn, variant, False)
        except Exception as e:
            print('%s: cannot be written as %s: %s %s' % (fn, variant, type(e).__name__, str(e)[:80]))
            continue
        with gen_lock():
            stem = free_name()
            path = sdk_place.where(stem, [fn])          # a library's function in its library's folder, the game's in src/
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, 'w').write('/* A function proven on cases written by hand (tools/6-agentic/handcase.py). */\n\n' +
                                               gen_drv.head_protos([(fn, src, None, c.protos)]) + '\n\n' + src)
            os.makedirs('tests/%s' % stem)
            json.dump(cases, open('tests/%s/%s.json' % (stem, fn), 'w'), indent=1)
            r = subprocess.run(['python3', 'tools/sim/equiv.py', path, fn], capture_output=True, text=True)
            line, unrun = verdict(r.stdout + r.stderr, fn)
            print('%s as %s: %s' % (fn, variant, line[:200]))
            if unrun:
                print('    %s' % unrun[:200])
            if ' EQUIVALENT' in line:
                print('kept in %s' % path)
                return
            os.remove(path)
            shutil.rmtree('tests/%s' % stem)
    print('%s: no variant passed; nothing kept' % fn)


if __name__ == '__main__':
    main(sys.argv)
