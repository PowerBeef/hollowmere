# SPDX-License-Identifier: MIT
"""Fresh-emulator check of governor history for the 32 chapel views.
Run from a built checkout. Pass a new output directory as the only argument.
"""
import csv
from concurrent.futures import ThreadPoolExecutor
from chapel import k

h = k.h


def measure(camera):
    level, name, x, y, angle = camera
    script = h.boot() + h.dismiss() + h.load_level(level) + ['run 320'] + h.dismiss() + ['run 60']
    script += h.teleport(x, y, angle, settle=24) + h.dismiss() + ['run 180', 'echo run']
    script += ['run 1', 'peek32 {g_lastFlip}', 'peek8 {g_quality}', 'peek8 {g_state+4}',
               'peek8 {g_gameSignal}', 'peek8 {g_cr}', 'peek32 {g_debugCmd}'] * 241
    script += k.io('end')
    records = dict(h.run(script, str(k.raw), name).sections())
    k.check(level, x, y, angle, records['end'][8:])
    data = records['run']
    assert len(data) == 241 * 6
    intervals = []
    for i in range(6, len(data), 6):
        assert data[i+2:i+6] == [3, 0, 0, 0], name
        if data[i] != data[i-6]:
            intervals.append(data[i] - data[i-6])
    assert intervals and min(intervals) >= 3
    late = sum(t > 3 for t in intervals)
    return name, len(intervals), late, sum(intervals), max(intervals), round(16777216/280896 * len(intervals)/sum(intervals), 3)


h.symbols()
with ThreadPoolExecutor(2) as pool:
    rows = list(pool.map(measure, k.VIEWS))
with (k.out / 'independent.csv').open('w') as f:
    writer = csv.writer(f, lineterminator='\n')
    writer.writerow(['view', 'frames', 'late', 'refreshes', 'max', 'fps'])
    writer.writerows(rows)
print(sum(r[2] for r in rows), 'late of', sum(r[1] for r in rows), 'completed intervals')
print('Missed most deadlines', [r[0] for r in rows if r[2] > r[1]/2])
