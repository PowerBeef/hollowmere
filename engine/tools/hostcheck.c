// SPDX-License-Identifier: MIT
// Checks of the engine's pure functions, compiled for the build machine and
// run by engine/tools/hostcheck.py. Each check prints a line when it fails;
// the exit status is the number of failures.
#include <stdio.h>
#include "objects.h"
#include "flow.h"

static int failures;
#define CHECK(cond, ...) do { if (!(cond)) { failures++; printf("hostcheck: " __VA_ARGS__); printf("\n"); } } while (0)

// the row of a model's face orders for a camera: hostcheck.py holds what this
// prints against the function the asset build orders the faces with
static int order_rows(void) {
    static const s32 radius[] = { 20, 111, 400, 700 };
    for (int k = 0; k < 4; k++)
        for (s32 y = -1500; y <= 1500; y += 75)
            for (s32 x = -1500; x <= 1500; x += 75) printf("%d %d %d %d\n", (int)x, (int)y, (int)radius[k], order_row(x, y, radius[k]));
    return 0;
}

// the flow field: every cell of an open 31 x 31 map reached (960 cells, more
// than the 512 the old byte queue held), at its true distance; doors asked
// about; nothing beyond the map's edge; the search in slices the same field
static int door_asked;
static int door31(int cell, int dir) { door_asked++; return cell != ((5 << MAP_SHIFT) | 5); }    // the door of (5,5) is locked
static void flow_fields(void) {
    static u8 dist[FLOW_CELLS], sliced[FLOW_CELLS], pass[FLOW_CELLS];
    static u16 queue[FLOW_CELLS + 8];
    for (int i = 0; i < 8; i++) queue[FLOW_CELLS + i] = 0xBEEF;
    // an open 31 x 31 map with a pillar at (20, 20); a door on every edge of
    // cells (5,5) and (9,9), the first locked
    for (int y = 0; y < MAP_H; y++)
        for (int x = 0; x < MAP_W; x++) {
            int m = 0;
            static const int dx[4] = { 0, 1, 0, -1 }, dy[4] = { -1, 0, 1, 0 };
            int in = x <= 30 && y <= 30 && !(x == 20 && y == 20);
            for (int d = 0; in && d < 4; d++) {
                int nx = x + dx[d], ny = y + dy[d];
                if (nx < 0 || ny < 0 || nx > 30 || ny > 30 || (nx == 20 && ny == 20)) continue;
                int door = (x == 5 && y == 5) || (nx == 5 && ny == 5) || (x == 9 && y == 9) || (nx == 9 && ny == 9);
                m |= (door ? 16 : 1) << d;
            }
            pass[(y << MAP_SHIFT) | x] = m;
        }
    pass[0] |= 0x99;            // a wrong map that says one can step off its edge
    Flow f;
    int target = (15 << MAP_SHIFT) | 15, steps = 0;
    flow_begin(&f, dist, queue, target);
    while (!flow_run(&f, FLOW_CELLS, pass, door31)) steps++;
    CHECK(steps == 0, "a whole-map budget did not finish the field in one call");
    int reached = 0, wrong = 0;
    for (int y = 0; y < MAP_H; y++)
        for (int x = 0; x < MAP_W; x++) {
            int d = dist[(y << MAP_SHIFT) | x];
            int in = x <= 30 && y <= 30 && !(x == 20 && y == 20);
            int want = (x > 15 ? x - 15 : 15 - x) + (y > 15 ? y - 15 : 15 - y);
            if (x == 5 && y == 5) { CHECK(d != FLOW_FAR, "the cell behind its own locked door is entered from outside"); continue; }
            if (in) { reached += d != FLOW_FAR; wrong += d != want; }
            else CHECK(d == FLOW_FAR, "cell (%d, %d) outside the map has distance %d", x, y, d);
        }
    // (20,19)..: the pillar only makes detours for cells behind it on the same row or column: none are farther by Manhattan distance here
    CHECK(reached == 959, "%d of 959 open cells reached", reached);
    CHECK(wrong == 0, "%d cells at the wrong distance", wrong);
    CHECK(door_asked > 0, "the doors were never asked about");
    CHECK(f.tail <= FLOW_CELLS, "the queue ran to %d entries", f.tail);
    for (int i = 0; i < 8; i++) CHECK(queue[FLOW_CELLS + i] == 0xBEEF, "the search wrote past its queue");
    flow_begin(&f, sliced, queue, target);
    int calls = 1;
    while (!flow_run(&f, 50, pass, door31)) calls++;
    int differ = 0;
    for (int i = 0; i < FLOW_CELLS; i++) differ += dist[i] != sliced[i];
    CHECK(differ == 0 && calls >= 19, "the search in slices of 50 cells took %d calls and differs in %d cells", calls, differ);
    flow_begin(&f, dist, queue, -1);
    CHECK(f.done && dist[target] == FLOW_FAR, "a target off the map is not an empty field");
}

int main(int argc, char **argv) {
    (void)argv;
    if (argc > 1) return order_rows();
    flow_fields();
    if (!failures) printf("hostcheck: OK\n");
    return failures;
}
