# SPDX-License-Identifier: MIT
"""Validate two rooms.py film captures. Write one row per matching pose."""
import csv
from pathlib import Path
import re
import sys


details = sys.argv[3:] == ['details']
expected = 7 if details else 13


def captures(root):
    root = Path(root)
    for i in range(90 * expected):
        assert (root/f'{i:04d}.ppm').stat().st_size == 115215, (root, i)
    for lv in range(4):
        parts = re.split(r'(?m)^([a-z]+)\n', (root/f'chapter{lv}.out').read_text())
        for scene, text in zip(parts[1::2], parts[2::2]):
            fields = [int(x) for x in re.findall(r'(?m)^0x\w+ = (\d+)', text)]
            assert len(fields) == 93 and (root/f'{scene}.wav').stat().st_size > 44
            flips = list(dict.fromkeys(fields[3:]))
            assert len(flips) > 1 and flips == sorted(flips)
            rate = 16777216 / 280896 * (len(flips)-1) / (flips[-1]-flips[0])
            yield [lv+1, scene, *fields[:3]], round(rate, 2)


writer = csv.writer(sys.stdout, lineterminator='\n')
old_label, new_label = ('v2.1_fps','v2.1.1_fps') if details else ('v2.0_fps','v2.1_fps')
writer.writerow(['chapter','scene','x_q16','y_q16','heading',old_label,new_label])
count = 0
for (a,old), (b,new) in zip(captures(sys.argv[1]), captures(sys.argv[2]), strict=True):
    assert a == b, (a,b)
    writer.writerow([*a,old,new])
    count += 1
assert count == expected
