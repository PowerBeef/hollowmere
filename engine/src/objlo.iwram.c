// SPDX-License-Identifier: MIT
// The object driver and the effect tables once more, as ARM code in the
// half-width detail levels' set (.ovB in gba.ld): the frames drawn at those
// levels are the ones with no time to spare. The cartridge has its own copies of both
// (objects.c, fxprep.c). For size: the set must not outgrow the other one.
#pragma GCC optimize ("Os")
#include "engine.h"
#include "assets.h"
#include "render.h"
#include "objects.h"
#include "world.h"
#include "fx.h"
#include "fxint.h"
#include "dev.h"

OVERLAY_B void draw_objects_lo(u8 *fb);
OVERLAY_B static int prop_visible_lo(const PropInst *pi, s32 *pf, s32 *pr, s32 *pd);
#define prop_visible prop_visible_lo
#define draw_objects draw_objects_lo
#include "objdrv.inc"
#undef draw_objects

OVERLAY_B void fx_prepare_lo(void);
#define FX_PREPARE fx_prepare_lo
#include "fxprep.inc"
