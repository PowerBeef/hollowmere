// SPDX-License-Identifier: MIT
// fx table builder (per frame)
#include "fx.h"
#include "engine.h"
#include "fxint.h"

static void fx_prepare_rom(void);
#define FX_PREPARE fx_prepare_rom
#include "fxprep.inc"

extern void fx_prepare_lo(void) __attribute__((long_call));     // the same in fast RAM (objlo.iwram.c)

void fx_prepare(void) {
    // (g_halfWidth: the last 3D frame was drawn at half width, so that set of code is the one in fast RAM)
    if (g_halfWidth) fx_prepare_lo(); else fx_prepare_rom();
}
