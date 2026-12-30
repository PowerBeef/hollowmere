# SPDX-License-Identifier: MIT
"""Check installed models in cartridge coordinates, independently of the camera."""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path('engine/tools').resolve()))
import sweep
import furniture

models = furniture.build_all()
# the lamps, the arches and the ward's curtains, near and far
OVERHEAD = {n for k in ('cage', 'pendant', 'electrolier', 'fanlight', 'chapel_rib', 'underpass', 'tie_beam', 'screen')
            for n in (k, k + '_far') if n in models}


def bounds(p, name):
    """Round only the origin. Mesh vertices already have eight fraction bits."""
    a = p.get('angle', 0) * math.tau / 256
    c, s = math.cos(a), math.sin(a)
    xx, yy = round(256*p['x']), round(256*p['y'])
    vertices = [(xx + x*c - y*s, yy + y*c + x*s, p.get('z', 0) + z)
                for x, y, z in models[name].verts]
    return [(min(axis), max(axis)) for axis in zip(*vertices)]


def variants(name):
    yield name
    if getattr(models[name], 'far', None):
        yield models[name].far


def blocked(level, x, low, high):
    # Map edges face west even when authored as the east side of the nave.
    return any(a == x and side == 'W' and b*256 < high and (b+1)*256 > low
               for a, b, side in level.mod.P.edges)


def check():
    anchored, installed, tested = [], [], set()
    for lv in range(4):
        level, _ = sweep.parsed(lv)
        fixed = [t for t in level.things if t.get('z', 0) > 0]
        for t in fixed:
            assert t.get('_on') and level.props[t['_on']-1]['model'] == t['rest'], t
        anchored.append(len(fixed))
        boxes = [(i, n, bounds(q, n)) for i, q in enumerate(level.props)
                 for n in variants(q['model'])]
        installed.append(sum(p['model'] in OVERHEAD for p in level.props))
        for i, name, box in boxes:
            if name not in OVERHEAD:
                continue
            tested.add(name)
            (x0, x1), (y0, y1), (z0, z1) = box
            assert 0 <= z0 < z1 <= 512 and 0 <= x0 <= x1 < 256*level.W
            assert 0 <= y0 <= y1 < 256*level.H
            cells = {level.cell[y][x] for y in range(int(y0//256), int(y1//256)+1)
                     for x in range(int(x0//256), int(x1//256)+1)}
            assert len(cells) == 1 and ' ' not in cells, (lv, name, cells)
            for j, other, obox in boxes:
                if i == j or not obox:
                    continue
                # Conservative axis-aligned test, including furniture at either LOD.
                assert any(b < c or d < a for (a,b), (c,d) in zip(box, obox)), (lv, i, name, j, other)
            if name.startswith(('underpass', 'chapel_rib', 'tie_beam')):
                walls = (round(x0/256), round(x1/256))
                for edge in walls:
                    assert not blocked(level, edge, y0, y1), (lv, name, edge, y0, y1)
            if name.startswith('chapel_rib'):
                assert 9*256 <= x0 <= 9*256+3 and 13*256-3 <= x1 <= 13*256
                assert 3*256+32 <= y0 < y1 <= 4*256-32
                assert not any(y == 3 and (x, side) in [(9,'W'), (12,'E')]
                               for x, y, side, _ in level.mod.DECOR)
                # Negative control. The v2.0 beam used to enter the east window.
                assert level.mod.P.edges[13,2,'W'] == 'w'
                _, (old0, old1), _ = bounds(dict(level.props[i], y=2.9), name)
                assert blocked(level, 13, old0, old1)
    assert tested == OVERHEAD
    assert anchored == [9, 6, 9, 5] and installed == [6, 9, 10, 5]
    print(sum(anchored), 'mounted items,', sum(installed), 'fixtures,', len(tested),
          'mesh variants. Chapel arch clear, old placement rejected.')


if __name__ == '__main__':
    check()
