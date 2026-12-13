<div align="center">

# Hollowmere

**First-person survival horror for the Game Boy Advance**

[**Latest public release**](https://github.com/PowerBeef/hollowmere/releases/latest) · [3.0 notes](docs/releases/v3.0.0.md) · [Controls](#play-it) · [Build your own game](#build-your-own-game)

<img src="docs/v3.0.0/title.png" width="600" alt="Hollowmere, a moonlit sanatorium seen from the lake">

*Four chapters. One flashlight. Something in the house that follows the light.*

</div>

## Hollowmere 3.0 · The Water Count

*One. Two. Three.* Sister Hollis counts as the children go under. In the silence that follows, the water counts back.

Listen for three notes on the title screen. You’ll hear them on the teeth of a music box, in the piano upstairs and, eventually, in the chapel. Turn in the hall and the box stays where it is. When the Sister sees you, the strings pick up her pace.

| The house | Sound cues |
|:---:|:---:|
| ![The long ground-floor corridor](docs/v3.0.0/gallery.png) | ![The music box can be heard to the left of Evie](docs/v3.0.0/cue.png) |

**Options → Sound cues → Captions** adds directions for the box, the phone, the hall clock, whispers, counting and wet footsteps. Play with headphones or use the captions with the volume at **Mute**. The game remembers both settings.

[Sound and design review](docs/v3.0.0/README.md) · [Record the nine soundtrack pieces](docs/v3.0.0/README.md#listening-edition)

## Inside Hollowmere 2.1.1

Follow the red carpet to the chapel window. Back downstairs, the hall clock is stuck at ten past two. Through the drawing room curtains you can see the pines across the lake.

<div align="center">
<img src="docs/v2.1.1/walk.gif" width="720" alt="Gameplay moving through the chapel, approaching the hall clock and curtains, crossing the cellar and entering the ward">
</div>

The new interiors combine textured 3D furniture, carved stonework and light from stained glass. The game adjusts detail as you move. The clip above shows the running GBA renderer in mGBA with the HUD hidden.

### From the original rooms to the rebuilt house

Each pair uses the same camera position and direction. Click a frame to see it on its own.

| v1.3.1 | **v2.1.1** |
|:---:|:---:|
| ![Original library with dark shelves](docs/v2.1.1/library-1.png) | ![Library with a lake view between the shelves](docs/v2.1.1/library-2.png) |
| ![Original cellar passage](docs/v2.1.1/passage-1.png) | ![Cellar with stone vaults and caged lamps](docs/v2.1.1/passage-2.png) |
| ![Original upstairs ward](docs/v2.1.1/ward-1.png) | ![Ward with folded curtains and cold light between the beds](docs/v2.1.1/ward-2.png) |
| ![Original altar and chapel wall](docs/v2.1.1/altar-1.png) | ![Embroidered altar cloth under the new stained glass](docs/v2.1.1/altar-2.png) |

[Explore the Blender scenes](docs/atlas/README.md#editing-the-art) · [Object checks and performance](docs/details/README.md) · [Engine architecture](docs/ENGINE.md) · [Making a game](docs/MAKING_A_GAME.md) · [Changelog](CHANGELOG.md)

## The game

*Autumn, 1958.* Your brother Thomas was sent to Hollowmere, a private sanatorium on an island in a cold, black lake, for "the water cure". His letters grew shorter, then stopped. One night you row across the lake alone. The house is dark — all but one window, high up under the roof.

Explore the manor floor by floor and piece together what happened from the notes left behind. You have no weapon. You have a flashlight, and you are not alone.

### The Night Sister

She walks the house at night with a lantern, and she is drawn to light and noise.

- **She sees.** Your flashlight shows you the way and shows her where you are.
- **She hears.** Running is fast and loud, and she hears it from five tiles away.
- **She remembers.** Lose her and she goes to where she last saw you, and searches the room.
- **She opens doors.** A closed door buys you a moment. No more.
- **She cannot leave a fire burning.** Light a hearth and she will come to it, kneel, and stay until it is cold.

<table>
<tr>
<td><img src="docs/media/door.gif" alt="The Night Sister opens the drawing room door and comes in"></td>
<td><img src="docs/media/fire.gif" alt="The Night Sister kneels to the drawing room fire until it is out"></td>
</tr>
</table>

Hide in a wardrobe and watch her through the slats. Hold still in the dark. Keep your light low, and never let her count you.

### Exploring the house

The map fills in as you explore the manor, cellars, wards and attic chapel. Your journal keeps the notes you find. Spare batteries keep the flashlight alive, and a box of matches lets you draw the Sister away from your route. Checkpoints save to cartridge SRAM.

| Map | Journal |
|:---:|:---:|
| ![The map screen](docs/media/map.png) | ![Reading a note](docs/media/note.png) |

### Play it

1. Download the ROM from [the latest public release](https://github.com/PowerBeef/hollowmere/releases/latest) or use the cartridge included with your build.
2. Open `Hollowmere.gba` in [mGBA](https://mgba.io) or another GBA emulator. Use **New Game** for the complete story.
3. If upgrading, back up your battery save first. Keep its name paired with the ROM or import it through your emulator. Use **Continue** to load a checkpoint. Emulator save states can depend on the exact build.

The game includes flashing lights and a jump scare. Headphones help you hear which way the Sister is walking. Physical hardware testing is still open. [Share your results](https://github.com/PowerBeef/hollowmere/issues).

| Button | Action |
|---|---|
| D-pad | Walk / turn |
| L / R | Step sideways. With alternate controls hold L and press Left or Right. R runs. |
| A | Open, take, read, hide |
| B (hold) | Run — she hears it |
| SELECT | Flashlight on / off (hold: map) |
| START | Pause, map, journal, options |

An alternative layout (B for the light, R to run, SELECT for the map) is in the options.

---

## The engine

Everything above is drawn by the Hollowmere Engine: a software renderer for the GBA's 240×160 bitmap mode, with the systems a first-person game needs around it. It is separate from the game, MIT licensed, and comes with the tools that make its content and the tests that keep it honest.

**What you get**

- **Room layout.** Walls sit on the edges of a grid, so rooms share thin walls the way real ones do, with doorways, arches and windows you can see through, three deep. Rooms are two tiles tall, with textured floors and ceilings.
- **Real 3D objects.** Furniture, props and door leaves are textured polygon meshes, depth-sorted and clipped against the walls. Doors swing on their hinges.
- **Light as a game mechanic.** A flashlight cone, a light level per cell, and lights that flicker, pulse, burn like a fire and go out, switched by scripts or by the game's own rules.
- **Sound in space.** Ten stereo voices share a mixer with positional sound, a live note sequencer and long chapter arrangements.
- **Scripted events.** A small bytecode machine runs eight scripts at once: doors, lights, sounds, messages, the enemy, cutscenes.
- **The rest of a game.** Collision, line of sight, locks and keys, triggers and pickups, a HUD, map data, and saves that survive a power cut.
- **Adaptive detail.** The target is three LCD refreshes per frame. Dense furniture and close pursuits can exceed that budget.

### Build your own game

<img src="docs/media/minimal.png" width="360" align="right" alt="The example game: a door in a lit room">

A game is a folder: its C code, its content as Python, and four lines of `game.mk`. It includes one header of the engine, [`engine/src/game_api.h`](engine/src/game_api.h), and defines nine hooks (how to draw a frame, what a script's "enemy" operation means, whether a save is valid...).

[`examples/minimal`](examples/minimal) is the smallest complete one: a lit room, a closet behind a door, a key. One 180-line C file and nine short content modules.

```sh
make GAME=examples/minimal assets all      # -> build/minimal/minimal.gba
```

```c
int main(void) {
    engine_init();
    load_level(0);
    for (;;) {
        engine_frame_start();
        for (int n = engine_ticks(); n > 0; n--) update();   // input, movement, scripts
        engine_frame();                                      // draw, govern detail, show
    }
}
```

Copy the example, change the room, and you have a game. [docs/MAKING_A_GAME.md](docs/MAKING_A_GAME.md) covers the rest: floor plans, models, every script operation, and the limits. Hollowmere itself, in [`game/`](game), is the full-size example, and it is MIT too: take whatever is useful.

### Content is code

There is no editor and no binary asset to lose. A level is a floor plan typed as text, a table is a few boxes, a wallpaper is a function, a door creak is a synthesizer patch, and an event is a short script:

- **`make assets` builds all of it**, and a cache rebuilds only what changed.
- **Mistakes are caught at build time.** A 41st door, a 129th vertex, a line of text too long for the screen: the tools refuse each in one line that names the level, event or model. The limits live in one file, [`engine/src/limits.h`](engine/src/limits.h), which the C code, the tools and the linker all read.
- **Builds are reproducible.** The same sources give the same ROM, byte for byte; each release is rebuilt from a clean checkout and compared with its recorded hash before it is published.

<img src="docs/media/sister-v1.2.png" width="720" alt="Frames of the Night Sister searching, rising from prayer, opening a door and lunging">

*Characters can be pre-rendered. The Night Sister is a 3D rig posed in Python and drawn by a small ray marcher in the repository: 424 frames at four sizes, including 16 directions during a close chase.*

### How it gets 3D out of a GBA

The GBA has a 16.78 MHz ARM7, no 3D hardware, no divide instruction and 32 KB of fast memory. Everything that runs per pixel is hand-written ARM code living in those 32 KB.

**Walls and floors**
- A thin-wall raycaster at full horizontal resolution: 240 columns, drawn in pairs by assembly fillers
- Wall textures stored in seven layouts (column order, pairs, four quad alignments), so one memory read fetches two or four texels, with four mip levels each
- An occluder pre-pass, so walls hidden behind large furniture are never drawn

**Meshes**
- Projected with reciprocal tables instead of divisions, back-face culled, sorted, and clipped against walls and lintels
- Three fill paths: wall-like faces as perspective-correct trapezoids, general convex polygons through per-column edge buffers, wide faces as exact rows
- Level of detail per face, and simpler models far away

**Light and effects**
- 32 light levels through colormaps: a flashlight cone, a light grid per cell, and lights that scripts switch and flicker
- The GBA's own hardware for the rest: affine head-bob, shake, roll and zoom, per-scanline wave distortion, window vignettes and cinema bars, fades

**Tricks worth stealing**
- Renderer tables live in the video memory the letterbox hides: the off-screen rows of both frame buffers hold the depth buffer, colormaps and projection scratch, read as fast as internal RAM
- The cartridge is spent on speed: about 10 MB of the 26.64 MB ROM is texture data arranged in advance for the fillers
- A fixed budget of 842,688 cycles per frame, measured on every frame, interrupts included. Work that would cost several frames (light tables, text, path searches) is spread over ticks

The full tour of the runtime is in [docs/ENGINE.md](docs/ENGINE.md).

### It comes with its tests

A headless [mGBA](https://mgba.io) harness scripts input, reads and writes memory by symbol, takes screenshots and fails on any bad memory access. On it, `make check` runs:

| | |
|---|---|
| Playthrough | the whole game from power-on to the ending, asserting progress at every stage, also with a death in every chapter |
| Regression tests | 48 focused checks for controls, rendering, AI, game progression and audio |
| Soundscape | Linked PCM and loop boundaries, panning and captions, chapter changes, pursuit, the final cut and persistent mute |
| View sweep | 20,280 fixed views at three detail levels in the full suite. See the [2.1.1 coverage](docs/details/README.md) for the sampled views and object checks |
| Hostile saves | 43 save files (blank, random, cut off mid-write, valid checksum with nonsense inside): each must end in a running game |
| Content limits | 48 kinds of bad content, each refused by the asset tools in one line |
| Stack, frame rate, boot | stack headroom from a canary painted at boot, frame rate at benchmark views, the release ROM through a minute of random input |

A new game gets the same harness and every check that applies to it. Details in [docs/TOOLS.md](docs/TOOLS.md).

### What to know before you build on it

- **Measured performance.** The 14 standard views averaged 19.8 fps in 3.0. A close pursuit in the chapel averaged 13.8 fps.
- **Validation.** Local timings use mGBA 0.10.5. SkyEmu and NanoBoyAdvance completed a checkpoint replay. Original hardware remains untested.
- **It has limits**: 40 doors and 160 props a level, 128 vertices a model, 8 scripts at once. They are all in [`limits.h`](engine/src/limits.h), and the tools tell you when you reach one.

---

## Building

The checked-in assets build without Blender. See the [art workflow](docs/atlas/README.md) to edit the house, fixtures or chapter illustrations.

You need an ARM GCC toolchain and Python 3 with NumPy, Pillow and SciPy:

```sh
sudo apt install gcc-arm-none-eabi libnewlib-arm-none-eabi     # Debian/Ubuntu
pip install -r requirements.txt
make assets   # generate gen/ from game/content (about two minutes the first time, cached after)
make          # build hollowmere.gba
```

With the versions pinned in `requirements.txt` and listed in [docs/TOOLS.md](docs/TOOLS.md), a clean build gives the released ROM byte for byte: `sha256sum -c game/release.sha256` checks it.

To run the tests as well, install `libmgba-dev`:

```sh
make check                                          # everything; about an hour (the full view sweep)
make test-rom harness && python3 engine/tools/check.py --quick      # ten minutes: the sweep on every 12th view
```

Re-rendering the Night Sister (`python3 game/content/sister/make.py`) needs Numba (`requirements-optional.txt`).

## Repository layout

```
engine/
  src/        the runtime: renderer, 3D objects, lighting, audio, effects, world, scripting VM, HUD, saves,
              the frame loop; game_api.h is its whole interface to a game, limits.h its limits
  tools/      the toolchain: asset compiler, level/mesh/script compilers, checks, benchmarks
  harness/    headless mGBA test runner
game/         Hollowmere
  src/        its code: play loop, game rules, the player, the Night Sister, the map screen, menus
  content/    its content as code: levels, models, textures, sprites, sounds, music, story
  assets/     Night Sister frames, title art, chapter paintings, exported meshes and fonts
  tests/      the playthrough, regression tests, hostile saves, benchmark views
examples/
  minimal/    the smallest game the engine builds: one C file, a room, a door, a key
docs/         architecture, content and tooling guides
CHANGELOG.md  what changed between releases
```

## License

Everything in this repository is released under the [MIT License](LICENSE): the engine, the toolchain, the documentation, and the game itself — Hollowmere's code, levels, story, models, textures, sounds, music and characters, and the screenshots in `docs/media/`. Use the engine for your own GBA games, and take whatever is useful from the game.

The title screen is set in TeX Gyre Bonum, which ships in `game/assets/fonts` under the GUST Font License.

## Credits

The original Hollowmere and the Hollowmere Engine were directed by [PowerBeef](https://github.com/PowerBeef) and designed, programmed and generated by Claude (Anthropic). The 2.1 art pass includes a generated title illustration, Blender models and Cycles stills. The 3.0 score, sound design and game refinements were developed with OpenAI Codex. The test harness uses [mGBA](https://mgba.io) by endrift and contributors.
