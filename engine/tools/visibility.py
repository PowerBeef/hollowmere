# SPDX-License-Identifier: MIT
"""Conservative visibility from entire cells to static models.
Only an uninterrupted strip of fixed masonry can reject a model.
Doors, arches, moving actors and breakable scenery cannot be blockers.
"""
import math


def bounds(p, models):
    """(x0, x1, y0, y1): what a model covers of the floor where it stands, its far version included."""
    m = models[p['model']]
    a = (int(p.get('angle', 0)) & 255) * math.pi / 128
    co, so = math.cos(a), math.sin(a)
    V = [(x * co - y * so, x * so + y * co) for k in (m, models.get(getattr(m, 'far', None))) if k for x, y, _ in k.verts] or [(0, 0)]          # (a hiding place has no model)
    X, Y = [p['x'] + x / 256 for x, _ in V], [p['y'] + y / 256 for _, y in V]
    return min(X), max(X), min(Y), max(Y)


def lists(L, models):
    solids = {k for k, v in L.edge_info.items() if v == 'wall'}
    def blocked(x, y, u0, u1, v0, v1, axis):
        # At each intervening gridline bound all rays between both boxes.
        # Extend each endpoint slightly for fixed-point and projection error.
        # (Across the line the model's own is taken in by as much: most stand
        # with their backs against the wall that hides them, on the line.)
        for line in range(math.floor(min(x+1.03,u0))+1, math.ceil(max(x-.03,u1))+1):
            if not (x+1.03 < line < u0+.03 or u1-.03 < line < x-.03):
                continue
            t = [min(max((line-a)/(b-a),0),1) for a in (x-.03,x+1.03) for b in (u0,u1)]
            lo = min(y-.03 + k*(v0-.05-y+.03) for k in t)
            hi = max(y+1.03 + k*(v1+.05-y-1.03) for k in t)
            if all(((line,j,'W') if axis==0 else (j,line,'N')) in solids
                   for j in range(math.floor(lo-.02),math.ceil(hi+.02))):
                return True
        return False
    boxes = [bounds(p, models) for p in L.props]
    offsets = []
    data = bytearray([len(boxes), *range(len(boxes))])
    known = {bytes(data): 0}
    for y in range(32):
        for x in range(32):
            if L.cell[y][x] == ' ':
                offsets.append(0)
                continue
            visible = [i for i,(u0,u1,v0,v1) in enumerate(boxes)
                       if not blocked(x,y,u0,u1,v0,v1,0) and not blocked(y,x,v0,v1,u0,u1,1)]
            key = bytes([len(visible), *visible])
            if key not in known:
                known[key] = len(data)
                data.extend(key)
            offsets.append(known[key])
    assert len(data) <= 65535
    return offsets, bytes(data)
