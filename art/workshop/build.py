#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Builds Hollowmere's furniture in Blender and bakes it for the cartridge.

  pip install bpy                                  (Blender 5.3 as a Python module; Python 3.13)
  python3 art/workshop/build.py [NAME ...]         bake these pieces (default: all of them)
  python3 art/workshop/build.py --sheet OUT.png [NAME ...]   and show them: detailed, then as the game draws them
  python3 art/workshop/build.py --pairs OUT.png [NAME ...]   side by side: in detail above, as the game draws them below
  python3 art/workshop/build.py --blend            write art/Workshop.blend, every piece in detail and light

Each piece is a function in seating.py, tables.py, ... (kit.py says how they
work). What comes out is in game/assets/workshop: a PNG of textures per
piece and models.json, which game/content/furniture.py reads. The asset
build does not need Blender.
"""
import fcntl
import importlib
import json
import math
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE.parent.parent / 'game' / 'assets' / 'workshop'
FAMILIES = [f.stem for f in sorted(HERE.glob('[a-z]*.py')) if f.stem not in ('build', 'kit', 'bake', 'parts', 'catalogue')]


def pieces():
    from parts import PIECES
    for f in FAMILIES:
        importlib.import_module(f)
    return PIECES


def write(path, done, known):
    """Puts the new entries into models.json (another run may be writing the others)."""
    with open('/tmp/workshop.lock', 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        book = json.loads(path.read_text()) if path.exists() else {}
        book = {n: d for n, d in {**book, **done}.items() if n in known}
        path.write_text('{\n' + ',\n'.join(f"{json.dumps(k)}: {json.dumps(book[k], separators=(',', ':'))}" for k in sorted(book)) + '\n}\n')


def pairs(all_, names, path):
    """The README's picture: the pieces from the same side, in detail and light."""
    import bake
    import kit
    import numpy as np
    from PIL import Image
    W, H, gap, edge, back = 300, 250, 8, 14, (9, 19, 28)
    book = json.loads((OUT / 'models.json').read_text())
    sheet = Image.new('RGB', (2 * edge + len(names) * (W + gap) - gap, 2 * edge + 2 * H + gap), back)
    for i, name in enumerate(names):
        fn, opt = all_[name]
        kit.reset()
        p = kit.Piece(name, **opt)
        fn(p)
        V = np.array([v for f in p.faces for v in f['v']], float)
        lo, hi = V.min(0), V.max(0)
        mid, r = (lo + hi) / 2, np.linalg.norm(hi - lo) / 2
        tex, q = np.array(Image.open(OUT / f"{name}.png")), math.radians(58)
        for d in np.arange(max(2.3 * r, 1.6), 20, 0.1):         # (near enough to fill its frame at twice its size or more)
            at = (mid[0] + d * math.cos(q), mid[1] + d * math.sin(q))
            im = bake.view(book[name], tex, *at, mid=tuple(mid[:2]), size=(240, 400), back=(-1, -1, -1))
            there = (im >= 0).all(2)
            ys, xs = np.where(there)
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            k = min((W - 16) // (x1 - x0), (H - 16) // (y1 - y0))
            if k >= 2:
                break
        png = f"{bake.TMP}/{name}.png"
        bake.portrait(p, png, size=(2 * W, 2 * H), at=at, eye=1.0, room=1.2)
        a = Image.open(png).convert('RGBA').resize((W, H), Image.Resampling.LANCZOS)
        ground = Image.new('RGBA', a.size, (30, 35, 44, 255))
        sheet.paste(Image.alpha_composite(ground, a).convert('RGB'), (edge + i * (W + gap), edge))
        cut = np.where(there[..., None], im * 255, (30, 35, 44))[y0:y1, x0:x1].astype('uint8')
        cut = Image.fromarray(cut).resize(((x1 - x0) * k, (y1 - y0) * k), Image.Resampling.NEAREST)
        x, y = edge + i * (W + gap), edge + H + gap
        sheet.paste((30, 35, 44), (x, y, x + W, y + H))
        sheet.paste(cut, (x + (W - cut.width) // 2, y + (H - cut.height) // 2))
    sheet.save(path, optimize=True)


def main():
    import kit
    import bake
    args = sys.argv[1:]
    sheet = None
    if '--sheet' in args:
        i = args.index('--sheet')
        sheet = args[i + 1]
        del args[i:i + 2]
    all_ = pieces()
    if '--blend' in args:
        import catalogue
        return catalogue.write(all_, HERE.parent / 'Workshop.blend')
    beside = None
    if '--pairs' in args:
        i = args.index('--pairs')
        beside = args[i + 1]
        del args[i:i + 2]
    unknown = [a for a in args if a not in all_]
    if unknown:
        sys.exit(f"no piece called {', '.join(unknown)}; there are {', '.join(all_)}")
    if beside:
        return pairs(all_, args or ['piano', 'armchair', 'generator', 'stairs_grand'], beside)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / 'models.json'
    rows, done = [], {}
    t0 = time.time()
    for name in args or all_:
        fn, opt = all_[name]
        kit.reset()
        p = kit.Piece(name, **opt)
        fn(p)
        done[name] = bake.finish(p, OUT)
        write(path, done, all_)
        if sheet:
            import numpy as np
            from PIL import Image
            png = f"{bake.TMP}/{name}.png"
            if p.sprite:
                bake.portrait(p, png, at=(0.35, 0.8), eye=0.55)
                t = Image.open(OUT / f"{name}.png")
                k = 340 // max(t.size)
                t = t.resize((t.width * k, t.height * k), 0)
                rows.append((name, [Image.open(png).convert('RGB'), Image.alpha_composite(Image.new('RGBA', t.size, (60, 56, 60, 255)), t).convert('RGB')]))
                continue
            r = max(math.hypot(v[0], v[1]) for f in p.faces for v in f['v'])
            hi = max(v[2] for f in p.faces for v in f['v'])
            d = max(r * 1.5 + 0.35, hi * 0.9, 0.8)
            cy = sum(v[1] for f in p.faces for v in f['v']) / sum(len(f['v']) for f in p.faces)
            bake.portrait(p, png, at=(d * 0.62, cy + d * 0.85), eye=max(1.0, 0.55 + hi / 2))
            tex = np.array(Image.open(OUT / f"{name}.png"))
            if p.picture:
                book_ = dict(verts=[[round(c * 256) for c in v] for v in p.faces[0]['v']], faces=[dict(v=[0, 1, 2, 3], t=0, uv=[[0, 64], [64, 64], [64, 0], [0, 0]], n=[0, 64, 0], flags=1)])
            else:
                book_ = done[name]
            row = [Image.open(png).convert('RGBA')]
            row[0] = Image.alpha_composite(Image.new('RGBA', row[0].size, (42, 44, 54, 255)), row[0]).convert('RGB')
            models = [book_] * 3 + ([dict(book_['far'])] if 'far' in book_ else [])
            for k, m in enumerate(models):
                # (from the game's eye, far enough away to see it whole, enlarged by whole pixels)
                dist = max(2.55 if hi < 1.05 else 0, r + 1.1, (hi - 1) * 160 / 50 + r * 0.7)
                ang, dd = ((62, 1.0), (118, 1.0), (235, 1.0), (62, 1.5))[k]
                q = math.radians(ang)
                im = bake.view(m, tex, dist * dd * math.cos(q), cy + dist * dd * math.sin(q), mid=(0, cy))
                im = Image.fromarray((im * 255).astype('uint8'))
                sc = max(2, min(8, int(400 / (2.1 * r * 160 / dist)), int(340 / (hi * 175 / dist + 4))))
                w2, h2 = 400 // sc // 2, 348 // sc
                y0 = max(0, min(116 - h2, int(58 + (1 - hi / 2) * 160 / (dist * dd)) - h2 // 2))
                row.append(im.crop((120 - w2, y0, 120 + w2, y0 + h2)).resize((2 * w2 * sc, h2 * sc), 0))
            t = Image.fromarray(tex, 'RGBA').resize((170 * 1, 170 * (tex.shape[0] // 64)), 0)
            row.append(Image.alpha_composite(Image.new('RGBA', t.size, (200, 60, 200, 255)), t).convert('RGB'))
            rows.append((name, row))
    print(f"{len(args or all_)} pieces in {time.time() - t0:.0f} s")
    if sheet:
        from PIL import Image, ImageDraw
        H = 366
        W = max(sum(i.width + 6 for i in r) for _, r in rows)
        S = Image.new('RGB', (W, H * len(rows)), (24, 24, 30))
        dr = ImageDraw.Draw(S)
        for j, (n, r) in enumerate(rows):
            x = 0
            for i in r:
                S.paste(i.crop((0, 0, i.width, min(i.height, H - 16))), (x, j * H + 14))
                x += i.width + 6
            dr.text((4, j * H + 1), f"{n}: {len(done[n].get('faces', ()))} faces", fill=(255, 255, 255))
        S.save(sheet)


if __name__ == '__main__':
    main()
