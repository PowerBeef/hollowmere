# Hollowmere 2.1 · Environment preview

These captures and measurements describe 2.1. See the [2.1.1 update](../details/README.md) for the current cartridge and inspection model.

Use New Game for the full story. For an inspection in Chapter IV, put the supplied chapel ROM and its matching 32 KiB SRAM save in a separate directory and select Continue. The cartridge code is still **HLWE**. Back up existing saves. Import the battery save if needed and avoid carrying emulator states between builds. The chapel shortcut starts near the ending. The game contains flashes and a jump scare.

## The east window

| 2.0 | 2.1 |
|---|---|
| ![Beam intersecting the window](original.png) | ![Beam meeting the new stone support](glass.png) |

Both sides in 2.1

![East wall](east.png) ![Opposite support](west.png)

The old rib ended inside the window at y = 2.9. The rebuilt rib spans the nave at y = 3.34. Its two supports occupy y = 809–866 on the 1/256 tile grid. The stained-glass opening ends at 768. The nearest support clears the opening by 41 units. Moving the west portrait one bay keeps the other support clear. Both mesh resolutions pass the same check, and a negative control deliberately puts the rib back at the old location.

Thirty fixtures and architectural pieces use fourteen Blender meshes including six distance variants. The checks cover all placements against surrounding furniture and wall openings, in addition to the usual level audit. The cellar vaults clear the door frames, the boiler lamp clears the flue, the curtain rails sit outside the iron beds and the attic braces clear the wardrobe. The hall wall regression now takes two shots, first verifying the opal light, then hiding only that fixture and testing the entire original strip of wall behind it.

Twenty-nine raised items reference a specific prop surface. The compiler transforms each item back into local mesh coordinates, requires a unique upward face at the intended height, and stores a one-based support index. The renderer keeps the sprite in front of that surface. The save format and pickup order are unchanged. The existing light grid still determines creature perception.

## A tour of the house

| Chapter art | In the game |
|---|---|
| ![Chapter I](plate0.png) | ![Hall](hall.png) |
| ![Chapter II](plate1.png) | ![Generator](works.png) |
| ![Chapter III](plate2.png) | ![Ward](ward.png) |
| ![Chapter IV](plate3.png) | ![Nave](nave.png) |

The title uses a generated view of the island, the existing embedded typeface, rain sprites, lightning and a separately animated window. Four Blender Cycles renders become 240 × 160 indexed plates with chapter text from the game. Chapter transitions clear all hardware sprites to prevent old prompts and subtitles carrying over. Surface treatments add the shoreline, damp masonry, wood grain, aged brass, bedside curtains, upholstery and gold trim. Warm fixture and cold glass materials use indices 226–233 as inputs to the existing light tables. The chapel retains 234–239 for stained glass. The game keeps its letterboxed 3D viewport.

## Editing the art

All source paths below are relative to the checkout. Blender 4.3.2 was used. A normal build uses the exported assets in `game/assets/atelier`.

| File | Purpose |
|---|---|
| [House.blend](../../art/House.blend) | Open roofs and fixed furniture on all four floors, 176 packed texture maps in 2.1 and 181 in 2.1.1. Use the East glass or Nave camera, or toggle the Pickup anchors collection and overlays. |
| [Hollowmere.blend](../../art/Hollowmere.blend) | Local-space near and distant meshes with materials, UV coordinates, face flags and distance settings. |
| [Relics.blend](../../art/Relics.blend) | Four still lifes and cameras named Chapter 1 through Chapter 4. |

The house is a one-way inspection model. Its walls use the authored openings and both surface finishes. The floor plans are separated for inspection. Moving doors, actors, in-game lighting and ceiling surfaces are omitted, pickups are markers and runtime texture overrides use a neutral placeholder. Make placement changes in `game/content/levels` and regenerate the house. Editing the survey alone does not change the ROM.

```sh
python3 art/layout.py build/layout
blender -b --factory-startup --python-exit-code 1 --python art/house.py -- build/layout
```

For cartridge geometry, edit in mesh space, retain the face attribute `gba_flags`, the UV layer and material names, then save and export. Model origins are the placement pivots. Scene positions are display offsets. Keep vertical wall faces in bottom-left, bottom-right, top-right, top-left order. South maps to negative Blender Y.

```sh
blender -b art/Hollowmere.blend --python-exit-code 1 --python art/export.py
make -j4 assets all test-rom harness
python3 game/tests/acceptance/architecture.py
python3 game/tests/acceptance/plates.py build/plates
```

The following optional authoring commands regenerate the source scenes and overwrite edits. Preserve any manual work first. Cycles renders may vary between computers. The checked-in exports are the reference inputs.

```sh
blender -b --factory-startup --python-exit-code 1 --python art/atelier.py
blender -b --factory-startup -t 4 --python-exit-code 1 --python art/relics.py
```

## Emulator results

The normal cartridge has 18,726,400 bytes. The 13 core checks passed, including all 43 save cases. Separate compatibility checks verified 55 scripts and 219 legacy text slots. mGBA 0.10.5 ran the campaign test with developer-assisted positioning, 47 regression tests and a cold boot of an unmodified 1.3.1 checkpoint with ordinary controls. SkyEmu and NanoBoyAdvance also reached the ending from that checkpoint using the normal ROM. The latter two used the replacement BIOS distributed with SkyEmu. These are limited checkpoint tests. No original console, physical cartridge or hosted release pipeline was tested.

- The [14 standard views](fps.txt) averaged 19.9 fps. The slowest was 19.6. The normal build had 32,944 bytes of EWRAM reserve and at least 844 bytes of main stack and 892 bytes of IRQ stack left on measured paths. The developer main stack had only 272 bytes left.
- In [32 independently booted chapel views](independent.csv), 699 of 2,327 completed intervals took more than three refreshes. Eleven angles missed most deadlines, up from eight in 2.0. See the [camera coordinates](poses.csv). The hardest held angles ran at roughly 14.9 fps.
- The [live chapel trace](trace.csv) measured 57 completed intervals in 205 refreshes walking the aisle, 23 in 70 strafing, 52 in 164 turning and 30 in 137 during a close chase. Those translate to about 16.6, 19.6, 18.9 and 13.1 fps. The most useful remaining performance work is reducing close-up prop and actor costs.
- Before the chapter HUD fix, the pixel sweep covered all 3,888 Chapter IV cameras and every twelfth camera in Chapters I–III at three settings. All 15,765 comparisons passed. A repeat on the final build sampled every twelfth view of all chapters, with no uncovered pixels in 5,073 comparisons. A pixel coverage test detects unwritten pixels. The independent geometry tests and camera checks cover placement.
- The Chapter III ordinary-input replay was retimed to walk down the middle of the corridor. The test verifies the actual route and both save headers. The action test now exercises the refresh before the Sister appears, the first prayer frame and a later frame. A separate transition check reads all 128 hardware sprite slots on all four cards.

Recreate the focused sweep from a built checkout with `FOCUS_CHAPEL=1 WORKERS=5 python3 game/tests/acceptance/sweep_parallel.py`. Omit the first variable to run every view on every level. See [the earlier preview](../preview/README.md) for additional test commands.

For the comparison film, run the 2.1 version of `game/tests/acceptance/rooms.py` by absolute path from each built checkout. Pass the output folder followed by `film`. Call the folders `old` and `new` and run `compare21.sh` from their parent with Bash, FFmpeg, libx264 and DejaVu fonts. The comparison uses thirteen matching initial poses and scripted controls with the HUD hidden and enemy dismissed. Each side records every other display refresh, including repeated frames. Audio comes from 2.1. The east glass close-up begins around 30 seconds. Run `python3 game/tests/acceptance/room_rates.py old new` from the capture directory using the absolute path to the script to verify the [matched camera coordinates and rates](movie.csv).
