# SPDX-License-Identifier: MIT
"""Capture repeatable close views using the real renderer in mGBA."""
import math
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

sys.path.insert(0, os.path.abspath('engine/tools'))
import paths, harness as h, hm, sweep

DETAILS = [
    (0,'dial',5.19,6.5,180), (0,'examine',5.06,6.5,180),
    (0,'case',6.76,6.5,180), (0,'clock_left',5.67,5.72,152),
    (0,'clock_right',5.54,7.3,211), (0,'pendulum',6.01,6.5,180),
    (0,'study_clock',5.00,1.15,343), (0,'library',1.37,2.88,197),
    (0,'drapes',1.94,5.55,180), (0,'oak',5.5,9.17,90),
    (0,'curtain',5.50,10.02,90), (0,'hall',6.30,10.20,285),
    (0,'piano',1.98,9.0,0), (0,'stove',10.64,1.94,258),
    (0,'kitchen',11.5,2.35,270), (0,'dessert',11.44,9.6,270),
    (0,'mirror',9.66,6.68,270), (0,'red',12.55,6.52,0),
    (0,'warm',12.92,8.1,20), (0,'front',11.6,8.68,89),
    (1,'rack',2.02,1.88,270), (1,'engine',11.43,7.91,270),
    (1,'vault',7.52,2.64,90), (1,'boiler',11.51,3.29,270),
    (2,'ward',4.50,3.6,270), (2,'beds',7.54,2.37,270),
    (2,'suite',11.50,7.91,90), (2,'landing',6.51,7.62,90),
    (2,'nursery',2.23,7.45,180), (2,'floral',1.97,1.94,270),
    (2,'closet',1.31,2.64,0), (2,'shelves',12.40,8.41,0),
    (3,'attic',2.07,2.5,270), (3,'lancet',10.92,2.04,10),
    (3,'altar',10.78,2.78,270), (3,'nave',10.98,8.31,270),
]


# The corner chest is below the eye line, the cistern hides a second
# barrel, and ceiling fixtures in small rooms require a longer diagonal.
VANTAGES = {
    (0,42):(12.25,2.25), (0,51):(7.42,3.39),
    (2,49):(5.63,3.65), (2,50):(6.81,3.72),
    (3,23):(7.28,1.43), (3,35):(7.34,1.12), (3,36):(2.26,5.52),
}


def survey(lv):
    """Choose an in-room inspection viewpoint for every placed mesh."""
    level, void = sweep.parsed(lv)
    free = sweep.standable(lv)
    meshes = sweep.furniture.build_all()
    for i, p in enumerate(level.props):
        model = meshes[p['model']]
        if not model.verts:
            continue
        xs, ys, zs = zip(*model.verts)
        a = p['angle']*math.tau/256
        dx, dy = (min(xs)+max(xs))/512, (min(ys)+max(ys))/512
        cx = p['x'] + dx*math.cos(a) - dy*math.sin(a)
        cy = p['y'] + dy*math.cos(a) + dx*math.sin(a)
        if p['model'] in ('stairs_grand', 'stairs_balustrade'):
            cx,cy = p['x'],p['y']-.65
        ideal = min(3.85, max(1.65, max(zs)/84-1.6, 2.9-min(zs)/86,
                              (max(xs)-min(xs))/260))
        choices = []
        for yaw in range(0,360,15):
            ang = a + math.radians(yaw+90)
            for d in [ideal, ideal+.45, ideal-.45, ideal-.85, 1.25, .8]:
                x, y = cx+d*math.cos(ang), cy+d*math.sin(ang)
                if not free(x,y) or min(x,y,level.W-x,level.H-y) < .23:
                    continue
                def room(t):
                    cell = level.cell[int(cy+(y-cy)*t)][int(cx+(x-cx)*t)]
                    # The upstairs landing looks into the open stairwell.
                    return 'H' if cell in void else cell
                if len({room(j/24) for j in range(1,25)}) > 1:
                    continue
                score = abs(d-ideal) + min(yaw,360-yaw)/115
                choices.append((score,x,y,math.degrees(ang+math.pi)%360))
        if (lv,i) in VANTAGES:
            x,y = VANTAGES[lv,i]
            assert free(x,y), (lv,i,x,y)
            choices = [(0,x,y,math.degrees(math.atan2(cy-y,cx-x))%360)]
        if not choices:
            raise ValueError((lv,i,p))
        _,x,y,angle = min(choices)
        yield lv, f'p{lv}_{i:02}_{p["model"]}',x,y,angle


# Views between the dining chairs, over the stair threshold, past the
# laundry tub and through the two small bedrooms' doors respectively.
ITEM_VIEWS = {
    (0,3):(10.,8.56), (1,0):(8.28,4.12), (1,6):(3.47,8.13),
    (2,0):(12.23,3.59), (3,0):(5.29,4.65),
}


def open_for_items(lv):
    # Approach and use the linen room or maid's room door before freezing.
    approach = {2:(12.5,2.8,270), 3:(5.5,4.7,270)}
    if lv in approach:
        return h.teleport(*approach[lv], settle=32) + hm.act(58)
    return []


def items(lv):
    """Frame a pickup or decoration, keeping a clear line over its support."""
    level, _ = sweep.parsed(lv)
    free = sweep.standable(lv)
    for i, thing in enumerate(level.things):
        cx, cy = thing['x'], thing['y']
        ideal = 3.05 - 2.6 * thing.get('z', 0)
        cell = level.cell[int(cy)][int(cx)]
        choices = []
        for yaw in range(0, 360, 10):
            a = math.radians(yaw)
            for d in (ideal, ideal+.4, ideal-.32, ideal+.8, ideal-.6, 1.2, .8):
                x, y = cx - d*math.cos(a), cy - d*math.sin(a)
                if not free(x,y) or min(x,y,level.W-x,level.H-y) < .23:
                    continue
                ray = [(cx+(x-cx)*t/24,cy+(y-cy)*t/24) for t in range(1,25)]
                if any(level.cell[int(j)][int(k)] != cell for k,j in ray):
                    continue
                blocked = sum(not free(k,j) for k,j in ray[6:])
                choices.append((abs(d-ideal)+blocked*.15+abs(math.sin(a*2))*.1, x, y, yaw))
        if (lv,i) in ITEM_VIEWS:
            x, y = ITEM_VIEWS[lv,i]
            assert free(x,y), (lv,i,x,y)
            choices = [(0,x,y,math.degrees(math.atan2(cy-y,cx-x))%360)]
        if not choices:
            raise ValueError((lv,i,thing))
        _, x, y, yaw = min(choices)
        yield lv, f't{lv}_{i:02}_{thing["type"]}', x, y, yaw


def capture(lv):
    script = h.boot() + hm.dismiss() + (h.load_level(lv) if lv else []) + ['run 380'] + hm.dismiss(36)
    if '--all' in sys.argv:
        script += open_for_items(lv)
    script += hm.HUD_OFF + ['run 24', 'poke32 {g_dbgFreeze} 4000','run 24']
    poses = [r for r in DETAILS if r[0] == lv]
    if '--all' in sys.argv:
        poses.extend(survey(lv))
        poses.extend(items(lv))
    for _,name,x,y,a in poses:
        script += h.teleport(x,y,a,settle=48) + ['expect32 {g_debugCmd} == 0',
            f'expect8 {{g_state+4}} == {lv}', 'expect8 {g_gameSignal} == 0',
            f'echo {name}', 'peek32 {g_player}', 'peek32 {g_player+4}', 'peek16 {g_player+8}',
            f'shot {out}/{name}.ppm']
    sections = list(h.run(script,str(out),f'floor{lv}',timeout=1200).sections())
    assert len(sections) == len(poses)
    for n,vals in sections:
        print(n,*vals,flush=True)


if __name__ == '__main__':
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True,exist_ok=True)
    h.symbols()
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(capture,range(4)))
