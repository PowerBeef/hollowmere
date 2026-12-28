// SPDX-License-Identifier: MIT
// Two sets of drawing code share one block of fast RAM (gba.ld, .ovA and
// .ovB): the room code of the upper detail levels, and what the lowest level
// draws with. A frame uses one of them, and the level crosses that border
// seldom: the copy takes some 10,000 cycles.
#include "engine.h"

extern const u32 __load_start_ovA[], __load_stop_ovA[], __load_start_ovB[], __load_stop_ovB[];
extern u32 __ov_vma[];

void overlay_use(int lowest) {
    static u8 s_have = 255;             // neither yet
    if (s_have == lowest) return;
    s_have = lowest;
    const u32 *from = lowest ? __load_start_ovB : __load_start_ovA;
    const u32 *to = lowest ? __load_stop_ovB : __load_stop_ovA;
    bios_cpufastset(from, __ov_vma, to - from);
}
