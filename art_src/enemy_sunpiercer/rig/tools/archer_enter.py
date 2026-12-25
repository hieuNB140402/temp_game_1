"""The Sunpiercer comes in (1.3 s): a drop of the dead sun falls straight down, the ash of the dead gathers round it from the feet to the hood, the ring in his chest catches last. Until THERE the picture is the sheet enter_ash
(../../fx/gather.py, made from this clip's pose at THERE); from then on it is he: bowed over the ring, he lifts his head as it burns up, his feet never move."""
from archer_anims import breathe
from archer_pose import clip

ENTER_SEC, THERE = 1.3, 0.90
BOWED = {"fol": 0.6, "pel": (2, 16, 0), "tor": -9, "head": (-3, 3, -17), "bh": (4, 10), "bw": -5, "rh": (-4, 8), "rw": 10, "pau": 4, "flap": 0}
FILLED = {"fol": 0.6, "pel": (0, 2, 0), "tor": 5, "head": (2, -2, 11), "bh": (-6, -10), "bw": 9, "rh": (8, -12), "rw": -12, "pau": -6, "flap": 12}


def enter(rig) -> dict:
    t = THERE
    return clip(rig, "enter", [(0.0, dict(BOWED, gone=1), "l"), (t, dict(BOWED, gone=1), "l"), (t + 0.002, BOWED, "l"), (t + 0.03, BOWED, "l"), (t + 0.17, FILLED, "o"), (t + 0.21, FILLED, "l"), (ENTER_SEC, breathe(0.0, {}), "s")], {})


def build(rig) -> dict: return {"enter": enter(rig)}


PX = 2.8
META = {"enter": {"hidden": THERE - 0.02, "dim": [0.46, 0.01, 0.74, 0.42], "shakes": [[0.17, 4, 0.12]]}}
