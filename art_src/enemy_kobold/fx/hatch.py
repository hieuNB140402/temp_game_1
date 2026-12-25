"""The furnace hatch the Kobold Mage climbs out of, 60 fps: python -I hatch.py <out dir>   (times from rig/tools/kobold_anims.py, clip "enter")
  hatch_waits  the iron hatch in the floor, shut, the fire under it breathing in the slots (loop): it lies there while the hero comes in
  hatch        the lid is flung back, fire gushes up behind him; it falls shut, the glow dies and the stones close over it (behind him)
  hatch_lip    the near edge of the opening and the tongues that lick over it, before him while he is still down there
Pivot = the ground line in the middle of the hatch."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1] / "rig" / "tools")]
import kobold_anims as ka  # noqa: E402
from fire import RAMP, Noise, dot, heat  # noqa: E402
from fxkit import Frame, save  # noqa: E402

OUT = Path(sys.argv[1])
W, H, PX, PY = 92, 84, 46.0, 72.0
IRON = [(24, 22, 26), (48, 45, 48), (78, 73, 72), (116, 108, 102)]
FRONT, BACK, HF, HB = -4.0, 7.0, 25.0, 21.0        # the frame on the floor: its near and far edge, half widths there
OPEN0, OPEN1, SHUT0, SLAM = 0.07, 0.17, ka.OUT + 0.04, ka.SLAM
SECS, GO = 1.45, 1.06
LID = 19.0                                          # how long the lid is
r = np.random.default_rng(17)
yy, xx = np.mgrid[0:H, 0:W]
X, Y = xx + 0.5 - PX, PY - yy - 0.5
V = (Y - FRONT) / (BACK - FRONT)                    # 0 near edge .. 1 far edge
U = X / (HF + (HB - HF) * V)                        # -1 .. 1 across the frame
FLAT = (V >= 0) & (V <= 1) & (np.abs(U) <= 1)
HOLE = (V >= 0.3) & (V <= 0.86) & (np.abs(U) <= 0.84)
no, lumps = Noise(31, 9, 9), Noise(7, 9, 9).at(xx / 7.0, yy / 4.0)
SPARKS = [(r.uniform(-18, 18), r.uniform(0.1, 0.6), r.uniform(50, 120), r.uniform(0, 6)) for _ in range(26)]


def frame(f: Frame, only=None) -> None:
    m = FLAT & ~HOLE if only is None else FLAT & ~HOLE & only
    f.put(m, IRON[1])
    f.put(m & (V > 0.86), IRON[2])
    f.put(m & (V < 0.14), IRON[0])
    f.put(m & (V >= 0.22) & (V < 0.31), IRON[3])
    f.put(m & (np.abs(((X + 100) % 8) - 4) < 0.9) & (V > 0.13) & (V < 0.22), IRON[3])      # studs


def glow(f: Frame, m: np.ndarray, h: float) -> None:
    """The slots and the hole, by how hot it is under them (0..1)."""
    f.put(m, (20, 10, 12))
    for lv, c in ((0.15, RAMP[0]), (0.42, RAMP[1]), (0.7, RAMP[2]), (0.93, RAMP[3])):
        f.put(m & (h * (1.15 - 0.4 * np.abs(U)) > lv), c)


def lid(f: Frame, a: float, hot: float) -> None:
    """The lid turned up by a (deg) about the far edge: 0 lies shut, 100 leans back; its underside is lit by the fire."""
    hinge = FRONT + 0.88 * (BACK - FRONT)
    q = math.radians(a)
    near = hinge - LID * 0.46 * math.cos(q) + LID * math.sin(q)
    if abs(near - hinge) < 0.8: near = hinge + 0.8
    v = (hinge - Y) / (hinge - near)                # 0 at the hinge .. 1 at the free edge
    half = HB * 0.86 + (HF - HB) * v * (math.cos(q) if a < 90 else 0) + 1.5 * v * math.sin(q)
    m = (v >= 0) & (v <= 1) & (np.abs(X) <= half) & ~((v > 0.86) & (np.abs(X) > half - 2.5))
    under = a > 28
    f.put(m, IRON[1] if not under else IRON[0])
    if under and hot > 0:
        f.put(m & (v < 0.75 * hot) & (np.abs(X) < half - 3), RAMP[0])
        f.put(m & (v < 0.32 * hot) & (np.abs(X) < half - 5), RAMP[1])
    rim = m & ((np.abs(X) > half - 2) | (v > 0.9) | (v < 0.08))
    f.put(rim, IRON[2])
    f.put(m & (v > 0.93), IRON[3])
    slot = m & (np.abs(((X + 98) % 7) - 3.5) < 1.1) & (v > 0.26) & (v < 0.76) & (np.abs(X) < half - 4)
    if under: f.put(slot, IRON[1])
    else: glow(f, slot, hot)
    f.put(m & (np.abs(np.abs(X) - half * 0.55) < 1.0) & (v > 0.8) & (v < 0.9), IRON[3])


def flames(f: Frame, t: float, tall: float, wide: float, cut: float) -> None:
    if tall < 1: return
    up = Y - cut
    s = np.clip(up / tall, 0, 2)
    n = no.at(X / 5.5 + 40, Y / 7.0 - t * 9.0 + 90)
    h = 1.2 - s * 1.05 - (np.abs(X + 1.8 * np.sin(up / 6 - t * 11) * s) / (wide * (1.0 - 0.45 * np.clip(s, 0, 1)))) ** 2 * 0.9 + (n - 0.5) * (0.7 + 0.9 * s)
    heat(f, np.where(up > 0, h, -1))


def reach(t: float) -> float:
    """How high the fire stands."""
    if t < OPEN0: return 0.0
    if t < 0.22: return 40.0 * math.sin((t - OPEN0) / (0.22 - OPEN0) * math.pi / 2)
    if t < SHUT0: return 17.0 + 23.0 * math.exp(-(t - 0.22) * 11) + 3 * math.sin(t * 40)
    return max(0.0, 17.0 * (1 - (t - SHUT0) / (SLAM - SHUT0)))


def turn(t: float) -> float:
    if t < OPEN0: return 5.0 * abs(math.sin(t * 90)) * (t > 0.03)
    if t < OPEN1: return 108.0 * (1 - (1 - (t - OPEN0) / (OPEN1 - OPEN0)) ** 2)
    if t < SHUT0: return 104.0 + 5 * math.exp(-(t - OPEN1) * 14) * math.cos((t - OPEN1) * 60)
    if t < SLAM: return 104.0 * (1 - ((t - SHUT0) / (SLAM - SHUT0)) ** 2)
    return 5.0 * max(0.0, 1 - abs((t - SLAM - 0.03) / 0.03))


def hatch() -> list:
    fr = []
    for k in range(int(SECS * 60)):
        t = k / 60
        f = Frame(W, H)
        a, tall = turn(t), reach(t)
        hot = 1.0 if t < SLAM else max(0.0, 1 - (t - SLAM) / 0.3)
        if a > 60: lid(f, a, 1.0)
        frame(f); glow(f, HOLE, hot)
        flames(f, t, tall, 19.0, 0.0)
        if a <= 60: lid(f, a, hot)
        for x, t0, v, w in SPARKS:
            q = t - t0
            if 0 < q < 0.45: dot(f, PX + x + 3 * math.sin(w + q * 10), PY - 5 - v * q, RAMP[4] if q < 0.1 else RAMP[3] if q < 0.28 else RAMP[1])
        if t >= SLAM:                               # soot pressed out all round
            q = (t - SLAM) / 0.34
            if q < 1:
                for i in range(20):
                    g = -1 + 2 * i / 19 + 0.05 * math.sin(i * 5)
                    e = 1 - (1 - q) ** 2.2
                    x, y, R = g * (24 + 9 * e), -1.5 + 4.5 * e * (0.4 + abs(math.sin(i * 2.3))), (2.0 + 1.6 * abs(math.sin(i * 1.7))) * (1 - q * 0.5)
                    m = ((X - x) ** 2 + ((Y - y) / 0.7) ** 2 <= R * R) & (lumps > q * 0.95 - 0.1)
                    f.put(m, (70, 54, 50)); f.put(m & (Y > y + R * 0.2), (98, 78, 70))
        if t > GO: f.put(lumps * 0.45 + (1 - np.abs(X) / 27) * 0.5 < (t - GO) / (SECS - GO) * 0.95, (0, 0, 0), 0)
        fr.append(f)
    return fr


def lip() -> list:
    fr = []
    for k in range(int(ka.OUT * 60)):
        t = k / 60
        f = Frame(W, H)
        if t >= OPEN0:
            for x, w in ((-15, 0), (-6, 2), (5, 4), (14, 1)):       # short tongues over the edge
                tall = min(1.0, (t - OPEN0) / 0.08) * (5.0 + 3.5 * math.sin(t * 23 + w * 2.1))
                up = Y - 1.0
                s = np.clip(up / max(tall, 1), 0, 2)
                heat(f, np.where(up > 0, 0.95 - s * 0.9 - (np.abs(X - x - 1.2 * np.sin(t * 17 + w + up * 0.4)) / 4.2) ** 2, -1), (0.08, 0.26, 0.46, 0.7, 0.9))
            frame(f, V < 0.62)
            f.put(HOLE & (V < 0.62) & (f.a[..., 3] == 0), RAMP[1])
        fr.append(f)
    return fr


def waits() -> list:
    fr = []
    for k in range(12):
        f = Frame(W, H)
        frame(f); glow(f, HOLE, 0.8); lid(f, 0.0, 0.78 + 0.2 * math.sin(2 * math.pi * k / 12))
        fr.append(f)
    return fr


save(OUT, "hatch_waits", waits(), 12.0, (PX, PY), True)
save(OUT, "hatch", hatch(), 60.0, (PX, PY))
save(OUT, "hatch_lip", lip(), 60.0, (PX, PY))
