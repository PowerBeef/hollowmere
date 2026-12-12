# SPDX-License-Identifier: MIT
"""Bake floor occlusion along isolated open aisles. No door lies inside a patch.
Four subcells per half-tile filter thin rails before the final 2 samples/tile.
Each key at runtime has one byte per half tile (0..128 transmission).
"""
import numpy as np
from levels import l4_attic, l3_upper


def field(x0, w, h, lamp_x, planes, steps, step):
    y, x = np.mgrid[:4*h, :4*w] * .25 + .125
    x += x0
    keys = []
    for i in range(steps):
        ly = (i + .5) * step
        strength = np.ones_like(y)
        for cx, cy, width, height in planes:
            # Intersection with a finite upright rectangle from a 0.98-high flame.
            t = (cy - ly) / np.where(abs(y-ly) < .0001, .0001, y-ly)
            dx = abs(lamp_x + (x-lamp_x)*t - cx)
            cast = np.clip((width+.08-dx)*8, 0, 1) * np.clip((height-.98*(1-t)+.08)*8, 0, 1)
            strength = np.minimum(strength, np.where((t > 0) & (t < 1), 1-.84*cast, 1.))
        # Integrate the quantized samples. The decoded format costs less
        # than unpacking and filtering both keys in the ARM7 inner loop.
        q = np.rint(strength*15).reshape(h*2,2,w*2,2)
        keys.append(np.rint(q.mean(axis=(1,3)) * (128./15)).astype('u1'))
    return np.array(keys).tobytes()


def bake():
    pews = [(p['x'], p['y']+.16, .75, .68) for p in l4_attic.PROPS if p['model']=='pew']
    assert len(pews)==6
    data = field(9,4,8,10.98,pews,64,.125)
    for x in (3,6):
        beds = [(p['x'], p['y']+1.28, .34, .55) for p in l3_upper.PROPS
                if p['model']=='bed_iron' and x<p['x']<x+3 and p['y']<1]
        assert len(beds)==2
        data += field(x,3,4,x+1.5,beds,32,.125)
    assert len(data)==11264
    return data
