# SPDX-License-Identifier: MIT
"""Resolve tabletop props on the exact mesh coordinates used by the GBA."""
from math import cos, sin, tau
from limits import check


def inside(x, y, polygon):
    # A fan triangulation has shared edges. Accept a point on a shared edge.
    cross = [(b[0]-a[0])*(y-a[1]) - (b[1]-a[1])*(x-a[0])
             for a,b in zip(polygon, polygon[1:]+polygon[:1])]
    return min(cross) >= -1e-5 or max(cross) <= 1e-5


def attach(t, props, models, level):
    hits = set()
    for i, p in enumerate(props):
        if p['model'] != t['rest']:
            continue
        a = p.get('angle', 0)*tau/256
        dx = int(256*t['x']) - round(256*p['x'])
        dy = int(256*t['y']) - round(256*p['y'])
        x, y = dx*cos(a)+dy*sin(a), dy*cos(a)-dx*sin(a)
        m = models[p['model']]
        for face in m.faces:
            if face['n'] != (0, 0, 64):
                continue
            poly = [m.verts[v] for v in face['v']]
            z = poly[0][2] + p.get('z', 0)
            if abs(t['z']*256-z) <= 1.01 and inside(x, y, poly):
                hits.add((i+1, z))
    check(len(hits)==1, level, f"{t['type']} at {t['x']}, {t['y']} needs one {t['rest']} surface, got {hits}")
    t['_on'], z = hits.pop()
    t['z'] = z/256
