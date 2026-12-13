# SPDX-License-Identifier: MIT
"""The Water Count. Live celesta, organ and felt piano parts, in GBA refreshes.
A bar of six eighths: three syllables, then a gap for the water's reply.
The same bars and clock drive the rendered chamber parts in sounds.py.
"""
TICK = 23
BAR = 6*TICK
CALL = (74, 77, 76)       # D F E
ANSWER = (75, 74, 69)     # Eb D A
# bass, upper voice, open fifth or suspension. The first eight bars
# return with a changed bass, then the floor drops out for the last call.
HARMONY = (
    (38,53,57), (34,50,57), (31,53,58), (33,52,55),
    (38,53,57), (41,52,57), (36,50,55), (33,49,55),
    (34,50,53), (36,52,55), (38,53,60), (29,53,57),
    (31,50,58), (27,50,55), (33,50,52), (33,49,55),
    (38,53,57), (36,52,57), (34,50,53), (31,53,58),
    (27,50,55), (33,49,55), (38,52,57), (38,50,57),
)


def part(rows, bars, tick=TICK):
    events = []
    for bar, offset, notes, velocity in rows:
        for j, note in enumerate(notes):
            if note:
                # The last tooth catches just behind the beat.
                t = (bar*6 + offset + j)*tick + (2 if j == 2 else 0)
                events.append((t, note, velocity - j*10))
    return sorted(events), bars*6*tick


def lullaby():
    return part([
        (0,0,CALL,234), (1,1,ANSWER,172), (2,0,(70,74,0,72),191),
        (3,2,(69,73),145), (4,0,CALL,225), (5,0,(81,0,79,77),192),
        (6,1,(76,72,74),174), (7,3,(73,),121),
        (8,0,(65,69,74),208), (9,1,(72,76,79),182),
        (10,0,(81,84,82),222), (11,2,(81,77),172),
        (12,0,(79,0,77,74),203), (13,1,(75,70,67),170),
        (14,0,(69,74,76),177), (15,2,(73,),154),
        (16,0,CALL,185), (17,1,(76,72,69),156), (18,0,(70,69,65),152),
        (20,0,ANSWER,186), (21,1,(73,69),149), (22,0,(74,),154),
    ], 24)


def fragment():
    return part([(0,0,CALL,239),(1,1,ANSWER,184),(2,0,CALL,212),
                 (3,2,(69,73),155),(4,0,(74,),197)], 6)


def vespers():
    # The attic has space for a low answer between Sister Hollis's counts.
    return part([(0,3,(62,),173),(2,2,(65,64),172),(4,4,(63,),141),
                 (6,0,(62,0,57),138),(9,0,(58,),153),(11,2,(57,),125)], 14, 34)


def ending():
    return part([(0,0,(62,65,64),233),(0,0,(50,),154),(1,1,(60,57),167),
                 (2,0,(65,69,72),198),(2,0,(46,),144),(3,2,(70,69),149),
                 (4,0,(67,70,74),187),(4,0,(43,),144),(5,0,(76,0,73),158),
                 (6,0,CALL,191),(6,0,(50,),144),(7,2,(69,65),138),
                 (8,0,(62,66,69),162),(9,0,(74,),125)], 11, 31)


SEQUENCES = dict(lullaby=lullaby, fragment=fragment, ending=ending, vespers=vespers)
