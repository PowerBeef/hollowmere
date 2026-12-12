# SPDX-License-Identifier: MIT
"""Summarize capture.py traces. Pass the old and new directories, in that order."""
import csv
from pathlib import Path
import re
import sys


def rates(folder):
    for level in range(4):
        text = Path(folder, f'take{level}.out').read_text()
        sections = re.split(r'(?m)^([a-z]+)\n', text)
        for name, data in zip(sections[1::2], sections[2::2]):
            raw = [int(x) for x in re.findall(r'(?m)^0x\w+ = (\d+)', data)]
            # Four initial state reads, then pairs of flip and actor index.
            stamps = list(dict.fromkeys(raw[4:-3:2]))
            assert len(stamps) > 1 and stamps == sorted(stamps)
            frames = len(stamps) - 1
            refreshes = stamps[-1] - stamps[0]
            yield name, raw[:4], frames, refreshes, round(16777216 / 280896 * frames / refreshes, 4)


out = csv.writer(sys.stdout, lineterminator='\n')
out.writerow(['take', 'x_q16', 'y_q16', 'angle', 'actor', 'old_frames', 'old_vblanks',
              'old_fps', 'preview_frames', 'preview_vblanks', 'preview_fps'])
for a, b in zip(rates(sys.argv[1]), rates(sys.argv[2]), strict=True):
    assert a[:2] == b[:2], (a, b, 'mismatched initial conditions')
    out.writerow([a[0], *a[1], *a[2:], *b[2:]])
