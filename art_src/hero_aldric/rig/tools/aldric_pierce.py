"""Flesh-Splitting Point (the owner's call, 2026-12-22): the heavy steps with the sword couched at the hip, a thrust from the hips that buries the
blade (0.56 s), a beat pushing against it, the blade turned in the wound and wrenched out (0.78 s), then the steps back. Clip "skill_pierce";
the body's way is skills.json "march"."""
import aldric_basic as B
import aldric_rend as R

LATE, HOLD, IMPACT, WRENCH = 0.04, 0.27, 0.56, 0.78
DUR = B.DUR + LATE + HOLD
CH = {
    "hx": [(0, 0), (0.1, -2), (0.26, 0), (0.5, -3), (0.56, 6), (0.62, 7), (0.72, 7.5), (0.76, 8), (0.82, 1), (0.98, 1), (1.1, 0), (DUR, 0)],
    "hy": [(0, 0), (0.1, 3), (0.17, 1.4), (0.21, 3), (0.27, 1.4), (0.32, 3), (0.41, 1.4), (0.49, 3.8), (0.56, 4.6), (0.72, 4.8), (0.76, 5), (0.82, 2.4), (0.98, 2),
           (1.1, 1.4), (DUR, 0)],
    "torso": [(0, 0), (0.12, -3), (0.4, -4), (0.5, -8), (0.56, 14), (0.62, 16), (0.72, 17), (0.76, 19), (0.82, -7), (0.9, -4), (1.1, 1), (DUR, 0)],
    "head": [(0, 0), (0.12, 2), (0.5, 5), (0.56, -9), (0.72, -11), (0.76, -12), (0.82, 5), (0.98, 2), (DUR, 0)],
    "turn": [(0, 0), (0.12, -0.5), (0.4, -0.9), (0.5, -1), (0.56, 1.1), (0.62, 1.2), (0.76, 1.2), (0.82, -0.6), (0.98, -0.3), (1.15, 0), (DUR, 0)],
    "handx": [(0, 17.5), (0.12, 10), (0.4, 7), (0.5, 3), (0.56, 40), (0.62, 42), (0.72, 41), (0.76, 43), (0.82, 14), (0.88, 11), (0.98, 13), (1.15, 17), (DUR, 17.5)],
    "handy": [(0, 39), (0.12, 35), (0.4, 33), (0.5, 32), (0.56, 27), (0.72, 27), (0.76, 28), (0.82, 24), (0.88, 23), (0.98, 27), (1.15, 38), (DUR, 39)],
    "ang": [(0, 25.9), (0.12, 8), (0.4, 2), (0.5, 0), (0.56, 1), (0.66, 1), (0.7, -7), (0.74, 7), (0.76, 9), (0.82, -30), (0.9, -36), (0.98, -28), (1.15, 22), (DUR, 25.9)],
    "tabard": [(0, 0), (0.12, 10), (0.24, 15), (0.34, 17), (0.46, 14), (0.56, -14), (0.64, 2), (0.76, -4), (0.84, 14), (0.98, -8), (1.1, -10), (DUR, 0)],
    "arm_l": [(0, 0), (0.2, -8), (0.5, -18), (0.56, 20), (0.62, 26), (0.76, 26), (0.82, -16), (0.98, -6), (1.15, 0), (DUR, 0)],
    "fore_l": [(0, 0), (0.2, 6), (0.5, 10), (0.56, -10), (0.76, -12), (0.82, 8), (0.98, 4), (DUR, 0)],
    "len": [(0, 1), (0.545, 1), (0.56, 0.86), (0.6, 0.68), (0.7, 0.66), (0.76, 0.58), (0.79, 0.9), (0.81, 1), (DUR, 1)],   # what of the blade is not in the enemy
}


def _step(t: float) -> float:
    """The moment of Iron Cut's walk: it stands still in the thrust."""
    t = max(0.0, t - LATE)
    return t if t < 0.6 else 0.6 if t < 0.6 + HOLD else t - HOLD


def body(t: float) -> float:
    return B.way(_step(t)) * B.WAY


def march() -> list:
    n = int(round(DUR * 60))
    return [[round(i / 60, 4), round(body(i / 60) / B.WAY, 4)] for i in range(n + 1)]


def pose(t: float) -> tuple:
    c = {k: B._ease(v, t) for k, v in CH.items()}
    return R.figure(c, _step(t), c["handx"] + c["hx"], c["handy"] + c["hy"], c["ang"]), c["len"]


def build() -> dict:
    return R.baked(pose, DUR)
