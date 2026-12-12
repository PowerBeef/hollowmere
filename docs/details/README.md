# Hollowmere 2.1.1 · Object, window and wall corrections

![The hall clock and the drawing room window before and after the fix](compare.png)

These are mGBA captures from matching camera positions. The comparison displays the active rows of the GBA screen at twice their original size using nearest-neighbour scaling. The top row includes the game's Examine prompt. The second row hides the HUD.

![The same corridor before and after the wall finish correction](corridor.png)

The left view shows the blue-green band across the door and wallpaper in a preview build. The right view shows the release at the same angle. The gallery in the main README compares 1.3.1 with 2.1.1.

## What changed

- **Corridor.** The striped wallpaper gets its colour before the wooden rail and panelling are drawn. The wall finish goes underneath the frame, door, curtains and artwork. The door keeps the same colour when it opens.
- **Cellar.** A close doorway can place its lintel above the screen. The renderer now clamps the first writable row before combining the limits from successive openings. A regression test checks all 240 column limits and the background palette at four angles and three detail settings.

- **Hall clock.** The dial previously occupied part of a texture spread over the tall trunk. The hood now measures 88 × 88 in the model's 1/256-tile units. A separate wood and glass panel encloses the pendulum. Both the hall and study clocks show the story time of 2:10. A plain oak recess hides the diamond inlay that used to peek past the hood.
- **Curtains.** One build-time pass draws the window recess, frame, lake, glass, dividers, sill, velvet, tiebacks and rod in that order. Cloth masks keep the ward dado and attic board joints behind the fabric. Blue cloth cannot inherit the moonlight palette codes even when a smaller texture combines glass and velvet. Chapel stained glass uses its own material path.
- **Other surfaces.** The piano has separate cabinet, key and front edge textures. The cellar bottle ends account for the dimensions of the wine rack. The altar linen and embroidered front use separate textures.
- **Blender.** [House.blend](../../art/House.blend) has 181 packed images and two extra cameras named Hall clock and Drawing room window. The house is an inspection model. The cartridge takes its furniture and material definitions from [the game content](../../game/content). See the [authoring instructions](../atlas/README.md#editing-the-art) to regenerate the scene.

The normal cartridge is 18,868,736 bytes. The [SHA-256 digest](../../game/release.sha256) belongs to the normal build. The save format and cartridge code HLWE are unchanged. Back up the battery save before switching builds.

## How the art was checked

| Test | Observed result |
|---|---|
| [Mesh and material checks](materials.txt) | 1,009 faces across 72 model definitions, 22 curtained openings with 11 finishes and 39 closed-door textures, all four texture sizes |
| Dial at the closest test point | The illuminated area grew from 15 × 48 to 55 × 55 pixels at full detail. In the nine distance and quality combinations, the two diameters differed by at most two pixels. |
| [Object visibility](objects.csv) | Each of 185 placed meshes and 51 item or decoration sprites contributed at least 14 pixels in its own test view. All 236 frames were identical on restoration. One additional placement is a logic marker with no mesh. |
| Placement | All 29 raised items resolved to a support. The architectural bounds check covered 30 fixtures and 14 mesh variants, including the chapel arch. |
| Matched views | The original and updated games reported identical starting positions and headings for 236 object views and 36 detail views. |
| Pixel coverage | The release check covers 20,280 fixed views across the four chapters at three detail levels. Publication requires all 60,840 comparisons to pass. |

For visibility, the test cartridge fixes the simulation frame and requests full detail. It draws a scene with one object visible, hides just that object and draws again, then restores it. The linen room and maid's room tests use the action button to open a door before the simulation freezes. A pixel change identifies a visible contribution. A second check fills the two video pages with different colours before identical draws and looks for pixels that still depend on those colours. These tests cover selected views. They cannot establish correct occlusion at every possible angle.

## Emulator results

mGBA 0.10.5 passed 13 core checks, including the developer-assisted campaign, 48 regression tests and 43 save cases. The controls-only replay and the action press on every refresh from 275 through 281 passed. The Sister entered her prayer state on refresh 277. The other compatibility checks covered 55 scripts and 219 legacy text slots. A 1.3.1 nave save reached the ending with the normal cartridge in mGBA, NanoBoyAdvance and SkyEmu. The two secondary cores used the SkyEmu replacement BIOS. These runs covered the checkpoint only on those two cores. These local results cover emulator testing only.

The [14 standard views](fps.txt) averaged 19.9 fps. In the earlier 2.1.1 preview, [seven moving comparisons](movie.csv) ranged from 18.33 to 19.91 fps. The [32 separate chapel runs](independent.csv) at [these poses](poses.csv) recorded 695 late intervals out of 2,330 against a three-refresh target. The [close pursuit](trace.csv) still ran at about 13.0 fps, with 29 flips across 133 refreshes. The normal build retained 32,928 bytes of external work RAM and measured stack margins of 828 bytes on the main stack and 892 on the interrupt stack. The developer build had 256 bytes of main stack margin.

## Reproduce

Run from a configured checkout, as described in [the build instructions](../../README.md). Use the pinned toolchain for the digest check.

```sh
make -j4 assets all test-rom harness
sha256sum -c game/release.sha256
python3 game/tests/acceptance/architecture.py
python3 game/tests/acceptance/materials.py build/check/materials
python3 game/tests/acceptance/prop_pixels.py build/check/objects
python3 game/tests/acceptance/details.py build/check/views --all
WORKERS=4 python3 game/tests/acceptance/sweep_parallel.py
python3 engine/tools/check.py build/check --only limits,cache,audit,text,lz77,host,selftest,boot,playthrough,regress,fps,stack,saves
```

For the film, run the 2.1.1 copy of `game/tests/acceptance/rooms.py` by absolute path from each built checkout. Give it the absolute output directory and the argument `details`. Name the directories `old` and `new` in the same parent. From that parent use `python3 /path/to/room_rates.py old new details` and `bash /path/to/compare21.sh comparison.mp4 details`. The harness positions the player, dismisses the pursuer and hides the HUD. It records every second display refresh during scripted controls. The comparison uses game audio from the new build.
