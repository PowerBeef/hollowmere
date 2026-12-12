#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Bake intermediate 22.5 degree chase views. The original 360 IDs stay fixed."""
import os
import sys
import numpy as np
from make import render_one, WIDE, HERE


def bake(ss):
    rgb, alpha, glow, names = [], [], [], []
    for view in range(8):
        for phase in range(8):
            arrays = render_one('chase', view + 0.5, phase, ss)
            for seq, pixels in zip((rgb, alpha, glow), arrays):
                seq.append((np.clip(pixels, 0, 1) * 255 + 0.5).astype(np.uint8))
            names.append(f'midchase_{view}_{phase}')
        print(f'view {view + 1}/8', flush=True)
    np.savez_compressed(os.path.join(HERE, '../../assets/chase_mid.npz'),
                        names=names, rgb=rgb, alpha=alpha, em=glow, widths=[WIDE]*64)


if __name__ == '__main__':
    bake(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
