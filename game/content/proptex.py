# SPDX-License-Identifier: MIT
"""Textures for 3D props: 64x64, stored column-major in ROM.

Nearly all are pictures of the detailed models in art/workshop, baked in
Blender: a piece's own are "piece:0", "piece:1"... with a fourth channel,
0 where there is nothing (the face is see-through there) and 0.8 where it
shines by itself. The others are named, because the game or the level's
compiler asks for them by name: the hearths' states and the doors' leaves."""
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

from noise import *

S = 64
TEXTURES = {}
WORKSHOP = Path(__file__).resolve().parents[1] / 'assets' / 'workshop'


def tex(name):
    def deco(fn):
        TEXTURES[name] = fn
        return fn
    return deco


def house_light(img, gain=0.74):
    """The workshop's daylight pictures as the house shows them: deeper, the
    colours fuller, the hollows darker."""
    a = img.copy()
    c = a[..., :3]
    lum = (c @ np.array([0.30, 0.55, 0.15]))[..., None]
    c = lum + (c - lum) * 1.40
    c = c * gain * np.clip(lum / 0.26, 0.05, 1.8) ** 0.45 * np.array([1.03, 0.96, 0.82])
    lit = (a[..., 3:] > 0.6) & (a[..., 3:] < 0.95)       # (a lamp's own light stays as it is)
    a[..., :3] = np.where(lit, a[..., :3], c.clip(0, 1))
    return a


def baked(piece):
    """A piece's textures as art/workshop baked them, one under the other:
    (64 n, 64, 4)."""
    return house_light(np.asarray(Image.open(WORKSHOP / f'{piece}.png').convert('RGBA'), float) / 255)


def parts(piece):
    """A picture made for another texture (walltex's frames, lamps...): its
    parts by name, each (h, w, 4)."""
    sheet = baked(piece)
    return {k: sheet[y:y + h, x:x + w] for k, (x, y, w, h) in _BOOK[piece]['parts'].items()}


_BOOK = json.loads((WORKSHOP / 'models.json').read_text())


def _workshop():
    for piece, data in _BOOK.items():
        if not data.get('picture'):
            for k in range(data['tex']):
                TEXTURES[f'{piece}:{k}'] = lambda piece=piece, k=k: baked(piece)[64 * k:64 * k + 64]


_workshop()


def fingerprint():
    """Changes when a baked picture does (for the asset build's cache)."""
    h = hashlib.sha256((WORKSHOP / 'models.json').read_bytes())
    for f in sorted(WORKSHOP.glob('*.png')):
        h.update(f.name.encode() + f.read_bytes())
    return h.hexdigest()


# ------------------------------------------------------------- door leaves
# Hinge at u=0, handle near u=63. The open leaf wears it as it is; the shut
# door in the wall (walltex.make_closed) is the same picture, scaled.
for _leaf in ('leaf_panel', 'leaf_double', 'leaf_cellar'):
    TEXTURES[_leaf] = lambda name=_leaf: baked(name)[..., :3]


# ----------------------------------------------------------------- hearths
# The fireplace's front, one texture per state of its fire (the game swaps
# them on the instance: game/src/hearth.c).
for _state in ('fire_cold', 'fire_dead'):
    TEXTURES[_state] = lambda name=_state: baked(name)[..., :3]


def _burning(k, seed=224):
    """Frame k of the fire: flame tongues painted into the hearth that was
    baked with its embers alight."""
    img = baked('fire_lit')[..., :3]
    yy, xx = np.mgrid[0:S, 0:S].astype(float)
    # the opening: straight sides and a flat arch
    arch = 25 + 9 * (1 - np.sqrt(np.clip(1 - ((xx - 31.5) / 14) ** 2, 0, 1)))
    inside = (np.abs(xx - 31.5) < 14) & (yy > arch + 0.5) & (yy < 60)
    rng, steady = np.random.default_rng(seed * 31 + k), np.random.default_rng(seed)
    # the bricks behind, red in the firelight, brightest low in the middle
    back = np.clip(1.15 - np.hypot((xx - 31.5) / 19, (yy - 46) / 25), 0, 1) * inside * (yy < 49)
    img = img * (1 + back[..., None] * np.array([1.9, 0.8, 0.3])) + back[..., None] * np.array([0.26, 0.055, 0.01]) * (0.9 + 0.1 * (k % 2))
    # heat: 1 at the heart of a tongue's foot, 0 at its edge and its tip
    heat = np.zeros((S, S))
    for i in range(6):
        cx = 22.0 + i * 3.9 + rng.uniform(-1.2, 1.2)
        base = rng.uniform(43.0, 46.0) - (3.0 if i in (2, 3) else 0.0)
        h = rng.uniform(10.0, 14.0) + (3.0 if (i + k) % 3 == 0 else 0.0)
        w = rng.uniform(3.2, 4.4)
        lean, wave, ph = rng.uniform(-0.2, 0.2), rng.uniform(0.6, 1.5), rng.uniform(0, 6.28)
        t = np.clip((base - yy) / h, 0, 1)
        mid = cx + lean * (base - yy) + wave * np.sin((base - yy) / 3.2 + ph) * t
        half = w * (1 - t) ** 0.8 + 0.25
        heat = np.maximum(heat, np.clip(1 - np.abs(xx - mid) / half, 0, 1) * np.clip(1.15 - t, 0, 1) * (yy <= base + 2) * (yy > base - h))
    heat = np.clip(heat * inside * (0.9 + 0.25 * fbm(S, S, 9, 2, rng)), 0, 1)
    logs = (np.abs(xx - 31) < 8.5 - 0.35 * (47 - yy)) & (yy > 40.5) & (yy < 49)
    ramp = [(0.00, [0.42, 0.08, 0.02]), (0.22, [0.85, 0.24, 0.04]), (0.48, [1.00, 0.55, 0.08]),
            (0.72, [1.00, 0.80, 0.25]), (1.00, [1.00, 0.95, 0.62])]
    col = np.zeros((S, S, 3))
    for (h0, c0), (h1, c1) in zip(ramp, ramp[1:]):
        f = np.clip((heat - h0) / (h1 - h0), 0, 1)[..., None]
        col = np.where((heat >= h0)[..., None], np.array(c0) * (1 - f) + np.array(c1) * f, col)
    img = lerp(img, col, np.clip(heat * 3.0, 0, 1) * ~logs)
    # small flames licking up in front, over the logs
    for i in range(3):
        cx, base, h = 25.5 + i * 6.0 + rng.uniform(-1.5, 1.5), rng.uniform(47.0, 49.5), rng.uniform(5.0, 9.0)
        t = np.clip((base - yy) / h, 0, 1)
        lick = np.clip(1 - np.abs(xx - cx - 0.8 * np.sin((base - yy) / 2.0 + i)) / (1.9 * (1 - t) + 0.3), 0, 1) * (yy <= base) * (yy > base - h) * inside
        img = lerp(img, np.array([1.0, 0.62, 0.12]), np.clip(lick * 2.2, 0, 1))
        img = lerp(img, np.array([1.0, 0.90, 0.50]), np.clip(lick * 2.2 - 1.2, 0, 1))
    # coals brightening and dimming behind the bars, a spark or two above
    bed = inside & (yy > 50) & (yy < 58) & (img[..., 0] > 0.35)
    img[bed] *= (0.8 + 0.5 * fbm(S, S, 14, 2, rng))[bed][:, None]
    for _ in range(3):
        img[int(rng.integers(28, 33)), int(rng.integers(24, 40))] = [1.0, 0.72, 0.22]
    return np.clip(img, 0, 1)


for _k, _frame in enumerate(('fire_a', 'fire_b', 'fire_c')):
    TEXTURES[_frame] = lambda k=_k: _burning(k)
