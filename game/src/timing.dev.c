// SPDX-License-Identifier: MIT
// The test ROM's timing screen (make test-rom; the release ROM has none of
// this): what a frame costs on the machine it runs on. Every other timing in
// this repository comes from an emulator. Put build/dev/hollowmere-dev.gba on
// a flash cartridge, hold L and R while it starts, wait a minute and a half
// and copy the table down (docs/ENGINE.md, "On a console").
#include "dev.h"
#include "engine.h"
#include "world.h"
#include "audio.h"
#include "gfx.h"
#include "fx.h"
#include "hud.h"
#include "game.h"
#include "ui.h"
#include "timing.h"

// eight of the benchmark views (game/tests/views.py), in 1/256 tile
#define DEG(d) ((u16)((d) * 65536L / 360))
static const struct { const char *name; u8 level; s16 x, y; u16 angle; } views[NUM_TIMINGS] = {
    { "HALL",      0,  6.30 * 256, 10.20 * 256, DEG(285) }, { "STAIRS",   0,  5.60 * 256, 8.90 * 256, DEG(10) },
    { "DINING",    0,  9.40 * 256,  9.60 * 256, DEG(320) }, { "CORRIDOR", 0,  0.50 * 256, 4.50 * 256, 0 },
    { "GENERATOR", 1,  9.50 * 256,  8.60 * 256, DEG(320) }, { "WARD",     2,  4.50 * 256, 3.60 * 256, DEG(270) },
    { "CHAPEL",    3, 10.90 * 256,  7.60 * 256, DEG(270) }, { "BOXROOM",  3,  4.30 * 256, 1.20 * 256, DEG(190) },
};
EWRAM_BSS Timing g_timing[NUM_TIMINGS];
volatile u8 g_timingState;

extern volatile u32 g_dbgFreeze, g_govOff, g_profNoIrq;
extern u32 g_profRaw, g_lodScale, g_vhalf;
extern s32 g_halfDist, g_floorSplit, g_wallHalfLh, g_fullC0, g_fullC1;

static void place(int i) {
    g_player.x = views[i].x << 8; g_player.y = views[i].y << 8; g_player.angle = views[i].angle;
}

// the game, for so many vblanks: nobody at the keys and nobody after the player
static void live(int i, u32 vblanks) {
    u32 end = g_vblanks + vblanks;
    while ((s32)(end - g_vblanks) > 0) {
        engine_frame_start();
        for (int n = engine_ticks(), k = 0; k < n; k++) {
            creature_despawn();
            g_cr.cooldown = 30000;
            place(i);
            game_update(k == n - 1);
        }
        engine_frame();
    }
}

// what bench.py measures: all of the drawing at full detail, the world
// frozen and interrupts off. Nothing refills the sound meanwhile, so it is off.
static u32 draw_cost(int i) {
    u16 sound = REG_SOUNDCNT_H;
    REG_SOUNDCNT_H = sound & ~0x3300;
    place(i);
    g_dbgFreeze = 4000; g_govOff = 1; g_profNoIrq = 1;
    g_lodScale = 256; g_floorSplit = 0; g_wallHalfLh = 0; g_halfDist = 0x24000; g_fullC0 = 0; g_fullC1 = VIEW_W; g_vhalf = 0;
    for (int n = 0; n < 12; n++) { engine_frame_start(); game_update(1); engine_frame(); }
    u32 cost = g_profRaw;
    g_dbgFreeze = 0; g_govOff = 0; g_profNoIrq = 0;
    live(i, 6);
    REG_SOUNDCNT_H = sound;
    return cost;
}

static void measure(int i) {
    Timing *t = &g_timing[i];
    t->draw = draw_cost(i);
    engine_frame_reset();
    live(i, 180);
    // the frames of the next three seconds, from the governor's own history
    u32 first = g_historySeq;
    live(i, 180);
    u32 n = g_historySeq - first, late = 0, levels = 0, work = 0;
    if (n > 60) n = 60;
    for (u32 k = 1; k <= n; k++) {
        volatile FrameSample *f = &g_history[(g_historySeq - k) & 63];
        late += f->interval > 3;
        levels += f->drawn;
        work += f->update + f->draw;
    }
    t->work = work / n;
    t->onTime = 100 * (n - late) / n;
    t->level10 = (10 * levels + n / 2) / n;
}

static void number(int right, int y, u32 v, int point, u8 color) {
    char s[16];
    int k = sizeof s - 1, digits = 0;
    s[k] = 0;
    do {
        s[--k] = '0' + v % 10; v /= 10; digits++;
        if (digits == point) { s[--k] = '.'; if (!v) s[--k] = '0'; }
        else if (!point && digits % 3 == 0 && v) s[--k] = ',';
    } while (v);
    text_draw(right - text_width(s + k), y, s + k, color, 0);
}

static void heading(int right, const char *s) { text_draw(right - text_width(s), 22, s, C_GREY, 0); }

static void table(void) {
    hud_set_visible(0);
    hud_update();
    ui_plain_fx();
    canvas_clear(0);
    text_draw(8, 6, "HOLLOWMERE " GAME_VERSION "  TIMING", C_PAPER, 0);
    heading(112, "DRAWING"); heading(160, "FRAME"); heading(204, "ON TIME"); heading(234, "LEVEL");
    for (int i = 0; i < NUM_TIMINGS; i++) {
        int y = 35 + 12 * i;
        text_draw(8, y, views[i].name, C_LGREY, 0);
        number(112, y, g_timing[i].draw, 0, C_WHITE);
        number(160, y, g_timing[i].work, 0, C_LGREY);
        number(204, y, g_timing[i].onTime, 0, C_LGREY);
        number(234, y, g_timing[i].level10, 1, C_LGREY);
    }
    text_draw(8, 134, "CYCLES A FRAME, PERCENT ON TIME, DETAIL LEVEL", C_GREY, 0);
    text_draw(8, 146, "A: MEASURE AGAIN", C_GREY, 0);
    canvas_present();
}

void timing_screen(void) {
    while (1) {
        g_timingState = TIMING_RUNNING;
        g_fx.fade = 0;
        pal_bg_game();
        for (int i = 0, level = -1; i < NUM_TIMINGS; i++) {
            if (views[i].level != level) {
                level = views[i].level;
                if (!i) game_new();
                game_load_level(level, 0);
                engine_frame_reset();
                live(i, 320);           // the level's opening lines
            }
            measure(i);
        }
        snd_stop_all();
        table();
        g_timingState = TIMING_DONE;
        while (!(ui_keys_pressed() & KEY_A)) { }
    }
}
