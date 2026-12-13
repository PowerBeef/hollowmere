# The Water Count

**Hollowmere 3.0 · Design review and cartridge verification**

> Last night, when I counted, the water counted back.
>
> *Sister Hollis’s Diary*

Hollis counts her patients down into the water. Evie is trying to bring one of them back. That exchange gives the game its musical form. The box calls with D, F, E. The answer begins a semitone above the first D and descends through E♭, D, A. In a six-beat bar, three beats belong to one voice and three are left for the other. The last tooth of the box catches two refreshes late.

The visual starting point is the house in 2.1.1. Oak and brass belong to the family, iron and enamel to the clinic, blue glass and cold light to the water. The same building has to read as all three. The room layouts, clues, paintings, clock proportions, curtain overlaps and chapel ribs stay in place. The new work concentrates on what the player notices while moving, listening, reading and hiding.

## Walking the four chapters

| Place | Problem found | Decision and player check |
|---|---|---|
| I · The House | The ground floor shared the ward ambience. The key could leave the musical clue ringing. | Put rain, lake wash, wood and low strings downstairs. Turn in the corridor to locate the box. Reading the ledger sets off two strikes. Taking the key releases the box. |
| II · Beneath | The generator had a start, but the room could sound unpowered again. A tune here would contradict the opening line. | Replace the melody with bending pipe resonances. The running motor stays at the generator and rebuilds from the power flag. Walk toward the lift and listen to it recede. |
| III · The Wards | A repeating high melody competed with the nursery clue. Carpet and staff passages sounded alike. | Leave space for the real box. Reverse the piano’s attack in the room tone. Cross from carpet to boards and collect the nursery key. The guiding phrase lets go. |
| IV · The Chapel | The directions promised counting. The source was a generic whisper, over a return of the title tune. | Give the altar its own three-part vocal sound and a sparse harmonium. Crossing the nave cuts the guide and leaves the room quieter. Taking the lantern clears the room before the scream and bell. |

## What can the player trust?

**Direction.** Only an active positional voice can create a sound caption. The caption checks the source’s actual gain, age and angle. Wet footsteps have priority. A queued objective takes precedence, and dialogue and prompts keep separate lines. A caption can briefly outlive its source to give the player time to read it. No marker points through the map to a silent enemy. The count is synthesized from air, pitches and vowel resonances. The caption supplies the literal words.

| A source to Evie’s left | Persistent options |
|---|---|
| ![Left music box caption](cue.png) | ![Sound cues set to captions in Options](options.png) |

**Pursuit.** The score follows the Sister’s actual chase state. The room ducks, the pulse rises and the pulse cools over several seconds when she loses the player. Reacquiring the player during the tail brings the same phrase back up in time. Losing a mixer voice no longer leaves her permanently breathless. The lantern cut takes precedence over that recovery.

**Footing.** The same half-cell material bits drive both the floor renderer and the player’s steps. Boards, parquet, stone, tile, concrete, shallow water, carpet and the choir floor have three variants apiece. The Sister has her own wet steps. The new sounds preserve the running noise rule and the existing random draw per footfall.

**Reading.** The introduction lays out whole words before revealing letters. Chapter cards have separate musical entries. Pause gives Evie an objective from the first instant and the journal shares its border and ornaments. The book, the title return and the credits release their own sounds. The old lowest volume still produced a signal. The new mute yields silence with captions available.

**Resolution.** The piano holds the ordinary ending. The extra memory in the complete ending gets the three-note figure alone. The credits carry its answer. No change to the route or to the notes needed for either ending.

## Inside the cartridge

The original 51 slots have new waveforms. Another 38 bring the bank to 89. All 14 loops join at matching endpoint samples. The bank checks include a hash comparison of every linked waveform and a walk across all eight floor materials. The music box, piano and harmonium play live from note sequences. Long parts combine instruments and room response during the asset build so a whole ensemble occupies one of ten mixer voices. No external music files are required. The mixer emits 224 stereo samples per refresh at approximately 13.38 kHz.

| File | Purpose |
|---|---|
| [music.py](../../game/content/music.py) | Call, reply, harmony, rhythmic clock and four live sequences |
| [sounds.py](../../game/content/sounds.py) | Instruments, impulses, material impacts, voice synthesis, room arrangements and loops |
| [soundscape.c](../../game/src/soundscape.c) | World position, story flags, pursuit, footsteps and captions |
| [soundscape.py](../../game/tests/acceptance/soundscape.py) | Linked sample data, live mixer decisions, caption performance and cold-boot mute |

When several game ticks fit in a draw, the last listener position is the one the mixer needs. The mixer divides only at a sample boundary. The HUD skips the empty words on either side of a short caption while retaining its one-pixel outline. These changes keep the original chase update limit of 100,000 cycles. In the delayed-start test that motivated the HUD change, the peak fell from 100,493 to 93,925. The worst across four caption timings was 98,032.

## Listening edition

From a checkout with the toolchain installed, build the game and capture the arrangements.

```sh
make assets
make all test-rom harness
python3 game/tests/acceptance/soundscape.py build/listening-check
python3 game/tests/acceptance/score.py build/score
```

The title runs normally. For the other pieces the recorder uses the Options screen as a quiet space and cues the cartridge mixer directly. The recordings isolate the arrangements from random events and movement. In play, the lengths, direction, volume and order depend on the player.

| Track | Piece | Listen for |
|---|---|---|
| 01 | The Water Count | The box against the storm. The full title cycle lasts 24 bars. |
| 02 | The Crossing | Bowed notes rise out of the lake wash. |
| 03 | The House | The box on one side, two strikes on the other. |
| 04 | Beneath | The pipes hold the notes the piano has left behind. |
| 05 | The Empty Cot | Piano tails swell toward the box. |
| 06 | Rounds | The short pulse heard only in a pursuit. |
| 07 | Vespers | An answer from the altar, with room for the counting. |
| 08 | The Little Bell | The two ending cues, together for this recording. |
| 09 | West | The opening figure, now carried by piano and strings. |

## Test boundaries

The campaign test uses developer positioning to reach interactions in all four chapters. The early stair test uses ordinary buttons on the retail ROM after a game-generated save. The chapel fixture boots from a 1.3.1 battery save. The common route reaches the lantern and the opening of the ending in mGBA, SkyEmu and NanoBoyAdvance. The latter two used the replacement BIOS distributed with SkyEmu and the revisions in the [earlier replay notes](../preview/README.md#evidence-and-remaining-limits). [View the replay frames, including an ending spoiler](replay.png).

The script comparison checks all 55 scripts and 219 legacy text positions. It checks the two changed chapter IV cue operands at their exact offsets. The earlier transfer guard and two revised clues remain accounted for. Sound captions share an unused settings bit. Save migration checks cover 221 interrupted-write boundaries and six cold boots.

The visual review included 32 room positions, 236 prop checks, the 39 door textures and 22 curtain placements. The coverage test looks for pixels the renderer leaves unwritten. It cannot judge the composition or whether a clue is easy to understand.

This build uses 26,638,080 bytes of the 32 MiB cartridge budget. The retail build has 33,504 bytes of external RAM in reserve. The standard 14 views averaged 19.8 fps. The close chapel pursuit averaged 13.8 fps over 31 displayed frames and 134 refreshes. Frame pacing there and the intelligibility of the synthesized count on small speakers are the first things to judge on a new device. Physical GBA hardware and the iOS Delta app have not been tested for this build.
