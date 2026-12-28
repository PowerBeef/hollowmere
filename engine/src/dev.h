// SPDX-License-Identifier: MIT
// Test-build hooks. The test ROM (make test-rom) is compiled with -DDEV and
// carries the debug commands, the profiling counters and the sampling
// profiler the tools in engine/tools drive; the release ROM has none of them.
#ifndef DEV_H
#define DEV_H
#include "gba.h"

#ifdef DEV
#define DEV_ONLY(...) __VA_ARGS__
// cycles since the frame's timers were started (timers 2+3 cascaded, see main.c)
#define PROF_T() (((u32)REG_TM3CNT_L << 16) | REG_TM2CNT_L)

// The last 64 frames (runtime.c): the vblank each went up in, the cycles of
// its game update and of its drawing, the vblanks the one before it was up.
typedef struct {
    u32 flip, update, draw, irq;
    u16 heading, interval;
    u8 drawn, next, hud, hint;          // drawn: the detail level it was drawn at; next: the one chosen after it
    u32 state;
} FrameSample;
extern volatile FrameSample g_history[64];
extern volatile u32 g_historySeq;       // frames so far: the newest is at (g_historySeq - 1) & 63
#else
#define DEV_ONLY(...)
#endif

// Time and count per face inside the prop drawer (g_objT, g_objF): only with
// make test-rom DEFS=-DFACEPROF, because the code is fast RAM the stack
// would otherwise have (engine/tools/stackcheck.py).
#if defined(DEV) && (defined(FACEPROF) || defined(FACELOG))
#define FACEPROF_ONLY(...) __VA_ARGS__
#else
#define FACEPROF_ONLY(...)
#endif

#endif
