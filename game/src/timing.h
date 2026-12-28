// SPDX-License-Identifier: MIT
#ifndef TIMING_H
#define TIMING_H
#include "gba.h"

#ifdef DEV
#define NUM_TIMINGS 8
typedef struct {
    u32 draw;           // cycles of all the drawing at full detail: the figure of game/tests/budget.json
    u32 work;           // mean cycles of a frame in play, game update and sound included
    u16 onTime;         // percent of frames that stayed up for three vblanks
    u16 level10;        // mean detail level, in tenths
} Timing;
extern Timing g_timing[NUM_TIMINGS];
extern volatile u8 g_timingState;
enum { TIMING_OFF = 0, TIMING_RUNNING, TIMING_DONE };
void timing_screen(void);
#endif

#endif
