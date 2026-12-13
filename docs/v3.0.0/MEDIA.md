# The Water Count · Capture notes

Open [index.html](index.html) from an extracted source tree. Keep its [media folder](media) beside it. The page works from disk with no server, remote fonts or streaming service. Its only external links lead to the project and public releases. The [project README](../../README.md) also links directly to the MP4 and each MP3 for viewers that filter embedded players.

To make a single file with the same controls, run the following from the repository root. The packer uses the Python standard library, embeds the page’s local resources and refuses to overwrite an existing file.

```sh
python3 docs/v3.0.0/pack.py build/Hollowmere-3.0-Showcase.html
```

## The picture

These captures come from the 3.0.0 game and its mGBA harness. The reference retail build is identified by [the ROM checksum](../../game/release.sha256). The minimal room is the [example game](../../examples/minimal) built with the same engine.

The trailer begins on the retail title screen. In the playable scenes, the test build placed Evie at chosen locations and cued game events, including the pursuit. The footage shows the running renderer with the HUD hidden. The cuts, fades, chapter labels and closing title belong to the trailer. It is a montage, so timings between rooms do not represent a continuous playthrough.

| Media | Treatment |
|---|---|
| [Trailer](media/trailer.mp4) | 65 seconds, 960 × 640 H.264 with the stereo mix from the scenes. The game image is enlarged four times with nearest-neighbour sampling. |
| [House tour](media/walk.gif) | A silent, shorter edit from the hall to the chapel. |
| [Door](media/door.gif) and [hearth](media/fire.gif) | Staged encounters on the ground floor and in the upstairs ward. The door shot uses reduced motion. |
| [Room stills](media/stills) | The 240 × 116 play area enlarged by an integer factor. Menus, chapter cards, captions and the trailer poster retain the full 240 × 160 composition. |
| [Cover](media/cover.png), [score](media/score.png) and [character study](media/sister.png) | Editorial artwork using the [island painting](../../game/assets/atelier/island.png), a waveform from the opening piece and six frames from the encounters. |

The trailer includes optional English sound captions in the browser’s video controls and a written description below it. The chapter selector changes the view without starting audio. Press the track button under a room to hear its piece. The browser page respects the reduced motion preference and includes an explicit switch for the Sister’s two loops.

## The sound

To record the arrangements, follow the [listening edition instructions](README.md#listening-edition). The recordings use the GBA mixer. The first track captures the title screen. Tracks two through nine cue the mixer while the game is stationary, so the previews can stand alone without player movement or random events. The [full listening edition](media/Hollowmere-The-Water-Count.m4a) runs 8 minutes 21 seconds. The M4A has a chapter marker for each track. Only the following excerpts are embedded.

| Track | Start in recording | Length |
|---|---:|---:|
| [The Water Count](media/sound/01.mp3) | 0:00 | 0:18 |
| [The Crossing](media/sound/02.mp3) | 0:02 | 0:18 |
| [The House](media/sound/03.mp3) | 0:04 | 0:18 |
| [Beneath](media/sound/04.mp3) | 0:07 | 0:18 |
| [The Empty Cot](media/sound/05.mp3) | 0:00 | 0:18 |
| [Rounds](media/sound/06.mp3) | 0:00 | 0:16 |
| [Vespers](media/sound/07.mp3) | 0:08 | 0:18 |
| [The Little Bell](media/sound/08.mp3) | 0:02 | 0:18 |
| [West](media/sound/09.mp3) | 0:07 | 0:18 |

The excerpts have a short fade at each end and a level adjustment before stereo MP3 encoding at 160 kbps. The cartridge needs none of the files in this folder.
