# Hollowmere 3.2 · Capture notes

The pictures, loops and trailer come from the 3.2.0 game in its mGBA harness, recorded by [capture.py](../capture.py). The release ROM is identified by [its checksum](../../game/release.sha256). To record them again, from the repository root (the loops and the trailer need `ffmpeg`):

```sh
make assets && make all test-rom harness
make GAME=examples/minimal assets all test-rom
python3 docs/capture.py build/media
```

The title screen is the release ROM's. Elsewhere the test build places Evie, cues the Night Sister and hides the text over the view. From there the game runs as it does for a player, and every picture is one it drew, with the detail it chose.

| Media | Treatment |
|---|---|
| [Trailer](media/trailer.mp4) | 68 seconds, 960 × 640 H.264 with the game's own stereo mix from each scene. The game image is enlarged four times without smoothing. The cuts, fades, chapter labels and closing title belong to the trailer. |
| [House tour](media/walk.gif) | A silent, shorter edit at half the frame rate. |
| [Door](media/door.gif) and [hearth](media/fire.gif) | One take each, every picture, with Options → Motion on Reduced. At the hearth Evie is kept from being noticed. |
| [Room stills](media/stills) | The 240 × 116 view enlarged four times. Menus, chapter cards and captions keep the whole 240 × 160 screen, enlarged three times. |
| [Furniture](media/pieces.png) | Not from the game: `python3 art/workshop/build.py --pairs` (needs `pip install bpy`). Above, the detailed models as Blender renders them. Below, the models of the cartridge by the engine's rules, in full light and before the palette. |
| [Character study](media/sister.png) | Six crops from the two loops. |
| [Cover](media/cover.png) | The 3.0 cover with its number changed. |

The music has not changed. Its excerpts, the listening edition and the interactive showcase are [those of 3.0](../v3.0.0/MEDIA.md).
