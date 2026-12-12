# SPDX-License-Identifier: MIT
"""Exercise both epilogues on the normal cartridge with synthetic save variants.
Only the note and death counters and corresponding checksum change before boot.
Compare the final two centered stat lines against the game's own font.
"""
import os
from pathlib import Path
import sys

from PIL import Image

sys.path.insert(0, os.path.abspath('engine/tools'))
import paths, harness, hm, font, savecheck

dest = Path(sys.argv[1]).resolve()
dest.mkdir(parents=True, exist_ok=True)
base = Path(__file__).with_name('fixtures').joinpath('nave-1.3.1.sav').read_bytes()
glyphs = font.glyph_table()


def check_line(image, y, text):
    width = sum(glyphs[c][0] + 1 for c in text) - 1
    x = 120 - width // 2
    expected = set()
    for c in text:
        w, rows = glyphs[c]
        for j, row in enumerate(rows):
            expected.update((x + i, y + j) for i in range(w) if row & (1 << i))
        x += w + 1
    bg = image.getpixel((0, 0))
    actual = {(i, j) for i in range(240) for j in range(y, y + 9) if image.getpixel((i, j)) != bg}
    assert expected == actual, (text, len(expected ^ actual), 'mismatched pixels')


def finish(deaths, notes):
    trial = dest / f'deaths-{deaths}.sav'
    data = bytearray(base)
    for offset in (32, 288):
        slot = data[offset:offset + 220]
        slot = savecheck.poke(slot, 'deaths', 'H', deaths)
        slot = savecheck.poke(slot, 'notesFound', 'I', (1 << notes) - 1)
        data[offset:offset + 220] = slot
    trial.write_bytes(data)
    lines = hm.boot()[:4] + ['run 380', 'expect8 {g_state+4} == 3',
        f'expect16 {{g_state+22}} == {deaths}', f'expect32 {{g_state+8}} == {(1 << notes) - 1}',
        'hold UP', 'run 184', 'hold L', 'run 23', 'hold UP', 'run 46', 'hold -', 'run 12',
        'tap A', 'run 185', 'expect8 {g_gameSignal} == 3']
    for page in range(3 + int(notes == 12)):
        lines += ['tap A 6', 'run 40', f'shot {dest}/page-{deaths}-{page}.ppm', 'tap A 6', 'run 86']
    lines += ['run 455', 'tap START 6', 'run 32', f'shot {dest}/stats-{deaths}.ppm']
    harness.run(lines, str(dest), f'end-{deaths}', rom=paths.RELEASE_ROM, save=str(trial))
    with Image.open(dest / f'stats-{deaths}.ppm') as image:
        check_line(image, 70, f'Notes found: {notes}/12')
        check_line(image, 84, f'Deaths: {deaths}')
    saved = trial.read_bytes()
    assert saved[32:36] == saved[288:292] == bytes(4), 'save should be cleared after reaching the ending'
    print(f'{notes} notes, {deaths} deaths, final statistics match and both save slots cleared', flush=True)


for i, deaths in enumerate([0, 9, 99, 999, 1000, 65535]):
    finish(deaths, [0, 12, 9, 12, 11, 12][i])
