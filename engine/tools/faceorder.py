# SPDX-License-Identifier: MIT
"""The order in which a model's faces are drawn, worked out by the asset build.

The engine paints a model's faces one over the other, so a face must come
after every face behind it. How far the middle of a face is does not tell
that: a baluster beside a newel post, a table's top over its apron or a rail
along a step can have its middle nearer and still be the one behind. Which
of two faces hides the other depends on where the camera stands, and on
nothing else. So the ground around a model is cut into ROWS places (sixteen
directions, near and far), rays are cast from a few points of each, and the
faces are put in an order that leaves the nearest face of every ray on top.
The engine looks up the camera's place (order_row in objects.h) and draws in
that order without sorting anything.

  python3 engine/tools/faceorder.py       every model of the game: how much of
                                          it is still drawn wrong, and from where
"""
import math

import numpy as np

EYE = 256                   # the eye's height, 1/256 tile (EYE_256 in render.h)
DIRS, ROWS = 16, 32         # directions; the second sixteen are for a camera farther off
NEAR_BAND = 224             # how far beyond the model's radius the near rows reach, 1/256 tile
SECTOR = [0.0, math.atan(0.40625), math.pi / 4, math.pi / 2 - math.atan(0.40625), math.pi / 2]


def row_of(dx, dy, radius):
    """order_row() of objects.h: the camera at (dx, dy) from the model's centre."""
    ax, ay = abs(int(dx)), abs(int(dy))
    mx, mn = max(ax, ay), min(ax, ay)
    r = (dx < 0) | (dy < 0) << 1 | (ay > ax) << 2 | (32 * mn > 13 * mx) << 3
    return int(r | (mx > radius + NEAR_BAND) << 4)


def sectors():
    """[(row & 15, from, to)]: the angles each direction covers."""
    out = []
    for q in range(4):
        for s in range(4):
            a0, a1 = SECTOR[s], SECTOR[s + 1]
            am = (a0 + a1) / 2
            c, d = math.cos(am), math.sin(am)
            sx, sy = (-1 if q & 1 else 1), (-1 if q & 2 else 1)
            r = row_of(c * sx * 1e4, d * sy * 1e4, 1e9)
            lo, hi = sorted((math.atan2(math.sin(a) * sy, math.cos(a) * sx) for a in (a0 + 1e-6, a1 - 1e-6)))
            out.append((r, lo, hi))
    return sorted(out)


class Shape:
    """A model's faces as arrays; holes(tex) gives the 64x64 picture's opaque
    texels for a see-through face, or None."""

    def __init__(self, m, holes=None):
        V = np.array(m.verts, float)
        self.n = len(m.faces)
        self.P = np.zeros((self.n, 4, 3))
        self.N = np.zeros((self.n, 3))
        self.two = np.zeros(self.n, bool)
        self.stand = np.zeros(self.n, bool)
        self.uvm = [None] * self.n
        self.mask = [None] * self.n
        for i, f in enumerate(m.faces):
            p = V[f['v']]
            self.P[i] = p if len(p) == 4 else np.vstack([p, p[2]])
            n = np.array(f['n'], float)
            self.N[i] = n / (np.linalg.norm(n) or 1)
            self.two[i] = bool(f['flags'] & 2)
            self.stand[i] = f.get('cut') == 2       # (stands in for a part of another face, is not drawn)
            if f.get('cut') == 1 and holes is not None:
                self.mask[i] = holes(f['tex'])
                self.uvm[i] = f['uv']
        self.D = (self.N * self.P[:, 0]).sum(1)
        xs, ys = V[:, 0], V[:, 1]
        self.cx, self.cy = (int(xs.min()) + int(xs.max())) // 2, (int(ys.min()) + int(ys.max())) // 2
        self.radius = int(math.ceil(max(math.hypot(x, y) for x, y in zip(xs, ys)))) + 8
        self.half = max(xs.max() - xs.min(), ys.max() - ys.min()) / 2
        self.zs = V[:, 2].min(), V[:, 2].max()
        # each face's edges as planes through the face's normal, inside positive
        self.E = np.zeros((self.n, 4, 4))
        for i in range(self.n):
            c = self.P[i].mean(0)
            for k in range(4):
                a, b = self.P[i][k], self.P[i][(k + 1) % 4]
                e = np.cross(b - a, self.N[i])
                if np.linalg.norm(e) < 1e-9:
                    self.E[i, k] = (0, 0, 0, 1)
                    continue
                d = -e @ a
                if e @ c + d < 0:
                    e, d = -e, -d
                self.E[i, k] = (*e, d)

    def hits(self, cam, nu=56, nv=40, jit=0.5):
        """(faces, rays): the distance along each ray to each face drawn from
        cam (x, y, z in 1/256 tile), inf where it misses."""
        c = np.array(cam, float)
        side = self.N @ c - self.D
        on = np.nonzero(((side > 0.5) | (self.two & (abs(side) > 0.5))) & ~self.stand)[0]
        if not len(on):
            return on, None
        rel = self.P[on].reshape(-1, 3) - c
        base = math.atan2(self.cy - c[1], self.cx - c[0])
        az = (np.arctan2(rel[:, 1], rel[:, 0]) - base + math.pi) % (2 * math.pi) - math.pi
        el = rel[:, 2] / np.maximum(np.hypot(rel[:, 0], rel[:, 1]), 20)
        a = base + np.linspace(max(az.min(), -1.4), min(az.max(), 1.4), nu + 1)[:-1] + jit * (min(az.max(), 1.4) - max(az.min(), -1.4)) / nu
        e = np.linspace(max(el.min(), -3), min(el.max(), 3), nv + 1)[:-1] + jit * (min(el.max(), 3) - max(el.min(), -3)) / nv
        A, L = np.meshgrid(a, e)
        R = np.stack([np.cos(A).ravel(), np.sin(A).ravel(), L.ravel()], 1)
        nd = self.N[on] @ R.T
        t = np.where(abs(nd) > 1e-9, -side[on][:, None] / np.where(abs(nd) > 1e-9, nd, 1), np.inf)
        t[t <= 0] = np.inf
        for j, i in enumerate(on):
            ok = np.isfinite(t[j])
            k = np.nonzero(ok)[0]
            Q = c + t[j, k][:, None] * R[k]
            inside = (Q @ self.E[i, :, :3].T + self.E[i, :, 3] >= -1e-6).all(1)
            if self.mask[i] is not None and inside.any():
                inside[inside] = self._solid(i, Q[inside])
            t[j, k[~inside]] = np.inf
        return on, t

    def _solid(self, i, Q):
        """Which points of a see-through upright face fall on a texel that is there."""
        a, b, tb, ta = self.P[i]
        d = b[:2] - a[:2]
        s = ((Q[:, :2] - a[:2]) @ d / (d @ d)).clip(0, 0.9999)
        uv = self.uvm[i]
        lo, hi = a[2] + s * (b[2] - a[2]), ta[2] + s * (tb[2] - ta[2])
        w = ((hi - Q[:, 2]) / np.maximum(hi - lo, 1e-6)).clip(0, 0.9999)
        u = uv[0][0] + s * (uv[1][0] - uv[0][0])
        v = uv[3][1] + w * (uv[0][1] - uv[3][1])
        return self.mask[i][v.astype(int) & 63, u.astype(int) & 63]


def cameras(sh, lo, hi, far):
    """Points a camera of this row could stand on (never inside the model)."""
    out = []
    for k, fr in enumerate((0.12, 0.5, 0.88)):
        a = lo + (hi - lo) * fr
        c, s = math.cos(a), math.sin(a)
        mx = max(abs(c), abs(s))
        lim = (sh.radius + NEAR_BAND) / mx              # where the near rows end, along this direction
        ds = (lim * 1.12, lim * 1.9) if far else (lim * 0.97, lim * 0.55 + sh.half * 0.45, sh.half / mx + 40)
        for d in ds:
            out.append((sh.cx + d * c, sh.cy + d * s))
    return out


def arrange(W, depth):
    """An order (far first) for faces with W[i][j] rays on which j, the
    nearest there, must come after i. Among those free to go, the farthest."""
    n = len(depth)
    left = list(range(n))
    need = W.sum(0).astype(float)                       # what still has to come before each
    order = []
    while left:
        best = min(left, key=lambda j: (need[j], -depth[j]))
        order.append(best)
        left.remove(best)
        need -= W[best]
    # what a cycle left wrong: move a face where that costs less
    pos = order
    for _ in range(3):
        moved = False
        for f in list(pos):
            i = pos.index(f)
            rest = pos[:i] + pos[i + 1:]
            # cost of putting f at place k: rays of f over later faces that hide it... both ways
            before, after = W[f][rest], W[rest, f]      # f before r is right / r before f is right
            cost = np.concatenate([[after.sum()], after.sum() + np.cumsum(before) - np.cumsum(after)])
            k = int(np.argmin(cost))
            if cost[k] < cost[i]:
                pos = rest[:k] + [f] + rest[k:]
                moved = True
        if not moved:
            break
    return pos


def orders(m, holes=None, report=None):
    """ROWS lists of the model's face numbers, far to near."""
    sh = Shape(m, holes)
    rows = [None] * ROWS
    for r, lo, hi in sectors():
        for far in (0, 1):
            W = np.zeros((sh.n, sh.n))
            depth = np.zeros(sh.n)
            tests = []
            for q, (x, y) in enumerate(cameras(sh, lo, hi, far)):
                assert row_of(round(x) - sh.cx, round(y) - sh.cy, sh.radius) == r | far << 4, (r, far, x, y)
                cam = (x, y, EYE)
                depth += np.linalg.norm(sh.P.mean(1) - cam, axis=1)
                on, t = sh.hits(cam, jit=(0.5, 0.2, 0.8)[q % 3])
                if t is None:
                    continue
                first = t.argmin(0)
                seen = np.isfinite(t[first, np.arange(t.shape[1])])
                t, first = t[:, seen], first[seen]
                near = t[first, np.arange(t.shape[1])]
                # (faces that touch, a mat on a table, count as behind only when clearly so)
                behind = (np.isfinite(t) & (t > near * 1.0005 + 0.01)).astype(np.float32)
                front = np.zeros((t.shape[1], len(on)), np.float32)
                front[np.arange(t.shape[1]), first] = 1
                W[np.ix_(on, on)] += behind @ front
                tests.append((on, t.shape[1]))
            rows[r | far << 4] = order = arrange(W, depth)
            if report is not None:
                at = np.argsort(order)
                wrong = sum(W[i, j] for i in range(sh.n) for j in range(sh.n) if W[i, j] and at[i] > at[j])
                report.append((r | far << 4, wrong / max(1, sum(k for _, k in tests))))
    return rows


def main():
    import paths  # noqa: F401  (the game's content on the import path)
    import furniture
    import proptex
    models = furniture.build_all()
    masks = {}

    def holes(tex):
        if tex not in masks:
            im = proptex.TEXTURES[tex]()
            masks[tex] = im[..., 3] > 0.5 if im.shape[2] == 4 else np.ones(im.shape[:2], bool)
        return masks[tex]
    worst = []
    for n, m in models.items():
        if m.faces:
            rep = []
            orders(m, holes, rep)
            worst.append((max(w for _, w in rep), sum(w for _, w in rep) / len(rep), n, len(m.faces)))
    for w, a, n, k in sorted(worst, reverse=True):
        print(f"  {n:24} {k:3} faces  {100 * a:5.2f}% of it drawn wrong on average, {100 * w:5.2f}% at worst")


if __name__ == '__main__':
    main()
