"""Pixels the kit cut into the wrong part: harmless at rest, but they come loose as soon as he bends. Each goes to the part it was drawn on, so the rest
pose stays pixel for pixel demon_128.png. fix(cells) changes {part: 128 x 128 RGBA} in place."""
import numpy as np

MOVES = [("leg_front_thigh", "tail_base", lambda x, y: (x >= 85) & (y >= 84)),          # a square of tail stuck to the thigh
         ("wing_front_inner", "wing_back", lambda x, y: (x <= 76) & (y >= 28) & (y <= 36)),   # a rib of the far wing
         ("torso", "arm_front_forearm", lambda x, y: (x >= 80) & (y >= 62)),
         ("torso", "arm_back_forearm", lambda x, y: (x <= 48) & (y >= 71)),
         ("torso", "pelvis", lambda x, y: (x >= 76) & (y >= 70))]


def fix(cells: dict) -> None:
    y, x = np.mgrid[0:128, 0:128]
    for a, b, where in MOVES:
        m = where(x, y) & (cells[a][..., 3] > 0)
        cells[b][m] = cells[a][m]
        cells[a][m] = 0
