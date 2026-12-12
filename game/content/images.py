# SPDX-License-Identifier: MIT
"""Full-screen 240x160 images with their own 248-colour palettes:
title (the island at night), jumpscare (the Night Sister's face), dawn."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import paths
from noise import fbm, value_noise
import palette as P

W, H = 240, 160
# TeX Gyre Bonum Bold, vendored (GUST Font License, see game/assets/fonts)
FONT_SERIF = os.path.join(paths.ASSETS, 'fonts', 'texgyrebonum-bold.otf')
IMAGES = {}


def image(name):
    def deco(fn):
        IMAGES[name] = fn
        return fn
    return deco


def grid():
    yy, xx = np.mgrid[0:H, 0:W]
    return yy.astype(float), xx.astype(float)


def poly_mask(pts, w=W, h=H, ss=4):
    im = Image.new('L', (w * ss, h * ss), 0)
    ImageDraw.Draw(im).polygon([(x * ss, y * ss) for x, y in pts], fill=255)
    im = im.resize((w, h), Image.LANCZOS)
    return np.asarray(im, float) / 255


def ellipse_mask(cx, cy, rx, ry, w=W, h=H, ss=4):
    im = Image.new('L', (w * ss, h * ss), 0)
    ImageDraw.Draw(im).ellipse([(cx - rx) * ss, (cy - ry) * ss, (cx + rx) * ss, (cy + ry) * ss], fill=255)
    im = im.resize((w, h), Image.LANCZOS)
    return np.asarray(im, float) / 255


def blend(img, mask, color):
    m = mask[..., None]
    return img * (1 - m) + np.asarray(color) * m


def building_silhouette(rng, base_y, x0, x1, scale=1.0):
    """Returns (mask, window list) for the sanatorium on the island."""
    pts = []
    sil = np.zeros((H, W))
    wins = []
    # main long block
    roof = base_y - 22 * scale
    sil = np.maximum(sil, poly_mask([(x0, base_y), (x0, roof), (x1, roof), (x1, base_y)]))
    # gabled wings
    for cx in (x0 + 10 * scale, x1 - 10 * scale):
        sil = np.maximum(sil, poly_mask([(cx - 11 * scale, roof), (cx, roof - 9 * scale), (cx + 11 * scale, roof)]))
    # chapel bell tower + spire (right side)
    tx = x1 - 26 * scale
    sil = np.maximum(sil, poly_mask([(tx - 5 * scale, roof), (tx - 5 * scale, roof - 22 * scale),
                                     (tx + 5 * scale, roof - 22 * scale), (tx + 5 * scale, roof)]))
    sil = np.maximum(sil, poly_mask([(tx - 6.5 * scale, roof - 22 * scale), (tx, roof - 40 * scale), (tx + 6.5 * scale, roof - 22 * scale)]))
    # central entrance block with cupola
    mx = (x0 + x1) / 2 - 6 * scale
    sil = np.maximum(sil, poly_mask([(mx - 9 * scale, roof), (mx - 9 * scale, roof - 8 * scale), (mx + 9 * scale, roof - 8 * scale), (mx + 9 * scale, roof)]))
    sil = np.maximum(sil, ellipse_mask(mx, roof - 8 * scale, 4 * scale, 4 * scale))
    # chimneys
    for cx in (x0 + 24 * scale, x0 + 48 * scale, x1 - 44 * scale):
        sil = np.maximum(sil, poly_mask([(cx, roof), (cx, roof - 7 * scale), (cx + 3 * scale, roof - 7 * scale), (cx + 3 * scale, roof)]))
    # windows grid
    for row in range(2):
        wy = roof + (5 + row * 9) * scale
        x = x0 + 4 * scale
        while x < x1 - 6 * scale:
            wins.append((x, wy, 3 * scale, 4 * scale))
            x += 7 * scale
    return sil, wins, tx, roof


def plate(name):
    """Resample art at build time, then encode directly for Mode 4."""
    filename=os.path.join(paths.ASSETS,'atelier',name+'.png')
    with Image.open(filename) as art:
        return np.asarray(art.convert('RGB').resize((W,H),Image.Resampling.LANCZOS),float)/255


def inscription(img,text,x,y,size,color,tracking=0,shadow=True):
    scale=4
    page=Image.new('L',(scale*W,scale*H))
    font=ImageFont.truetype(FONT_SERIF,round(size*scale))
    draw=ImageDraw.Draw(page)
    widths=[draw.textlength(c,font=font) for c in text]
    u=x*scale-(sum(widths)+scale*tracking*(len(text)-1))*.5
    for c,w in zip(text,widths):
        draw.text((u,y*scale),c,font=font,anchor='ls',fill=255)
        u+=w+scale*tracking
    ink=np.asarray(page.resize((W,H),Image.Resampling.LANCZOS),float)/255
    if shadow:
        img=img*(1-.89*np.roll(ink,1,axis=0)[...,None])
    return blend(img,np.clip(ink*1.12,0,1),np.array(color))


@image('title')
def title():
    y,x=np.mgrid[:H,:W]
    img=plate('island')
    # Keep the water visible around the menu. Darken the actual text footprint.
    fog=np.clip((y-94)/14,0,1)*np.exp(-((x-120)/41)**4)
    img=img*(1-.90*fog[...,None])*(.64+.36*np.minimum(y/30.,1))[...,None]
    img=inscription(img,'HOLLOWMERE',120,23,21.5,(1.,.925,.718),2)
    img[28,71:169]=[.51,.374,.21]
    img[27:30,119:122]=[.86,.72,.44]
    img[28,116:125]=[.89,.74,.50]
    # Animate the warm window pane independently from its stone tracery.
    special=(x>=135)&(x<145)&(y>69)&(y<82)&(img[:,:,0]>.78)&(img[:,:,1]>.395)
    assert special.any()
    return img,special


def chapter(index):
    import story
    img=plate('relic'+str(index))
    y,x=np.mgrid[:H,:W]
    shade=(.20+.76*np.clip((x-49)/106.,0,1))*(.95-.39*((y-80)/81)**2)
    img=img*shade[...,None]+np.array([.013,.022,.038])
    gold=(.80,.616,.36)
    for a in (10,149):
        img[a,11:229]=[.29,.215,.11]
        for b in (11,228):
            img[min(a,a+(8 if a==10 else -8)):max(a,a+(8 if a==10 else -8))+1,b]=gold
            img[a,max(11,b-9):min(229,b+10)]=gold
    img=inscription(img,'CHAPTER',61,49,7.25,gold,1.55)
    img=inscription(img,story.CHNUMS[index],61,79,30,(.92,.757,.445),1)
    img[86,28:95]=[.49,.35,.177]
    img[85:88,60:63]=gold
    img=inscription(img,story.CHAPTERS[index],61,107,14,(.99,.89,.71),.07)
    return img.clip(0,1),None


for _index in range(4):
    IMAGES[f'chapter{_index}'] = lambda i=_index: chapter(i)


@image('jumpscare')
def jumpscare():
    """The Night Sister's face in the flashlight, from the same model as her
    in-game sprites (rendered by game/content/sister/make.py --jumpscare)."""
    import os
    rng = np.random.default_rng(666)
    yy, xx = grid()
    z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sister_jumpscare.npz'))
    rgb, a = z['rgb'].astype(float), z['alpha'].astype(float)
    # behind her: black, a faint warm haze from the lantern
    haze = np.exp(-np.hypot(xx - 200, yy - 150) / 90)[..., None] * np.array([0.10, 0.05, 0.02])
    img = haze * (1 - a[..., None]) + rgb * a[..., None]
    # harsh contrast, vignette, grain, red cast at the edges
    img = np.clip((img - 0.03) * 1.12, 0, 1)
    v = np.clip(1.25 - np.hypot((xx - 120) / 150, (yy - 80) / 110), 0, 1)
    img = img * v[..., None]
    img = img + rng.normal(0, 0.025, (H, W, 1))
    img = img + ((1 - v) * 0.15)[..., None] * np.array([0.6, 0.0, 0.0])
    return np.clip(img, 0, 1), None


@image('dawn')
def dawn():
    rng = np.random.default_rng(1959)
    yy, xx = grid()
    horizon = 92
    t = yy / horizon
    sky = np.stack([0.42 - 0.18 * (1 - t) + 0.10 * t, 0.42 - 0.15 * (1 - t), 0.48 - 0.08 * (1 - t)], -1)
    sun = np.exp(-np.hypot(xx - 70, (yy - horizon) * 2) / 50)
    sky = sky + sun[..., None] * np.array([0.35, 0.20, 0.10])
    clouds = fbm(H, W, 4, 5, rng, wrap=False, aspect=0.3)
    cl = np.clip((clouds - 0.5) * 2, 0, 1)
    sky = sky * (1 - cl[..., None] * 0.35) + cl[..., None] * np.array([0.30, 0.28, 0.32]) * 0.35
    img = np.zeros((H, W, 3)); img[:] = sky
    island = poly_mask([(150, horizon + 1), (160, horizon - 5), (200, horizon - 7), (226, horizon - 4), (236, horizon + 1)])
    img = blend(img, island, np.array([0.12, 0.13, 0.15]))
    sil, wins, tx, roof = building_silhouette(rng, horizon - 5, 164, 226, 0.5)
    img = blend(img, sil, np.array([0.13, 0.14, 0.16]))
    wx, wy, ww, wh = wins[5]
    img = blend(img, poly_mask([(wx, wy), (wx + ww, wy), (wx + ww, wy + wh), (wx, wy + wh)]), np.array([0.85, 0.55, 0.20]))
    water = yy > horizon
    ripple = fbm(H, W, 10, 4, rng, wrap=False, aspect=0.1)
    for y in range(horizon + 1, H):
        src = 2 * horizon - y
        off = (ripple[y] - 0.5) * 8
        xs = np.clip((np.arange(W) + off).astype(int), 0, W - 1)
        img[y] = img[max(0, src), xs] * 0.7 + np.array([0.05, 0.06, 0.07])
    # mist
    mist = np.exp(-np.abs(yy - horizon) / 9) * (0.6 + 0.4 * fbm(H, W, 6, 3, rng, wrap=False))
    img = img * (1 - mist[..., None] * 0.5) + mist[..., None] * np.array([0.55, 0.55, 0.58]) * 0.5
    # rowboat in the foreground
    boat = poly_mask([(30, 128), (130, 124), (118, 142), (44, 145)])
    img = blend(img, boat, np.array([0.08, 0.06, 0.05]))
    img = blend(img, poly_mask([(60, 126), (64, 108), (67, 108), (64, 126)]), np.array([0.06, 0.05, 0.04]))
    img = blend(img, poly_mask([(84, 124), (88, 112), (91, 112), (88, 124)]), np.array([0.06, 0.05, 0.04]))
    img = blend(img, poly_mask([(118, 128), (160, 150), (163, 148), (121, 126)]), np.array([0.07, 0.05, 0.04]))
    v = 1 - 0.4 * (((xx - 120) / 150) ** 2 + ((yy - 80) / 110) ** 2)
    img = img * np.clip(v, 0.3, 1)[..., None]
    return np.clip(img, 0, 1), None


def render(fn, game_pal):
    """Quantize an image to its own palette: 0..246 k-means, 247 special, 248..255 UI."""
    img, special = fn()
    rng = np.random.default_rng(0)
    if special is None:
        special = np.zeros((H, W), bool)
    px = img[~special].reshape(-1, 3)
    lab = P.srgb_to_lab(px)
    sel = rng.choice(len(lab), min(len(lab), 20000), replace=False)
    cent = P.kmeans(lab[sel], np.ones(len(sel)), 247, iters=20)
    # back to rgb by averaging members
    d = ((lab[sel][:, None, :] - cent[None]) ** 2).sum(-1).argmin(1)
    rgb = np.zeros((247, 3))
    cnt = np.bincount(d, minlength=247)
    for ch in range(3):
        rgb[:, ch] = np.bincount(d, px[sel][:, ch], minlength=247) / np.maximum(cnt, 1)
    pal = np.zeros((256, 3))
    pal[:247] = P.q5(rgb)
    pal[247] = special_color = np.array([1.0, 0.72, 0.30]) if special.any() else pal[0]
    pal[248:] = game_pal[248:]
    # ordered dither then nearest
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.47
    yy, xx = np.mgrid[0:H, 0:W]
    dimg = np.clip(img + bayer[yy % 4, xx % 4][..., None] / 40, 0, 1)
    idx = P.nearest(dimg, pal, 0, 247)
    idx[special] = 247
    return idx.astype(np.uint8), pal


if __name__ == '__main__':
    import sys
    import pickle
    out = []
    for nm, fn in IMAGES.items():
        img, sp = fn()
        out.append(Image.fromarray((img * 255).astype(np.uint8)))
    sheet = Image.new('RGB', (W * len(out) + 8 * len(out), H))
    for i, im in enumerate(out):
        sheet.paste(im, (i * (W + 8), 0))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(sys.argv[1])
