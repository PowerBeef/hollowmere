# Figures

Written by `python3 engine/tools/figures.py build/figures --record`: do not edit it by hand. `check.py` measures the first two tables again and fails when a figure has moved further than the last column allows. Every speed is an emulator's: nothing here has been run on a console.

## The build

| | | May move by |
|---|---|---|
| The cartridge | 27.4 MB | 0.3 |
| Wall textures, each in seven layouts | 10.1 MB in 133 pieces | 0.3 |
| Sounds | 9.5 MB in 89 pieces | 0.3 |
| Sprites: the enemy's frames at four sizes, items | 5.1 MB in 1,738 pieces | 0.3 |
| Textures of the models | 3.5 MB in 212 pieces | 0.3 |
| Fast RAM left for the stack | 1,876 bytes | 100 |
| ... the deepest use seen of it, in random play of every level | 1,052 bytes | 100 |

## The hardest scenes

The benchmark views, the slowest places, walks, turns and the pursuits (`views.py`), with the detail governor on. 19.9 fps is the most: three refreshes a frame.

| | mGBA 0.10.2 | NanoBoyAdvance 55b5cf0a | May move by |
|---|---|---|---|
| Mean of 35 scenes | 19.8 fps | 19.8 fps | 0.2 |
| The slowest, `chase-chapel` | 19.0 fps | 18.2 fps | 0.4 |
| Scenes under 19.5 fps | 3 | 1 | 1 |
| Frames on time (three refreshes) | 99% | 99% | 1.5 |
| Mean detail level (0 is full, 6 the lowest) | 3.6 | 3.9 | 0.3 |

## Over the whole house

Measured in mGBA 0.10.2 on 28 December 2026, on the release ROM `2a523e8a`, by `figures.py --house`; not measured again by the checks.

| | |
|---|---|
| Places and headings, standing still for two seconds each | 3,381 |
| Under 19.5 fps | 28 |
| The slowest | 19.4 fps |
| At full detail | 78% |
| At the half-width levels, 5 and 6 | 107 and 6 |
