// SPDX-License-Identifier: MIT
// Hollowmere world renderer: thin-wall raycaster with see-through doorways,
// per-room floor/ceiling materials and colormap lighting, full resolution.
// Compiled as ARM code and placed in IWRAM.
//
// A frame: mark the wall rows that big furniture faces will hide; cast all
// 240 rays; fill floors and ceilings; draw walls and lintels; then the
// objects (3D furniture, door leaves, sprites; objects.iwram.c) far to near.
#include "engine.h"
#include "assets.h"
#include "render.h"
#include "dev.h"

// ---------------------------------------------------------------- state
// g_colormap (32 light levels x 256 colours) lives in VRAM, see gba.ld
#ifdef PIXCNT
u32 g_castStat[8];
#endif
// g_zbuf: perpendicular distance of each column's solid wall (VRAM, see gba.ld)
// g_zmax8, g_zmin8, g_cdmin8: per block of 8 columns (VRAM, see gba.ld)
extern s32 g_zmax8[VIEW_W / 8], g_zmin8[VIEW_W / 8], g_cdmin8[VIEW_W / 8];
EWRAM_BSS u8 g_edges[MAP_W * MAP_H * 2] ALIGN4;
const EdgeType *g_edgeTypes;

#define MAXOV 3      // see-through openings remembered per column (nearest first)
// (the first two in the column's ColHit, whose layout rasm.s knows; a third,
// which takes a view through three doorways in a row, beside it)
typedef struct { s32 dist; const u8 *tex; u8 light, lintel, pad[2]; } Ov3;
EWRAM_BSS static Ov3 s_ov3[8];
EWRAM_BSS ClipMore g_clipMore[VIEW_W];
EWRAM_BSS u32 g_multi8w[(VIEW_W / 8 + 2) / 4];
u8 g_multiAny;

// for objects: anything farther than clipDepth is hidden above row clipTop
// g_clipTop / g_clipDepth live in VRAM (see gba.ld)

// tables (filled by render_init / render_build_flash_tables)
// g_camX (Q14 camera-plane coordinate per column), g_coneOf (flashlight cone
// class per column, 0 = centre) and g_rowDist2 (floor pair distance, 8.8
// tiles) live in VRAM (see gba.ld; rebuilt by render_enter_3d)
u8 (*g_flashW)[256];                    // what the flashlight gives a wall, in eighths of a light level, by cone class and dist (1/16 tile): one of lighting.c's tables
// g_flatTbl / g_flatTblF (per-pair d<<16 | lc<<8 | lf, 0 ends) live in VRAM, see gba.ld
extern u32 g_flatTbl[NCONE][NPAIR_C + 1];
extern u32 g_flatTblF[NCONE][NPAIR_F - NPAIR_C + 1];
FlatCtx g_flatCtx;
s32 g_floorSplit = 0;
u8 g_halfWidth;                    // this frame is drawn at half width (the last two detail levels)
extern u32 g_vhalf;              // one sample per two rows (propasm.s)
s32 g_wallHalfLh = 0;
// g_fullC0, g_fullC1: the full-resolution band of columns (the rest: one
// sample per pair); defined next to each other in propasm.s (read as a pair)

typedef struct { u32 sdx, sdy, ddx, ddy; const u8 *p; s32 stepXb, stepYb, ex, ey; } DDAE;
#define SEC_NEVER 0x7FFFFFF     // sec4096[] where the cosine is zero (build_assets.py)
extern u32 dda_edge(DDAE *d);

// Occluders: rows of the wall that big opaque prop faces in front of it will
// cover anyway (filled by the object pre-pass; covF = depth of the face).
// In spare VRAM (see gba.ld).
extern s16 g_covT[VIEW_W], g_covB[VIEW_W];
extern s32 g_covF[VIEW_W];

typedef struct {
    s32 dist;
    u32 lh;
    const u8 *tcol;
    u8 light, nov, pad[2];
    s32 ovDist[2];
    const u8 *ovTex[2];
    u8 ovLight[2], ovLintel[2];
    // for interpolating the column between two hits on the same plain wall
    u32 key;            // edge cell << 1 | side; 0 = not a plain wall
    const u8 *tex;      // texture of the face hit
    u16 f;              // hit position along the edge (16-bit fraction)
    u8 flip, l8;        // texture read right to left; light in eighths of a level
} ColHit;

typedef struct {
    s32 px, py, dirX, dirY, plX, plY;
    const u8 *edges, *start;
    const EdgeType *types;
    u32 fracX, fracY;
    u16 camA;
} CastCtx;

// The light on a wall at column col, in eighths of a level: the flashlight's
// or the room's, whichever is brighter. Both are kept coarsely, the beam in
// classes of 7.5 columns and the room in half cells, and are blended between
// the two nearest, or their steps would stand on the wall as stripes.
static inline __attribute__((always_inline)) u32 wall_light(int col, u32 di, int gx, int gy, s32 w, int side) {
    s32 c = 2 * col - (VIEW_W - 1);
    if (c < 0) c = -c;
    c = ((c * (256 * NCONE * 16 / VIEW_W)) >> 8) - 8;       // 16 to a class, from the middle of the first
    if (c < 0) c = 0;
    if (c > (NCONE - 1) * 16) c = (NCONE - 1) * 16;
    const u8 *t = g_flashW[c >> 4] + di;
    u32 l = t[0];
    s32 fr = c & 15;
    if (fr) l = (l * (16 - fr) + t[256] * fr) >> 4;
    // the half cell beside this one along the wall, on the side w is nearer
    // to, unless a wall stands between them
    const u8 *g = &g_lightgrid[((gy & 63) << 6) | (gx & 63)];
    s32 g0 = *g & LG_LIGHT, g8 = g0 << 3;
    int along = side ? gx : gy, d = 1;
    fr = (w & 0x7FFF) - 0x4000;
    if (fr < 0) { fr = -fr; d = -1; }
    int open = 1;
    if ((along ^ (d >> 1)) & 1) {                          // the next half cell is in the next cell
        int e = (((gy >> 1) & (MAP_W - 1)) << MAP_SHIFT | ((gx >> 1) & (MAP_W - 1))) + (d > 0 ? (side ? 1 : MAP_W) : 0);
        open = !g_edges[e * 2 + !side];
    }
    if (open) g8 += (((g[side ? d : d * 64] & LG_LIGHT) - g0) * fr) >> 12;
    g8 += 4;                                                // (to the nearest level: the beam's table is rounded down)
    return g8 > (s32)l ? (u32)g8 : l;
}

// cast the ray of one column through the thin-wall map
__attribute__((noinline)) IWRAM_CODE static void cast_column(const CastCtx *k, int col, ColHit *h) {
    u32 ai = ((u16)(k->camA + ray_angle[col])) >> 4;        // 0..4095 (both are whole steps)
    s32 rc = sin4096[(ai + 1024) & 4095];                   // cos, Q14
    s32 rs = sin4096[ai];                                   // sin, Q14
    u32 ddx = sec4096[ai];                                  // |1/cos| 16.16
    u32 ddy = sec4096[(ai + 3072) & 4095];                  // |1/sin|
    s32 fish = ray_fishcos[col];
    const s32 px = k->px, py = k->py;
    DDAE dd;
    int stepX, stepY;
    dd.ddx = ddx; dd.ddy = ddy;
    if (rc < 0) { stepX = -1; dd.sdx = (u32)(((u64)k->fracX * ddx) >> 16); }
    else        { stepX = 1;  dd.sdx = (u32)(((u64)(0x10000 - k->fracX) * ddx) >> 16); }
    if (rs < 0) { stepY = -1; dd.sdy = (u32)(((u64)k->fracY * ddy) >> 16); }
    else        { stepY = 1;  dd.sdy = (u32)(((u64)(0x10000 - k->fracY) * ddy) >> 16); }
    // a ray exactly along an axis never crosses the edges parallel to it
    // (the table's top value is "no crossing", not a distance to scale)
    if (ddx == SEC_NEVER) dd.sdx = 0xFFFFFFFF;
    if (ddy == SEC_NEVER) dd.sdy = 0xFFFFFFFF;
    dd.p = k->start;
    dd.stepXb = stepX * 2; dd.stepYb = stepY * (MAP_W * 2);
    dd.ex = stepX > 0 ? 0 : 2;
    dd.ey = stepY > 0 ? 1 : MAP_W * 2 + 1;
    const u8 *edges = k->edges;
    const EdgeType *types = k->types;

#ifdef PIXCNT
    g_castStat[0]++;
#endif
    int nov = 0;
    s32 e = 0x80000;
    const u8 *tex = walltex[0];
    u32 texx = 0, ff = 0, flip = 0, key = 0;
    int side = 0, gx = 0, gy = 0;
    s32 along = 0;
    for (int guard = 0; guard < 24; guard++) {
        u32 r = dda_edge(&dd);
        const EdgeType *et = &types[r & 0xFF];
        side = r >> 8;
        s32 w;
        int low;            // viewer on the low-coordinate side of the edge
        if (side == 0) { e = (s32)(dd.sdx - ddx); w = py + (s32)(((s64)e * rs) >> 14); low = stepX > 0; }
        else           { e = (s32)(dd.sdy - ddy); w = px + (s32)(((s64)e * rc) >> 14); low = stepY > 0; }
        u32 f = w & 0xFFFF;
        u32 tx = f >> 10;
        u32 fl = side == 0 ? stepX < 0 : stepY > 0;
        if (fl) tx = 63 - tx;      // read left to right
        int fi = low ? 0 : 1;
        u32 tid = et->tex[fi];
        // light: the half cell just in front of the edge, on the viewer's side
        int cell = (dd.p - edges) >> 1;
        if (side == 0) {
            int bx = (cell & (MAP_W - 1)) + (stepX < 0);
            gx = 2 * bx - (stepX > 0); gy = w >> 15;
        } else {
            int by = (cell >> MAP_SHIFT) + (stepY < 0);
            gy = 2 * by - (stepY > 0); gx = w >> 15;
        }
        if (et->kind != EK_WALL) {
            u32 pw = (u32)et->panel << 10;
            if (f >= pw && f < 0x10000 - pw) {
                int closed = et->kind == EK_DOOR && g_doors[et->param].open == 0;
                if (closed) tid = et->alt[fi];
                else {
                    // see-through: remember the lintel above the opening, keep going
                    if (nov < 2) {
                        h->ovDist[nov] = (s32)(((s64)e * fish) >> 14);
                        h->ovTex[nov] = walltex[tid] + (tx << 7);
                        h->ovLight[nov] = g_lightgrid[((gy & 63) << 6) | (gx & 63)] & LG_LIGHT;
                        h->ovLintel[nov] = et->lintel;
                        nov++;
                    } else if (nov < MAXOV) {
                        Ov3 *o = &s_ov3[col & 7];
                        o->dist = (s32)(((s64)e * fish) >> 14);
                        o->tex = walltex[tid] + (tx << 7);
                        o->light = g_lightgrid[((gy & 63) << 6) | (gx & 63)] & LG_LIGHT;
                        o->lintel = et->lintel;
                        nov++;
                    }
                    continue;
                }
            }
        }
        tex = walltex[tid];
        texx = tx; along = w;
        ff = f; flip = fl;
        if (et->kind == EK_WALL) key = ((u32)(dd.p - edges) << 1) | side | 0x80000000u;
        break;
    }
    h->nov = nov;
#ifdef PIXCNT
    if (nov) g_castStat[2]++;
    if (!key) g_castStat[3]++;
#endif
    s32 dist = (s32)(((s64)e * fish) >> 14);
    if (dist < 0x1000) dist = 0x1000;
    h->dist = dist;
    g_zbuf[col] = dist;
    u32 lh;
    if (dist < (8 << 16)) lh = lh_near[dist >> 6];
    else { u32 i = dist >> 9; lh = i < 8192 ? lh_far[i] : 2; }
    h->lh = lh;
    h->tcol = tex + (texx << 7);
    u32 di = dist >> 12; if (di > 255) di = 255;
    u32 l = wall_light(col, di, gx, gy, along, side);
    h->key = nov ? 0 : key;
    h->tex = tex; h->f = ff; h->flip = flip; h->l8 = l;
    l >>= 3;
    if (side && l > 1) l--;   // subtle axis shading
    h->light = l;
}

// The column between two columns that hit the same plain wall hits it too:
// on a plane 1/z and u/z are linear across the screen, so its distance and
// texture coordinate follow from the neighbours' without a ray. Its light is
// taken half way between theirs.
__attribute__((noinline)) IWRAM_CODE static void lerp_column(int col, const ColHit *a, const ColHit *c, ColHit *h) {
#ifdef PIXCNT
    g_castStat[1]++;
#endif
    s32 wa = (s32)rcp16((u32)a->dist), wc = (s32)rcp16((u32)c->dist);
    u32 rs = rcp16((u32)(wa + wc));
    s32 dist = (s32)(rs << 1);
    if (dist < 0x1000) dist = 0x1000;
    s32 t = (s32)(((u64)(u32)wc * rs) >> 16);              // weight of c (16.16)
    s32 f = a->f + (s32)(((s64)((s32)c->f - (s32)a->f) * t) >> 16);
    u32 tx = (u32)f >> 10;
    if (a->flip) tx = 63 - tx;
    h->nov = 0;
    h->dist = dist;
    g_zbuf[col] = dist;
    u32 lh;
    if (dist < (8 << 16)) lh = lh_near[dist >> 6];
    else { u32 i = dist >> 9; lh = i < 8192 ? lh_far[i] : 2; }
    h->lh = lh;
    h->tex = a->tex;
    h->tcol = a->tex + (tx << 7);
    h->key = a->key; h->f = f; h->flip = a->flip;
    u32 l = (a->l8 + c->l8) >> 1;
    h->l8 = l;
    l >>= 3;
    if ((a->key & 1) && l > 1) l--;
    h->light = l;
}

// ------------------------------------------------------------ walls
typedef struct { s32 y0, y1, top; u32 step; } WallSpan;

static inline void wall_span(const ColHit *h, WallSpan *w) {
    int top = HORIZON - (int)(h->lh >> 1);
    int y0 = top, y1 = top + (int)h->lh;
    if (y0 < ROW0) y0 = ROW0;
    if (y1 > ROW1) y1 = ROW1;
    w->top = top; w->y0 = y0; w->y1 = y1;
    w->step = (u32)(((u64)h->dist * 26214) >> 16);     // 128 texels / lh rows = 0.4 * dist
}

// one opening of a column: its depth, and the row its lintel comes down to
static inline s32 opening(int col, const ColHit *h, int k, int *bottom, const u8 **tex, u32 *light) {
    s32 od; int lintel;
    if (k < 2) { od = h->ovDist[k]; lintel = h->ovLintel[k]; *tex = h->ovTex[k]; *light = h->ovLight[k]; }
    else { const Ov3 *o = &s_ov3[col & 7]; od = o->dist; lintel = o->lintel; *tex = o->tex; *light = o->light; }
    if (od < 0x1000) od = 0x1000;
    u32 olh = od < (8 << 16) ? lh_near[od >> 6] : lh_far[od >> 9];
    *bottom = HORIZON - (int)(olh >> 1) + (int)((olh * (u32)(WALL_H * 32 - lintel)) >> 6);
    return od;
}

// what a column's openings hide of the objects behind them (see render.h)
__attribute__((optimize("Os"))) IWRAM_CODE static void lintel_clip(int col, const ColHit *h) {
    const u8 *tex; u32 light;
    int b0, b;
    g_clipDepth[col] = opening(col, h, 0, &b0, &tex, &light);
    // A nearby lintel can project above the screen. Polygon spans use
    // this limit directly as their first writable row. Clamp before
    // saving it or accumulating the limits for more distant openings.
    if (b0 < ROW0) b0 = ROW0;
    g_clipTop[col] = b0;
    ClipMore *m = &g_clipMore[col];
    m->d1 = m->d2 = 0x7FFFFFFF;
    if (h->nov < 2) return;
    // (the openings come nearest first; each lintel hides at least what the nearer ones do)
    m->b0 = b0;
    m->d1 = opening(col, h, 1, &b, &tex, &light);
    if (b < b0) b = b0;
    m->b1 = m->b2 = b;
    if (h->nov > 2) {
        int b2;
        m->d2 = opening(col, h, 2, &b2, &tex, &light);
        m->b2 = b2 > b ? b2 : b;
    }
    g_multi8[col >> 3] = 1;
    g_multiAny = 1;
}

// lintels over the openings a column looks through, far to near
__attribute__((optimize("Os"))) IWRAM_CODE static void draw_lintels(u8 *fb, int col, const ColHit *h) {
    int cone = g_coneOf[col];
    for (int k = h->nov - 1; k >= 0; k--) {
        const u8 *tex; u32 light;
        int obot;
        s32 od = opening(col, h, k, &obot, &tex, &light);
        u32 olh = od < (8 << 16) ? lh_near[od >> 6] : lh_far[od >> 9];
        int otop = HORIZON - (int)(olh >> 1);
        // the lintel covers the wall above the opening height
        int a = otop < ROW0 ? ROW0 : otop, b = obot > ROW1 ? ROW1 : obot;
        if (b <= a) continue;
        u32 ostep = (u32)(((u64)od * 26214) >> 16);
        u32 ol = g_flashW[cone][od >> 12 > 255 ? 255 : od >> 12] >> 3;
        if (light > ol) ol = light;
        col_one(fb + a * 240 + col, b - a, tex, g_colormap + (ol << 8), (u32)(a - otop) * ostep, ostep);
    }
}

// the rows of a column's wall that a big prop face in front of it will hide
static inline void occ_rows(int col, s32 dist, s32 *sT, s32 *sB) {
    if (g_covF[col] < dist) { *sT = g_covT[col]; *sB = g_covB[col]; }
    else { *sT = *sB = ROW1; }
}

// the walls of a column pair (rasm.s)
extern void wall_pair(u8 *fb, int col, const ColHit *ha, const ColHit *hb);

// four columns of one plain wall at once (rasm.s)
typedef struct {
    u8 *p0; s32 ra, rb, Y0, Y1; s32 y0[4], y1[4];
    const u8 *qtex; u32 tp, st; const u8 *cm[4]; u32 flip, hmax;
} QuadArgs;
extern void quad_span(QuadArgs *q);

// The four columns of a group on one plain wall, at a level where its
// texels are about one per column: drawn together, each row from one read
// of four neighbouring texels (the quad's texels may stand one off from each
// column's own, and column 1's rows stand for all four). Returns 0 when they
// do not qualify (the pairs draw them then). (rasm.s)
extern int wall_quad(u8 *fb, int col, const ColHit *h);

// Where a wall runs steeply away from the viewer its foot differs by several
// rows between the columns that share a floor sample, and the first samples
// under it lie behind it: on the next room's floor, whose white tiles showed
// as a dotted line along a dark corridor's skirting. For the columns in which
// that happens the row pairs' distances (8.8, in the high halves) are cut to
// the wall's, between the two columns that the sample's ray runs between.
#define FLAT_CUT 4
static struct { u32 *t; int n; u32 keep[FLAT_CUT]; } s_cut;
__attribute__((noinline, optimize("Os"))) IWRAM_CODE static void flat_cut(u32 *t, u32 lim) {
    int n = 0;
    for (u32 w; n < FLAT_CUT && (w = t[n]) >> 16 > lim; n++) { s_cut.keep[n] = w; t[n] = lim << 16 | (w & 0xFFFF); }
    s_cut.t = t; s_cut.n = n;
}
__attribute__((noinline, optimize("Os"))) IWRAM_CODE static void flat_uncut(void) {
    while (s_cut.n) { s_cut.n--; s_cut.t[s_cut.n] = s_cut.keep[s_cut.n]; }
}
#define FLAT_AT(cone, j) ((j) < NPAIR_C ? &g_flatTbl[cone][j] : &g_flatTblF[cone][(j) - NPAIR_C])
#define FLAT_LIM(a, b) ((u32)((a)->dist + (b)->dist - 0x800) >> 9)       // (their mean, and a hair)

// ------------------------------------------------------------- the frame
#ifdef DEV
EWRAM_BSS u32 g_profStage[4];          // cycles: ray casting, floors + walls, occluder pass, objects
volatile u32 g_noObjects;    // bench: skip the objects
#endif

// what both ways to draw the room start with
static inline __attribute__((always_inline)) void room_start(CastCtx *k) {
    k->px = g_cam.x; k->py = g_cam.y;
    k->dirX = g_cam.dirX; k->dirY = g_cam.dirY;
    k->plX = g_cam.planeX; k->plY = g_cam.planeY;
    k->edges = g_edges;
    k->types = g_edgeTypes;
    k->fracX = k->px & 0xFFFF; k->fracY = k->py & 0xFFFF;
    k->camA = ANGLE4(g_cam.angle);
    k->start = k->edges + ((((k->py >> 16) << MAP_SHIFT) | (k->px >> 16)) << 1);
    g_flatCtx.px64 = k->px << 6;
    g_flatCtx.py64 = k->py << 6;
    if (g_multiAny) { g_multiAny = 0; for (int i = 0; i < (VIEW_W / 8 + 2) / 4; i++) g_multi8w[i] = 0; }
}

// the farthest and nearest wall and the nearest lintel in each block of 8
// columns (prop culling, depth tests skipped), from a group of four
static inline __attribute__((always_inline)) void block_depths(int col, s32 mx, s32 mn, s32 cd) {
    int b = col >> 3;
    if (col & 4) {
        if (g_zmax8[b] > mx) mx = g_zmax8[b];
        if (g_zmin8[b] < mn) mn = g_zmin8[b];
        if (g_cdmin8[b] < cd) cd = g_cdmin8[b];
    }
    g_zmax8[b] = mx; g_zmin8[b] = mn; g_cdmin8[b] = cd;
}

// Walls, floors and ceilings. A function of its own so that its frame (the
// ring of column hits is most of 600 bytes) is off the stack again before
// the objects are drawn: that is where the stack is deepest. Returns the
// time spent casting (test ROM).
OVERLAY_A static u32 draw_room(u8 *fb) {
    CastCtx k;
    room_start(&k);
    int js = g_floorSplit;
    DEV_ONLY(u32 tc = 0;)
    // The view in groups of four columns, left to right. Rays: every even
    // column, the odd ones in between mostly interpolated on plain walls
    // (a ring of the last few hits, in IWRAM).
    ColHit ring[8];
    #define H(c) (&ring[(c) & 7])
    DEV_ONLY(u32 tq = PROF_T();)
    cast_column(&k, 0, H(0));
    DEV_ONLY(tc += PROF_T() - tq;)
    for (int col = 0; col < VIEW_W; col += 4) {
        DEV_ONLY(tq = PROF_T();)
        // every fourth column is cast; the one between two hits on the same
        // plain wall is interpolated, then the odd ones the same way
        if (col + 4 < VIEW_W) {
            cast_column(&k, col + 4, H(col + 4));
            if (H(col)->key && H(col)->key == H(col + 4)->key) lerp_column(col + 2, H(col), H(col + 4), H(col + 2));
            else cast_column(&k, col + 2, H(col + 2));
        } else cast_column(&k, col + 2, H(col + 2));
        for (int o = col + 1; o < col + 4; o += 2) {
            ColHit *a = H(o - 1), *c = H(o + 1);
            if (o + 1 < VIEW_W && a->key && a->key == c->key) lerp_column(o, a, c, H(o));
            else cast_column(&k, o, H(o));
        }
        for (int c = col; c < col + 4; c++) {
            if (H(c)->nov) lintel_clip(c, H(c));
            else { g_clipDepth[c] = 0x7FFFFFFF; g_clipTop[c] = ROW0; }
        }
        {
            s32 mx = g_zbuf[col], mn = mx, cd = g_clipDepth[col];
            for (int c = col + 1; c < col + 4; c++) {
                s32 z = g_zbuf[c];
                if (z > mx) mx = z;
                if (z < mn) mn = z;
                if (g_clipDepth[c] < cd) cd = g_clipDepth[c];
            }
            block_depths(col, mx, mn, cd);
        }
        DEV_ONLY(tc += PROF_T() - tq;)
        // floors and ceilings: one sample per 2x2 pixels near the viewer, per
        // 4x2 beyond g_floorSplit (far, small and dim), along the ray between
        // the columns sampled
        const ColHit *h0 = H(col), *h1 = H(col + 1), *h2 = H(col + 2), *h3 = H(col + 3);
        u32 m0 = h0->lh < h1->lh ? h0->lh : h1->lh;
        u32 m1 = h2->lh < h3->lh ? h2->lh : h3->lh;
        int jg = (int)((m0 < m1 ? m0 : m1) >> 2);   // row pairs from the eye line to the lowest wall foot
        if (jg < js) {
            int cone = g_coneOf[col + 1];
            s32 cx = (g_camX[col + 1] + g_camX[col + 2]) >> 1;
            s32 rdx = k.dirX + ((k.plX * cx) >> 14), rdy = k.dirY + ((k.plY * cx) >> 14);
            int j = jg;
            if (j < NPAIR_C) {
                int e = js < NPAIR_C ? js : NPAIR_C;
                u32 *t = &g_flatTbl[cone][e], keep = *t;
                *t = 0;
                u32 *f = FLAT_AT(cone, j), lim = FLAT_LIM(h1, h2);
                if (*f >> 16 > lim) flat_cut(f, lim);
                flat_column2(fb + (HORIZON + 2 * j) * 240 + col, fb + (HORIZON - 1 - 2 * j) * 240 + col,
                             &g_flatTbl[cone][j], &g_flatCtx, rdx, rdy);
                if (s_cut.n) flat_uncut();
                *t = keep;
                j = e;
            }
            if (j < js && j >= NPAIR_C) {
                u32 *t = &g_flatTblF[cone][js - NPAIR_C], keep = *t;
                *t = 0;
                flat_floor2(fb + (HORIZON + 2 * j) * 240 + col, &g_flatTblF[cone][j - NPAIR_C], &g_flatCtx, rdx, rdy);
                *t = keep;
            }
        }
        for (int pc = col; pc < col + 4; pc += 2) {
            const ColHit *ha = H(pc), *hb = H(pc + 1);
            s32 cx = (g_camX[pc] + g_camX[pc + 1]) >> 1;
            s32 rdx = k.dirX + ((k.plX * cx) >> 14);
            s32 rdy = k.dirY + ((k.plY * cx) >> 14);
            u32 lhm = ha->lh < hb->lh ? ha->lh : hb->lh;
            int j = (int)(lhm >> 2);
            if (j < js) j = js;
            if (j < NPAIR_F) {
                int cone = g_coneOf[pc];
                u32 *f = FLAT_AT(cone, j), lim = FLAT_LIM(ha, hb);
                if (*f >> 16 > lim) flat_cut(f, lim);
                if (j < NPAIR_C) {
                    flat_column(fb + (HORIZON + 2 * j) * 240 + pc, fb + (HORIZON - 1 - 2 * j) * 240 + pc,
                                &g_flatTbl[cone][j], &g_flatCtx, rdx, rdy);
                    j = NPAIR_C;
                }
                flat_floor(fb + (HORIZON + 2 * j) * 240 + pc, &g_flatTblF[cone][j - NPAIR_C], &g_flatCtx, rdx, rdy);
                if (s_cut.n) flat_uncut();
            }
        }
        // walls and lintels (skipping rows big furniture faces will hide)
        if (!wall_quad(fb, col, H(col))) {
#ifdef PIXCNT
            ((volatile u32 *)0x02037000)[11]++;
#endif
            wall_pair(fb, col, H(col), H(col + 1));
            wall_pair(fb, col + 2, H(col + 2), H(col + 3));
        }
        for (int c = col; c < col + 4; c++) if (H(c)->nov) draw_lintels(fb, c, H(c));
    }
    #undef H
#ifdef DEV
    return tc;
#else
    return 0;
#endif
}

// ---- the half-width levels: a pair of columns is one sample, from the ray
// to the store. (draw_room works out both columns of a pair, then finds them
// the same.) The tables the objects are tested against still have both.

// a pair's wall: a texel per row, or per two when g_vhalf is set or the wall is so near that two rows share one
OVERLAY_B static void wall_half(u8 *fb, int col, const ColHit *h) {
    static const u16 mips[4] = { 0, 8192, 10240, 10752 };       // (where each half-size copy of a texture starts: rasm.s, WT_CM)
    WallSpan w;
    wall_span(h, &w);
    int m = w.step < 0x16A0A ? 0 : w.step < 0x2D414 ? 1 : w.step < 0x5A828 ? 2 : 3;
    const u8 *t = h->tex + mips[m] + (((u32)(h->tcol - h->tex) >> 7 >> m) << (7 - m));
    const u8 *cm = g_colormap + (h->light << 8);
    s32 T = ROW1, B = ROW1;             // the rows a big prop face in front will cover in both columns
    if (g_covF[col] < h->dist && g_covF[col + 1] < h->dist) {
        T = g_covT[col] > g_covT[col + 1] ? g_covT[col] : g_covT[col + 1];
        B = g_covB[col] < g_covB[col + 1] ? g_covB[col] : g_covB[col + 1];
        if (T >= B) T = B = ROW1;
    }
    int y0 = w.y0, e = w.y1 < T ? w.y1 : T;
    void (*fill)(u8 *, const u8 *, const u8 *, u32, u32, int) = g_vhalf || h->lh >= 256 ? wall_column2 : wall_column;
    for (;;) {                          // above them, then below
        if (e > y0) fill(fb + y0 * 240 + col, t, cm, ((u32)(y0 - w.top) * w.step) >> m, w.step >> m, e - y0);
        if (B >= ROW1) break;
        if (y0 < B) y0 = B;
        e = w.y1; B = ROW1;
    }
}

// what a pair's openings hide of the objects behind them
OVERLAY_B static void clips_half(int c, const ColHit *h) {
    if (h->nov) {
        lintel_clip(c, h);
        g_clipDepth[c + 1] = g_clipDepth[c]; g_clipTop[c + 1] = g_clipTop[c]; g_clipMore[c + 1] = g_clipMore[c];
    } else {
        g_clipDepth[c] = g_clipDepth[c + 1] = 0x7FFFFFFF;
        *(u32 *)&g_clipTop[c] = ROW0 | ROW0 << 16;
    }
}

static inline void lintels_half(u8 *fb, int c, const ColHit *h) {
    if (!h->nov) return;
    if (h->nov > 2) s_ov3[(c + 1) & 7] = s_ov3[c & 7];
    draw_lintels(fb, c, h);
    draw_lintels(fb, c + 1, h);
}

OVERLAY_B static u32 draw_room_half(u8 *fb) {
    CastCtx k;
    room_start(&k);
    DEV_ONLY(u32 tc = 0, tq = PROF_T();)
    ColHit hit[3], *a = &hit[0], *b = &hit[1], *c = &hit[2];
    cast_column(&k, 0, a);
    DEV_ONLY(tc += PROF_T() - tq;)
    for (int col = 0; col < VIEW_W; col += 4) {
        DEV_ONLY(tq = PROF_T();)
        int more = col + 4 < VIEW_W;
        if (more) cast_column(&k, col + 4, c);
        if (more && a->key && a->key == c->key) lerp_column(col + 2, a, c, b);
        else cast_column(&k, col + 2, b);
        s32 za = a->dist, zb = b->dist;
        g_zbuf[col + 1] = za; g_zbuf[col + 3] = zb;
        clips_half(col, a);
        clips_half(col + 2, b);
        block_depths(col, za > zb ? za : zb, za < zb ? za : zb,
                     g_clipDepth[col] < g_clipDepth[col + 2] ? g_clipDepth[col] : g_clipDepth[col + 2]);
        DEV_ONLY(tc += PROF_T() - tq;)
        // floors and ceilings: one sample per 4x2 pixels
        int j = (int)((a->lh < b->lh ? a->lh : b->lh) >> 2), cone = g_coneOf[col + 1];
        if (j < NPAIR_F) {
            s32 cx = (g_camX[col + 1] + g_camX[col + 2]) >> 1;
            s32 rdx = k.dirX + ((k.plX * cx) >> 14), rdy = k.dirY + ((k.plY * cx) >> 14);
            u32 *f = FLAT_AT(cone, j), lim = FLAT_LIM(a, b);
            if (*f >> 16 > lim) flat_cut(f, lim);
            if (j < NPAIR_C) {
                flat_column2(fb + (HORIZON + 2 * j) * 240 + col, fb + (HORIZON - 1 - 2 * j) * 240 + col, &g_flatTbl[cone][j], &g_flatCtx, rdx, rdy);
                j = NPAIR_C;
            }
            flat_floor2(fb + (HORIZON + 2 * j) * 240 + col, &g_flatTblF[cone][j - NPAIR_C], &g_flatCtx, rdx, rdy);
            if (s_cut.n) flat_uncut();
        }
        wall_half(fb, col, a);
        wall_half(fb, col + 2, b);
        lintels_half(fb, col, a);
        lintels_half(fb, col + 2, b);
        ColHit *t = a; a = c; c = t;
    }
#ifdef DEV
    return tc;
#else
    return 0;
#endif
}

ROM_ARM void render_view(u8 *fb) {
#ifdef PIXCNT
    { volatile u32 *pc = (volatile u32 *)0x02037000; for (int i = 0; i < 20; i++) pc[i] = 0; }
    for (int i = 0; i < 4; i++) g_castStat[i] = 0;
#endif
    DEV_ONLY(u32 t0 = PROF_T();)
    occluders_prepass();
    DEV_ONLY(u32 t1 = PROF_T();)
    g_halfWidth = g_fullC0 >= g_fullC1 && g_wallHalfLh > 320 && g_floorSplit >= NPAIR_F;
    overlay_use(g_halfWidth);
    DEV_ONLY(u32 tc =) (g_halfWidth ? draw_room_half : draw_room)(fb);
    DEV_ONLY(u32 t2 = PROF_T();)
#ifdef PIXCNT
    { volatile u32 *pc = (volatile u32 *)0x02037000; for (int i = 0; i < 20; i++) pc[64 + i] = pc[i]; }
#endif
    // objects, far to near
#ifdef DEV
    if (!g_noObjects)
#endif
    (g_halfWidth ? draw_objects_lo : draw_objects)(fb);
    DEV_ONLY(u32 t3 = PROF_T();)
#ifdef PIXCNT
    { volatile u32 *pc = (volatile u32 *)0x02037000; for (int i = 0; i < 20; i++) { pc[32 + i] = pc[i]; pc[96 + i] = pc[64 + i]; }
      for (int i = 0; i < 4; i++) pc[124 + i] = g_castStat[i]; }
#endif
#ifdef DEV
    g_profStage[0] = tc; g_profStage[1] = t2 - t1 - tc; g_profStage[2] = t1 - t0; g_profStage[3] = t3 - t2;
#endif
}
