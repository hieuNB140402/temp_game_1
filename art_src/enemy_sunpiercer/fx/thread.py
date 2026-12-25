"""Skill 2, Homing Shaft: home_thread, the burning thread between his fist and the arrow, from the moment he lets go (0.22 s before the first blow) to the second blow. Anchored on the hero's stand (4.96 pt a cell), drawn behind him.
It flies out, sags and drifts over the hero while the arrow is out of sight, snaps straight when he tears at it, and grows short as the arrow comes back. Usage: python -I thread.py <vfx dir> <source dir> <rig dir>"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1] / "rig/tools")]
import fxkit  # noqa: E402
from archer_attacks import BACK_HIT, HOME_END, HOME_HIT  # noqa: E402
from fires import DEEP, F, FIRE, GOLD, RED, WHITE  # noqa: E402
from states import dot, streak  # noqa: E402

PX, SHOW, FAR = 4.96, 0.70, 561.6   # a cell, the rig's display scale, how far apart the two stand
W, H, X0, Y0, FPS = 190, 100, 56, 96, 30; LEAD, SECOND = 0.22, 0.95; YANK = SECOND - BACK_HIT + 0.18


class Where:
    """Where a point of the rig is in a clip, in cells from the hero's stand."""
    def __init__(self, rd: Path): self.r = json.loads((rd / "rig.json").read_text()); self.P = {p["name"]: p for p in self.r["parts"]}

    def pose(self, clip: str, t: float) -> dict:
        out = {}
        for tr in self.r["anims"][clip]["tracks"]:
            ks = [[k[0], *(list(k[1:-1] if isinstance(k[-1], str) else k[1:]) + [0, 0, 0, 1, 1][len(k) - (2 if isinstance(k[-1], str) else 1):])] for k in tr["keys"]]; j = next((i for i in range(1, len(ks)) if t <= ks[i][0]), len(ks) - 1); p, q = ks[max(0, j - 1)], ks[j]; u = min(1.0, max(0.0, (t - p[0]) / max(1e-6, q[0] - p[0]))); out[tr["part"]] = tuple(p[i] + (q[i] - p[i]) * u for i in range(1, 6))
        return out

    def mat(self, pose: dict, n: str) -> np.ndarray:
        p = self.P[n]; q = self.P[p["parent"]]["pivot"] if p["parent"] else (0, 0); dx, dy, r, sx, sy = pose.get(n, (0, 0, 0, 1, 1)); c, s = math.cos(math.radians(r)), math.sin(math.radians(r)); m = np.array([[c * sx, -s * sy, p["pivot"][0] - q[0] + dx], [s * sx, c * sy, p["pivot"][1] - q[1] + dy], [0, 0, 1]]); return self.mat(pose, p["parent"]) @ m if p["parent"] else m

    def at(self, clip: str, t: float, point: str) -> tuple: n, (x, y) = self.r["fx_points"][point]; v = self.mat(self.pose(clip, t), n) @ (x, y, 1); g = self.r["ground"]; return (FAR + (v[0] - g[0]) * SHOW) / PX, (v[1] - g[1]) * SHOW / PX


def main() -> None:
    out = Path(sys.argv[1]); w = Where(Path(sys.argv[3])); rng = np.random.default_rng(5); fr = []; muz = w.at("atk_shome_1", HOME_HIT - LEAD - 0.01, "muzzle"); sp = [(rng.uniform(0, 1), rng.uniform(-1, 1), rng.uniform(40, 130), rng.uniform(0.12, 0.34)) for _ in range(26)]
    for i in range(int((LEAD + SECOND) * FPS) + 1):
        t = i / FPS - LEAD; f = F(W, H); T = HOME_HIT + t; hx, hy = w.at("atk_shome_1", T, "nock") if T < HOME_END else w.at("atk_shome_2", T - HOME_END, "nock")
        if t < 0: u = (t + LEAD) / LEAD; ax, ay = muz[0] * (1 - u), muz[1] + (-38 - muz[1]) * u; sag, wob = 1.5 + 4 * u, 0.8
        elif t < YANK: u = min(1.0, t / 0.14); ax, ay = -62 * u, -38 - 8 * u; k = min(1.0, max(0.0, t - 0.05) / 0.3); sag, wob = 5.5 - 19 * k * (1 - 0.25 * max(0.0, (t - 0.35) / 0.2)), 0.8 + 1.7 * k   # the slack: it drifts up on its own heat
        else: u = max(0.0, (t - (SECOND - 0.2)) / 0.2); ax, ay = -62 + 60 * max(0.0, min(1.0, u)), -38; q = (t - YANK) / 0.09; sag, wob = (-14 * (1 - q) ** 2 if q < 1 else 0.0), (2.5 * max(0.0, 1 - (t - YANK) / 0.3))
        taut = t >= YANK; n = max(2, int(math.hypot(hx - ax, hy - ay) * 1.6)); last = None
        for j in range(n + 1):
            u = j / n; x = hx + (ax - hx) * u; y = hy + (ay - hy) * u + sag * 4 * u * (1 - u) + wob * math.sin(u * (17 if taut else 9) - t * (60 if taut else 6.5)) * math.sin(math.pi * u); c = (math.floor(x), math.floor(y))
            if c == last or (not taut and t > 0.12 and (j * 7 + i) % 23 == 0): continue
            last = c; run = (u - (t - YANK) / 0.1) if taut else 9; g = math.sin(u * 40 - i * 1.4); col = WHITE if abs(run) < 0.09 else (GOLD if g > -0.2 else FIRE) if taut else (GOLD if g > 0.86 else FIRE if g > 0.0 else RED); dot(f, X0 + x, Y0 + y, col)
            if taut and (abs(run) < 0.09 or (j + i) % 9 == 0): dot(f, X0 + x, Y0 + y + 1, FIRE); dot(f, X0 + x, Y0 + y - 1, FIRE if abs(run) < 0.09 else RED)
            if not taut and g > 0.93: dot(f, X0 + x, Y0 + y - 1, RED)
        if taut:   # what the jerk shakes off the thread
            for a, v, sp_, life in sp:
                s = t - YANK - 0.1 * a
                if 0 < s < life: x, y = hx + (ax - hx) * a, hy + (ay - hy) * a; streak(f, X0 + x + v * 12 * s, Y0 + y + v * sp_ * s + 140 * s * s, v * 12, v * sp_ + 280 * s, 3 * (1 - s / life), 4.4 - 4 * s / life)
        if t > -0.18: dot(f, X0 + hx, Y0 + hy, WHITE); [dot(f, X0 + hx + a, Y0 + hy + b, GOLD) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        fr.append(f)
    fxkit.save(out, "home_thread", fr, FPS, (X0, Y0))


main()
