// SPDX-License-Identifier: MIT
// The Night Sister: perception, pathfinding and behaviour
#include "game.h"
#include "world.h"
#include "flow.h"
#include "audio.h"
#include "assets.h"
#include "hud.h"
#include <string.h>

Creature g_cr;
s16 g_fear;

#define SPD_PATROL  1100
#define SPD_INVEST  1600
#define SPD_CHASE   2450
#define SPD_SEARCH  1300
#define SPD_SCRIPT  1000
#define CATCH_DIST  0xA000     // 0.625 tiles
// kneeling to a fire (CR_TEND), in ticks: down on her knees, there (the fire
// is out TEND_OUT ticks in), up again. Down and up are the six pictures of
// rising from prayer, six ticks each.
#define TEND_DOWN   36
#define TEND_KNEEL  150
#define TEND_OUT    70
#define TEND_UP     36

// Her flow field (engine/src/flow.h): the steps from every cell to the cell
// she is making for. A new one is worked out a few cells per tick in the
// second buffer while she follows the one she has, and swapped in when done
// (the whole search in one tick was a spike of 150,000 cycles each time the
// player she chases crossed into another cell).
EWRAM_BSS static u8  s_fieldBuf[2][FLOW_CELLS];
EWRAM_BSS static u16 s_queue[FLOW_CELLS];
EWRAM_BSS static u8  s_pass[FLOW_CELLS];     // where one can step from each cell (flow.h), per level
static u8 *s_field = s_fieldBuf[0];          // the field she follows
static u8  s_fieldOk;                        // ... is a field for somewhere (else: nothing to follow yet)
static Flow s_flow;                          // the one in the making, if s_flowBusy
static u8  s_flowBusy;
static int s_fieldTarget = -1;               // the cell the newest field (done or in the making) leads to
static u8  s_fieldDoors;                     // g_doorEpoch when it was begun
#define FLOW_PER_TICK 32
static u8 s_vis[9][9];                   // cells her lantern reaches, around tile s_visTile
EWRAM_BSS static u32 s_visRevision;
EWRAM_BSS static s32 s_srcX, s_srcY;
static int s_visTile = -1;
EWRAM_BSS static u8 s_visNew[9][9];      // the same for the tile she has just entered, in the making
static s8  s_visRow = -1;                // ... its next row (-1: none in the making)
static s16 s_visNewTile;
static u32 s_rngState = 99;

static u32 rnd(void) { s_rngState = s_rngState * 1103515245u + 12345u; return (s_rngState >> 16) & 0x7FFF; }

// ------------------------------------------------------------- pathing
// cells she can stand in: inside the house, not filled by furniture
static int cell_free(int cell) {
    return (g_cellFlags[cell] & (CELLF_INSIDE | CELLF_BLOCKED)) == CELLF_INSIDE;
}

// can she get through this edge? open, arch, or a door she is able to open
static int edge_ok(u8 e) {
    if (!e) return 1;
    const EdgeType *t = &g_edgeTypes[e];
    if (t->kind == EK_ARCH) return 1;
    if (t->kind != EK_DOOR) return 0;
    int i = t->param;
    Door *d = &g_doors[i];
    u8 ds = g_state.doorState[i];
    if (d->flags & DOORF_NOMONSTER) return 0;
    if (d->open > 0xC000) return 1;
    if (ds & DS_LOCKED) return 0;
    if (d->flags & DOORF_SCRIPTED) return 0;
    if (d->lock && !(ds & DS_UNLOCKED)) return 0;
    return 1;
}

static int step_ok(int c, int dir) {
    int x = c & 31, y = c >> 5;
    return edge_ok(world_edge_dir(x, y, dir));
}

// The map as the flow field needs it, once per level: from each cell, the
// directions in which there is a cell she can stand in behind an edge that
// is always open (or an arch), and those behind a door, which is asked
// about when the search gets there. (From any cell: the search starts at
// her goal, which can be a cell the player stands in beside furniture that
// leaves no room for her.)
static void build_pass(void) {
    static const s8 to[4] = { -MAP_W, 1, MAP_W, -1 };
    for (int c = 0; c < FLOW_CELLS; c++) {
        int m = 0, x = c & 31, y = c >> 5;
        for (int d = 0; d < 4; d++) {
            if ((d == 0 && y == 0) || (d == 1 && x == 31) || (d == 2 && y == 31) || (d == 3 && x == 0)) continue;
            if (!cell_free(c + to[d])) continue;
            u8 e = world_edge_dir(x, y, d);
            if (!e || g_edgeTypes[e].kind == EK_ARCH) m |= 1 << d;
            else if (g_edgeTypes[e].kind == EK_DOOR) m |= 16 << d;
        }
        s_pass[c] = m;
    }
}

static void field_swap(void) {
    s_field = s_flow.dist;
    s_fieldOk = 1;
    s_flowBusy = 0;
}

// a field towards this cell: at once if she has none to follow meanwhile
static void build_field(int target) {
    u8 *spare = s_field == s_fieldBuf[0] && s_fieldOk ? s_fieldBuf[1] : s_fieldBuf[0];
    if (!s_fieldOk) spare = s_fieldBuf[0];
    flow_begin(&s_flow, spare, s_queue, world_inside(target & 31, target >> 5) ? target : -1);
    s_fieldTarget = target;
    s_fieldDoors = g_doorEpoch;
    s_flowBusy = 1;
    if (!s_fieldOk) { while (!flow_run(&s_flow, FLOW_CELLS, s_pass, step_ok)) { } field_swap(); }
}

// each tick: a little more of the field in the making
static void field_tick(void) {
    if (s_flowBusy && flow_run(&s_flow, FLOW_PER_TICK, s_pass, step_ok)) field_swap();
}

static int cell_of(s32 x, s32 y) { return ((y >> 16) << 5) | (x >> 16); }

// pick the next waypoint toward the field target. Returns cell or -1.
static int next_cell(int c) {
    int x = c & 31, y = c >> 5;
    int best = -1, bd = s_field[c];
    // N E S W, then diagonals NW NE SW SE
    static const s8 dx8[8] = { 0, 1, 0, -1, -1, 1, -1, 1 }, dy8[8] = { -1, 0, 1, 0, -1, -1, 1, 1 };
    for (int k = 0; k < 8; k++) {
        int nx = x + dx8[k], ny = y + dy8[k];
        if ((unsigned)nx >= 32 || (unsigned)ny >= 32) continue;
        int n = (ny << 5) | nx;
        if (s_field[n] >= bd) continue;
        if (k < 4) { if (!step_ok(c, k)) continue; }
        else {
            // diagonal: both L-shaped routes must be open, with no door on them
            int a = (y << 5) | nx, b = (ny << 5) | x;
            int dh = dx8[k] > 0 ? 1 : 3, dv = dy8[k] > 0 ? 2 : 0;
            if (s_field[a] == 255 || s_field[b] == 255) continue;
            if (world_edge_dir(x, y, dh) || world_edge_dir(x, y, dv) ||
                world_edge_dir(nx, ny, dh ^ 2) || world_edge_dir(nx, ny, dv ^ 2)) continue;
        }
        if (s_field[n] < bd || best < 0) { bd = s_field[n]; best = n; }
    }
    return best;
}

// ------------------------------------------------------------- helpers
static void set_goal(s32 x, s32 y) {
    g_cr.goalX = x; g_cr.goalY = y;
    int t = cell_of(x, y);
    // (a door locked, unlocked or shut since the field was built changes the ways through)
    if (t != s_fieldTarget || s_fieldDoors != g_doorEpoch) { build_field(t); g_cr.pathAge = 0; }
}

static int pick_patrol_node(int far) {
    const LevelDef *L = g_level;
    if (!L->numPatrol) return -1;
    int best = -1; s32 bestD = far ? -1 : 0x7FFFFFFF;
    for (int tries = 0; tries < 8; tries++) {
        int i = rnd() % L->numPatrol;
        s32 nx = (L->patrol[i].x << 16) + 0x8000, ny = (L->patrol[i].y << 16) + 0x8000;
        s32 d = dist_approx(nx - g_player.x, ny - g_player.y);
        if (far) { if (d > bestD) { bestD = d; best = i; } }
        else {
            s32 dc = dist_approx(nx - g_cr.x, ny - g_cr.y);
            if (dc > 0x30000) { best = i; break; }
            best = i;
        }
    }
    return best;
}

static void face_toward(s32 dx, s32 dy, int rate) {
    u16 want = angle_to(dx, dy);
    s16 diff = (s16)(want - g_cr.angle);
    if (diff > rate) diff = rate;
    if (diff < -rate) diff = -rate;
    g_cr.angle += diff;
}

// ------------------------------------------------------------- lifecycle
void creature_init(int mode) {
    memset(&g_cr, 0, sizeof g_cr);
    g_cr.state = CR_OFF;
    g_cr.mode = mode;
    g_cr.breath = g_cr.lantern = -1;
    g_cr.cooldown = mode >= 1 ? 60 * 25 : 0;
    s_fieldTarget = -1; s_fieldOk = 0; s_flowBusy = 0;
    build_pass();
    s_visTile = -1; s_visRow = -1;
    s_rngState ^= g_frame * 2654435761u;
}

void creature_spawn(s32 x, s32 y, int state) {
    // never inside furniture: move to the nearest free cell
    int c0 = cell_of(x, y);
    if (!cell_free(c0) || world_point_blocked(x, y)) {
        int bx = x >> 16, by = y >> 16, best = -1, bd = 99;
        for (int dy = -2; dy <= 2; dy++)
            for (int dx = -2; dx <= 2; dx++) {
                int cx = bx + dx, cy = by + dy;
                if ((unsigned)cx >= 32 || (unsigned)cy >= 32) continue;
                int c = (cy << 5) | cx;
                int d = (dx < 0 ? -dx : dx) + (dy < 0 ? -dy : dy);
                if (cell_free(c) && d < bd && world_los(x, y, (cx << 16) + 0x8000, (cy << 16) + 0x8000)) { bd = d; best = c; }
            }
        if (best >= 0) { x = ((best & 31) << 16) + 0x8000; y = ((best >> 5) << 16) + 0x8000; }
    }
    g_cr.x = x; g_cr.y = y;
    g_cr.state = state;
    g_cr.goalX = x; g_cr.goalY = y;
    g_cr.alert = 0;
    g_cr.timer = 0;
    g_cr.lostTimer = 0;
    g_cr.knowsHiding = 0;
    g_cr.screamed = 0;
    g_cr.angle = angle_to(g_player.x - x, g_player.y - y);
    s_fieldTarget = -1; s_fieldOk = 0; s_flowBusy = 0;
    s_visTile = -1; s_visRow = -1;
    if (g_cr.breath < 0 || !snd_active(g_cr.breath)) g_cr.breath = snd_play3d(SND_CBREATH, x, y, 120, 0, 140);
    if (state == CR_PATROL) g_cr.timer = 30;
    if (state == CR_PRAY) {
        g_cr.timer = 600; g_cr.prayTurn = 0;
        g_cr.prayX = x; g_cr.prayY = y;
        if (!g_cr.prayAngle) g_cr.prayAngle = 49152;
        g_cr.lookAngle = g_cr.prayAngle; g_cr.angle = g_cr.prayAngle;
    }
}

void creature_despawn(void) {
    g_cr.state = CR_OFF;
    if (g_cr.breath >= 0) { snd_fade(g_cr.breath, 6); g_cr.breath = -1; }
    g_cr.cooldown = g_cr.mode == 2 ? 60 * (14 + rnd() % 12) : 60 * (35 + rnd() % 25);
}

void creature_goto(s32 x, s32 y) {
    set_goal(x, y);
    g_cr.timer = 0;
}

void creature_hear(s32 x, s32 y, s32 radius) {
    if (g_cr.state == CR_OFF || g_cr.state == CR_SCRIPT || g_cr.state == CR_KILL) return;
    s32 d = dist_approx(x - g_cr.x, y - g_cr.y);
    if (!world_los(g_cr.x, g_cr.y, x, y)) radius = radius * 5 / 8;
    if (d > radius) return;
    if (g_cr.state == CR_CHASE) { g_cr.lastX = x; g_cr.lastY = y; g_cr.lostTimer = 0; return; }
    if (g_cr.state == CR_PRAY) {
        if (radius < (5 << 16)) return;
        g_cr.state = CR_INVESTIGATE;
    }
    if (g_cr.state == CR_TEND && g_cr.tendT > 0 && radius < (5 << 16)) return;      // kneeling to a fire: as deaf as at prayer
    // close loud noises trigger a chase immediately
    if (d < (4 << 16) && radius >= (6 << 16) && !g_player.hiding) {
        g_cr.state = CR_CHASE; g_cr.alert = 256; g_cr.lastX = x; g_cr.lastY = y; g_cr.lostTimer = 0;
        return;
    }
    g_cr.state = CR_INVESTIGATE;
    g_cr.timer = 0;
    set_goal(x, y);
}

// ------------------------------------------------------------- perception
static int perceive(void) {
    Player *p = &g_player;
    if (p->hiding && !g_cr.knowsHiding) { g_cr.hasLOS = 0; return 0; }
    s32 d = g_cr.dist;
    if (d > (18 << 16)) { g_cr.hasLOS = 0; return 0; }
    if ((g_frame & 1) == 0) g_cr.hasLOS = world_los(g_cr.x, g_cr.y, p->x, p->y);
    if (!g_cr.hasLOS) return 0;
    int diff = (s16)(angle_to(p->x - g_cr.x, p->y - g_cr.y) - g_cr.angle);
    if (diff < 0) diff = -diff;
    int inFront = diff < 13600;               // ~75 degrees
    int dt = d >> 12;                          // 1/16 tiles
    if (g_cr.state == CR_PRAY && !g_cr.prayTurn) {
        // kneeling with her back turned: only the glow of a lamp or a running step gives you away
        int r = (g_flashOn && dt < 12 * 16) ? 6 : 0;
        if (p->running && dt < 6 * 16) r += 12;
        return r;
    }
    int rate = 0;
    if (g_flashOn) {
        if (dt < 16 * 16) rate = inFront ? (16 * 16 - dt) / 10 : (dt < 5 * 16 ? 8 : 0);
        // the beam is pointed at her face
        int pd = (s16)(angle_to(g_cr.x - p->x, g_cr.y - p->y) - p->angle);
        if (pd < 0) pd = -pd;
        if (pd < 4000 && inFront) rate = rate * 2;
    } else {
        // in the dark she sees movement, not shapes: keep still and she may pass you by
        int still = p->speed < 400 && !p->running;
        if (still && dt >= 24) return 0;
        if (dt < 56 && inFront) rate = 18;
        else if (dt < 26) rate = 26;
        int gx = (p->x >> 15) & 63, gy = (p->y >> 15) & 63;
        int lit = g_lightgrid[(gy << 6) | gx] & LG_LIGHT;
        if (lit > 11 && dt < 9 * 16 && inFront) rate += (lit - 11) * 2;
    }
    if (p->running && dt < 6 * 16) rate += 10;
    if (dt < 16) rate = 256;
    if (g_cr.state == CR_SCRIPT) rate = 0;
    return rate;
}

// ------------------------------------------------------------- light
EWRAM_BSS static u16 s_litIdx[160];
EWRAM_BSS static u8  s_litFall[160];
static int s_litN, s_litKey = -1;
EWRAM_BSS static u8 s_base[160];
static int s_drawN;

void creature_light(void) {
    s_drawN = 0;
    if (g_cr.state == CR_OFF) return;
    int tx = g_cr.x >> 16, ty = g_cr.y >> 16;
    int tile = (ty << 5) | tx;
    int cx = g_cr.x >> 15, cy = g_cr.y >> 15;
    int key = (cy << 6) | cx;
    // What the lantern can reach: the cells she has a line of sight to in
    // the 9 x 9 around her tile. Worked out again when she enters another
    // tile, two rows a frame (all 81 lines at once were a spike of 100,000
    // cycles); until it is done the light keeps the shape it had.
    if (g_sightRevision != s_visRevision) {
        // An old footprint must never survive a closing door, even if
        // the source stayed in the same light cell for the whole swing.
        s_visRevision = g_sightRevision;
        memset(s_vis, 0, sizeof s_vis);
        s_visTile = -2;
        s_visRow = -1;
        s_litKey = -1;
    }
    if ((tile != s_visTile && s_visRow < 0) || (s_visRow >= 0 && s_visNewTile != tile)) {
        s_visRow = 0; s_visNewTile = tile;
        s_srcX = g_cr.x; s_srcY = g_cr.y;
    }
    if (s_visRow >= 0) {
        int vx = s_visNewTile & 31, vy = s_visNewTile >> 5;
        for (int n = s_visTile == -1 ? 9 : 2; n > 0 && s_visRow < 9; n--, s_visRow++) {      // (all of it when she has just appeared)
            int j = s_visRow - 4;
            for (int i = -4; i <= 4; i++) {
                int x = vx + i, y = vy + j;
                s_visNew[s_visRow][i + 4] = (unsigned)x < 32 && (unsigned)y < 32 && world_inside(x, y) &&
                                            world_los(s_srcX, s_srcY, (x << 16) + 0x8000, (y << 16) + 0x8000);
            }
        }
        if (s_visRow == 9) {
            memcpy(s_vis, s_visNew, sizeof s_vis);
            s_visTile = s_visNewTile;
            s_visRow = -1;
            s_litKey = -1;
        }
    }
    if (s_visTile < 0) { (void)rng_next(); return; }
    tx = s_visTile & 31; ty = s_visTile >> 5;
    if (key != s_litKey) {
        // rebuild the list of lit light-grid cells around the lantern
        static const u8 fall[50] = {
            26,26,25,25,24,23,22,22,21,20,19,18,17,16,15,14,13,12,11,10,10,9,8,7,7,6,5,5,4,4,3,3,
            2,2,2,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0 };
        s_litKey = key;
        int n = 0;
        for (int j = -7; j <= 7; j++) {
            int gy = cy + j;
            if ((unsigned)gy >= 64) continue;
            for (int i = -7; i <= 7; i++) {
                int gx = cx + i;
                if ((unsigned)gx >= 64) continue;
                int d2 = i * i + j * j;
                if (d2 >= 50 || !fall[d2]) continue;
                int vt = (gx >> 1) - tx, vy = (gy >> 1) - ty;
                if (vt < -4 || vt > 4 || vy < -4 || vy > 4 || !s_vis[vy + 4][vt + 4]) continue;
                if (n < 160) { s_litIdx[n] = (gy << 6) | gx; s_litFall[n] = fall[d2]; n++; }
            }
        }
        s_litN = n;
    }
    int flick = 200 + (rng_next() & 55);
    if (g_cr.state == CR_KILL) flick = 256;
    world_light_guest(cx - 7, cy - 7, 15, 15);      // (the grid gets these cells back when she has moved on)
    s_drawN = s_litN;
    u8 *grid = g_lightgrid;
    for (int k = 0; k < s_litN; k++) {
        u32 v = (s_litFall[k] * flick) >> 8;
        u8 *g = &grid[s_litIdx[k]];
        s_base[k] = *g & LG_LIGHT;
        if (v > (u32)s_base[k]) *g = (*g & ~LG_LIGHT) | v;
    }
}

// ------------------------------------------------------------- movement
#define CR_DOOR_FRAMES 4        // pictures of her pushing a door (CR_DOOR_N below must agree)
static int move_toward_goal(s32 speed) {
    int c = cell_of(g_cr.x, g_cr.y);
    int goalCell = cell_of(g_cr.goalX, g_cr.goalY);
    s32 tx, ty;
    if (c == goalCell || s_field[c] == 255) {
        tx = g_cr.goalX; ty = g_cr.goalY;
        if (s_field[c] == 255 && c != goalCell) {
            if (s_flowBusy) { g_cr.moving = 0; return 0; }   // (the field she has is for her last goal: the new one is nearly there)
            return 2;                                        // unreachable
        }
    } else {
        int n = next_cell(c);
        if (n < 0) {
            // No way on from here though the field says there is one: it is
            // for another goal (wait for the new one), or a door on it has
            // been locked since. Then a fresh field tells whether another
            // way exists.
            g_cr.moving = 0;
            if (s_flowBusy) return 0;
            s_fieldOk = 0;
            build_field(goalCell);
            return s_field[c] == 255 ? 2 : 0;
        }
        // a closed door between here and there: open it and wait
        int ddx = (n & 31) - (c & 31), ddy = (n >> 5) - (c >> 5);
        if (ddx == 0 || ddy == 0) {
            int dir = ddy < 0 ? 0 : ddx > 0 ? 1 : ddy > 0 ? 2 : 3;
            u8 e = world_edge_dir(c & 31, c >> 5, dir);
            Door *d = world_door_on(e);
            if (d && d->open < 0xC000) {
                // locked since she chose this way: not hers to open; she looks for another
                if (!edge_ok(e)) { s_fieldOk = 0; build_field(goalCell); g_cr.moving = 0; return 0; }
                if (!d->moving) {
                    d->moving = 1;
                    g_state.doorState[d - g_doors] |= DS_OPEN;
                    s32 mx = (d->x << 16) + (d->axis ? 0x8000 : 0), my = (d->y << 16) + (d->axis ? 0 : 0x8000);
                    snd_play3d(SND_DOOR_OPEN, mx, my, 200, 3300, 130);
                }
                g_cr.moving = 0;
                g_cr.doorPush = 1 + d->open * CR_DOOR_FRAMES / 0xC000;      // her hand on it as it swings: reach, push, lean, let go
                face_toward(((n & 31) << 16) + 0x8000 - g_cr.x, ((n >> 5) << 16) + 0x8000 - g_cr.y, 1200);
                return 0;
            }
        }
        tx = ((n & 31) << 16) + 0x8000; ty = ((n >> 5) << 16) + 0x8000;
    }
    s32 dx = tx - g_cr.x, dy = ty - g_cr.y;
    s32 d = dist_approx(dx, dy);
    if (c == goalCell && d < 0x2000) { g_cr.moving = 0; return 1; }
    if (d < 1) return 1;
    s32 step = speed < d ? speed : d;
    // (dx, dy: to the next cell's centre or within her own, under two tiles;
    // a step is a few hundredths of one: the products fit 32 bits)
    g_cr.x += dx * step / d;
    g_cr.y += dy * step / d;
    g_cr.moving = 1;
    g_cr.anim += step;
    g_cr.strideAcc += step;
    face_toward(dx, dy, 1100);
    return 0;
}

static void footstep(void) {
    // one footfall per step of the animation: walk 0.375 tiles, chase 0.5
    s32 step = g_cr.state == CR_CHASE ? 0x8000 : 0x6000;
    if (g_cr.strideAcc < (u32)step) return;
    g_cr.strideAcc -= step;
    int vol = g_cr.state == CR_CHASE ? 255 : 190;
    if (!g_cr.hasLOS) vol = vol * 3 / 4;
    snd_play3d((rnd() & 3) ? SND_CSTEP0 : SND_CSTEP1, g_cr.x, g_cr.y, vol, 3600 + (rnd() & 1023), 130);
}

// ------------------------------------------------------------- update
// Check all candidates against a single field. A fire is allowed to
// draw her nearer, but never into view, a locked island or the player.
static int arrival_node(int fire) {
    const LevelDef *L = g_level;
    int best = -1;
    s32 limit = (fire ? 3 : 8) << 16;
    s_fieldOk = 0;
    build_field(cell_of(g_player.x, g_player.y));
    int start = rnd() % L->numPatrol;
    for (int k = 0; k < L->numPatrol; k++) {
        int i = start + k;
        if (i >= L->numPatrol) i -= L->numPatrol;
        s32 x = (L->patrol[i].x << 16) + 0x8000, y = (L->patrol[i].y << 16) + 0x8000;
        s32 d = dist_approx(x - g_player.x, y - g_player.y);
        if (d <= limit || s_field[cell_of(x, y)] == 255 || world_los(x, y, g_player.x, g_player.y)) continue;
        best = i;
        limit = d;
    }
    return best;
}

static void to_chase(void) {
    if (g_cr.state != CR_CHASE) {
        if (!g_cr.screamed || g_cr.timer < -600) {
            snd_play3d(SND_CSCREAM, g_cr.x, g_cr.y, 255, 0, 250);
            g_cr.screamed = 1;
        }
        g_cr.state = CR_CHASE;
    }
    g_cr.lostTimer = 0;
    g_cr.lastX = g_player.x; g_cr.lastY = g_player.y;
}

void creature_update(void) {
    Player *p = &g_player;
    if (g_cr.state == CR_OFF) {
        // roaming modes: she comes back on patrol after a while (mode 3, at
        // prayer, is placed by the level's scripts and nowhere else)
        if ((g_cr.mode == 1 || g_cr.mode == 2) && g_level->numPatrol) {
            if (g_cr.cooldown > 300 && hearth_burning()) g_cr.cooldown = 300;      // a fire brings her within five seconds
            if (g_cr.cooldown > 0) g_cr.cooldown--;
            else {
                int n = arrival_node(hearth_burning());
                if (n >= 0)
                    creature_spawn((g_level->patrol[n].x << 16) + 0x8000,
                                   (g_level->patrol[n].y << 16) + 0x8000, CR_PATROL);
                else g_cr.cooldown = 120;    // retry only after a concealed route opens
            }
        }
        return;
    }
    g_cr.dist = dist_approx(g_cr.x - p->x, g_cr.y - p->y);
    g_cr.doorPush = 0;          // (set again below while she stands at a door she is opening)
    if (g_cr.state == CR_KILL) { g_cr.moving = 0; return; }

    // perception -> alert (a script holding the player still for a scene
    // holds her too: she neither notices nor catches)
    int held = p->frozen;
    int rate = held ? 0 : perceive();
    if (rate) {
        g_cr.alert += rate;
        if (g_cr.alert > 300) g_cr.alert = 300;
    } else if (g_cr.alert > 0) {
        g_cr.alert -= 2;
    }
    if (g_cr.alert >= 256 && g_cr.state != CR_SCRIPT) to_chase();
    else if (rate && g_cr.alert > 110 && (g_cr.state == CR_PATROL || g_cr.state == CR_SEARCH || g_cr.state == CR_LEAVE || g_cr.state == CR_RETURN ||
                                          (g_cr.state == CR_TEND && g_cr.tendT == 0))) {      // (on her way to a fire; kneeling to it, only a certainty moves her)
        // something caught her eye: turn and approach
        g_cr.state = CR_INVESTIGATE;
        g_cr.timer = 0;
        set_goal(p->x, p->y);
    }
    if (g_cr.state == CR_CHASE && g_cr.hasLOS && (!p->hiding || g_cr.knowsHiding)) {
        g_cr.lastX = p->x; g_cr.lastY = p->y; g_cr.lostTimer = 0;
    }

    // A fire is burning: on her rounds, or on her way out, she turns to it
    // once it has burnt long enough for her to have noticed (hearth.c).
    if ((g_frame & 15) == 0 && (g_cr.state == CR_PATROL || g_cr.state == CR_LEAVE)) {
        int h = hearth_calling(g_cr.x, g_cr.y);
        if (h >= 0) {
            g_cr.state = CR_TEND; g_cr.tend = h; g_cr.tendT = 0;
            set_goal(g_hearths[h].sx, g_hearths[h].sy);
        }
    }

    g_cr.pathAge++;
    field_tick();
    s32 speed = SPD_PATROL;
    switch (g_cr.state) {
    case CR_SCRIPT:
        speed = SPD_SCRIPT;
        if (move_toward_goal(speed)) g_cr.moving = 0;
        break;
    case CR_PATROL:
        if (g_cr.timer > 0) {
            g_cr.timer--; g_cr.moving = 0;
            if ((g_cr.timer & 63) == 0) g_cr.lookAngle = rnd() << 1;
            face_toward(lu_cos(g_cr.lookAngle), lu_sin(g_cr.lookAngle), 300);
            if (g_cr.timer == 0) {
                int n = pick_patrol_node(0);
                if (n >= 0) set_goal((g_level->patrol[n].x << 16) + 0x8000, (g_level->patrol[n].y << 16) + 0x8000);
            }
        } else if (move_toward_goal(SPD_PATROL)) {
            g_cr.timer = 90 + rnd() % 150;
        }
        break;
    case CR_INVESTIGATE:
        speed = SPD_INVEST;
        if (g_cr.timer > 0) {
            g_cr.moving = 0;
            if ((g_cr.timer & 31) == 0) g_cr.lookAngle = g_cr.angle + (rnd() & 0x7FFF) - 0x4000;
            face_toward(lu_cos(g_cr.lookAngle), lu_sin(g_cr.lookAngle), 500);
            if (--g_cr.timer == 0) {
                if (g_cr.mode == 3) { g_cr.state = CR_RETURN; set_goal(g_cr.prayX, g_cr.prayY); }
                else { g_cr.state = CR_PATROL; g_cr.timer = 1; }
            }
        } else {
            int r = move_toward_goal(speed);
            if (r) g_cr.timer = 150 + rnd() % 90;
        }
        break;
    case CR_CHASE: {
        speed = SPD_CHASE;
        g_cr.lostTimer++;
        if (g_cr.lostTimer < 80 && (!p->hiding || g_cr.knowsHiding)) set_goal(p->x, p->y);    // she still tracks you briefly
        else set_goal(g_cr.lastX, g_cr.lastY);
        int r = move_toward_goal(speed);
        if (g_cr.lostTimer > 80 && r) {
            g_cr.state = CR_SEARCH;
            g_cr.timer = 700;
            g_cr.alert = 120;
        }
        if (g_cr.lostTimer > 600) { g_cr.state = CR_SEARCH; g_cr.timer = 500; }
        // Thin walls separate points inside catch range. Check the current
        // segment here, since the perception test runs only every other tick.
        int close = p->hiding ? (g_cr.knowsHiding && g_cr.dist < 0x10000)
                              : g_cr.dist < CATCH_DIST;
        if (!held && close && world_reach(g_cr.x, g_cr.y, p->x, p->y)) {
            g_cr.state = CR_KILL;
            g_gameSignal = GS_DEAD;
        }
        break; }
    case CR_SEARCH:
        speed = SPD_SEARCH;
        if (--g_cr.timer <= 0) {
            if (g_cr.mode == 3) { g_cr.state = CR_RETURN; set_goal(g_cr.prayX, g_cr.prayY); }
            else if (g_cr.mode >= 1) { g_cr.state = CR_LEAVE; int n = pick_patrol_node(1); if (n >= 0) set_goal((g_level->patrol[n].x << 16) + 0x8000, (g_level->patrol[n].y << 16) + 0x8000); }
            else { g_cr.state = CR_PATROL; g_cr.timer = 1; }
            break;
        }
        if (g_cr.lookTimer > 0) {
            g_cr.lookTimer--; g_cr.moving = 0;
            face_toward(lu_cos(g_cr.lookAngle), lu_sin(g_cr.lookAngle), 400);
        } else if (move_toward_goal(speed)) {
            g_cr.lookTimer = 40 + rnd() % 60;
            g_cr.lookAngle = rnd() << 1;
            // wander near the last known position
            for (int k = 0; k < 6; k++) {
                int x = (g_cr.lastX >> 16) + (int)(rnd() % 9) - 4, y = (g_cr.lastY >> 16) + (int)(rnd() % 9) - 4;
                if ((unsigned)x < 32 && (unsigned)y < 32 && cell_free((y << 5) | x)) {
                    set_goal((x << 16) + 0x8000, (y << 16) + 0x8000);
                    break;
                }
            }
        }
        break;
    case CR_LEAVE:
        speed = SPD_SEARCH;
        if (move_toward_goal(speed) || (g_cr.dist > (11 << 16) && !g_cr.hasLOS)) creature_despawn();
        break;
    case CR_RETURN:
        set_goal(g_cr.prayX, g_cr.prayY);
        if (move_toward_goal(SPD_PATROL)) {
            g_cr.state = CR_PRAY;
            g_cr.timer = 500; g_cr.prayTurn = 0;
            g_cr.lookAngle = g_cr.prayAngle;
            g_cr.alert = 0;
        }
        break;
    case CR_TEND: {
        // To the hearth; there she sets her lantern down and kneels (the
        // pictures of rising from prayer, backwards), stays on her knees
        // while the fire goes out under her, gets up, and looks about the
        // room for whoever lit it.
        const Hearth *h = &g_hearths[g_cr.tend];
        if (g_cr.tendT == 0) {
            speed = SPD_INVEST;
            int r = move_toward_goal(speed);
            if (r == 2) { g_hearths[g_cr.tend].ignored = 20; g_cr.state = CR_PATROL; g_cr.timer = 1; }   // no way to it: she tries again in twenty seconds
            else if (r == 1) g_cr.tendT = 1;
            break;
        }
        g_cr.moving = 0;
        face_toward(h->x - g_cr.x, h->y - g_cr.y, 900);
        if (held) break;
        if (++g_cr.tendT == TEND_DOWN + TEND_OUT) hearth_smother(g_cr.tend);
        if (g_cr.tendT >= TEND_DOWN + TEND_KNEEL + TEND_UP) {
            g_cr.state = CR_SEARCH;
            g_cr.timer = 420; g_cr.lookTimer = 50;
            g_cr.lookAngle = g_cr.angle + 32768;          // she turns to the room
            g_cr.lastX = g_cr.x; g_cr.lastY = g_cr.y;
            if (g_cr.alert < 60) g_cr.alert = 60;
        }
        break; }
    case CR_PRAY:
        g_cr.moving = 0;
        if (held) break;                 // (her prayer waits out the scene too)
        if (!g_cr.prayTurn && g_cr.timer == 120) {
            snd_play3d(SND_WHISPER, g_cr.x, g_cr.y, 190, 3600, 120);   // she stirs before turning
            if (!script_flag(FLAG_GAME)) { script_set_flag(FLAG_GAME, 1); game_message(STR_M_STIRRING, 200); }
        }
        if (g_cr.timer > 0) g_cr.timer--;
        if (g_cr.timer == 0) {
            if (!g_cr.prayTurn) { g_cr.prayTurn = 1; g_cr.timer = 170; snd_play3d(SND_CSTEP1, g_cr.x, g_cr.y, 160, 3000, 130); }
            else { g_cr.prayTurn = 0; g_cr.timer = 480 + rnd() % 300; }
        }
        {
            u16 want = g_cr.prayTurn ? g_cr.lookAngle + 32768 : g_cr.lookAngle;
            s16 diff = (s16)(want - g_cr.angle);
            if (diff > 900) diff = 900;
            if (diff < -900) diff = -900;
            g_cr.angle += diff;
        }
        break;
    }
    if (g_cr.state == CR_CHASE && g_cr.timer > -2000) g_cr.timer--;
    footstep();

    // sound follows her
    if (g_cr.breath >= 0) {
        snd_set_pos(g_cr.breath, g_cr.x, g_cr.y);
        snd_set_vol(g_cr.breath, g_cr.state == CR_CHASE ? 210 : (g_cr.hasLOS ? 150 : 100), 0);
    }
}

// The Night Sister is drawn from one of 8 view angles (45 degrees apart,
// clockwise from in front of her) at one of 4 sizes picked by distance, so
// her texels stay about one per pixel (see game/content/sister).
#define CR_WORLD_H  351            // 1.37 tiles
#define CR_WORLD_W  175            // 112 texels wide
#define CR_WORLD_WW 251            // 160 texels wide (chase, door, attack)
#define CR_LIGHT_FLOOR 20
// pictures per view of each kind (game/content/sister/make.py renders them: PHASES there)
#define CR_IDLE_N   6
#define CR_SEARCH_N 8
#define CR_KNEEL_N  4
#define CR_RISE_N   6
#define CR_DOOR_N   CR_DOOR_FRAMES
#define CR_ATTACK_N 8
_Static_assert(CRF_SEARCH - CRF_IDLE == 8 * CR_IDLE_N && CRF_KNEEL - CRF_SEARCH == 8 * CR_SEARCH_N && CRF_RISE - CRF_KNEEL == 8 * CR_KNEEL_N &&
               CRF_DOOR - CRF_RISE == 8 * CR_RISE_N && CRF_ATTACK - CRF_DOOR == 8 * CR_DOOR_N && CRF_MIDCHASE - CRF_ATTACK == CR_ATTACK_N && CR_NFRAMES - CRF_MIDCHASE == 64,
               "the Sister's sprite sheets (game/assets/sister.npz) and the frame counts here disagree");
u16 g_crFrame;
int creature_sprite(RSprite *s) {
    if (g_cr.state == CR_OFF) return 0;
    s->x = g_cr.x; s->y = g_cr.y;
    s->worldW = CR_WORLD_W; s->worldH = CR_WORLD_H; s->zoff = 0;
    // she carries her own light: never darker than her lantern makes her,
    // brighter in the flashlight
    s->support = 0;
    s->flags = SPR_OWNLIGHT;
    s->lightBoost = CR_LIGHT_FLOOR;
    // which side of her the camera is on
    u16 diff = (u16)(angle_to(g_cam.x - g_cr.x, g_cam.y - g_cr.y) - g_cr.angle);
    int view = (u16)(diff + 4096) >> 13;
    int f;
    if (g_cr.state == CR_KILL) {
        // the lunge: 30 frames of the death scene (main.c) over its 8 pictures
        int k = g_cr.frame * CR_ATTACK_N / 30;
        f = CRF_ATTACK + (k < CR_ATTACK_N ? k : CR_ATTACK_N - 1);
        s->worldW = CR_WORLD_WW;
    } else if (g_cr.state == CR_PRAY && !g_cr.prayTurn) {
        f = CRF_KNEEL + view * CR_KNEEL_N + (g_frame / 28) % CR_KNEEL_N;         // rocking, a little under two seconds a round
    } else if (g_cr.state == CR_PRAY && (170 - g_cr.timer < CR_RISE_N * 6 || g_cr.timer < CR_RISE_N * 6)) {
        // getting up when she stirs (the first 36 ticks of her 170 on her
        // feet), and down on her knees again over the last 36
        int k = 170 - g_cr.timer < CR_RISE_N * 6 ? (170 - g_cr.timer) / 6 : g_cr.timer / 6;
        f = CRF_RISE + view * CR_RISE_N + (k < 0 ? 0 : k);
    } else if (g_cr.state == CR_TEND && g_cr.tendT > 0) {
        int t = g_cr.tendT;
        if (t < TEND_DOWN) f = CRF_RISE + view * CR_RISE_N + (CR_RISE_N - 1 - t / 6);
        else if (t < TEND_DOWN + TEND_KNEEL) f = CRF_KNEEL + view * CR_KNEEL_N + (g_frame / 28) % CR_KNEEL_N;
        else { int k = (t - TEND_DOWN - TEND_KNEEL) / 6; f = CRF_RISE + view * CR_RISE_N + (k < CR_RISE_N ? k : CR_RISE_N - 1); }
    } else if (g_cr.doorPush) {
        f = CRF_DOOR + view * CR_DOOR_N + (g_cr.doorPush - 1);                   // her free hand on the door she is opening
        s->worldW = CR_WORLD_WW;
    } else if (!g_cr.moving) {
        if (g_cr.state == CR_INVESTIGATE || g_cr.state == CR_SEARCH)
            f = CRF_SEARCH + view * CR_SEARCH_N + (g_frame / 18) % CR_SEARCH_N;  // turning with the lantern, a round in 2.4 s
        else
            f = CRF_IDLE + view * CR_IDLE_N + (g_frame / 16) % CR_IDLE_N;        // a breath in 1.6 s
    } else if (g_cr.state == CR_CHASE) {
        // Only the close chase uses the extra headings. Lock stride phase.
        int bin = (u16)(diff + 2048) >> 12;
        int base = (g_cr.dist < 4 * ONE && (bin & 1)) ? CRF_MIDCHASE + (bin >> 1) * 8 : CRF_CHASE + view * 8;
        f = base + ((g_cr.anim >> 13) & 7);           // a tile a stride pair
        s->worldW = CR_WORLD_WW;
    } else {
        f = CRF_WALK + view * 8 + (g_cr.anim % 49152) / 6144;          // three quarters of a tile
    }
    // size: about one texel per pixel at this distance
    s32 d = dist_approx(g_cr.x - g_cam.x, g_cr.y - g_cam.y);
    int lv = d < 0x17800 ? 0 : d < 0x2F000 ? 1 : d < 0x5E000 ? 2 : 3;
    g_crFrame = f;
    s->img = creature_frames[lv][f];
    return 1;
}

// Render-only receivers. Each strip and all its occluders are inside one
// room. Only cells visited by this frame's revision-checked spill qualify.
// Using base as a floor keeps the lantern from eclipsing static lamps.
static void cast_field(int x0, int width, int height, int off) {
    int x = g_cr.x >> 15;
    int y = g_cr.y >> 15;
    if ((unsigned)(x-x0) >= (unsigned)width || (unsigned)y >= (unsigned)height) return;
    int pos = (g_cr.y - 4096) >> 5;               // key 0 centred at 1/16
    if (pos < 0) pos = 0;
    int limit = ((4*height - 1) << 8) - 1;
    if (pos > limit) pos = limit;
    int stride = width * height;
    const u8 *a = shadow_fields + off + (pos >> 8)*stride;
    int f = pos & 255;
    for (int k = 0; k < s_drawN; k++) {
        int idx = s_litIdx[k], col = (idx & 63) - x0, row = idx >> 6;
        if ((unsigned)col >= (unsigned)width || row >= height) continue;
        int g = g_flatLight[idx], v = g & LG_LIGHT, b = s_base[k];
        if (v <= b) continue;
        int j = row*width + col;
        int t = a[j]*(256-f) + a[j+stride]*f;
        int l = (v*t + 16384) >> 15;
        g_flatLight[idx] = (g & ~LG_LIGHT) | (l < b ? b : l);
    }
}

static inline void pool(int i, int intensity) {
    int g = g_flatLight[i];
    if ((g & LG_LIGHT) < intensity) g_flatLight[i] = (g & ~LG_LIGHT) | intensity;
}

// An eye and a virtual lamp one tile either side of the water plane
// intersect at the midpoint. Clip the short broken streak to this room.
static void reflection(int lx, int ly, int x0, int y0, int x1, int y1) {
    if (!world_los(g_cam.x, g_cam.y, lx, ly)) return;
    int x = (g_cam.x + lx) >> 16, y = (g_cam.y + ly) >> 16;
    static const u8 streak[] = {9,14,20,12,16,9};
    for (int j = 0; j < 6; j++) {
        int u = x + (j == 4), v = y+j-2;
        if (u>=x0 && u<x1 && v>=y0 && v<y1) pool(v*64+u, streak[j]);
    }
}

void light_receivers(void) {
    int x = g_cam.x >> 16, y = g_cam.y >> 16;
    if (g_state.level == 3 && x >= 8) {
        if (s_drawN && (unsigned)(g_cr.x - 10*ONE - ONE/2) < ONE)
            cast_field(18, 8, 16, 0);
        // Two lancets throw broken shafts across the choir carpet.
        for (int i = 0; i < 6; i++) {
            int cell = (4 + (i>>1))*64 + 25-i;
            pool(cell, 17-i);
            pool(cell+384, 15-i);
        }
    } else if (g_state.level == 2 && s_drawN && y < 6) {
        if ((unsigned)(g_cr.x - 4*ONE) < ONE) cast_field(6,6,8,8192);
        if ((unsigned)(g_cr.x - 7*ONE) < ONE) cast_field(12,6,8,9728);
    } else if (g_state.level == 1 && g_quality < 6) {
        if (x>=6 && x<9 && y>=2 && y<11)
            reflection(y<6?412877:570163, y<6?294912:557056, 12,4,18,22);
        else if (x>=9 && y>=9 && x<14 && y<13) reflection(720896,799539,18,18,28,26);
    }
    if (s_drawN) {
        int at = ((g_cr.y>>15) & 63)*64 + ((g_cr.x>>15) & 63);
        int v = g_flatLight[at];
        g_flatLight[at] = (v & ~LG_LIGHT) | ((v & LG_LIGHT)*5 >> 3);
    }
}
