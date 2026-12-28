// SPDX-License-Identifier: MIT
// The frame loop every game runs on: the vblank interrupt (sound, the page
// flip, the HUD's sprites, key presses), the frame's clock and the detail
// governor that keeps a frame within three vblanks (20 fps).
#include "game_api.h"
#include "render.h"
#include "world.h"
#include "assets.h"
#include "audio.h"
#include "gfx.h"
#include "fx.h"
#include "hud.h"
#include "dev.h"

volatile u32 g_vblanks;
volatile u8  g_flipReq;
volatile u8  g_dispPage, g_bgHide;
volatile u32 g_lastFlip;
volatile u8  g_minFrames = 3;          // vblanks a frame stays up at least: 3 = 20 fps
u8 g_quality;               // the detail level the governor chose (0 = full)
#ifdef DEV
EWRAM_BSS static u8 s_wallProfile;
#endif
EWRAM_BSS u8 g_detailHint;       // 0 auto, 1 preserve walls, 2 complex interior
u32 g_profRaw;              // cycles the last render took
u32 g_renderCount, g_profUpdate;
#ifdef DEV
u32 g_profFrame, g_profIrq;
EWRAM_BSS volatile FrameSample g_history[64];
EWRAM_BSS volatile u32 g_historySeq;
EWRAM_BSS u32 g_irqParts[5];
volatile u32 g_govOff;      // test harness: hold the detail level fixed
volatile u32 g_profNoIrq;   // bench: draw with interrupts off
volatile u32 g_dbgPhase;    // test harness: hold each finished frame until this display line (bits 16 up) and so many loops into it
EWRAM_BSS u32 g_pcSamples[4097];   // the sampling profiler's buffer (crt0.s)
#endif

volatile u16 g_keyPressAcc;
static u16 s_keyPrevIrq;

// the detail governor's state (engine_frame)
static u8 s_q, s_hold, s_since = 255;
static u16 s_wait = 8, s_stale;
static u32 s_prevWork, s_tried, s_failed = 0xFFFFFFFF;       // the frame cost the last try up started from; the one that failed
static s32 s_failX, s_failY;                                 // ... and where the camera was
static u16 s_failA;

// ---------------------------------------------------------------- the clock
// Timers 2 and 3, cascaded: CPU cycles since engine_frame_start().
void engine_frame_start(void) {
    REG_TM2CNT_H = 0; REG_TM3CNT_H = 0;
    REG_TM2CNT_L = 0; REG_TM3CNT_L = 0;
    REG_TM3CNT_H = 0x84; REG_TM2CNT_H = 0x80;
}
// (the two halves are read one after the other: when the low one wraps in
// between, the high one read first is one short, 65,536 cycles in all)
static inline u32 prof_read(void) {
    u32 hi = REG_TM3CNT_L, lo = REG_TM2CNT_L, hi2 = REG_TM3CNT_L;
    if (hi2 != hi) lo = REG_TM2CNT_L;
    return (hi2 << 16) | lo;
}

static volatile s32 s_late;     // how long after its vblank the last frame went up, in cycles
#define FRAME_CYCLES 842688
#define LATE_LINE (VIS0 - 4)    // before this display line a frame can still go up, behind the top bar (fx_vblank_at takes up to three)
// ------------------------------------------------------------- interrupts
EWRAM_BSS u32 g_irqStack[256] ALIGN4;      // the interrupt handlers' stack (crt0.s)
void irq_dispatch(u32 flags) {
    if (flags & IRQ_VBLANK) {
        DEV_ONLY(u32 ta = prof_read();)
        audio_vblank();
        g_vblanks++;
        u16 k = ~REG_KEYINPUT & KEY_MASK;
        g_keyPressAcc |= k & ~s_keyPrevIrq;
        s_keyPrevIrq = k;
        int flipped = 0;
        if (g_flipReq && g_vblanks - g_lastFlip >= g_minFrames) {
            g_dispPage ^= 1;
            g_bgHide = 0;
            g_flipReq = 0;
            g_lastFlip = g_vblanks;
            flipped = 1;
            s_late = 0;
        }
        DEV_ONLY(u32 t1 = prof_read();)
        fx_vblank(flipped);
        DEV_ONLY(u32 t2 = prof_read();)
        hud_oam_commit();
        DEV_ONLY(u32 t3 = prof_read();)
        music_tick();
        DEV_ONLY(u32 t4 = prof_read();)
        audio_mix();
        DEV_ONLY(u32 tb = prof_read();
                 g_profIrq = (g_profIrq * 7 + (tb - ta)) >> 3;
                 g_irqParts[0] = t1 - ta; g_irqParts[1] = t2 - t1; g_irqParts[2] = t3 - t2; g_irqParts[3] = t4 - t3; g_irqParts[4] = tb - t4;)
    }
}

// A frame ready just after its vblank does not have to wait for the next:
// until the beam reaches the picture (the top bar is VIS0 lines tall) the
// page can still change unseen.
static void late_flip(void) {
    u16 ime = REG_IME;
    REG_IME = 0;
    // (a vblank that has just begun, its interrupt still waiting, shows the frame itself)
    if (g_flipReq && !(REG_IF & IRQ_VBLANK) && g_vblanks - g_lastFlip >= g_minFrames) {
        int v = REG_VCOUNT;
        while (v >= 226) v = REG_VCOUNT;        // (the last two lines: too close to the picture to say which it will count for)
        if (v >= 160 || v < LATE_LINE) {
            g_dispPage ^= 1; g_bgHide = 0; g_flipReq = 0;
            g_lastFlip = g_vblanks;
            s_late = (v >= 160 ? v - 160 : v + 70) * 1232;      // (behind the bar it waits for up to two lines)
            fx_vblank_at(1, v < 160);
        }
    }
    REG_IME = ime;
}

u16 engine_keys_pressed(void) {
    REG_IME = 0;
    u16 p = g_keyPressAcc;
    g_keyPressAcc = 0;
    REG_IME = 1;
    return p;
}

int engine_ticks(void) {
    static u32 last;
    u32 now = g_vblanks;
    int steps = now - last;
    last = now;
    return steps < 1 ? 1 : steps > 4 ? 4 : steps;
}

void engine_present(void) {
    g_flipReq = 1;
    while (g_flipReq) bios_halt();

}

// ----------------------------------------------------------------- frames
// a new scene (a level just loaded, a checkpoint restored): full detail
// until its frames prove too slow, which takes one frame per level
void engine_frame_reset(void) { s_q = 0; s_hold = 0; s_since = 255; s_wait = 8; s_prevWork = 0; s_failed = 0xFFFFFFFF; s_stale = 0; }

// Draws a frame and waits for it to be shown. The governor adds the time
// since the last engine_frame_start() (the game update that led to this
// frame) to the time of the render: every caller starts the clock before
// its update, or just before the call when it renders without one.
void engine_frame(void) {
    DEV_ONLY(u32 last = g_lastFlip; u8 drawn = s_wallProfile ? 7 : g_quality; u8 hud = g_hudDrew;)
    g_profUpdate = prof_read();
    s32 s_late0 = s_late;       // the frame before went up this late: this one started late
    engine_frame_start();
    // (all of the drawing, not just the 3D view: a vblank inside it would
    // add the sound of that moment to the measured frame. The first frame
    // after a screen without a 3D view waits for a vblank itself.)
    DEV_ONLY(u16 ime = REG_IME; if (g_profNoIrq && g_vram3d) REG_IME = 0;)
    game_render();
    g_renderCount++;
    g_profRaw = prof_read();
    DEV_ONLY(REG_IME = ime;)
    DEV_ONLY(g_profFrame = (g_profFrame * 7 + g_profRaw) >> 3;)
    // detail governor for the 20 fps frame (3 vblanks = 842k cycles): when
    // a frame comes close to the deadline the far floor gets coarser, far
    // walls and far furniture drop to one sample per column pair and small
    // furniture faces are dropped sooner; near things keep full detail.
#ifdef DEV
    if (!g_govOff)
#endif
    {
        // levels, cheapest-looking first: the far floor coarser (split), far
        // furniture at one sample per column pair (hd, 1/4096 tile), far
        // walls at one sample per pair (whalf: walls shorter than this) and
        // everything at one sample per pair also one sample per two rows
        // (vh), small far faces dropped sooner (lod); then the whole view at
        // one sample per pair, on every row and at last on every second:
        // those two have drawing code of their own, a good deal cheaper
        // (overlay.c). (band: this far either side of the middle every
        // column has a sample of its own)
        static const struct { u8 band, split, vh, pad; u16 whalf, hd, lod; } q[] = {
            { 120,  0, 0, 0,   0, 0x2400, 256 },
            { 120, 20, 0, 0,   0, 0x2000, 256 },
            { 120, 26, 1, 0,  96, 0x1C00, 288 },
            { 120, 30, 1, 0, 128, 0x1800, 320 },
            { 120, 35, 1, 0, 192, 0x1400, 384 },
            {   0, 35, 0, 0, 400, 0x0000, 512 },
            {   0, 35, 1, 0, 400, 0x0000, 768 },
            { 120, 35, 0, 0,   0, 0x1000, 512 },   // library
        };
        // a frame has 842,688 cycles (3 vblanks); the work is measured from
        // the start of the game update to the end of the render, interrupts
        // included. What counts is when the frame ends: it started late if
        // the one before went up late (s_late0), and late_flip() can still
        // show it some 100,000 cycles past its vblank. Too close to that:
        // one level down at once. Comfortably early for 8 frames: try one
        // level up; if that level then proves too slow at once, wait longer
        // before the next try.
        // (Successive frames alternate in cost by 20-25k: going up is judged
        // on the mean of the last two, going down on each frame.)
        // (A frame whose update drew a line of text is no measure of the
        // scene: it counts as its predecessor did.)
        u32 work = g_profUpdate + g_profRaw;
        if (g_hudDrew) { g_hudDrew = 0; if (s_prevWork) work = s_prevWork; }
        u32 pair = (work + s_prevWork) >> 1;
        s_prevWork = work;
        if (s_since < 255) s_since++;
        s32 fin = s_late0 + (s32)work - FRAME_CYCLES;       // past its vblank by this much
        if (fin > 60000) {
            if (s_q < 6) {
                s_q++;
                if (s_since <= 2) {                 // the try failed
                    s_wait = s_wait < 240 ? s_wait * 2 : 240;
                    s_failed = s_tried;             // ... from frames this cheap, here: no use trying again as things are
                    s_failX = g_cam.x; s_failY = g_cam.y; s_failA = g_cam.angle;
                }
            }
            s_hold = 0;
        } else if (pair + s_late0 < 790000 && (pair < s_failed - (s_failed >> 5) || s_stale > 600 ||
                                               dist_approx(g_cam.x - s_failX, g_cam.y - s_failY) > 0x8000 ||
                                               (u16)(g_cam.angle - s_failA + 0x1000) > 0x2000)) {
            // (not while the view is the one in which the last try failed and
            // costs what it did: a try that fails is a frame dropped. Half a
            // tile or a sixteenth of a turn away, 3% cheaper, or half a minute
            // on, it is worth another.)
            if (++s_hold >= s_wait && s_q > 0) { s_q--; s_hold = 0; s_since = 0; s_tried = pair; s_stale = 0; }
        } else s_hold = 0;
        if (s_stale < 0xFFFF) s_stale++;
        if (s_since > 60 && s_wait > 8) { s_wait--; }
        extern u32 g_lodScale;
        extern s32 g_halfDist, g_floorSplit, g_wallHalfLh, g_fullC0, g_fullC1;
        extern u32 g_vhalf;
        // Forecast expensive views, then let the feedback controller
        // recover with its normal hysteresis as the player turns away.
        if (g_detailHint == 2 && s_q < 5 && work > 790000) s_q = 5;
        int profile = (g_detailHint == 1 && s_q == 2) ? 7 : s_q;
        DEV_ONLY(s_wallProfile = profile == 7;)
        g_vhalf = q[profile].vh;
        g_floorSplit = q[profile].split;
        g_wallHalfLh = q[profile].whalf;
        g_halfDist = (s32)q[profile].hd << 4;
        g_lodScale = q[profile].lod;
        g_fullC0 = VIEW_W / 2 - q[profile].band;
        g_fullC1 = VIEW_W / 2 + q[profile].band;
        g_quality = s_q;
    }
#ifdef DEV
    if (g_dbgPhase) {
        u32 line = g_dbgPhase >> 16;
        while (g_vblanks - g_lastFlip < g_minFrames) { }
        while (REG_VCOUNT == line) { }
        while (REG_VCOUNT != line) { }
        // (two loops of different length: together they reach every cycle of a line)
        for (u32 n = g_dbgPhase & 0xFF; n; n--) asm volatile("nop");
        for (u32 n = g_dbgPhase >> 8 & 0xFF; n; n--) asm volatile("nop\n nop\n nop");
    }
#endif
    g_flipReq = 1;
    late_flip();
    while (g_flipReq) bios_halt();
#ifdef DEV
    u32 stamp = g_cam.x ^ (g_cam.y * 2654435761u) ^ g_cam.angle;
    g_history[g_historySeq & 63] = (FrameSample){
        g_lastFlip, g_profUpdate, g_profRaw, g_profIrq, g_cam.angle,
        g_lastFlip-last, drawn, s_wallProfile ? 7 : g_quality, hud, g_detailHint, stamp };
    g_historySeq++;
#endif
}

// --------------------------------------------------------------- start-up
void engine_init(void) {
    REG_WAITCNT = 0x4317;
    REG_DISPCNT = DCNT_MODE4 | DCNT_BG2 | DCNT_OBJ | DCNT_OBJ_1D;
    pal_bg_game();
    bios_lz77_wram(cmap_default, g_colormapSrc);
    render_init();
    fx_init();
    hud_init();
    audio_init();
    REG_DISPSTAT = 8;
    REG_IE = IRQ_VBLANK;
    REG_IME = 1;
}
