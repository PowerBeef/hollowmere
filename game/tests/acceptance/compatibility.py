# SPDX-License-Identifier: MIT
"""Check event order, waits, opcode operands and old text IDs against v1.3.1.
Only the placement guard and two same-width sound operands may change.
"""
from pathlib import Path
import hashlib
import re
import json

def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    data = Path(path).read_text()
    events = {name:bytes(map(int,values.split(','))) for name,values in
              re.findall(r'static const u8 (lv_\w+_ev_\w+)\[\] = \{([^}]*)\};',data)}
    order = re.findall(r'static const u8 \*const lv_\w+_events\[\] = \{([^}]*)\};',data)
    text = data.split('const char *const str_table[] = {\n')[1].split('\n};')[0].splitlines()
    return events,order,[x.strip().rstrip(',') for x in text]


def ledger(path,preview):
    events,order,strings = read(path)
    if preview:
        old = 'lv_l2_cellar_ev_fusebox'
        program = bytearray(events[old])
        if program[15:17] != bytes((39,0)): raise ValueError('unexpected transfer guard')
        program[15:17] = bytes((28,1))
        events[old] = bytes(program)
        # Vespers replaces the attic waltz and the spoken count replaces
        # generic whispers. No wait, branch, PC or event ID can move.
        for event, index, new, prior in [('start', 29, 3, 0), ('counting', 5, 57, 26)]:
            key = 'lv_l4_attic_ev_' + event
            program = bytearray(events[key])
            if program[index] != new:
                raise ValueError('unexpected chapel cue in ' + event)
            program[index] = prior
            events[key] = bytes(program)
    return {'scripts':{name:sha(b) for name,b in events.items()}, 'order':order,
            'strings':{str(i):sha(s.encode()) for i,s in enumerate(strings[:219]) if i not in (153,211)}}


if __name__=='__main__':
    expected = json.loads(Path(__file__).with_name('v1.3.1.json').read_text())
    actual = ledger('gen/assets.c',True)
    for k in expected:
        if expected[k]!=actual[k]:
            raise SystemExit('Compatibility change in '+k)
    _,_,texts = read('gen/assets.c')
    if 'Boiler room' not in texts[153] or 'lantern' not in texts[211]:
        raise SystemExit('Updated text lost its original meaning')
    print('55 scripts and 219 legacy text slots verified, including 2 revised clues, 2 audio operands and one two-byte transfer guard')
