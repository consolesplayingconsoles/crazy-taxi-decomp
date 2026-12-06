"""The compiler's runtime helpers, by name. Stdlib only.

Code compiled by SHC calls a few routines of the compiler's own library (sh4nlfzn.lib) that no C source names: division and
modulo, variable shifts, block copies, string compares and copies, bit-field loads and stores, double arithmetic. They are
hand-written assembly with a register convention of their own (operands in r0-r2, most other registers kept), so a tool cannot
treat a call to one as a call to a C function: the checker and the drawer run them for real instead of comparing or answering
the call, and the generator reads no argument registers for them.

The names here are the ones functions.txt carries: one underscore less than the library's (`_divls` for `__divls`), because the
assembler exports `_<name>`. A leading underscore alone says nothing: the C library's ordinary functions carry one too
(`_fmtout`, `_in_coss`, `_power`), and those are compared like any other callee.
"""

_SIZES = [a + b for a in 'bwl' for b in 'su']                    # byte, word, long; signed, unsigned

NAMES = frozenset(
    ['_div' + s for s in _SIZES] + ['_mod' + s for s in _SIZES]                               # division and modulo
    + ['_sftl', '_sftra', '_sftrl']                                                           # shifts by a variable count
    + ['_sta_sftl%d' % n for n in range(10)]                                                  # shifts by a constant count
    + ['_sta_sftra%d' % n for n in range(10, 32)] + ['_sta_sftrl%d' % n for n in range(10, 32)]
    + ['_quick_mvn', '_quick_evn_mvn', '_quick_odd_mvn', '_slow_mvn']                         # block copies
    + ['_quick_strcmp', '_quick_strcmp1', '_slow_strcmp', '_slow_strcmp1', '_quick_strcpy', '_slow_strcpy']
    + ['_bfs' + s for s in _SIZES] + ['_bfx' + s for s in _SIZES]                             # bit-field store and load
    + ['_addd', '_subd', '_subdr', '_muld', '_divd', '_divdr', '_negd']                       # double arithmetic
    + ['_eq' + k for k in 'ds'] + ['_ne' + k for k in 'ds'] + ['_gt' + k for k in 'ds']       # float and double compares
    + ['_ge' + k for k in 'ds'] + ['_lt' + k for k in 'ds'] + ['_le' + k for k in 'ds']
    + ['_dtoi', '_dtou', '_itod', '_utod', '_utos', '_utof', '_dtof', '_ftod', '_ftou'])      # conversions

# The helpers the generator reads as what they do (a division is `/`, a block copy a structure assignment) from their operands in
# r0-r2: generated C never calls these by name, and C that does is reported (consistency.py).
OPERAND_HELPERS = ('_divls', '_divlu', '_modls', '_modlu', '_divws', '_quick_mvn', '_quick_odd_mvn', '_quick_evn_mvn', '_slow_mvn',
                   '_slow_strcpy')


def is_runtime(name):
    """True when a name of functions.txt is one of the compiler's runtime helpers."""
    return name in NAMES


def addresses(table):
    """The addresses of the runtime helpers in {name: address}."""
    return {a for n, a in table.items() if n in NAMES}
