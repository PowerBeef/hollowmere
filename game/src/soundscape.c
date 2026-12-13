// SPDX-License-Identifier: MIT
// Musical cues belong to story state, never the simulation RNG. The long
// acoustic beds each occupy one Direct Sound voice, including their tails.
#include "game.h"
#include "audio.h"
#include "assets.h"
#include "hud.h"

typedef struct {
    int pursuit, motor, pressure, room, motorGain;
    u8 stoppedBox, reachedNave;
} Soundscape;
static EWRAM_BSS Soundscape mix;

void soundscape_start(const LevelDef *level) {
    mix = (Soundscape){.pursuit = -1, .motor = -1, .room = 112};
    g_listenerMuffle = 256;
    snd_update_3d(g_player.x, g_player.y, g_player.angle);
    if (level->ambience)
        g_ambience = snd_play(level->ambience, mix.room, 0, 0, 255);
}

static int move_gain(int from, int to, int rise, int fall) {
    if (from < to) return from + rise > to ? to : from + rise;
    return from - fall < to ? to : from - fall;
}

// Caption only a source the mixer actually accepted. Ignore the reverb
// tail and ongoing machinery. Mute deliberately leaves these cues visible.
static void describe_sound(void) {
    const Voice *source = 0;
    const char *label = 0;
    int best = 0;
    for (int i = 0; i < NUM_VOICES; i++) {
        const Voice *v = &g_voices[i];
        if (!v->active || !v->is3d || v->fadeRate || (v->volL < 10 && v->volR < 10)) continue;
        int rank;
        const char *text;
        u32 elapsed = v->pos >> 12;
        switch (v->id) {
        case SND_CSTEP0: case SND_CSTEP1:
            if (elapsed > 6900) continue;
            text = "Wet steps"; rank = 5; break;
        case SND_COUNT:
            if (elapsed > 45000) continue;
            text = "One. Two. Three."; rank = 4; break;
        case SND_PHONE_RING: text = "Telephone"; rank = 3; break;
        case SND_CLOCK_STRIKE: text = "Clock"; rank = 3; break;
        case SND_MUSICBOX_PHRASE:
            if (elapsed > 157000) continue;
            text = "Music box"; rank = 2; break;
        case SND_WHISPER: text = "Whisper"; rank = 1; break;
        default: continue;
        }
        if (rank > best) { source = v; label = text; best = rank; }
    }
    if (!source) return;
    int dx = (source->x - g_player.x) >> 8, dy = (source->y - g_player.y) >> 8;
    int c = lu_cos(g_player.angle), s = lu_sin(g_player.angle);
    int side = dy*c - dx*s, front = dx*c + dy*s;
    int span = front < 0 ? -front : front;
    const char *dir = side > span ? "  >" : front < 0 ? " behind" : " ahead";
    char line[32];
    int n = 0;
    if (side < -span) { line[n++] = '<'; line[n++] = ' '; }
    while (*label) line[n++] = *label++;
    if (side >= -span) while (*dir) line[n++] = *dir++;
    line[n] = 0;
    hud_caption(line);
}

void soundscape_tick(void) {
    // OP_STOPSOUNDS marks the silence after taking the lamp. Never
    // replenish the beds during this cut, including after a voice steal.
    if (g_ambience < 0) return;
    if (g_settings.captions && !(g_frame & 15)) describe_sound();
    int level = g_state.level;
    if (!mix.stoppedBox && ((level == 0 && script_flag(FLAG_L1_KEY)) ||
                           (level == 2 && script_flag(FLAG_L3_NURSERY)))) {
        snd_release_id(SND_MUSICBOX_PHRASE, 6);
        mix.stoppedBox = 1;
    }
    if (level == 3 && !mix.reachedNave && script_flag(FLAG_L4_NAVE)) {
        music_stop();
        snd_release_id(SND_COUNT, 5);
        mix.reachedNave = 1;
    }
    // Only a pursuit commits to the ostinato. A short break in sight
    // leaves the strings running down, so a second sighting resumes in time.
    int chase = g_cr.state == CR_CHASE;
    int target = chase ? 129 : 0;
    if (mix.pressure || chase) {
        mix.pressure = move_gain(mix.pressure, target, 9, 2);
        if (chase && !snd_active(mix.pursuit))
            mix.pursuit = snd_play(SND_PURSUIT, 4, 0, 0, 81);
        if (mix.pressure) snd_set_vol(mix.pursuit, mix.pressure, 0);
        else { snd_stop(mix.pursuit); mix.pursuit = -1; }
    }
    // Power survives a checkpoint. Rebuild the source from the flag at
    // the actual coordinates of the machine in the generator room.
    if (level == 1 && script_flag(FLAG_L2_POWER)) {
        if (!snd_active(mix.motor)) {
            mix.motor = snd_play3d(SND_MOTOR, 747110, 6*ONE, 1, 0, 74);
            mix.motorGain = 0;
        }
        if (mix.motorGain < 103) {
            mix.motorGain = move_gain(mix.motorGain, 103, 2, 2);
            snd_set_vol(mix.motor, mix.motorGain, 0);
        }
    }
    int quiet = g_player.hiding || mix.reachedNave;
    int bed = (quiet ? 68 : 112) - mix.pressure/3 - mix.motorGain/5;
    if (mix.room != bed) {
        mix.room = move_gain(mix.room, bed, 2, 5);
        snd_set_vol(g_ambience, mix.room, 0);
    }
}

int soundscape_step(s32 x, s32 y, int step) {
    // Same material bits used by the floor caster, at half-cell resolution.
    static const u8 floors[4][4] = {
        {SND_PARQUET0, SND_STEP0, SND_TILE0, SND_STONE0},
        {SND_STONE0, SND_CONCRETE0, SND_TILE0, SND_WATER0},
        {SND_CARPET0, SND_STEP0, SND_TILE0, SND_STEP0},
        {SND_STEP0, SND_STEP0, SND_CHOIR0, SND_STONE0}
    };
    int at = (((y >> 15) & 63) << 6) | ((x >> 15) & 63);
    return floors[g_state.level][(g_lightgrid[at] & LG_MAT) >> 5] + step % 3;
}


// A render can batch four simulation ticks. Publish only the last pose:
// no mixer interrupt can hear all four intermediate positions.
void soundscape_listen(void) {
    if (g_ambience < 0) return;
    // A one-shot can steal this voice. Recover it while she is present.
    if (g_cr.state != CR_OFF && g_cr.state != CR_KILL && !snd_active(g_cr.breath))
        g_cr.breath = snd_play3d(SND_CBREATH, g_cr.x, g_cr.y, 100, 0, 140);
    if (g_cr.breath >= 0) {
        snd_set_pos(g_cr.breath, g_cr.x, g_cr.y);
        snd_set_vol(g_cr.breath, g_cr.state == CR_CHASE ? 210 : (g_cr.hasLOS ? 150 : 100), 0);
    }
    snd_update_3d(g_player.x, g_player.y, g_player.angle);
}
