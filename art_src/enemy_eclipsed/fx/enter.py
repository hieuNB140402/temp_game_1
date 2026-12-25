"""How he comes in (rig clip "enter", rig/tools/knight_enter.py): python -I enter.py <out dir>   (cells of 4.96 pt; needs the rig in the project)
  enter_cut    the greatsword's trail as he comes down out of the leap, counted from his PLACE on the ground (the game carries him: rig.json "enter" path)
  enter_flare  the dead sun flares once: long black tongues with a thin burning rim go out from its edge, curl and are drawn in again (pivot = the sun's centre)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); import fxkit as fk  # noqa: E402
from rigtrail import EMBER, F, Rig, trail, umbra  # noqa: E402

HERE = Path(__file__).resolve(); PROJECT = next(p for p in HERE.parents if (p / "project.godot").exists())
RIG_FILE = PROJECT / "assets/sprites/units/enemy_eclipsed_knight/rig/rig.json"


class Carried(Rig):
    """The rig as the entrance carries it over the field."""
    def pose(self, clip: dict, t: float) -> dict:
        q = super().pose(clip, t); path = self.d["enter"]["path"]; dx, dy = path[0][1:] if t <= path[0][0] else path[-1][1:]
        for a, b in zip(path, path[1:]):
            if a[0] < t <= b[0]: u = (t - a[0]) / (b[0] - a[0]); dx, dy = (a[i] + (b[i] - a[i]) * u for i in (1, 2)); break
        x, y, r = q.get("pelvis", (0.0, 0.0, 0.0)); q["pelvis"] = (x + dx / self.d["display"], y + dy / self.d["display"], r); return q


def flare(out: Path) -> None:
    S, n = 96, 25; c = S / 2; rng = np.random.default_rng(8); fr = []; yy, xx = np.mgrid[0:S, 0:S]; r = np.hypot(xx + .5 - c, yy + .5 - c)
    arms = [(-math.pi + (i + rng.uniform(-.28, .28)) * 2 * math.pi / 11, rng.uniform(17, 27) if i % 2 else rng.uniform(8, 13), rng.uniform(1.7, 2.7), rng.uniform(-.9, .9), rng.uniform(0, .05)) for i in range(11)]
    em = [(rng.uniform(0, 6.28), rng.uniform(40, 120), rng.uniform(.15, .34)) for _ in range(22)]
    for i in range(n):
        t = i / 60; v = np.full((S, S), -1.0)
        for a0, L, wd, curl, late in arms:
            q = t - late
            if not 0 <= q < .29: continue
            g = 1 - (1 - min(1., q / .09)) ** 3; back = max(0., (q - .11) / .18) ** 1.6; tip = L * g * (1 - back); a = a0; x, y = c + 11 * math.cos(a), c + 11 * math.sin(a)
            for k in np.arange(0, tip, .4):
                f = k / max(1., tip); a = a0 + curl * (f + .5 * back) ** 1.5 + .22 * math.sin(f * 7 - t * 24 + a0 * 3); x += .4 * math.cos(a); y += .4 * math.sin(a) - .10 * f; w = wd * (1 - f) ** .8 * (1 - .45 * back) + .35
                m = (xx + .5 - x) ** 2 + (yy + .5 - y) ** 2 < w * w; v[m] = np.maximum(v[m], .62 * (1 - back) * (1 - .35 * f) + .04)
        rim = 12.6 * (1 + .10 * math.sin(min(1., t / .36) * math.pi)); a = umbra(v, vein=False)
        a[r < rim - 1.2] = 0   # his own black disc stays in view
        for an, sp, life in em:
            q = (t - .05) / life
            if 0 < q < 1: d = 14 + sp * (t - .05) * (1 - .5 * q); x, y = int(c + d * math.cos(an)), int(c + d * math.sin(an) - 30 * (t - .05) ** 2 * 4); a[max(0, min(S - 1, y)), max(0, min(S - 1, x))] = (*EMBER[5 - min(3, int(4 * q))], 255)
        fr.append(F(a))
    fk.save(out, "enter_flare", fr, 60, (c, c))


if __name__ == "__main__":
    OUT = Path(sys.argv[1]); trail(Carried(RIG_FILE), OUT, "enter_cut", "enter", [("sword_tip", 1.04, 0.42)], -0.14, 0.06, 0.14, 0.26, (150, 176), (96, 160), 5, climb=5, dark=True, sparks=34); flare(OUT)
