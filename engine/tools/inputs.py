# SPDX-License-Identifier: MIT
"""Write a stable build input fingerprint only when source bytes change."""
import hashlib
import sys
from pathlib import Path
import numpy, PIL, scipy

game, dest = map(Path,sys.argv[1:])
digest = hashlib.sha256()
digest.update(repr((str(game.resolve()),sys.version,numpy.__version__,PIL.__version__,scipy.__version__)).encode())
for root,pattern in [(game/'content','*.py'),(game/'assets','*'),(Path('engine/tools'),'*.py'),(Path('engine/src'),'limits.h')]:
    for path in sorted(root.rglob(pattern)):
        if not path.is_file() or '__pycache__' in path.parts:
            continue
        digest.update(str(path).encode() + b'\0' + hashlib.sha256(path.read_bytes()).digest())
dest.parent.mkdir(parents=True,exist_ok=True)
stamp=digest.hexdigest()
# A missing blob must invalidate a warm build even if data.s still
# names it. The names are emitted as quoted .incbin directives.
assembly = dest.parent / 'data.s'
missing = assembly.exists() and any(not Path(line.split('"')[1]).is_file()
    for line in assembly.read_text().splitlines() if line.strip().startswith('.incbin "'))
if missing or not dest.exists() or dest.read_text()!=stamp:
    dest.write_text(stamp)
