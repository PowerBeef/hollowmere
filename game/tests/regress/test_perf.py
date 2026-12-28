# SPDX-License-Identifier: MIT
"""Regression tests: work that used to arrive in one frame and cost it
several (measured in CPU cycles by the test ROM's own timers)."""
import bench
import hm
from views import VIEWS

FRAME = 842688                      # three vblanks: the budget of a frame at 20 fps
LATE = 101024                       # ... and as much longer it may take: the vblank and the top bar's first lines (runtime.c, late_flip)
WORK = ["peek32 {g_renderCount}", "peek32 {g_profUpdate}", "peek32 {g_profRaw}"]


def watch(frames):
    L = []
    for _ in range(frames):
        L += ["run 1"] + WORK
    return L


def frames_of(values):
    """{rendered frame: (cycles of its logic updates, cycles of its drawing)}"""
    return {values[i]: (values[i + 1], values[i + 2]) for i in range(0, len(values) - 2, 3)}


def test_flashlight_switch_fits_a_frame(t):
    """Switching the flashlight off and on rebuilt its light tables in the
    frame of the switch (1.2 million cycles: a frame and a half). The tables
    of each power step are kept now. And at some moments the switch still
    cost a frame in the heaviest view, the hall from the front door (858,000
    cycles in v1.2): when it fell together with the lamps' flicker step,
    which now waits two frames. Tried at four moments, a tick or more apart."""
    for wait in (600, 603, 611, 620):
        L = hm.boot() + hm.dismiss() + [f"run {wait}", "echo quiet"] + watch(40) + ["echo off", "tap SELECT 3"] + watch(40)
        L += ["run 61", "echo on", "tap SELECT 3"] + watch(40)
        parts = {k: frames_of(v) for k, v in t.run(L).sections()}
        for k in ('off', 'on'):
            worst = max(u + r for u, r in parts[k].values())
            t.check(worst <= FRAME + LATE, f"switching the flashlight {k}, {wait} ticks in: a frame of {worst:,} cycles (the budget is {FRAME:,} and {LATE:,})")
        # what the player would see of it: a frame that stays up for a fourth vblank
        L = hm.boot() + hm.dismiss() + [f"run {wait}"] + ["tap SELECT 3", "echo flips"] + ["run 1", "peek32 {g_lastFlip}"] * 40
        L += ["run 61", "tap SELECT 3"] + ["run 1", "peek32 {g_lastFlip}"] * 40
        flips = dict(t.run(L).sections())['flips']
        up = [b - a for part in (flips[:40], flips[40:]) for a, b in zip(sorted(set(part)), sorted(set(part))[1:])]
        t.check(max(up) <= 3, f"switching the flashlight, {wait} ticks in: a frame stayed up for {max(up)} vblanks")
    L = hm.boot() + hm.dismiss() + ["run 600", f"poke32 {{g_state+{hm.BATTERY}}} 50000", "echo low"] + watch(1200)
    low = [u + r for u, r in frames_of(dict(t.run(L).sections())['low']).values()]
    slow = sum(1 for w in low if w > 900000)
    t.check(slow <= len(low) // 40, f"with a flickering, nearly flat battery {slow} of {len(low)} frames cost over 900,000 cycles")


def test_long_subtitle_is_drawn_over_several_frames(t):
    """A long line of text was drawn inside one logic update (0.77 million
    cycles for the 97 characters of the vestry's sign)."""
    L = hm.boot() + hm.dismiss() + hm.load_level(3) + ["run 600", "echo quiet"] + watch(90) + ["echo before", "peek8 {g_quality}"]
    L += ["echo text"] + hm.start_event(hm.event_id(3, 'vestry'), settle=0) + watch(120) + ["echo after", "peek8 {g_quality}"]
    raw = dict(t.run(L).sections())
    parts = {k: frames_of(raw[k]) for k in ('quiet', 'text')}
    quiet = max(u for u, _ in parts['quiet'].values())
    text = max(u for u, _ in parts['text'].values())
    t.check(text < 150000, f"the updates of one frame cost {text:,} cycles while the sign's text came up ({quiet:,} with no text)")
    t.check(raw['after'][0] <= raw['before'][0], f"drawing the text cost the view detail: level {raw['before'][0]} before it, {raw['after'][0]} two seconds after")


def test_chase_updates_stay_small(t):
    """The Sister's path search ran whole when the player changed cell (up
    to 171,000 cycles in one update) and her lantern's light was rebuilt
    whole on every new tile. Both are spread over several updates now."""
    L = hm.boot() + hm.dismiss() + ["run 600"] + hm.teleport(1.5, 4.5, 0) + hm.spawn(9.0, hm.CR_CHASE)
    L += ["echo chase"]
    for x in (1.5, 2.5, 1.5, 2.5, 1.5, 2.5):                # the player changes cell: a new path each time
        L += hm.teleport(x, 4.5, 0, settle=0) + watch(24)
    L += ["peek8 {g_cr}"]
    r = t.run(L)
    v = dict(r.sections())['chase']
    state, fr = v[-1], frames_of(v[:-1])
    worst = max(u for u, _ in fr.values())
    t.check(state == hm.CR_CHASE, f"the Sister is no longer chasing (state {state}): the test measured nothing")
    t.check(worst < 100000, f"the updates of one frame cost {worst:,} cycles during a chase")


def test_benchmark_repeats(t):
    """bench.py said the world was frozen and it was not: the lamps, the
    flashlight's sway and the sound of a vblank inside the frame moved its
    render column by up to 15,600 cycles with the refresh it was read at."""
    views = [v for v in VIEWS if v[0] == 0]
    runs = []
    for wait in (30, 31, 45):
        L = [l for l in bench.script(views, wait=wait) if not l.startswith('shot')]
        runs.append({n: (sum(v[:4]), v[4]) for n, v in t.run(L).sections() if len(v) >= 11})
    t.check(len(runs[0]) == len(views), f"{len(runs[0])} of {len(views)} views gave numbers")
    for n in runs[0]:
        for i, column in enumerate(('3d', 'render')):
            seen = [r[n][i] for r in runs]
            t.check(max(seen) - min(seen) <= 500, f"{n}: the {column} column reads {seen} at three moments of the same picture")


def test_slow_frames_keep_the_clock(t):
    """A frame of more than four refreshes stopped the game's clock for the
    rest: the world ran in slow motion. Every refresh counts now, up to eight
    (game_api.h, MAX_TICKS)."""
    L = hm.boot() + hm.dismiss() + ["run 300"]
    for held in (3, 5, 8):              # vblanks a frame stays up at least
        L += [f"poke8 {{g_minFrames}} {held}", "run 60", f"echo {held}", "peek32 {g_vblanks}", "peek32 {g_frame}", "peek32 {g_renderCount}",
              "run 240", "peek32 {g_vblanks}", "peek32 {g_frame}", "peek32 {g_renderCount}"]
    for held, (v0, f0, r0, v1, f1, r1) in t.run(L).sections():
        frames, ticks, refreshes = r1 - r0, f1 - f0, v1 - v0
        t.check(abs(frames * int(held) - refreshes) <= int(held), f"{frames} frames in {refreshes} refreshes: they did not take {held} each")
        t.check(abs(ticks - refreshes) <= int(held), f"{held} refreshes a frame: {ticks} ticks of the game in {refreshes} refreshes")
