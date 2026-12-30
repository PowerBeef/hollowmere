<h1 align="center"><img src="docs/v3.2.0/media/cover.png" width="100%" alt="Hollowmere 3.2 · The Water Count — First-person survival horror for Game Boy Advance"></h1>

<p align="center">
  <a href="#trailer"><b>Watch the trailer</b></a> &nbsp; ✦ &nbsp;
  <a href="#the-house">Explore the house</a> &nbsp; ✦ &nbsp;
  <a href="#the-score">Hear the score</a> &nbsp; ✦ &nbsp;
  <a href="https://github.com/PowerBeef/hollowmere/releases/tag/v3.2.1"><b>Download 3.2.1</b></a> &nbsp; ✦ &nbsp;
  <a href="#play-it">Controls</a> &nbsp; ✦ &nbsp;
  <a href="#the-engine">Engine</a>
</p>

<p align="center"><i>“Evie. Don’t let them take me down to the water.”</i><br>
<sub>THE LAST LETTER &nbsp; ◆ &nbsp; MARCH 1958</sub></p>

**Autumn, 1958.** Your brother Thomas went to Hollowmere for the water cure. In September, a solicitor wrote to say the sanatorium had closed and all the patients had been sent home. Thomas never came back.

Tonight you borrow a rowboat and a flashlight. From the middle of the lake you can see a single light high under the roof.

## Trailer

<p align="center">
  <a href="docs/v3.2.0/media/trailer.mp4?raw=true">
    <picture>
      <source media="(prefers-reduced-motion: reduce)" srcset="docs/v3.2.0/media/stills/gallery.png">
      <img src="docs/v3.2.0/media/walk.gif" width="840" alt="A walk from the corridor and the hall clock to the vaulted cellar, the wards and a pursuit in the chapel. Open the full trailer with sound.">
    </picture>
  </a><br>
  <a href="docs/v3.2.0/media/trailer.mp4?raw=true"><b>▶ &nbsp; The Water Count &nbsp; · &nbsp; Full trailer</b> &nbsp; · &nbsp; 1:08 &nbsp; · &nbsp; Stereo</a>
</p>

<details>
<summary>Watch here in viewers that support video</summary>
<video controls playsinline preload="none" width="100%" poster="docs/v3.2.0/media/stills/pursuit.png" src="docs/v3.2.0/media/trailer.mp4">
  <a href="docs/v3.2.0/media/trailer.mp4?raw=true">Open the MP4 trailer</a>
</video>
</details>

The silent loop above is a shorter cut. The full trailer contains flashing lights, sudden sounds and a brief pursuit. The [interactive showcase of 3.0](https://github.com/PowerBeef/hollowmere/releases/download/v3.0.0/Hollowmere-3.0-Showcase.html) is a single file to save and open in your browser: its own trailer with optional sound captions, a gallery and nine music previews play offline. From a source checkout, open [index.html](docs/v3.0.0/index.html).

## The house

| I &nbsp; · &nbsp; The House | II &nbsp; · &nbsp; Beneath |
|:---:|:---:|
| ![Two armchairs in the library, its shelves to the ceiling and the lake outside](docs/v3.2.0/media/stills/library.png) | ![A caged light in the cellar vaults](docs/v3.2.0/media/stills/passage.png) |
| ![Brass clock face in its oak case](docs/v3.2.0/media/stills/clock.png) | ![An altar in a stone chamber, its red cloth trimmed with gold](docs/v3.2.0/media/stills/spring.png) |
| *The clock reads ten past two. It strikes twice.* | *The music stops at the stairs. The pipes hold a note.* |
| **III &nbsp; · &nbsp; The Wards** | **IV &nbsp; · &nbsp; The Chapel** |
| ![Iron beds and their charts in front of a cold window](docs/v3.2.0/media/stills/ward.png) | ![The red aisle under the chapel ribs](docs/v3.2.0/media/stills/nave.png) |
| ![The nursery at night: a music box on a chair, a wardrobe and an empty cot](docs/v3.2.0/media/stills/nursery.png) | ![Blue stained glass along the east wall](docs/v3.2.0/media/stills/east.png) |
| *A piano sounds backwards. A little box plays in the nursery.* | *Someone at the far end of the aisle is counting.* |

<details>
<summary>View the four illustrated chapter cards</summary>

| I · The House | II · Beneath |
|:---:|:---:|
| ![I — The hall clock](docs/v3.2.0/media/stills/chapter-1.png) | ![II — A red valve](docs/v3.2.0/media/stills/chapter-2.png) |
| ![III — A brass key](docs/v3.2.0/media/stills/chapter-3.png) | ![IV — A lantern](docs/v3.2.0/media/stills/chapter-4.png) |

</details>

### Refurnished

Every chair, lamp and door in 3.2 was made twice in Blender. First in full, with turned legs, carving, bevels and folds of cloth. Then in the few faces that a Game Boy Advance can draw, painted with pictures of the first.

<p align="center"><img src="docs/v3.2.0/media/pieces.png" width="100%" alt="A piano, an armchair, the generator and the hall staircase: above as detailed Blender models, below as the light models in the cartridge"></p>

| The hall | The dining room |
|:---:|:---:|
| ![The staircase in the hall, its spindles standing free of the wall behind](docs/v3.2.0/media/stills/stairs.png) | ![A table laid for dinner, with carved chairs round it](docs/v3.2.0/media/stills/dining.png) |
| *Nine steps, then nothing. The upper flight has fallen in.* | *The table is laid. A card at its head reads MR. T. MARSH.* |

### The Night Sister

Your beam reaches the end of a corridor. So does her gaze. Run and she can follow the noise. Break her line of sight and she’ll search the last place she saw you.

<table>
<tr>
<td width="50%"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/v3.2.0/media/stills/door.png"><img src="docs/v3.2.0/media/door.gif" alt="The Night Sister opens the door and brings her lantern through"></picture></td>
<td width="50%"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/v3.2.0/media/stills/hearth.png"><img src="docs/v3.2.0/media/fire.gif" alt="The Sister kneels by a ward fireplace until the last flame goes out"></picture></td>
</tr>
<tr>
<td><b>A door buys you seconds.</b> Slip into a wardrobe and watch through the slats.</td>
<td><b>A fire buys you longer.</b> She’ll put down her lantern and stay until the hearth is cold.</td>
</tr>
</table>

<p align="center"><img src="docs/v3.2.0/media/sister.png" width="100%" alt="Six moments in the Sister’s rounds, from tending a hearth to closing the distance"></p>

### What Thomas left behind

The map fills in as you walk. Check the objective when you lose your bearings. Evie keeps the papers she finds in her journal. There are **twelve notes** and **two endings**.

| The ground floor | Evie’s journal |
|:---:|:---:|
| ![Ground floor map with a key for items, cleared rooms and locked doors](docs/v3.2.0/media/stills/map.png) | ![Three entries in the journal, with Letter to Evie selected](docs/v3.2.0/media/stills/journal.png) |

<details>
<summary>Read the first pages of the ledger and an unsent letter</summary>

| The housekeeper | Thomas |
|:---:|:---:|
| ![The housekeeper describes the last boat and a fire left burning](docs/v3.2.0/media/stills/ledger.png) | ![Thomas writes that his cough is worse and the Sister counts the patients at night](docs/v3.2.0/media/stills/letter.png) |

</details>

## The score

<img src="docs/v3.0.0/media/score.png" width="100%" alt="The Water Count · Original score · Nine tracks · Full listening edition 8 minutes 21 seconds">

*D, F, E.* The last tooth of the music box catches a little late. Three beats later, something answers a semitone higher. You’ll hear that exchange travel from the title screen to the chapel.

**Select a track for a stereo excerpt.** The recordings come from the GBA mixer in mGBA. The first runs over the title screen. The others isolate the arrangements so you can hear details that footsteps or a closing door might cover.

| &nbsp; | Preview | Listen for |
|---:|:---|:---|
| 01 | [▶ The Water Count](docs/v3.0.0/media/sound/01.mp3?raw=true) | A little metal comb against the storm. |
| 02 | [▶ The Crossing](docs/v3.0.0/media/sound/02.mp3?raw=true) | Bowed strings rising out of the lake. |
| 03 | [▶ The House](docs/v3.0.0/media/sound/03.mp3?raw=true) | A music box just to the right, with rain behind it. |
| 04 | [▶ Beneath](docs/v3.0.0/media/sound/04.mp3?raw=true) | Pipework taking the place of the piano. |
| 05 | [▶ The Empty Cot](docs/v3.0.0/media/sound/05.mp3?raw=true) | Piano notes swelling towards the box. |
| 06 | [▶ Rounds](docs/v3.0.0/media/sound/06.mp3?raw=true) | The pulse that follows the Sister into a chase. |
| 07 | [▶ Vespers](docs/v3.0.0/media/sound/07.mp3?raw=true) | A harmonium leaving space for the count. |
| 08 | [▶ The Little Bell](docs/v3.0.0/media/sound/08.mp3?raw=true) | The three notes returning on a lone piano. |
| 09 | [▶ West](docs/v3.0.0/media/sound/09.mp3?raw=true) | The opening figure returning on piano and strings. |

<details>
<summary>Stereo players and direct audio links</summary>
<p><b>01 &nbsp; The Water Count</b> &nbsp; · &nbsp; 0:18<br><audio controls preload="none" aria-label="The Water Count" src="docs/v3.0.0/media/sound/01.mp3"><a href="docs/v3.0.0/media/sound/01.mp3?raw=true">Listen to the excerpt</a></audio></p>
<p><b>02 &nbsp; The Crossing</b> &nbsp; · &nbsp; 0:18<br><audio controls preload="none" aria-label="The Crossing" src="docs/v3.0.0/media/sound/02.mp3"><a href="docs/v3.0.0/media/sound/02.mp3?raw=true">Listen to the excerpt</a></audio></p>
<p><b>03 &nbsp; The House</b> &nbsp; · &nbsp; 0:18<br><audio controls preload="none" aria-label="The House" src="docs/v3.0.0/media/sound/03.mp3"><a href="docs/v3.0.0/media/sound/03.mp3?raw=true">Listen to the excerpt</a></audio></p>
<p><b>04 &nbsp; Beneath</b> &nbsp; · &nbsp; 0:18<br><audio controls preload="none" aria-label="Beneath" src="docs/v3.0.0/media/sound/04.mp3"><a href="docs/v3.0.0/media/sound/04.mp3?raw=true">Listen to the excerpt</a></audio></p>
<p><b>05 &nbsp; The Empty Cot</b> &nbsp; · &nbsp; 0:18<br><audio controls preload="none" aria-label="The Empty Cot" src="docs/v3.0.0/media/sound/05.mp3"><a href="docs/v3.0.0/media/sound/05.mp3?raw=true">Listen to the excerpt</a></audio></p>
<p><b>06 &nbsp; Rounds</b> &nbsp; · &nbsp; 0:16<br><audio controls preload="none" aria-label="Rounds" src="docs/v3.0.0/media/sound/06.mp3"><a href="docs/v3.0.0/media/sound/06.mp3?raw=true">Listen to the excerpt</a></audio></p>
<p><b>07 &nbsp; Vespers</b> &nbsp; · &nbsp; 0:18<br><audio controls preload="none" aria-label="Vespers" src="docs/v3.0.0/media/sound/07.mp3"><a href="docs/v3.0.0/media/sound/07.mp3?raw=true">Listen to the excerpt</a></audio></p>
<p><b>08 &nbsp; The Little Bell</b> &nbsp; · &nbsp; 0:18<br><audio controls preload="none" aria-label="The Little Bell" src="docs/v3.0.0/media/sound/08.mp3"><a href="docs/v3.0.0/media/sound/08.mp3?raw=true">Listen to the excerpt</a></audio></p>
<p><b>09 &nbsp; West</b> &nbsp; · &nbsp; 0:18<br><audio controls preload="none" aria-label="West" src="docs/v3.0.0/media/sound/09.mp3"><a href="docs/v3.0.0/media/sound/09.mp3?raw=true">Listen to the excerpt</a></audio></p>
</details>

[Download the full soundtrack · M4A · 8:21](https://github.com/PowerBeef/hollowmere/releases/download/v3.0.0/Hollowmere-The-Water-Count.m4a) · [How the score follows Evie](docs/v3.0.0/README.md) · [Record the full listening edition](docs/v3.0.0/README.md#listening-edition)

### Play by ear or by sight

Turn around in the hall. The music box stays where it is. The sound shifts from one ear to the other and the caption changes direction. Wet steps take priority when the Sister is near.

| Facing the stairs | Looking back |
|:---:|:---:|
| ![Music box caption points left](docs/v3.2.0/media/stills/cue-east.png) | ![Music box caption points right](docs/v3.2.0/media/stills/cue-west.png) |

Choose **Options → Sound cues → Captions** to follow the clock, music box, telephone, whispers, counting and wet footsteps. Captions still work with volume set to **Mute**. Both choices persist when you switch off the game.

## Play it

| Start on the lake | Choose how to listen |
|:---:|:---:|
| ![3.2 title screen with the island and the rowboat](docs/v3.2.0/media/stills/title.png) | ![3.2 options showing the Sound cues setting](docs/v3.2.0/media/stills/options.png) |

1. Download [**Hollowmere.gba**](https://github.com/PowerBeef/hollowmere/releases/download/v3.2.1/Hollowmere.gba) or extract the [3.2.1 ZIP](https://github.com/PowerBeef/hollowmere/releases/download/v3.2.1/Hollowmere-v3.2.1.zip). You can also [build it from source](#building).
2. Load the `.gba` file in [mGBA](https://mgba.io/) or another GBA emulator. Choose **New Game** to hear the crossing and begin the story.
3. To carry on from an older build, back up your **battery save** first. Pair its name with the new ROM or import the SRAM file in your emulator, then select **Continue**. Save states can depend on the exact ROM.

The game includes flashing lights, sudden sounds and a jump scare. The 3.2 build has been tested in emulators. Testing on a physical Game Boy Advance and in Delta on iOS is still open. [Report a problem](https://github.com/PowerBeef/hollowmere/issues).

| Button | Default controls |
|---|---|
| D-pad | Walk and turn |
| L / R | Step sideways |
| A | Open, take, read, light a hearth or hide |
| Hold B | Run |
| SELECT | Tap for the flashlight, hold for the map |
| START | Pause, check the objective, read the journal or change options |

**Alternate layout** assigns the flashlight to **B**, running to **R** and the map to **SELECT**. Hold **L** and press **Left** or **Right** to step sideways.

## The engine

Hollowmere draws its world in software on the Game Boy Advance. A raycaster draws the rooms at 240 columns across. Textured meshes give the furniture depth and let doors swing on their hinges. Each is painted with pictures of a detailed Blender model, and may have holes to look through. The renderer uses the rows hidden by the cinema bars for its depth buffer, lighting tables and projection work.

The cartridge mixes ten stereo voices. The music box, piano and harmonium can play live note sequences. Longer arrangements share a single voice, leaving room for the sounds that tell you where to go.

<details>
<summary>Look inside the cartridge and see the test results</summary>

| 3.2 measurement | Result |
|---|---|
| ROM size | 27,360,000 bytes of 32 MiB |
| Hardest scenes | 19.8 fps average over 35 of them, in mGBA and in NanoBoyAdvance |
| Close pursuit in the chapel | 19.0 fps in mGBA, 18.0 in NanoBoyAdvance |
| Around the house | 3,381 places sampled in mGBA, none below 19.4 fps, 81% at full detail |
| Sound bank | 89 waveforms, 14 seamless loops, 8 floor materials with 3 steps each |
| Art checks | 32 room positions, 236 prop checks, 39 door textures and 22 curtain placements |

The full view sweep checks for undrawn pixels in 20,280 positions at four detail levels. The harness also runs 61 regression checks and loads 43 damaged or unusual saves. The sound tests follow the mix from the title screen through a chase, check the direction of captions and verify silence after restarting on Mute. Every night a longer run plays each chapter at random.

The renderer aims for one frame every three refreshes, 19.9 a second, and lowers the detail of a dense view to keep to it. The [figures](game/tests/FIGURES.md) are measured again with every change. A checkpoint replay also reached the opening of the ending in SkyEmu and NanoBoyAdvance. The campaign harness uses developer positioning for some interactions.

[Architecture](docs/ENGINE.md) · [Harness and tools](docs/TOOLS.md) · [Test methods and limits](docs/v3.0.0/README.md#test-boundaries) · [Asset workflow](docs/atlas/README.md#editing-the-art) · [Engine limits](engine/src/limits.h)

</details>

### Building

You’ll need an ARM GCC toolchain, Python 3.13 and the [pinned dependencies](requirements.txt). The exported art is included. You can build the game without Blender.

```sh
# Debian or Ubuntu with Python 3.13, from the project root
sudo apt install gcc-arm-none-eabi libnewlib-arm-none-eabi python3-venv
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
make assets
make
```

This produces `hollowmere.gba`. `main` is ahead of the last release. To rebuild a release byte for byte, check out its tag first (`git checkout v3.2.1`), use the [documented toolchain versions](docs/TOOLS.md) and compare the result with `sha256sum -c game/release.sha256`.

<details>
<summary>Run the checks or regenerate the character art</summary>

Install `libmgba-dev` for the headless test harness. The quick pass samples every twelfth view. The full pass runs the complete sweep.

```sh
make test-rom harness
python3 engine/tools/check.py --quick
make check
```

To redraw the Night Sister, install [the optional dependencies](requirements-optional.txt) and run `python3 game/content/sister/make.py`. The character rig is posed in Python and rendered at four sizes.

</details>

### Build your own game

<img src="docs/v3.2.0/media/stills/minimal.png" align="right" width="32%" alt="The example game running on the 3.2 engine, with one closed door and a key to find">

Start with [the minimal game](examples/minimal). It has a room, a door and a key. Each game owns its content and implements nine hooks through [one engine header](engine/src/game_api.h).

```sh
make GAME=examples/minimal assets all
```

Open `build/minimal/minimal.gba` to try it. The [authoring guide](docs/MAKING_A_GAME.md) covers floor plans, models and scripts. The [full game](game) shows how the pieces fit together.

<br clear="all">

## Credits and license

Directed by [PowerBeef](https://github.com/PowerBeef). The original game and engine were designed, programmed and generated with Claude (Anthropic). The art includes a generated island illustration, Blender models and Cycles stills. The 3.0 music, sound design, game refinements and presentation were developed with OpenAI Codex. The test harnesses use [mGBA](https://mgba.io/) by endrift and contributors and [NanoBoyAdvance](https://codeberg.org/nba-emu/NanoBoyAdvance) by fleroviux and contributors, with the [Cult-of-GBA BIOS](https://github.com/Cult-of-GBA/BIOS).

The game, engine, tools, documentation and original media are available under the [MIT License](LICENSE). TeX Gyre Bonum ships under the [GUST Font License](game/assets/fonts/GUST-FONT-LICENSE.txt).

<p align="center"><a href="docs/v3.2.0/MEDIA.md">Capture notes</a> &nbsp; ◆ &nbsp; <a href="docs/releases/v3.2.0.md">3.2 notes</a> &nbsp; ◆ &nbsp; <a href="docs/releases/v3.2.1.md">3.2.1 notes</a> &nbsp; ◆ &nbsp; <a href="CHANGELOG.md">Changelog</a></p>
