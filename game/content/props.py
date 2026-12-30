# SPDX-License-Identifier: MIT
"""What lies about and what the player takes, drawn as sprites: rendered in
Blender by art/workshop/items.py (game/assets/workshop/item_*.png)."""
import numpy as np

from proptex import WORKSHOP, house_light

GLINT = np.array([1.0, 1.0, 1.0])

PROPS = {}


def prop(name, world_w, world_h, solid=False, glint=False, gain=1.0):
    """world_w, world_h: what the whole picture measures, in tiles of 2 m
    (build_assets makes them the engine's)."""
    from PIL import Image
    path = WORKSHOP / f'item_{name}.png'
    w, h = Image.open(path).size

    def fn():
        """(rgb, mask, what shines by itself)"""
        a = np.asarray(Image.open(path).convert('RGBA'), float) / 255
        rgb = house_light(a, gain)[..., :3]
        there, lit = a[..., 3] > 0.5, (a[..., 3] > 0.6) & (a[..., 3] < 0.95)
        rgb[~there] = 0
        return rgb, there, lit
    PROPS[name] = dict(fn=fn, w=w, h=h, ww=world_w, wh=world_h, zoff=0.0, solid=solid, fullbright=False, glint=glint)


# decor
prop('doll', 0.17, 0.236)
prop('candles', 0.2, 0.169)
prop('bear', 0.17, 0.188)
prop('bodybag', 0.89, 0.25)
prop('rockinghorse', 0.42, 0.378)
prop('sheets', 0.6, 0.982)
prop('bucket', 0.15, 0.15)
prop('telephone', 0.208, 0.193, gain=1.25)

# items (they glint now and then, to be found)
prop('battery', 0.115, 0.187, glint=True, gain=1.15)
prop('fuse', 0.236, 0.11, glint=True, gain=1.15)
prop('key', 0.196, 0.118, glint=True, gain=1.15)
prop('note', 0.178, 0.129, glint=True, gain=1.1)
prop('matches', 0.13, 0.091, glint=True, gain=1.1)


def add_glint(res, x, y):
    rgb, mask, em = res
    rgb = rgb.copy(); mask = mask.copy(); em = em.copy()
    h, w = mask.shape
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        xx, yy = x + dx, y + dy
        if 0 <= xx < w and 0 <= yy < h:
            rgb[yy, xx] = GLINT if (dx, dy) == (0, 0) else np.array([1.0, 0.95, 0.75])
            mask[yy, xx] = True
            em[yy, xx] = True
    return rgb, mask, em


def fingerprint():
    """Changes when one of the pictures does (for the asset build's cache)."""
    import hashlib
    return hashlib.sha256(b''.join(f.read_bytes() for f in sorted(WORKSHOP.glob('item_*.png')))).hexdigest()


if __name__ == '__main__':
    import sys
    from spritekit import preview
    preview([p['fn']() for p in PROPS.values()], sys.argv[1], scale=3)
