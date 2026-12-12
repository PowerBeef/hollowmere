# Hollowmere 2.0 emulator preview

This is a playable four-chapter development build based on [v1.3.1](https://github.com/PowerBeef/hollowmere/commit/21f001af848b69b475e25680aadd61e9059a0f5a). The title shows **v2.0-dev**. The normal ROM has no developer command interface. The existing public release remains unchanged.

## Playing

Open the supplied preview ROM or build `hollowmere.gba`. Use an independent save directory and back up your original battery save. The cartridge still identifies itself as **HLWE**. Emulators can share saves across different filenames. Use battery saves to move between versions. Emulator save states can contain pointers and code from a different build.

For the chapel shortcut, unpack the matching ROM and 32 KiB SRAM file together. Use **Continue**. Import the .sav as a battery save if the emulator manages saves separately. Keep the light off and walk slowly toward the altar. The full campaign is available from New Game. Starting over requires confirmation and finishing an ending clears both checkpoint slots. Reduced motion dampens gameplay shake and wave effects. The game still contains flashes and a distorted close-up attack.

## Changes

- In the chapel the new six-segment arch frames stained glass behind the altar. Pew faces change with distance. The aisle carpet, glass, dark ramps, contact shadows and angle-dependent brass give the room depth. Ward beds and dining tables have less expensive distant models.
- Fixed masonry conservatively removes invisible props from consideration. The occlusion prepass and the final draw share a model selector. Doors and moving actors can change visibility. Both stay eligible.
- A visual light grid uses 4 KiB of EWRAM. It applies precomputed shadows in the chapel and wards and one clipped reflection in the wet cellar. The field data is 11,264 bytes. Creature sensing uses the original logical light. Cosmetic effects on the shared flat grid can affect ceilings.
- The existing rig generates 64 extra chase frames, raising the total to 424. Close pursuit uses sixteen directions, preserving the original eight animation phases and old frame IDs.
- The game now recognizes a saved praying Sister in Chapter IV. It checks current lantern reach, blocks captures through solid barriers, cancels stale light work on door changes and resolves delayed objectives against current story progress. It protects the previous slot during the first old-save migration.
- The boiler bypass, brief exposure grace and original diagonal movement remain intentional. New Game defaults to Cancel when a save exists. The motion preference persists in settings.

[All 51 plan items](work.tsv) have a disposition, including incomplete tests, measured fallbacks and proposed improvements left out. The heading-specific detail changes, additional fast code, shared floor and ceiling lighting, omitted extra floor and remaining motion costs are important qualifications.

## Measured results

Development ROM, mGBA 0.10.5, IRQs and governor active for motion runs. One LCD refresh represents 280,896 cycles. A late interval spans more than three refreshes. The target interval is 842,688 cycles, about 19.91 frames per second. The proposed 10% time reserve would leave about 758,419 cycles of work per frame.

| Test | v1.3.1 | Preview |
|---|---:|---:|
| Standard views held, late flips | 4 / 1,679 | 4 / 1,679 |
| Standard turning trials, late flips | 98 / 1,647 | 89 / 1,650 |
| 32 chapel views held, late flips | 644 / 2,346 | 493 / 2,395 |
| 32 chapel views from separate boots, late flips | 648 / 2,345 | 493 / 2,395 |
| Chapel aisle in comparison, fps | 17.07 | 17.12 |
| Pursuit in comparison, fps | 13.44 | 13.67 |
| Altar approach in comparison, fps | 15.18 | 15.12 |

See the [controlled takes](results/playback.csv), [flip intervals](results/cadence.csv), [chapel coordinates](results/poses.csv), [chapel intervals](results/chapel.csv) and [instrumented trace](results/trace.csv). The 14 static benchmarks average 19.8 fps. Eight held chapel views still miss most deadlines. Timing shifts of a few tenths in the movie are too small to establish a general performance gain. An independent instrumented chase missed 30 of 30 deadlines.

Fresh starts for each of the 32 views showed 11 angles missing most deadlines in [v1.3.1](results/independent-original.csv) and eight in the [preview](results/independent.csv). The eight views to prioritize are v02, v03 and v15–v20. The [32-pose profile study](results/chapel-detail.csv) and [standard profile study](results/detail.csv) measure frozen render stages separately from live timing. The camera is reset at full detail to verify repeatability. All 46 repeats matched. At the cheapest Q7 setting, v17, v18 and v20 still consumed 769,489, 766,275 and 746,508 core rendering cycles respectively before update, audio and other costs. Object work alone took 445,244, 438,796 and 423,241 cycles. The measurements point to prop drawing as the largest target in those three views.

Minimum observed main-stack space remaining was 844 bytes in the normal build and 272 bytes in the developer build. IRQ stack space remaining was 892 and 884 bytes respectively. These painted-stack measurements are workload-dependent. The normal ROM is 18,463,744 bytes with SHA-256 `912f6cf6e3afb3a9aec5c91d7269a53c1f1ad70cf5d12f3ed24662186909e2f6`.

## Building and checking

Run from the extracted source root on Linux with GNU Make 4.3 or newer, GCC for the host, gcc-arm-none-eabi 13.2.1, newlib, libmgba-dev, and Python 3.13. The measured build used Python 3.13.5 and the packages in requirements.txt. A clean generation can take time. Keep generated assets and the compiler cache out of version control.

```sh
python3 -m pip install -r requirements.txt
make -j4 assets all test-rom harness
sha256sum -c game/release.sha256
python3 engine/tools/check.py --quick --only limits,cache,audit,text,lz77,host,selftest,boot,playthrough,regress,sweep,fps,stack,saves
```

Drop `--quick` for full coverage. To parallelize the pixel checks separately, run `WORKERS=4 python3 game/tests/acceptance/sweep_parallel.py`. The utility creates a fresh output directory under SWEEP_OUT or the system temp folder. Each test places the camera, freezes the world, holds one of three profiles and compares two page fills. The [complete pass](results/coverage.csv) covered 20,280 poses and all three profiles exactly once, with zero unwritten pixels detected in 60,840 comparisons. It cannot by itself prove depth order or absence of clipping.

Run the additional acceptance checks with a fresh output path. Use the default Python interpreter settings so assertions remain active. The event-limit check builds an isolated test game in a temporary directory and copies the local asset cache.

```sh
set -e
tests=game/tests/acceptance
out=build/preview
mkdir -p "$out/legacy"
cp "$tests/fixtures/nave-1.3.1.sav" "$out/legacy/Nave.sav"
for t in compatibility boundaries paths_check test_audit budgets event_limits; do
    python3 "$tests/$t.py"
done
for t in migration title endings receivers telemetry cadence active_chapel independent hm_detail chapel; do
    python3 "$tests/$t.py" "$out/$t"
done
python3 "$tests/checkpoint.py" resume "$out/legacy"
```

For the culling check, build a second source tree with `make DEFS=-DALL_PROPS test-rom`. From the default tree run `python3 game/tests/acceptance/visibility_compare.py build/visibility /absolute/path/to/second/build/dev/hollowmere-dev.elf`. The packaged [comparison](results/visibility.csv) has 138 matching camera/profile pairs. The dedicated governor tests use an override held across frame boundaries because a one-time write can land during temporary prop detail changes.

For the movie, build v1.3.1 and the preview in separate directories. Run this preview's capture.py by absolute path from each checkout, passing output directories named old and new under the same parent. Run compare.sh with Bash from that parent. It needs FFmpeg, libx264, drawtext and DejaVu fonts. Run playback.py with arguments old and new to verify matched initial poses and write a CSV to stdout. The developer ROMs set up positions and actors, hide the HUD and record one frame per two LCD refreshes. Button timing then matches across both games. Time advances normally, with repeated rendered frames visible. The movie uses audio from the preview.

## Evidence and remaining limits

The mGBA campaign test uses developer commands to move between important interactions. The release cartridge also booted the v1.3.1 nave fixture with ordinary input and reached the ending. Synthetic copies with different note and death counters covered both epilogues, tested six centered death strings against the pixel font and verified that both checkpoint slots were erased. The interrupted-import tests model 221 byte boundaries with six cold boots. The event stress ROM filled eight threads and queued a ninth event. It resumed event ID 255 before and after item changes.

Two additional independently built cores played the normal ROM. Both used the replacement BIOS distributed with SkyEmu. These are visual smoke tests of the same chapter checkpoint. Neither the BIOS nor emulator binaries are included. The filmstrips contain an ending spoiler.

| Core | Source revision | Native frames |
|---|---|---|
| NanoBoyAdvance | `55b5cf0ae3d929582ac5bfd486558173502b8354` | [Playback](results/nanoboyadvance.png) |
| SkyEmu | `e339dc73ef72f2a941c2d75b288ef90c47ecbcbf` | [Playback](results/skyemu.png) |

With the battery save loaded before frame zero, hold A on frames 100–101 and 254–255. Hold Up on 638–821, L on 822–844, Up on 845–890 and A on 903–907. Leave all buttons released otherwise. Run through frame 1499. Other front ends or BIOS configurations may change the startup offset.

No original console, flash cartridge or physical display was tested. Hosted release automation has not run. A hardware release still needs the difficult aisle, close chase, audio, palette, save retention and scanline tests on a console. The first optimization target is the close actor and hidden surface work, followed by the slow held views. Recheck motion quality, object occlusion, stack margin and the entire regression suite after changes. An independent high-resolution floor mask and raised gallery remain outside the preview's timing budget.
