#!/usr/bin/env python3
"""Fetch the Hitachi programs a Dreamcast decomp builds with from decomp.me's compiler archive, so no Katana SDK is needed.

    get_compilers.py <folder> [<decomp>]

Puts shc, asmsh, lnk, elf2bin and the optimizer (optlnksh, optsh) in <folder>/bin. With <decomp>, writes SDK_PATH="<folder>" into its .env, unless it names one already.
Each archive is checked against its SHA-256. If a download or a check fails, use your own Katana SDK R10.1 instead: put its path in
the .env as SDK_PATH. The programs are Hitachi's: keep them on your own machine. Standard library only.
"""
import hashlib
import io
import os
import sys
import tarfile
import urllib.request

URL = 'https://github.com/decompme/compilers/releases/download/compilers/'
# archive, its SHA-256, the members taken (None: every file of bin/)
ARCHIVES = (
    ('shc-v5.1r11.tar.gz', '5fda932494434e31dd8b50754ba7b76c4bd1fb32a0e7c595b2f0d67ecaa5de39', None),
    ('shc-v5.1r13.tar.gz', '0da9982adc576171d93ceeeedff15c946fc570b0473e39b388e18d9e4ee1427a',
     {'bin/LNK.EXE': 'lnk.exe', 'bin/elf2bin.exe': 'elf2bin.exe', 'bin/optlnksh.exe': 'OPTLNKSH.EXE', 'bin/optsh.exe': 'OPTSH.EXE'}),
)


def fetch(name, digest):
    with urllib.request.urlopen(URL + name, timeout=60) as response:
        data = response.read()
    got = hashlib.sha256(data).hexdigest()
    if got != digest:
        raise ValueError('%s has SHA-256 %s, expected %s' % (name, got, digest))
    return data


def main(argv):
    if not 2 <= len(argv) <= 3:
        sys.exit(__doc__)
    folder = os.path.abspath(argv[1])
    out = os.path.join(folder, 'bin')
    try:
        archives = [(fetch(name, digest), members) for name, digest, members in ARCHIVES]
    except (OSError, ValueError) as error:
        sys.exit('[ERROR] %s\nUse your own Katana SDK R10.1 instead: put SDK_PATH="/path/to/it" in the decomp\'s .env.' % error)
    os.makedirs(out, exist_ok=True)
    for data, members in archives:
        with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as tar:
            for member in tar.getmembers():
                target = os.path.basename(member.name) if members is None else members.get(member.name)
                if member.isfile() and target and (members is not None or os.path.dirname(member.name) == 'bin'):
                    with open(os.path.join(out, target), 'wb') as f:
                        f.write(tar.extractfile(member).read())
    print('compilers in %s' % out)
    if len(argv) == 3:
        env = os.path.join(argv[2], '.env')
        text = open(env).read() if os.path.exists(env) else ''
        if any(line.startswith('SDK_PATH=') for line in text.splitlines()):
            print('%s already names an SDK_PATH: left as it is' % env)
        else:
            with open(env, 'a') as f:
                f.write(('' if not text or text.endswith('\n') else '\n') + 'SDK_PATH="%s"\n' % folder)
            print('SDK_PATH written to %s' % env)


if __name__ == '__main__':
    main(sys.argv)
