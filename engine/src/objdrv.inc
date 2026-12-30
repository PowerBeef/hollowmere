// SPDX-License-Identifier: MIT
// The object driver, draw_objects(): culls props and sprites, sorts them far
// to near and hands each one to the renderer in fast RAM. Compiled twice: as
// Thumb code in the cartridge (objects.c) and as ARM code in fast RAM for the
// half-width detail levels (objlo.iwram.c).
#define NEAR     OBJ_NEAR
#define FARCULL  OBJ_FARCULL

// depth: what the item is sorted by (a prop: its centre); f, r: a prop's origin in camera space
typedef struct { s32 depth, f, r; s16 idx; u8 kind, pad; } DrawItem;
extern s32 g_zmax8[VIEW_W / 8];
#define s_zmax8 g_zmax8
extern DrawItem s_items[MAX_PROPS + MAX_DYNPROPS + MAX_SPRITES];

#ifdef DEV
extern u32 g_frozenLog;
extern u32 g_objStats[4], g_objT[4], g_objPix[2], g_objF[6], g_objG[4], g_objPub[20], g_pixCount[3];
#endif

// (a * q) >> 14 for a 16.16 value a (|a| < 128 tiles) and a Q14 factor q
#ifdef __thumb__
static inline s32 mulq14(s32 a, s32 q) {        // in 32-bit arithmetic (Thumb has no long multiply)
    s32 hi = a >> 16, lo = a & 0xFFFF;
    return ((hi * q) << 2) + ((lo * q) >> 14);
}
#else
static inline s32 mulq14(s32 a, s32 q) { return (s32)(((s64)a * q) >> 14); }
#endif

// A single list for both passes. Retain the ordinary traversal for
// generated content without visibility data, and for reference renders.
static inline const u8 *visible_props(void) {
#ifndef ALL_PROPS
    if (g_level && g_level->propOffsets && g_numProps == g_level->numProps) {
        int cell = (((g_cam.y >> 16) & 31) << 5) | ((g_cam.x >> 16) & 31);
        return g_level->propLists + g_level->propOffsets[cell];
    }
#endif
    return 0;
}
// ---------------------------------------------------------------- driver
// *pf, *pr: depth and side of its origin; *pd: depth of its centre.
static int prop_visible(const PropInst *pi, s32 *pf, s32 *pr, s32 *pd) {
    const Model *m = &models[pi->model];
    s32 dx = pi->x - g_cam.x, dy = pi->y - g_cam.y;
    s32 rad = (s32)m->radius << 8;
    s32 lim = FARCULL + rad;
    if (dx > lim || dx < -lim || dy > lim || dy < -lim) return 0;
    s32 f = mulq14(dx, g_cam.dirX) + mulq14(dy, g_cam.dirY);
    s32 r = mulq14(dy, g_cam.dirX) - mulq14(dx, g_cam.dirY);
    *pf = f; *pr = r;
    if (f + rad < NEAR || f - rad > FARCULL) return 0;
    if ((r < 0 ? -r : r) > ((f * 3) >> 2) + rad + (rad >> 1)) return 0;
    // from here on its centre: what stands against a wall has its origin at
    // its back, and a circle about that reaches a good way into the next room
    u16 rel = (u16)(pi->angle - ANGLE4(g_cam.angle));
    s32 ca = lu_cos4(rel), sa = lu_sin4(rel);
    f += (m->cx * ca - m->cy * sa) >> 6;
    r += (m->cx * sa + m->cy * ca) >> 6;
    rad = (s32)m->reach << 8;
    *pd = f;
    if (f + rad < NEAR || f - rad > FARCULL) return 0;
    s32 ar = r < 0 ? -r : r;
    if (ar > ((f * 3) >> 2) + rad + (rad >> 1)) return 0;
    // hidden behind walls in every column it could cover?
    s32 fn = f - rad;
    if (fn > NEAR) {
        s32 w = (s32)rcp16((u32)fn);
        // columns of the bounding circle: r/f * COLK, with w = 1/f in 16.16
        // (in 64 bits: a big prop just beyond its radius, the hall stair
        // seen from three tiles, overflows 32 and was culled outright)
        // An edge of the circle's bounding box is widest on screen at the
        // near depth when it is on the far side of the view axis from the
        // other edge, at the far depth when it is between them.
        s64 kw = (s64)(w >> 6) * COLK;
        s64 kf = (s64)((s32)rcp16((u32)(f + rad)) >> 6) * COLK;
        s64 xl = ((s64)((r - rad) >> 6) * (r - rad >= 0 ? kf : kw)) >> 20;
        s64 xr = ((s64)((r + rad) >> 6) * (r + rad >= 0 ? kw : kf)) >> 20;
        int cl = xl < -VIEW_W ? -VIEW_W : xl > VIEW_W ? VIEW_W : VIEW_CX + (int)xl;
        int cr = xr < -VIEW_W ? -VIEW_W : xr > VIEW_W ? VIEW_W : VIEW_CX + (int)xr + 1;
        if (cl < 0) cl = 0;
        if (cr > VIEW_W - 1) cr = VIEW_W - 1;
        // the farthest wall in each block of 8 columns tells quickly whether
        // any column of the prop can show
        int vis = 0;
        for (int b = cl >> 3; b <= cr >> 3; b++) if (s_zmax8[b] > fn) { vis = 1; break; }
        if (!vis) return 0;
    }
    return 1;
}

void draw_objects(u8 *fb) {
    int n = 0;
#ifdef DEV
    { extern u32 g_nflog; if (!g_frozenLog) g_nflog = 0; }
    g_objStats[0] = g_objStats[1] = g_objStats[2] = g_objStats[3] = 0;
    g_objT[0] = g_objT[1] = g_objT[2] = g_objT[3] = 0; g_objPix[0] = g_objPix[1] = 0; for (int q = 0; q < 6; q++) g_objF[q] = 0; for (int q = 0; q < 4; q++) g_objG[q] = 0;
    u32 t0 = PROF_T();
#endif
    const u8 *list = visible_props();
    int count = list ? *list++ : g_numProps;
    for (int j = 0; j < count + g_numDynProps; j++) {
        int i = j >= count ? g_numProps + j - count : list ? list[j] : j;
        const PropInst *pi = i < g_numProps ? &g_props[i] : &g_dynProps[i - g_numProps];
        if (pi->flags & PIF_HIDDEN) continue;
        s32 f, r, d;
        if (!prop_visible(pi, &f, &r, &d)) continue;
        DrawItem *it = &s_items[n++];
        it->depth = d;
        it->f = f; it->r = r; it->idx = i; it->kind = 0;
    }
    int nprops = n;
    for (int i = 0; i < g_numSprites; i++) {
        RSprite *s = &g_sprites[i];
        if (s->flags & SPR_HIDDEN) continue;
        s32 dx = s->x - g_cam.x, dy = s->y - g_cam.y;
        if (dx > FARCULL || dx < -FARCULL || dy > FARCULL || dy < -FARCULL) continue;
        s32 depth = mulq14(dx, g_cam.dirX) + mulq14(dy, g_cam.dirY);
        if (depth < 0x2000 || depth > FARCULL) continue;
        s32 lat = mulq14(dy, g_cam.dirX) - mulq14(dx, g_cam.dirY);
        s32 alat = lat < 0 ? -lat : lat;
        if (alat > ((depth * 3) >> 2) + (s->worldW << 8)) continue;
        s->dist = depth;
        DrawItem *it = &s_items[n++];
        it->depth = depth; it->idx = i; it->kind = 2;
        // A sprite that stands on a prop (a note on a table, a candle on the
        // altar, someone on a rug) is drawn after it, wherever the prop's
        // centre is: the prop's top would paint over it otherwise.
        for (int k = 0; k < nprops; k++) {
            const DrawItem *ip = &s_items[k];
            // A dresser's mirror or a shelf above the battery can be
            // taller than its own supporting surface. Prefer the real
            // support and ignore nearby, unrelated furniture.
            if (s->support) {
                if (ip->idx + 1 != s->support) continue;
                if (it->depth >= ip->depth) it->depth = ip->depth - 1;
                break;
            }
            const PropInst *pi = ip->idx < g_numProps ? &g_props[ip->idx] : &g_dynProps[ip->idx - g_numProps];
            const Model *m = &models[pi->model];
            s32 rad = (s32)m->radius << 8;
            s32 px = s->x - pi->x, py = s->y - pi->y;
            if (px > rad || px < -rad || py > rad || py < -rad) continue;
            if (s->zoff + 24 < pi->z + m->zmax) continue;          // beside it, not on it
            if (it->depth >= ip->depth) it->depth = ip->depth - 1;
        }
    }
    DEV_ONLY(g_objT[2] = PROF_T() - t0;)
    // far to near
    for (int i = 1; i < n; i++) {
        DrawItem t = s_items[i];
        int j = i;
        while (j > 0 && s_items[j - 1].depth < t.depth) { s_items[j] = s_items[j - 1]; j--; }
        s_items[j] = t;
    }
    for (int i = 0; i < n; i++) {
        DrawItem *it = &s_items[i];
        if (it->kind == 2) draw_sprite(fb, &g_sprites[it->idx]);
        else {
            int k = it->idx;
            const PropInst *pi = k < g_numProps ? &g_props[k] : &g_dynProps[k - g_numProps];
            draw_prop(fb, pi, it->f, it->r);
        }
    }
#ifdef DEV
    g_objStats[3] = PROF_T() - t0;
    u32 *o = g_objPub;
    o[0] = g_objStats[3]; o[1] = g_objStats[0]; o[2] = g_objStats[1]; o[3] = g_objStats[2];
    o[4] = g_objT[0]; o[5] = g_objT[1]; o[6] = g_objT[2]; o[7] = g_objT[3];
    o[8] = g_objF[0]; o[9] = g_objF[1]; o[10] = g_objF[2]; o[11] = g_objF[3]; o[12] = g_objF[4]; o[13] = g_objF[5];
    o[17] = g_objG[0]; o[18] = g_objG[1]; o[19] = g_objG[2]; o[13] = g_objG[3] << 24 | (o[13] & 0xFFFFFF);
    o[14] = g_pixCount[0]; o[15] = g_pixCount[1]; o[16] = g_pixCount[2];
    g_pixCount[0] = g_pixCount[1] = g_pixCount[2] = 0;
#endif
}
