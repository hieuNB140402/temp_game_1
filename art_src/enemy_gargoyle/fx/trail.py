"""The trails of the Gargoyle's two cuts and of the Spearman's chop, painted from the rig itself: python -I trail.py <rig dir> <out dir>
Every frame (60 fps) shows where the dagger's edge has been in the last moments, so the trail sits on the blade whatever the clip does.
  cut_rise   Twin Cut, hit 1: cold blue, from the hip up over him
  cut_fall   Twin Cut, hit 2: orange, from overhead down to the stones
Pivot = the rig point "stones" (played there, he stands still while he cuts). Frame 0 is LEAD s before the blow. Run it again after changing the clips."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parents[1] / "rig" / "tools"))
import gargoyle_pose as vp  # noqa: E402
from fxkit import Frame, save  # noqa: E402

RIG, OUT = Path(sys.argv[1]), Path(sys.argv[2])
rig = json.loads((RIG / "rig.json").read_text())
R = vp.Rig({p["name"]: p for p in rig["parts"]})
G = rig["grid"]
BLUE = [(34, 62, 132), (74, 138, 226), (164, 214, 255), (250, 253, 255)]
FIRE = [(120, 38, 20), (222, 98, 30), (255, 184, 84), (255, 248, 220)]
EDGE = ("dagger_tip", "dagger_mid") if "dagger_tip" in rig["fx_points"] else ("spear_tip", "spear_mid")
W, H, PX, PY = 104, 92, 78.0, 84.0     # px of the sheet; the pivot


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


def trail(name: str, clip_id: str, t0: float, t1: float, lead: float, ramp: list, life: float, seed: int) -> None:
    """t0..t1 (s from the blow): the part of the swing that leaves light."""
    clip = rig["anims"][clip_id]
    hit = clip["hit"]
    N = 160
    pts = [edge(clip, hit + t0 + (t1 - t0) * i / N) for i in range(N + 1)]
    tm = np.array([t0 + (t1 - t0) * i / N for i in range(N + 1)])
    r = np.random.default_rng(seed)
    rag = r.uniform(0, 1, 40)
    sparks = [(r.integers(N // 4, N), r.uniform(20, 90), r.uniform(-0.5, 0.5), r.uniform(0.1, 0.26)) for _ in range(18)]
    fr = []
    for k in range(int((lead + t1 + life + 0.12) * 60) + 1):
        now = -lead + k / 60
        f = Frame(W, H)
        val = np.full((H, W), -1.0)
        for i in range(N):
            age = now - tm[i]
            if age < 0 or age > life: continue
            w = 1 - age / life                                # 1 at the blade, 0 at the tail
            (ax, ay), (mx, my) = pts[i]
            (bx, by), (nx, ny) = pts[i + 1]
            depth = (0.25 + 0.75 * w ** 0.8)                  # the tail thins towards the edge's outer line
            steps = max(2, int(math.hypot(bx - ax, by - ay) * 2.5))
            for q in range(steps):
                u = q / steps
                tx, ty, cx, cy = ax + (bx - ax) * u, ay + (by - ay) * u, mx + (nx - mx) * u, my + (ny - my) * u
                L = math.hypot(cx - tx, cy - ty)
                for d in np.arange(0, L * depth, 0.5):
                    s = d / max(1e-6, L * depth)
                    if s > 0.35 and rag[int(d) % 40] > w * 1.5: continue      # torn into strands as it dies
                    x, y = int(tx + (cx - tx) * d / L), int(ty + (cy - ty) * d / L)
                    if 0 <= x < W and 0 <= y < H: val[y, x] = max(val[y, x], w * (1 - 0.75 * s))
        for col, lo in zip(ramp, (0.0, 0.22, 0.46, 0.7)): f.put(val > lo, col)
        for i, v, a, ln in sparks:
            age = now - tm[i]
            if age < 0 or age > ln: continue
            (ax, ay), (bx, by) = pts[i - 2][0], pts[i][0]
            g = math.atan2(by - ay, bx - ax) + a
            x, y = bx + v * age * math.cos(g), by + v * age * math.sin(g) + 60 * age * age
            f.put((np.abs(f.x - x) < 0.8) & (np.abs(f.y - y) < 0.8), ramp[3] if age < 0.08 else ramp[2])
        f.put(f.y > PY + 1, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, name, fr, 60.0, (PX, PY))


if EDGE[0] == "spear_tip":
    trail("cut_fall", "atk_scombo_2", -0.07, 0.06, 0.066, FIRE, 0.17, 7)
    sys.exit()
trail("cut_rise", "atk_gcombo_1", -0.05, 0.075, 0.05, BLUE, 0.15, 4)
trail("cut_fall", "atk_gcombo_2", -0.07, 0.06, 0.066, FIRE, 0.17, 7)
