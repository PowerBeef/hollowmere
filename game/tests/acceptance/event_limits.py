# SPDX-License-Identifier: MIT
"""Build a temporary stress cartridge from a copy of the source tree.
Tests the eight-thread limit, a deferred snapshot, event ID 255 and item flags.
No changes to the built campaign or its generated assets. Run from repo root.
"""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.abspath('engine/tools'))
import paths, harness, hm, savecheck

EXTRA = """
from manifest import LEVEL_EVENTS
THINGS[0].update(name='normal')
THINGS[1].update(name='concealed', hidden=True)
EVENTS['start'] = []
EVENTS['resume'] = []
while len(set(EVENTS).union(LEVEL_EVENTS)) < 252:
    EVENTS['padding' + str(len(EVENTS))] = []
EVENTS['burst'] = [('start', 'busy')] * 7 + [
    ('start', 'final'), ('checkpoint',), ('wait', 600)]
EVENTS['busy'] = [('wait', 80)]
EVENTS['final'] = [
    ('thing', 'normal', True), ('thing', 'normal', False),
    ('thing', 'concealed', False), ('thing', 'concealed', True),
    ('give', 'key', 1), ('checkpoint',), ('wait', 250)]
"""


def stress(root):
    for name in ('game', 'engine', 'build/cache'):
        shutil.copytree(name, root / name, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    shutil.copy2('Makefile', root)
    with (root / 'game/content/levels/l1_ground.py').open('a') as f:
        f.write('\n' + EXTRA)
    subprocess.run(['make', '-s', '-j2', 'all', 'test-rom'], cwd=root, check=True)
    work = root / 'scratch'
    save = work / 'stress.sav'
    dev = str(root / 'build/dev/hollowmere-dev.gba')
    release = str(root / 'hollowmere.gba')

    def trial(key, lines, rom=dev):
        elf = str(root / 'build/release/hollowmere.elf') if rom == release else None
        harness.run(lines, str(work), key, rom=rom, save=str(save), elf=elf)
        data = save.read_bytes()
        slots = [data[o:o+220] for o in (32, 288)]
        return [s for s in slots if s[:4] == b'3WLH' and savecheck.sealed(s) == s]

    # End emulation before a worker finishes. No partial snapshot may exist.
    burst = hm.boot() + hm.dismiss() + hm.start_event(253, 15)
    pending = ['expect8 {s_count} == 1', 'expect8 {s_savePending} == 1']
    for i in range(8):
        pending.append(f'expect8 {{s_th+{i*12+10}}} == 1')
    first = trial('pending', burst + pending)
    assert len(first) == 1, 'partial checkpoint replaced the original'
    save.unlink()
    checks = ['expect8 {g_things+10} == 2', 'expect8 {g_things+26} == 0', 'expect16 {g_state+12} == 2']
    both = trial('drained', burst + pending + ['run 360', 'expect8 {s_count} == 0',
        'expect8 {s_savePending} == 0'] + checks)
    assert len(both) == 2 and all(255 in s[168:176] for s in both)
    assert sorted(s[12] for s in both) == [0, 2]
    # Replay the intermediate checkpoint before the queued event ran.
    # Then reload the completed checkpoint, which stores a later PC.
    complete = save.read_bytes()
    previous = bytearray(complete)
    for start in (32, 288):
        if previous[start+12] == 2:
            previous[start:start+4] = bytes(4)
    save.write_bytes(previous)
    cold = hm.boot()[:4] + ['run 480'] + checks
    trial('restore_before', cold, release)
    save.write_bytes(complete)
    trial('restore_after', cold, release)
    print('Eight busy threads, delayed checkpoint, dispatch and resume of ID 255, both visibility changes passed')


with tempfile.TemporaryDirectory(prefix='hollowmere-events-') as temp:
    stress(Path(temp))
