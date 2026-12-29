#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""The extra files of a release (a film, a soundtrack): releasefiles.py VERSION OUTDIR
Reads docs/releases/VERSION.files, puts each file into OUTDIR under the name
the release gives it and prints the names, one a line. No such list, no extra
files. A line of the list is a name and where the file comes from:

  Preview.mp4    docs/v3.1.0/media/trailer.mp4       a file of the repository
  Showcase.html  docs/v3.1.0/pack.py                 a script, run with the new file's path: it must make it
  Trailer.mp4    https://...  <sha256>               a download, checked against its hash

Films and music belong in the last kind: in git they stay in every clone for
good. Put them anywhere with a public address (the files of a pre-release, an
attachment of an issue) and list that.

  releasefiles.py --check      reads every list, and collects the files of a
                               made-up version from one of its own"""
import glob
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import paths

LISTS = os.path.join(paths.ROOT, 'docs', 'releases')
TAKEN = {'Hollowmere.gba', 'SHA256SUMS.txt'}        # (release.yml's own)


class ListError(Exception):
    pass


def read(path):
    """[(name, source, sha256 or None)]"""
    out = []
    with open(path, encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            p = line.split('#', 1)[0].split()
            if not p:
                continue
            where = f"{os.path.basename(path)}:{i}"
            if len(p) not in (2, 3):
                raise ListError(f"{where}: a line is a name, a source and, for a download, its sha256")
            name, source, sha = (p + [None])[:3]
            if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', name) or name in TAKEN or name in [n for n, _, _ in out]:
                raise ListError(f"{where}: '{name}' cannot be a file's name here (letters, digits, dots and dashes, each name once)")
            if source.startswith('https://'):
                if not sha or not re.fullmatch('[0-9a-f]{64}', sha):
                    raise ListError(f"{where}: a download needs its sha256")
            elif sha or '://' in source:
                raise ListError(f"{where}: a source is a file or a script of the repository, or an https:// address with its sha256")
            else:
                full = os.path.realpath(os.path.join(paths.ROOT, source))
                if not full.startswith(os.path.realpath(paths.ROOT) + os.sep) or not os.path.isfile(full):
                    raise ListError(f"{where}: no file {source} in the repository")
            out.append((name, source, sha))
    return out


def collect(version, out, root=LISTS):
    path = os.path.join(root, version + '.files')
    files = read(path) if os.path.exists(path) else []
    os.makedirs(out, exist_ok=True)
    for name, source, sha in files:
        to = os.path.join(os.path.abspath(out), name)
        if sha:
            with urllib.request.urlopen(source, timeout=300) as r, open(to, 'wb') as f:
                shutil.copyfileobj(r, f)
            with open(to, 'rb') as f:
                got = hashlib.file_digest(f, 'sha256').hexdigest()
            if got != sha:
                os.remove(to)
                raise ListError(f"{name}: {source} has the sha256 {got}, not {sha}")
        elif source.endswith('.py'):
            subprocess.run([sys.executable, os.path.join(paths.ROOT, source), to], cwd=paths.ROOT, check=True, stdout=sys.stderr)
        else:
            shutil.copyfile(os.path.join(paths.ROOT, source), to)
        if not os.path.isfile(to) or not os.path.getsize(to):
            raise ListError(f"{name}: {source} made no file")
    return [n for n, _, _ in files]


def trial():
    """A version that does not exist gets the files of its own list and no others; bad lists are refused."""
    with tempfile.TemporaryDirectory() as d:
        script = os.path.join(paths.ROOT, 'build', 'trial_pack.py')
        os.makedirs(os.path.dirname(script), exist_ok=True)
        with open(script, 'w') as f:
            f.write("import sys\nopen(sys.argv[1], 'w').write('packed')\n")
        try:
            with open(os.path.join(d, 'v0.0.1.files'), 'w') as f:
                f.write("# a comment\nNotes.md  docs/TOOLS.md\nPacked.html  build/trial_pack.py   # made\n")
            got = collect('v0.0.1', os.path.join(d, 'out'), d)
            if got != ['Notes.md', 'Packed.html'] or sorted(os.listdir(os.path.join(d, 'out'))) != got or collect('v0.0.2', os.path.join(d, 'none'), d):
                raise ListError(f"the made-up version got {got}")
        finally:
            os.remove(script)
        for bad in ("Only-a-name", "a/b.mp4 docs/TOOLS.md", "Hollowmere.gba docs/TOOLS.md", "x.md docs/nowhere.md", "x.md ../x", "x.mp4 https://example.com/x.mp4",
                    "x.mp4 http://example.com/x.mp4 " + '0' * 64, "x.md docs/TOOLS.md\nx.md docs/ENGINE.md"):
            with open(os.path.join(d, 'bad.files'), 'w') as f:
                f.write(bad + '\n')
            try:
                read(os.path.join(d, 'bad.files'))
            except ListError:
                continue
            raise ListError(f"a bad list was accepted: {bad!r}")


def main():
    try:
        if sys.argv[1:] == ['--check']:
            lists = sorted(glob.glob(os.path.join(LISTS, '*.files')))
            for path in lists:
                if not os.path.exists(path[:-6] + '.md'):
                    raise ListError(f"{os.path.basename(path)}: there are no release notes of that version beside it")
                print(f"  {os.path.basename(path)}: {len(read(path))} files")
            trial()
            print(f"release files: OK ({len(lists)} lists, and a made-up version's)")
            return
        if len(sys.argv) != 3:
            sys.exit(__doc__)
        for name in collect(sys.argv[1], sys.argv[2]):
            print(name)
    except (ListError, OSError, subprocess.CalledProcessError) as e:
        sys.exit(f"releasefiles.py: {e}")


if __name__ == '__main__':
    main()
