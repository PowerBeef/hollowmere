# SPDX-License-Identifier: MIT
"""Bundle the showcase with its local media for offline viewing."""
import argparse
from base64 import b64encode
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
TYPES = {'.gif': 'image/gif', '.png': 'image/png', '.mp3': 'audio/mpeg',
         '.mp4': 'video/mp4'}


def embed(match):
    path = ROOT / match[1]
    encoded = b64encode(path.read_bytes()).decode('ascii')
    return f'"data:{TYPES[path.suffix]};base64,{encoded}"'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='new HTML file')
    output = parser.parse_args().output
    page = (ROOT / 'index.html').read_text(encoding='utf-8')
    result = re.sub(r'"(media/[\w./-]+)"', embed, page)
    if '"media/' in result:
        parser.error('unresolved media in index.html')
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x', encoding='utf-8') as f:
        f.write(result)


if __name__ == '__main__':
    main()
