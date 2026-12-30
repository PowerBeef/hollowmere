// SPDX-License-Identifier: MIT
// 3D props (furniture, door leaves) and their data formats
#ifndef OBJECTS_H
#define OBJECTS_H
#include "engine.h"

// ---------------------------------------------------------------- models
// Model space: x, y on the floor plane, z up, units of 1/256 tile.
typedef struct { s16 x, y, z; } MVert;

// A face is a convex quad (v[3] != 0xFF) or triangle. Vertical faces with
// horizontal top and bottom edges (box sides) take a faster path: their
// v coordinates run from the top edge to the bottom edge.
typedef struct {
    u8 v[4];
    u8 tex;          // prop texture; FACE_TEXINST = the instance's own texture
    u8 flags;        // FF_*
    s8 n[3];         // outward normal (model space), length ~64
    u8 lod;          // drawn up to this distance (1/8 tile); 255 = always
    u8 uv[8];        // u,v per vertex in texels (0..255, textures repeat every 64)
    u8 cut, pad;     // 1: its texture has holes (upright faces only: vface_cut)
                     // 2: the solid middle of such a face, not drawn: it marks the wall behind (FF_OCC)
    s32 d;           // plane: n . p = d for points p on the face
    s16 cx, cy;      // where the face samples the light grid (model space)
} MFace;
#define FACE_TEXINST 255
#define FF_VERT   1
#define FF_2SIDED 2
#define FF_OCC    4      // big opaque wall-like face (listed first; Model.nocc of them)
#define FF_THIN   8      // post or pole: never dropped, at least one column wide
#define FF_SHADE(f) ((s8)((f) & 0xF0) >> 4)   // signed light offset, bits 4-7

typedef struct {
    const MVert *v;
    const MFace *f;
    u8  nv, nf;
    u16 radius;      // xy bounding radius from the origin, 1/256 tile
    s16 zmax;        // top, 1/256 tile
    u8  nocc;        // faces 0..nocc-1 are occluders (FF_OCC)
    u8  mflags;      // MF_*
    u8  far;         // 1 + the model drawn instead beyond farDist (0: none)
    u8  farDist;     // 1/8 tile, from the model's centre (scaled with the detail level)
    s16 cx, cy;      // the model's centre (1/256 tile)
    u16 reach, pad;  // bounding radius from there, its far model included
    const u8 *order; // 32 rows of nf face numbers, far to near: order_row()
} Model;
#define MF_HALF 1        // always one sample per column pair (big, soft-textured: rugs)

// Which of a model's face orders to draw in, for a camera (dx, dy) from its
// centre in model space (1/256 tile). What hides what depends on nothing but
// where the camera stands, so the asset build works the orders out ahead
// (engine/tools/faceorder.py) for sixteen directions, near and far.
static inline int order_row(s32 dx, s32 dy, s32 radius) {
    int r = 0;
    if (dx < 0) { dx = -dx; r |= 1; }
    if (dy < 0) { dy = -dy; r |= 2; }
    if (dy > dx) { s32 t = dx; dx = dy; dy = t; r |= 4; }
    if (32 * dy > 13 * dx) r |= 8;          // past 22 degrees off the axis
    if (dx > radius + 224) r |= 16;
    return r;
}
extern const Model models[];
extern const u8 *const base_proptex[];
extern const u8 *proptex[];      // 64x64 column-major textures (ROM)

// --------------------------------------------------------------- instances
typedef struct {
    s32 x, y;        // 16.16 world position of the model origin
    s16 z;           // base height above the floor, 1/256 tile
    u16 angle;       // 0..65535
    u8  model;
    u8  flags;       // PIF_*
    u8  tex;         // texture for FACE_TEXINST faces
    s8  light;       // light bonus
} PropInst;
#define PIF_HIDDEN 1

extern PropInst g_props[MAX_PROPS];
extern int g_numProps;
extern PropInst g_dynProps[MAX_DYNPROPS];   // rebuilt every frame (door leaves)
extern int g_numDynProps;
IWRAM_CODE void draw_prop(u8 *fb, const PropInst *pi, s32 f0, s32 r0);

// ------------------------------------------------- shared by the two halves
// (objects.c culls, sorts and marks occluders; objects.iwram.c draws: both
// must agree on these, or a prop is marked as covering a wall and then drawn
// as a different model, or not at all)
#define OBJ_NEAR     0x1800          // near plane, 0.09 tile
#define OBJ_FARCULL  (12 << 16)
#define OBJ_MAXV     MAX_MODEL_VERTS // vertices and faces a model may have (limits.h)
#define OBJ_MAXF     MAX_MODEL_FACES

// the model to draw for a prop whose centre is at depth fc: its far version
// beyond the far distance, and from half of it when the whole view is at
// half width. (At the levels before that it is fixed, so that the governor
// never swaps models under a still camera while the picture stays sharp.)
extern u32 g_lodScale;               // 512 and more at half width (runtime.c)
static inline const Model *model_lod(const Model *m, s32 fc) {
    if (m->far && fc > 0) {
        u32 d = (u32)fc >> 13;
        if (g_lodScale >= 512) d *= 2;
        if (d > m->farDist) return &models[m->far - 1];
    }
    return m;
}

// the depth of a prop's centre, about: its origin's depth f0 and lateral
// offset r0, moved by the centre's offset, plus half the lateral distance
static inline s32 prop_centre_depth(const Model *m, s32 f0, s32 r0, s32 ca, s32 sa) {
    s32 rc = r0 + ((m->cx * sa + m->cy * ca) >> 6);
    return f0 + ((m->cx * ca - m->cy * sa) >> 6) + ((rc < 0 ? -rc : rc) >> 1);
}

#endif
