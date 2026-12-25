"""Vaelor's weapon trails, painted from the rig itself: python -I trail.py <rig dir> <out dir> [names]
Every frame (60 fps) shows where the edge has been in the last moments, so the trail sits on the blade whatever the clip does. One cell = 4 rig px.
Pivot = the rig point "base" (on the stones under him). Frame 0 is LEAD s before the blow. Run it again after changing a clip.
  gravity_arc  Gravity Cleave: out of the floor behind him, up through the hero, over his own head
  rain_rise / rain_fall  Red Blade Rain 1 and 2: the sweep out of the floor, the drop from overhead
  enter_arc              he comes in: the greatsword down from behind his head into the crack
  rain_claw              Red Blade Rain 3: four talons straight down (void violet)"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import Frame, save  # noqa: E402

RIG, OUT, ONLY = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
rig = json.loads((RIG / "rig.json").read_text())
P = {p["name"]: p for p in rig["parts"]}
G = rig["grid"]
LAVA = [(64, 18, 78), (196, 34, 28), (252, 138, 48), (255, 242, 204)]      # void violet at the ragged end, lava at the edge
W, H, PX, PY = 170, 176, 100.0, 166.0


def pose_at(clip: dict, t: float) -> dict:
    out = {}
    for tr in clip["tracks"]:
        ks = tr["keys"]
        j = next((i for i in range(1, len(ks)) if t <= ks[i][0]), len(ks) - 1)
        a, b = ks[j - 1], ks[j]
        u = max(0.0, min(1.0, (t - a[0]) / max(1e-6, b[0] - a[0])))
        out[tr["part"]] = tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3, 4))
    return out


def world(pose: dict, n: str) -> np.ndarray:
    """2x3 matrix of joint n (the root may be mirrored: the spin)."""
    dx, dy, rot, sx = pose.get(n, (0.0, 0.0, 0.0, 1.0))
    if n == "hand_front": sx = 1.0          # hidden while a drawn hand is in its place, but it still leads the trail
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    if n == "": return np.array([[c * sx, -s, dx], [s * sx, c, dy], [0, 0, 1]])
    par = P[n]["parent"]
    px, py = P[par]["pivot"] if par else (0.0, 0.0)
    return world(pose, par) @ np.array([[c * sx, -s, P[n]["pivot"][0] - px + dx], [s * sx, c, P[n]["pivot"][1] - py + dy], [0, 0, 1]])


def at(pose: dict, point: str, inner: float = 1.0, side: float = 0.0) -> tuple:
    """A named rig point in sheet cells; `inner` pulls it towards its joint, `side` (rig px) moves it across."""
    n, loc = rig["fx_points"][point]
    L = math.hypot(*loc)
    x, y, _ = world(pose, n) @ (loc[0] * inner - loc[1] / L * side, loc[1] * inner + loc[0] / L * side, 1)
    return PX + (x - rig["ground"][0] - 10) / G, PY + (y - rig["ground"][1] - 2) / G


def trail(name: str, clip_id: str, edge: tuple, t0: float, t1: float, lead: float, ramp: list, life: float, seed: int, sparks: int = 22, hit: float = None) -> None:
    """edge: ((point, inner), (point, inner)): the outer and the inner end of the edge. t0..t1 (s from the blow): the part that leaves light."""
    if ONLY and name not in ONLY: return
    clip = rig["anims"][clip_id]; blow = clip["hit"] if hit is None else hit
    N = 200
    tm = np.array([t0 + (t1 - t0) * i / N for i in range(N + 1)])
    many = [edge] if isinstance(edge[0][0], str) else edge      # several edges at once: the claw's fingers
    poses = [pose_at(clip, blow + t) for t in tm]
    lines = [[(at(q, *e[0]), at(q, *e[1])) for q in poses] for e in many]
    r = np.random.default_rng(seed)
    rag = np.repeat(r.uniform(0, 1, 60), 2)      # strands two cells wide, torn out of the trail as it ages
    sp = [(r.integers(N // 4, N), r.uniform(30, 130), r.uniform(-0.5, 0.5), r.uniform(0.12, 0.3)) for _ in range(sparks)]
    fr = []
    for k in range(int((lead + t1 + life + 0.1) * 60) + 1):
        now = -lead + k / 60
        f = Frame(W, H)
        val = np.full((H, W), -1.0)
        for pts, i in ((ln, j) for ln in lines for j in range(N)):
            age = now - tm[i]
            if age < 0 or age > life: continue
            w = 1 - age / life
            (ax, ay), (mx, my) = pts[i]
            (bx, by), (nx, ny) = pts[i + 1]
            depth = 0.2 + 0.8 * w ** 0.8
            for q in range(max(2, int(math.hypot(bx - ax, by - ay) * 2.5))):
                u = q / max(2, int(math.hypot(bx - ax, by - ay) * 2.5))
                tx, ty, cx, cy = ax + (bx - ax) * u, ay + (by - ay) * u, mx + (nx - mx) * u, my + (ny - my) * u
                L = max(1e-6, math.hypot(cx - tx, cy - ty))
                d = np.arange(0, L * depth, 0.5)
                s = d / max(1e-6, L * depth)
                g = rag[d.astype(int) % 120]
                ok = (s < 0.06) | (g < 0.25 + 1.1 * w - 0.35 * s)
                x, y = (tx + (cx - tx) * d / L).astype(int), (ty + (cy - ty) * d / L).astype(int)
                ok &= (x >= 0) & (x < W) & (y >= 0) & (y < H)
                np.maximum.at(val, (y[ok], x[ok]), (w ** 1.25 * (1 - 0.62 * s) * (0.72 + 0.36 * g))[ok])
        for col, lo in zip(ramp, (0.0, 0.2, 0.46, 0.7)): f.put(val > lo, col)
        for i, v, a, ln in sp:
            age = now - tm[i]
            pts = lines[i % len(lines)]
            if age < 0 or age > ln: continue
            (ax, ay), (bx, by) = pts[i - 2][0], pts[i][0]
            g = math.atan2(by - ay, bx - ax) + a
            x, y = bx + v * age * math.cos(g), by + v * age * math.sin(g) + 90 * age * age
            f.put((np.abs(f.x - x) < 1.0) & (np.abs(f.y - y) < 1.0), ramp[3] if age < 0.08 else ramp[2])
        f.put(f.y > PY + 1, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, name, fr, 60.0, (PX, PY))


BLADE = (("edge", 1.0), ("edge", 0.68))
trail("gravity_arc", "atk_cleave_1", BLADE, -0.075, 0.1, 0.08, LAVA, 0.22, 5, 34)
trail("rain_rise", "atk_flurry_1", BLADE, -0.06, 0.06, 0.07, LAVA, 0.18, 7, 22)
trail("rain_fall", "atk_flurry_2", BLADE, -0.07, 0.035, 0.08, LAVA, 0.18, 9, 26)
VOID = [(44, 14, 70), (122, 44, 182), (206, 128, 246), (250, 236, 255)]
TALONS = [(("claw", r, o), ("claw", r - 0.27, o)) for r, o in ((2.15, -16), (1.72, -4), (1.29, 6), (0.86, 16))]
trail("rain_claw", "atk_flurry_3", TALONS, -0.06, 0.045, 0.06, VOID, 0.2, 13, 18)
trail("enter_arc", "enter", BLADE, -0.09, 0.0, 0.1, LAVA, 0.2, 15, 34, hit=0.95)
