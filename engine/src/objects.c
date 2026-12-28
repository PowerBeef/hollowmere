// SPDX-License-Identifier: MIT
// Hollowmere object renderer (Thumb, ROM): the driver, and the occluder pass
// before the world is drawn.
#include "engine.h"
#include "assets.h"
#include "render.h"
#include "objects.h"
#include "world.h"
#include "dev.h"

EWRAM_BSS PropInst g_props[MAX_PROPS];
int g_numProps;
EWRAM_BSS PropInst g_dynProps[MAX_DYNPROPS];
int g_numDynProps;

#include "objdrv.inc"
EWRAM_BSS DrawItem s_items[MAX_PROPS + MAX_DYNPROPS + MAX_SPRITES];
#ifdef DEV
u32 g_frozenLog;
#endif

// ---------------------------------------------------------------- occluders
// Before the world is drawn: mark, per column, the rows that a big opaque
// prop face will paint over anyway, so the wall behind it is not drawn
// (the faces themselves in occ_face, IWRAM).
extern s16 g_covT[VIEW_W], g_covB[VIEW_W];
extern s32 g_covF[VIEW_W];
extern void occ_face(const PropInst *pi, const MFace *fc, const MVert *mv, s32 f0, s32 r0, s32 ca, s32 sa, s32 hb);
extern u32 g_lodScale;

void occluders_prepass(void) {
    // (covT and covB are adjacent: one fill clears both)
    static const u32 zero = 0, far = 0x7FFFFFFF;
    bios_cpufastset(&zero, g_covT, (VIEW_W * 4 / 4) | (1 << 24));
    bios_cpufastset(&far, g_covF, (VIEW_W * 4 / 4) | (1 << 24));
    const u8 *list = visible_props();
    int count = list ? *list++ : g_numProps;
    for (int j = 0; j < count + g_numDynProps; j++) {
        int i = j >= count ? g_numProps + j - count : list ? list[j] : j;
        const PropInst *pi = i < g_numProps ? &g_props[i] : &g_dynProps[i - g_numProps];
        if (pi->flags & PIF_HIDDEN) continue;
        const Model *m = &models[pi->model];
        if (!m->nocc && (!m->far || !models[m->far - 1].nocc)) continue;
        s32 dx = pi->x - g_cam.x, dy = pi->y - g_cam.y;
        if (dx > (6 << 16) || dx < -(6 << 16) || dy > (6 << 16) || dy < -(6 << 16)) continue;
        s32 f0 = mulq14(dx, g_cam.dirX) + mulq14(dy, g_cam.dirY);
        s32 r0 = mulq14(dy, g_cam.dirX) - mulq14(dx, g_cam.dirY);
        if (m->far) {
            u16 rl = (u16)(pi->angle - ANGLE4(g_cam.angle));
            m = model_lod(m, prop_centre_depth(m, f0, r0, lu_cos4(rl), lu_sin4(rl)));
            if (!m->nocc) continue;
        }
        if (m->nv > OBJ_MAXV || m->nf > OBJ_MAXF) continue;           // (draw_prop will not draw it)
        s32 rad = (s32)m->radius << 8;
        if (f0 - rad < 0x4000 || f0 - rad > (5 << 16)) continue;     // far faces cover little
        s32 ar = r0 < 0 ? -r0 : r0;
        if (ar > ((f0 * 3) >> 2) + rad + (rad >> 1)) continue;
        s32 wx = -dx, wy = -dy;
        s32 co = lu_cos(pi->angle), so = lu_sin(pi->angle);
        s32 cmx = (mulq14(wx, co) + mulq14(wy, so)) >> 8;
        s32 cmy = (mulq14(wy, co) - mulq14(wx, so)) >> 8;
        s32 cmz = EYE_256 - pi->z;
        u16 rel = (u16)(pi->angle - ANGLE4(g_cam.angle));
        s32 ca = lu_cos4(rel), sa = lu_sin4(rel);
        s32 hb = ((s32)pi->z - EYE_256) << 8;
        for (int k = 0; k < m->nocc; k++) {
            const MFace *fc = &m->f[k];
            s32 dot = fc->n[0] * cmx + fc->n[1] * cmy + fc->n[2] * cmz - fc->d;
            if (dot <= 0) continue;
            occ_face(pi, fc, m->v, f0, r0, ca, sa, hb);
        }
    }
}


// ------------------------------------------------------------- lintels
// An object at this depth is about to be drawn in columns c0..c1: where a
// column looks through several openings, cut the object off at the lowest
// lintel of the ones nearer than it (see render.h). Rare: only views through
// two or three doorways in a row have such columns.
void clip_for_depth(int c0, int c1, s32 depth) {
    for (int b = c0 >> 3; b <= c1 >> 3; b++) {
        if (!g_multi8[b]) continue;
        int e = b * 8 + 7;
        if (e > c1) e = c1;
        for (int c = b * 8 < c0 ? c0 : b * 8; c <= e; c++) {
            if (g_clipDepth[c] == 0x7FFFFFFF) continue;
            const ClipMore *m = &g_clipMore[c];
            if (m->d1 == 0x7FFFFFFF) continue;
            g_clipTop[c] = depth > m->d2 ? m->b2 : depth > m->d1 ? m->b1 : m->b0;
        }
    }
}

