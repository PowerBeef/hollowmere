# SPDX-License-Identifier: MIT
"""Capture title and all chapter plates. No previous HUD or rain may remain."""
import os
from pathlib import Path
import struct
import sys

sys.path.insert(0, os.path.abspath('engine/tools'))
import paths
import harness as h

out = Path(sys.argv[1]).resolve()
out.mkdir(exist_ok=True, parents=True)
h.run(h.boot()[:3] + ['run 180', f'shot {out}/title.ppm'], str(out), 'title', rom=paths.RELEASE_ROM)
script = h.boot() + h.dismiss(48)
for lv in range(4):
    script += h.load_level(lv, frames=138)
    script += [f'shot {out}/plate{lv}.ppm', f'dump 0x07000000 1024 {out}/oam{lv}',
               'run 310', f'expect8 {{g_state+4}} == {lv}'] + h.dismiss(48)
h.run(script, str(out), 'plates')
frames = set()
for lv in range(4):
    blob = (out / f'oam{lv}').read_bytes()
    assert len(blob) == 1024
    assert all((a & 0x300) == 0x200 for a, in struct.iter_unpack('<H6x', blob)), lv
    frames.add((out / f'plate{lv}.ppm').read_bytes())
assert len(frames) == 4
print('All four chapter transitions hide all 128 hardware sprites')
