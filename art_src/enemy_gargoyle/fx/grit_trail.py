"""The stone wakes of the Gargoyle's Twin Cut, laid on the way the blade really goes: python -I grit_trail.py <rig dir> <out dir>    then pack.py. Run it again after changing the clips.
  grit_rise   hit 1, from the hip up over him       grit_fall   hit 2, from overhead into the floor
Thin strands of ground stone, torn and eaten away as they age, crumbs that leave the line and fall. Pivot = the rig point "stones"; frame 0 is LEAD s before the blow."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parents[1] / "rig" / "tools"))
import gargoyle_pose as vp  # noqa: E402
from gritkit import FLINT, Frame, lattice, save, strand  # noqa: E402

RIG, OUT = Path(sys.argv[1]), Path(sys.argv[2])
rig = json.loads((RIG / "rig.json").read_text())
R = vp.Rig({p["name"]: p for p in rig["parts"]})
G = rig["grid"]
EDGE = ("dagger_tip", "dagger_mid")
W, H, PX, PY = 112, 98, 84.0, 88.0     # px of the sheet; the pivot


def pose_at(clip: dict, t: float) -> dict:
    out = {}
    for tr in clip["tracks"]:
        ks = tr["keys"]
        j = next((i for i in range(1, len(ks)) if t <= ks[i][0]), len(ks) - 1)
        a, b = ks[j - 1], ks[j]
        u = max(0.0, min(1.0, (t - a[0]) / max(1e-6, b[0] - a[0])))
        out[tr["part"]] = tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
    return out


def edge(clip: dict, t: float) -> tuple:
    """(tip, middle) of the blade at clip time t, in sheet pixels."""
    pose, res = pose_at(clip, t), []
    sx, sy = rig["fx_points"]["stones"][1]
    ox, oy = rig["ground"][0] + sx, rig["ground"][1] + sy
    for n in EDGE:
        j, loc = rig["fx_points"][n]
        x, y = R.point(pose, j, loc)
        res.append((PX + (x - ox) / G, PY + (y - oy) / G))
    return tuple(res)


def wake(name: str, clip_id: str, t0: float, t1: float, lead: float, life: float, seed: int, strands: list) -> None:
    """strands: (depth along the blade 0 tip .. 1 middle, half width, its own life, torn)."""
    clip = rig["anims"][clip_id]; hit = clip["hit"]; r = np.random.default_rng(seed); grain = 0.6 * lattice(r, H, W, 3.0) + 0.4 * lattice(r, H, W, 1.2)
    tm = np.linspace(t0, t1, 120); P = np.array([edge(clip, hit + t) for t in tm]); crumbs = []
    for _ in range(46):
        i = int(r.integers(12, 119)); d = r.uniform(0, 0.8); p = P[i, 0] * (1 - d) + P[i, 1] * d; v = P[i, 0] - P[i - 3, 0]; a = math.atan2(v[1], v[0]) + r.uniform(-0.5, 0.5); s = r.uniform(15, 105); crumbs.append((tm[i], p[0], p[1], s * math.cos(a), s * math.sin(a), r.uniform(0.14, 0.42), r.uniform() < 0.22))
    fr = []
    for k in range(int((lead + t1 + life + 0.26) * 60) + 1):
        now = -lead + k / 60; f = Frame(W, H)
        for depth, wid, own, torn in strands[::-1]:
            m = (tm <= now) & (tm > now - own)
            if m.sum() < 4: continue
            q = P[m, 0] * (1 - depth) + P[m, 1] * depth; age = (now - tm[m]) / own; n = np.arange(m.sum()); w = wid * (1 - age) ** 0.7 * (1 + 0.5 * np.sin(tm[m] * 260 + 9 * depth)) * np.minimum(1, (n + 2) / 14)
            strand(f, q, np.maximum(w, 0.45), 1, grain, torn + 0.62 * age ** 1.3)
        for t, x, y, vx, vy, ln, hot in crumbs:
            u = now - t
            if 0 <= u < ln: f.put((np.abs(f.x - x - vx * u) < 0.6) & (np.abs(f.y - y - vy * u - 170 * u * u) < 0.6), FLINT[2] if hot and u < 0.07 else (206, 197, 180) if u < 0.09 else (146, 137, 126) if u < 0.22 else (96, 90, 88))
        f.put(f.y > PY + 1, (0, 0, 0), 0); fr.append(f)
    save(OUT, name, fr, 60.0, (PX, PY))


wake("grit_rise", "atk_gcombo_1", -0.05, 0.075, 0.05, 0.15, 4, [(0.0, 1.7, 0.15, 0.12), (0.34, 1.2, 0.12, 0.24), (0.66, 1.0, 0.09, 0.3), (0.95, 0.7, 0.07, 0.34)])
wake("grit_fall", "atk_gcombo_2", -0.07, 0.06, 0.066, 0.17, 7, [(0.0, 2.1, 0.17, 0.1), (0.3, 1.4, 0.13, 0.22), (0.62, 1.2, 0.1, 0.28), (0.95, 0.8, 0.08, 0.34)])
