# SPDX-License-Identifier: MIT
"""Feed all four human-editable floors to Blender via an intermediate JSON scene.
Run python3 art/layout.py build/layout, then see art/house.py. No ROM required.
"""
from pathlib import Path
import sys
import json
import math

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path('engine/tools').resolve()))
import sweep
import furniture
import textures
import walltex
import proptex
import patina
import props

out = Path(sys.argv[1])
out.mkdir(exist_ok=True, parents=True)
models = furniture.build_all()
catalog = {}
levels = []
palette = {}


def surface(family, name):
    if name == 255:
        return 'dynamic'
    key = family + '_' + name.replace(':', '-')
    if key not in palette:
        if family == 'wall':
            walltex.ensure(name)
            rgb = patina.wall(name, walltex.TEXTURES[name]())
        elif family == 'floor':
            rgb = patina.flat(name, textures.TEXTURES[name]())
        else:
            rgb = patina.textile(name, proptex.TEXTURES[name]())
        img = Image.fromarray(np.round(rgb.clip(0, 1)*255).astype('uint8'))
        img.save(out / (key + '.png'))
        palette[key] = True
    return key


for lv in range(4):
    level, void = sweep.parsed(lv)
    floor = dict(name=level.mod.NAME, planes=[], objects=[], items=[])
    levels.append(floor)
    for y in range(level.H):
        for x in range(level.W):
            if level.cell[y][x] in void or level.cell[y][x] == ' ':
                continue
            name = level.materials[level.cellmat[y,x]][0]
            floor['planes'].append((surface('floor', name),
                [(x,-y,0),(x,-y-1,0),(x+1,-y-1,0),(x+1,-y,0)],
                [(0,1),(0,0),(1,0),(1,1)]))
    for x,y,o in level.edge_info:
        edge = level.edge_types[level.edges[y,x,'WN'.index(o)]]
        u,v = (0,1) if o == 'W' else (1,0)
        for side in (0,1):
            xx, yy = x-(1-side)*v, y-(1-side)*u
            if not (0 <= xx < level.W and 0 <= yy < level.H and level.cell[yy][xx] != ' '):
                continue
            tex = surface('wall',edge[side])
            # Render both wall finishes, with one shared opening in the middle.
            d = (side-.5)/512
            def strip(a,b,z):
                def pt(t,h):
                    return (x+t*u+d*v,-y-t*v-d*u,h)
                if (o == 'W') == bool(side):
                    a,b = b,a
                floor['planes'].append((tex, [pt(a,z),pt(b,z),pt(b,2),pt(a,2)],
                                      [(a,z/2),(b,z/2),(b,1),(a,1)]))
            if edge[4] == 1:
                strip(0,1,0)
            else:
                jamb = edge[6]/64
                strip(0,jamb,0)
                strip(jamb,1-jamb,edge[7]/32)
                strip(1-jamb,1,0)
    for i,p in enumerate(level.props):
        key = p['model']
        m = models[key]
        if not m.faces:
            continue
        if key not in catalog:
            catalog[key] = [(surface('prop',f['tex']),
                [(m.verts[j][0]/256,-m.verts[j][1]/256,m.verts[j][2]/256) for j in f['v']],
                [(a/64,1-b/64) for a,b in f['uv']]) for f in m.faces if f.get('cut') != 2]
        floor['objects'].append((i,key,(round(p['x']*256)/256,-round(p['y']*256)/256,
                                       p.get('z',0)/256),-p.get('angle',0)*math.tau/256))
    for i,t in enumerate(level.things):
        sp = props.PROPS[t['type']]
        mid = (int(256*t['x'])/256,-int(256*t['y'])/256,t.get('z',0))
        floor['items'].append((i,t['type'], mid, t.get('_on',0)-1, sp['wh']*.75))
(out/'house.json').write_text(json.dumps(dict(models=catalog, levels=levels)))
print(len(catalog),'shared meshes',len(palette),'surface maps')
