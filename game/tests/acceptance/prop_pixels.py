# SPDX-License-Identifier: MIT
"""Test an object's presence using the actual GBA rasterizer, one mesh or sprite at a time."""
import csv
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

from details import h, hm, items, open_for_items, survey


def pixels(path):
    with Image.open(path) as shot:
        return np.asarray(shot)[18:134].copy()


def floor(lv):
    setup = h.boot() + hm.dismiss() + (h.load_level(lv) if lv else [])
    setup += ['run 640'] + hm.dismiss(42) + open_for_items(lv) + hm.HUD_OFF + h.FULL_DETAIL
    setup += ['run 24', 'poke32 {g_dbgFreeze} 4000', 'run 45']
    poses = list(survey(lv)) + list(items(lv))
    script = setup.copy()
    for _,name,x,y,a in poses:
        i = int(name.split('_')[1])
        if name.startswith('p'):
            flags = f'{{g_props+{i*hm.PROP_SIZE+hm.PROP_FLAGS}}}'
            hidden = hm.PIF_HIDDEN
        else:
            flags = f'{{g_things+{i*hm.THING_SIZE+hm.THING_FLAGS}}}'
            hidden = hm.THF_HIDDEN
        script += h.teleport(x,y,a,settle=30)
        script += ['expect32 {g_debugCmd} == 0', f'expect8 {{g_state+4}} == {lv}',
                   'expect8 {g_gameSignal} == 0', f'expect8 {flags} == 0',
                   f'shot {out}/{name}.ppm', f'poke8 {flags} {hidden}',
                   'run 24', f'shot {out}/{name}-hidden.ppm',
                   f'poke8 {flags} 0','run 24', f'shot {out}/{name}-again.ppm']
    h.run(script,str(out),f'prop{lv}',timeout=1200)
    rows = []
    for _,name,x,y,a in poses:
        on, off, again = [pixels(out/f'{name}{suffix}.ppm') for suffix in ('','-hidden','-again')]
        noise = np.any(on != again,axis=2)
        delta = np.any(on != off,axis=2) & ~noise
        rows.append([name, round(x,3),round(y,3),round(a,2), int(delta.sum()),int(noise.sum())])
    return rows


if __name__ == '__main__':
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True,exist_ok=True)
    h.symbols()
    with ThreadPoolExecutor(4) as pool:
        rows = [r for batch in pool.map(floor, range(4)) for r in batch]
    with (out/'objects.csv').open('w') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['id','x','y','degrees','visible_pixels','unstable_pixels'])
        writer.writerows(rows)
    bad = [r for r in rows if r[-2] < 8 or r[-1]]
    print(len(rows),'tested,',len(bad),'with insufficient visible area or unstable frames')
    for row in bad:
        print(*row)
    if bad:
        sys.exit(1)
