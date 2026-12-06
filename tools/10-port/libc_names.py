#!/usr/bin/env python3
"""libc_names.py: the game functions named like a function of the host's C library. Run in the repo, in the port's build
container (the host's library is read there), at the port's setup:

    python3 tools/10-port/libc_names.py

The native program links the game's C with the host's C library, and a name can belong to one of the two only: with a game
`free` or `rand` under its own name the game's calls and the runtime's would land in the same routine, whichever the linker took
(a heap set up by calling the game's own free on its region aborts in glibc's; a game rand answers 0 to 32767, glibc's up to
2147483647). So each such function gets the name game_<name> in the game's own files before the port is built
(PROMPT_setup.md). This prints them, one `<function address>\tgame_<name>` per line; it writes nothing. setjmp and longjmp are
left out: they save the host's own registers and stay the host's (native_build.py keeps the game's definition local).
"""
import os as _tp_os, sys as _tp_sys  # noqa: E401  every tools folder on the import path (tools/toolpath.py)
_tp_sys.path.insert(0, _tp_os.path.normpath(_tp_os.path.join(_tp_os.path.dirname(_tp_os.path.abspath(__file__)), '..')))
import toolpath  # noqa: E402,F401
import sys

import native_build as nb

def rename_map(fns, libc_names):
    """[(address, game_<name>)] by address, for the functions of fns ({name: address}) named like a host library function"""
    renames, _ = nb.libc_names_of_game({n: ['functions.txt'] for n in fns}, libc_names)
    return sorted((fns[n], g) for n, g in renames.items())


def map_text(pairs):
    return ''.join('%08x\t%s\n' % (a, g) for a, g in pairs)


def main():
    pairs = rename_map(nb.read_functions(), nb.host_libc())
    if not pairs:
        print('libc_names: no game function is named like a host C library function; nothing to rename')
        return 0
    print('libc_names: %d game functions named like a host C library function' % len(pairs))
    sys.stdout.write(map_text(pairs))
    return 0


if __name__ == '__main__':
    sys.exit(main())
