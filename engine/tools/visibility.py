# SPDX-License-Identifier: MIT
"""Conservative visibility from entire cells to static models.
Only an uninterrupted strip of fixed masonry can reject a model.
Doors, arches, moving actors and breakable scenery cannot be blockers.
"""
import math


def lists(L, models):
    solids = {k for k, v in L.edge_info.items() if v == 'wall'}
    def blocked(x, y, u, v, r, axis):
        # At each intervening gridline bound all rays between both boxes.
        # Extend each endpoint slightly for fixed-point and projection error.
        for line in range(math.floor(min(x+1.03,u+r))+1, math.ceil(max(x-.03,u-r))):
            if not (x+1.03 < line < u-r or u+r < line < x-.03):
                continue
            t = [(line-a)/(b-a) for a in (x-.03,x+1.03) for b in (u-r,u+r)]
            lo = min(y-.03 + k*(v-r-y+.03) for k in t)
            hi = max(y+1.03 + k*(v+r-y-1.03) for k in t)
            if all(((line,j,'W') if axis==0 else (j,line,'N')) in solids
                   for j in range(math.floor(lo-.02),math.ceil(hi+.02))):
                return True
        return False
    boxes = []
    for p in L.props:
        m = models[p['model']]
        far = models.get(getattr(m,'far',None),m)
        boxes.append((p['x'],p['y'],max(m.radius(), far.radius()) + .1))
    offsets = []
    data = bytearray([len(boxes), *range(len(boxes))])
    known = {bytes(data): 0}
    for y in range(32):
        for x in range(32):
            if L.cell[y][x] == ' ':
                offsets.append(0)
                continue
            visible = [i for i,(u,v,r) in enumerate(boxes)
                       if not blocked(x,y,u,v,r,0) and not blocked(y,x,v,u,r,1)]
            key = bytes([len(visible), *visible])
            if key not in known:
                known[key] = len(data)
                data.extend(key)
            offsets.append(known[key])
    assert len(data) <= 65535
    return offsets, bytes(data)
