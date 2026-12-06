"""heartbeat.py: what a long scan is doing, printed to stderr while it runs. Stdlib only.

A scan names each phase (`phase`) and the item it is on (`step`); once `start` is called, a line comes every few seconds with both. A
run shorter than that prints nothing more than it did.
An item that stays the same from line to line is where the run is stuck; a count that moves is a run that is slow. The timer is the
SIGALRM signal: where the system has none, nothing is printed.
"""
import signal
import sys
import time

_phase = _item = ''
_began = 0.0


def _beat(*_):
    sys.stderr.write('... %s: %s (%d s in this phase)\n' % (_phase, _item or 'starting', time.time() - _began))
    sys.stderr.flush()


def start(every=10):
    if hasattr(signal, 'SIGALRM'):
        signal.signal(signal.SIGALRM, _beat)
        signal.siginterrupt(signal.SIGALRM, False)
        signal.setitimer(signal.ITIMER_REAL, every, every)


def phase(name):
    global _phase, _item, _began
    _phase, _item, _began = name, '', time.time()


def step(done, total, item):
    global _item
    _item = '%d of %d, %s' % (done, total, item)
