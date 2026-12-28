// SPDX-License-Identifier: MIT
// Hollowmere software mixer (ARM, IWRAM). Called from the VBlank IRQ.
#include "audio.h"

EWRAM_BSS Voice g_voices[NUM_VOICES];
u8 g_masterVol = 64;

#define MIX_PART (MIX_LEN / 2)
_Static_assert(MIX_PART % 8 == 0, "mix_clear and mix_out go eight and four samples at a time");
static u32 s_acc[MIX_PART];
extern s8 g_mixL[MIX_LEN * 2], g_mixR[MIX_LEN * 2];
extern u8 g_mixHalf;      // half to mix into
extern u32 g_voiceVol[NUM_VOICES];     // packed volumes of the frame being mixed (in spare VRAM: see gba.ld)
#define s_vp g_voiceVol
_Static_assert(NUM_VOICES <= 16, "g_voiceVol in gba.ld holds 16 voices");
extern u32 mix_unity(u32 *acc, const s8 *data, u32 pos, int m, u32 vp);
extern void mix_out(const u32 *acc, u32 *outL, u32 *outR, int n);
extern void mix_clear(u32 *acc, int n) __attribute__((long_call));      // audio.c (the BIOS call is Thumb code)
extern u32 mix_packed(u32 *acc, const s8 *data, u32 pos, u32 inc, int m, u32 vp);

// a voice that is not heard this frame still runs on (and ends)
static inline void voice_skip(Voice *vo) {
    u32 pos = vo->pos + vo->inc * MIX_LEN;
    if (pos >= vo->end) {
        if (!vo->loopLen) { vo->active = 0; return; }
        while (pos >= vo->end) pos -= vo->loopLen;
    }
    vo->pos = pos;
}

// One vblank's sound, in two halves of MIX_PART samples (the accumulators
// for the whole of it would take 900 bytes of fast RAM).
__attribute__((optimize("Os"))) IWRAM_CODE void audio_mix(void) {
    u32 *acc = s_acc;
    // pass 1: volume ramps, inaudible voices, packed volumes and their sum
    s32 total = 0, mv = g_masterVol;
    for (int v = 0; v < NUM_VOICES; v++) {
        Voice *vo = &g_voices[v];
        s_vp[v] = 0;
        if (!vo->active) continue;
        if (vo->fadeRate) {
            vo->fadeL -= vo->fadeRate; vo->fadeR -= vo->fadeRate;
            if (vo->fadeL < 0) vo->fadeL = 0;
            if (vo->fadeR < 0) vo->fadeR = 0;
            if (!vo->fadeL && !vo->fadeR) { vo->active = 0; continue; }
        }
        s32 vl = vo->volL, vr = vo->volR;
        s32 tl = vo->fadeL, tr = vo->fadeR;
        // ramp halfway toward target per frame to avoid zipper noise
        vl += (tl - vl) >> 1; vr += (tr - vr) >> 1;
        if ((tl - vl) * (tl - vl) < 4) vl = tl;
        if ((tr - vr) * (tr - vr) < 4) vr = tr;
        vo->volL = vl; vo->volR = vr;
        // packed units are half volume (0..128) times the master volume,
        // which goes in here once instead of into every sample
        vl = (vl * mv + 64) >> 7; vr = (vr * mv + 64) >> 7;
        if (vl <= 0 && vr <= 0) { voice_skip(vo); continue; }
        if (vl > 128) vl = 128;
        if (vr > 128) vr = 128;
        total += vl > vr ? vl : vr;
        s_vp[v] = (u32)vl | ((u32)vr << 16);
    }
    // limiter: keep sum(vol) * 128 within 32768 so the packed halves never
    // wrap (256 at full master volume, and in proportion below it)
    s32 lim = 4 * mv;
    if (total > lim) {
        s32 k = (lim << 8) / total;
        for (int v = 0; v < NUM_VOICES; v++) {
            u32 p = s_vp[v];
            if (!p) continue;
            u32 l = ((p & 0xFFFF) * k) >> 8, r = ((p >> 16) * k) >> 8;
            s_vp[v] = l | (r << 16);
            if (!(l | r)) voice_skip(&g_voices[v]);       // scaled away: it still runs on
        }
    }
    s8 *outL = g_mixL + g_mixHalf * MIX_LEN, *outR = g_mixR + g_mixHalf * MIX_LEN;
    for (int part = 0; part < MIX_LEN; part += MIX_PART) {
        mix_clear(acc, MIX_PART);
        // pass 2: mix
        for (int v = 0; v < NUM_VOICES; v++) {
            u32 vp = s_vp[v];
            Voice *vo = &g_voices[v];
            if (!vp || !vo->active) continue;
            const s8 *data = vo->data;
            u32 pos = vo->pos, inc = vo->inc, end = vo->end;
            u32 *a = acc;
            int n = MIX_PART;
            while (n > 0) {
                u32 left = end - pos;
                // A software divide is only needed on the block containing
                // the end of a sample, never on an ordinary full block.
                int m = left >= inc * n ? n : (int)((left + inc - 1) / inc);
                n -= m;
                if (inc == 4096 && m >= 20) {
                    // at its own pitch: sixteen samples at a time, from the
                    // first word boundary on
                    int h = -((u32)data + (pos >> 12)) & 3;
                    if (h) { pos = mix_packed(a, data, pos, inc, h, vp); a += h; m -= h; }
                    pos = mix_unity(a, data, pos, m & ~15, vp);
                    a += m & ~15; m &= 15;
                }
                if (m) { pos = mix_packed(a, data, pos, inc, m, vp); a += m; }
                if (pos >= end) {
                    if (vo->loopLen) { while (pos >= end) pos -= vo->loopLen; }
                    else { vo->active = 0; break; }
                }
            }
            vo->pos = pos;
        }
        mix_out(acc, (u32 *)(outL + part), (u32 *)(outR + part), MIX_PART);
    }
}
