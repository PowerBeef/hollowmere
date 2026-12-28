# SPDX-License-Identifier: MIT
"""Hollowmere's benchmark views: (level, name, x, y, degrees). bench.py,
fps.py, stackcheck.py and abshot.py measure and photograph the game from
these spots. pace.py adds the slow places and the moving scenes below."""
import hm

VIEWS = [
    (0, 'hall', 6.30, 10.20, 285), (0, 'stairs', 5.6, 8.9, 10), (0, 'drawing', 3.60, 5.30, 140),
    (0, 'dining', 9.40, 9.60, 320), (0, 'library', 3.60, 3.60, 225), (0, 'kitchen', 7.6, 3.4, 300),
    (0, 'corridor', 0.5, 4.5, 0),
    (1, 'passage', 7.5, 2.6, 90), (1, 'generator', 9.5, 8.6, 320),
    (2, 'ward', 4.5, 3.6, 270), (2, 'nursery', 3.6, 5.4, 135), (2, 'study', 12.6, 8.6, 290),
    (3, 'chapel', 10.9, 7.6, 270), (3, 'boxroom', 4.3, 1.2, 190),
]
# fps.py fails below this at any of them
MIN_FPS = 19.0

# The slowest places of the frame-rate sweep (sweep.py --fps): furniture from
# close by, several layers deep.
SLOW = [
    (0, 'staircase-a', 6.23, 7.23, 11.25), (0, 'staircase-b', 7.5, 8.5, 0), (0, 'dining-table', 11.5, 8.5, 270),
    (0, 'staircase-side', 7.5, 9.5, 270),
    (2, 'ward-bed', 8.77, 1.77, 194.25), (2, 'ward-wardrobe', 3.23, 3.77, 287.25),
    (3, 'aisle-near', 10.97, 7.0, 268), (3, 'aisle-middle', 10.95, 6.1, 268), (3, 'pews-a', 9.36, 7.65, 299),
    (3, 'pews-b', 9.62, 6.2, 308), (3, 'pews-c', 12.68, 6.08, 220), (3, 'pews-d', 12.62, 1.6, 130), (3, 'pews-e', 12.62, 4.53, 210),
]


def chase(tiles):
    """The Sister that far ahead, already after the player."""
    return hm.spawn(tiles, hm.CR_CHASE, 6)


# (level, name, x, y, degrees, keys held, harness lines before they go down)
MOVING = [
    (0, 'turn-hall', 6.3, 10.2, 285, 'LEFT', []), (0, 'walk-corridor', 1.5, 4.5, 0, 'UP', []),
    (2, 'turn-ward', 4.5, 3.6, 270, 'LEFT', []), (3, 'walk-aisle', 10.98, 8.35, 270, 'UP', []),
    (3, 'sidestep-chapel', 10.98, 4.47, 305, 'R', []), (3, 'turn-chapel', 10.85, 6.25, 270, 'RIGHT', []),
    (3, 'chase-chapel', 10.98, 6.5, 270, 'DOWN', chase(4.5)), (0, 'chase-corridor', 3.5, 4.5, 0, 'DOWN', chase(5.0)),
]
