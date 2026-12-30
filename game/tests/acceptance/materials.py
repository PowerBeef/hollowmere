# SPDX-License-Identifier: MIT
"""Material placement checks for both the source geometry and the built cartridge."""
from pathlib import Path
import sys

import numpy as np
from PIL import Image

from details import h, hm, sweep
import furniture
import patina
import walltex


def model_checks():
    models = furniture.build_all()
    count = 0
    for name, mesh in models.items():
        for i, face in enumerate(mesh.faces):
            # Quantizing to 1/256 tile must not collapse either triangle.
            vertices = np.array([mesh.verts[j] for j in face['v']])
            area = np.cross(vertices[1:-1]-vertices[0], vertices[2:]-vertices[0])
            assert np.all(area.any(axis=1)), (name, i)
            assert len(face['uv']) == len(vertices)
            assert all(0 <= u <= 255 for pair in face['uv'] for u in pair), (name, i)
            count += 1
    # A baked picture must not be squeezed: a texel no more than two and a
    # half times as long one way as the other, on every face big enough to tell.
    worst = (0, '')
    for name, mesh in models.items():
        for i, face in enumerate(mesh.faces):
            if len(face['v']) != 4 or not face['flags'] & 1 or face['tex'] == 255 or face.get('cut') == 2:
                continue
            a, b, c, d = (np.array(mesh.verts[j], float) for j in face['v'])
            (u0, v0), (u1, _), _, (_, v1) = face['uv']
            w, hh = np.hypot(*(b - a)[:2]), max(d[2] - a[2], c[2] - b[2])
            if abs(u1 - u0) < 12 or abs(v1 - v0) < 12:
                continue
            ratio = (w / abs(u1 - u0)) / (hh / abs(v1 - v0))
            worst = max(worst, (max(ratio, 1 / ratio), name))
    assert worst[0] < 2.5, worst
    print(len(models), 'models,', count, 'faces, texels at most', round(worst[0], 2), 'to 1', worst[1])


def windows():
    installed = {}
    for level in range(4):
        room, _ = sweep.parsed(level)
        for i, edge in enumerate(room.edge_types[1:], 1):
            for name in edge[:2]:
                if name.startswith('window:') and name != 'window:chapel_wall':
                    installed[name] = installed.get(name, 0) + int((room.edges == i).sum())
    fabric, _, _ = patina.curtain_masks()
    assert installed and fabric[88:94, 6:14].all() and fabric[88:94, 50:58].all()
    for name in installed:
        wall = name.split(':')[1]
        img = walltex.make_window(wall)
        # Wall decoration must not reach the foreground, including attic
        # plank seams at the hem. Lighting may vary, hue must not.
        lit = patina.wall(name, img)
        cross = np.cross(img[fabric], lit[fabric])
        assert np.max(abs(cross)) < 1e-6, name
        red, green, blue = lit[88:94][fabric[88:94]].T
        velvet = (red > 2*green) & (red > 2*blue)
        teal = (green > 1.2*red) & (blue > 1.2*red)
        assert velvet.all() or teal.all(), name
        # These are the actual indexed, column-major levels before the
        # paired-column copies. Reserved moonlight codes must stay off cloth.
        with Path('gen/bin/wt_window_' + wall + '.bin').open('rb') as f:
            for width in (64, 32, 16, 8):
                height = width * 2
                q = np.fromfile(f, np.uint8, width*height).reshape(width, height).T
                coverage = fabric.reshape(height,128//height,width,64//width).any(axis=(1,3))
                glass = (q >= 226) & (q < 230)
                assert glass.any() and not (glass & coverage).any(), (name, width)
    print(sum(installed.values()), 'curtained windows,', len(installed), 'materials, four mip levels')


def doors():
    """Changing the surrounding wall must not repaint a door or its jambs."""
    names = {s for lv in range(4) for edge in sweep.parsed(lv)[0].edge_types[1:]
             for s in edge[:4] if isinstance(s, str) and s.startswith('dclosed:')}
    reference = {}
    for name in sorted(names):
        _, material, leaf, hinge = name.split(':')
        panel, lintel = (4,48) if hinge == 'D' else (13,45)
        top = 128 - 2*lintel
        # Include the wood trim. At coarse mips keep only complete blocks
        # inside the joinery, since boundary blocks also sample wallpaper.
        with Path('gen/bin/wt_' + name.replace(':', '_') + '.bin').open('rb') as f:
            for block in (1, 2, 4, 8):
                h, w = 128//block, 64//block
                q = np.fromfile(f, np.uint8, w*h).reshape(w, h).T
                x0 = (panel-4 + block-1)//block
                y0 = (top-4 + block-1)//block
                pixels = q[y0:, x0:w-x0]
                key = (leaf, hinge, block)
                ref = reference.setdefault(key, pixels)
                assert np.array_equal(ref, pixels), (material, key, 'wall tint on door')
    # In the ground-floor corridor there must be no sudden colour break
    # between two successive strips of wallpaper above the oak chair rail.
    stripe = patina.wall('paper_stripe', walltex.paper_stripe())
    above = stripe[75:81].mean(axis=(0,1))
    below = stripe[81:87].mean(axis=(0,1))
    assert np.max(abs(above - below)) < .04, (above, below)
    r, g, b = stripe[91:120].mean(axis=(0,1))
    assert r > 1.25*g and g > 1.25*b, (r,g,b)
    assert 'dclosed:paper_stripe:leaf_panel:L' in names and 'dclosed:paper_stripe:leaf_panel:R' in names
    print(len(names), 'closed-door textures checked at four mip levels, continuous paper and oak')


def screen(out):
    out.mkdir(parents=True, exist_ok=True)
    script = h.boot() + hm.dismiss() + ['run 850'] + hm.dismiss(26) + hm.HUD_OFF
    script += ['run 24', 'poke32 {g_dbgFreeze} 4000', 'run 24']
    shots = []
    for q, params in sweep.DETAIL.items():
        script += sweep.knobs(q)
        script += [f'poke32 {{g_halfDist}} {params[4]<<4}', 'run 1'] * 8
        for x in (5.06, 5.19, 5.55):
            shot = out/f'clock-{q}-{x}.ppm'
            script += h.teleport(x, 6.5, 180, settle=36)
            script += ['expect32 {g_debugCmd} == 0', f'shot {shot}']
            shots.append(shot)
    h.run(script, str(out), 'clock')
    for shot in shots:
        with Image.open(shot) as im:
            # Exclude the brass pendulum below the dial.
            r, g, b = np.asarray(im)[28:96,80:160].transpose(2,0,1)
            cream = (r > 175) & (g > 160) & (b > 95)
            # (rows and columns with more of it than the brass's highlights have)
            y, x = np.nonzero(cream & (cream.sum(1, keepdims=True) > 6) & (cream.sum(0, keepdims=True) > 6))
        assert len(x) > 300, shot
        w, height = np.ptp(x)+1, np.ptp(y)+1
        assert abs(w-height) <= 3, (shot, w, height)        # (the hands lie across the edge of its cream)
        assert abs((x.max()+x.min())/2-40) <= 4, shot
        print(shot.name, w, 'by', height)


if __name__ == '__main__':
    model_checks()
    windows()
    doors()
    screen(Path(sys.argv[1]).resolve())
