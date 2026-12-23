"""Veyrath's weapon trails, painted from the rig itself: python -I trail.py <rig dir> <out dir> [names]
Every frame (60 fps) shows where the edge has been in the last moments, so the trail sits on the blade whatever the clip does. One cell = 4 rig px.
Pivot = the rig point "base" (on the stones under him). Frame 0 is LEAD s before the blow. Run it again after changing a clip.
  rend_claw              Death Claw and Tail Spike 1: four talons straight down
  tail_stab / tail_slam  2 and 3: the spike under him and up through the hero; over his head and down
  gale_cut               Black Gale Wings 3: the dive, blade first
  fz_1..fz_5             Vengeful Frenzy: up from beneath, down, the spike, torn back up, the leaping blow (in black)
  scythe_fall / scythe_rip   Twin Black Scythes 1 and 2: down from overhead into the floor, out of it and up over his head"""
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
W, H, PX, PY = 190, 190, 116.0, 180.0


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
    n, loc = EXTRA.get(point) or rig["fx_points"][point]
    L = math.hypot(*loc)
    x, y, _ = world(pose, n) @ (loc[0] * inner - loc[1] / L * side, loc[1] * inner + loc[0] / L * side, 1)
    return PX + (x - rig["ground"][0] - 10) / G, PY + (y - rig["ground"][1] - 2) / G


def trail(name: str, clip_id: str, edge: tuple, t0: float, t1: float, lead: float, ramp: list, life: float, seed: int, sparks: int = 22) -> None:
    """edge: ((point, inner), (point, inner)): the outer and the inner end of the edge. t0..t1 (s from the blow): the part that leaves light."""
    if ONLY and name not in ONLY: return
    clip = rig["anims"][clip_id]
    N = 200
    tm = np.array([t0 + (t1 - t0) * i / N for i in range(N + 1)])
    many = [edge] if isinstance(edge[0][0], str) else edge      # several edges at once: the claw's fingers
    poses = [pose_at(clip, clip["hit"] + t) for t in tm]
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


EXTRA = {"claw": ("hand_front", [-28.0, 52.0]), "whip_mid": ("whip_27", [4.0, 0.0])}
BLADE = (("scythe_tip", 1.0), ("scythe_blade_mid", 0.6))
PINK = [(48, 14, 74), (156, 34, 140), (244, 92, 196), (255, 236, 250)]
VIOLET = [(26, 10, 48), (92, 34, 160), (184, 98, 250), (246, 230, 255)]
DARK = [(16, 8, 24), (36, 17, 52), (80, 42, 110), (206, 158, 236)]
HEW = (("scythe_tip", 1.0), ("scythe_blade_mid", 0.5))
trail("fz_1", "atk_frenzy_1", HEW, -0.085, 0.1, 0.09, DARK, 0.22, 23, 34)
trail("fz_2", "atk_frenzy_2", HEW, -0.07, 0.05, 0.08, DARK, 0.2, 29, 30)
trail("fz_3", "atk_frenzy_3", (("scythe_top_spike", 1.05, -13.0), ("scythe_top_spike", 1.05, 13.0)), -0.06, 0.05, 0.07, DARK, 0.18, 31, 34)
trail("fz_4", "atk_frenzy_4", HEW, -0.05, 0.11, 0.06, DARK, 0.22, 37, 34)
trail("fz_5", "atk_frenzy_5", HEW, -0.1, 0.045, 0.11, DARK, 0.24, 41, 44)
trail("gr_1", "atk_grave_1", HEW, -0.5, -0.35, 0.5, DARK, 0.24, 43, 40)
trail("gr_3", "atk_grave_3", HEW, -0.2, -0.08, 0.21, DARK, 0.22, 47, 34)
trail("gr_4", "atk_grave_4", HEW, -0.27, -0.1, 0.28, DARK, 0.24, 53, 40)
SUNFIRE = [(16, 8, 24), (52, 20, 72), (124, 34, 104), (250, 206, 236)]      # the black sun's own colours
trail("nf_2", "atk_nightfall_2", HEW, -0.07, 0.05, 0.08, SUNFIRE, 0.22, 59, 34)
trail("nf_3", "atk_nightfall_3", HEW, -0.05, 0.11, 0.06, SUNFIRE, 0.24, 61, 36)
trail("nf_5", "atk_nightfall_5", HEW, -0.085, 0.1, 0.09, SUNFIRE, 0.24, 67, 36)
trail("nf_6", "atk_nightfall_6", HEW, -0.1, 0.045, 0.11, SUNFIRE, 0.26, 71, 48)
trail("scythe_fall", "atk_scythe_1", BLADE, -0.1, 0.045, 0.11, PINK, 0.2, 5, 30)
trail("scythe_rip", "atk_scythe_2", BLADE, -0.06, 0.12, 0.07, VIOLET, 0.22, 7, 30)
BLOOD = [(58, 10, 34), (156, 20, 60), (240, 66, 98), (255, 230, 226)]
TALONS = [(("claw", q, o), ("claw", q - 0.27, o)) for q, o in ((2.2, -17), (1.78, -5), (1.34, 6), (0.9, 17))]
trail("rend_claw", "atk_rend_1", TALONS, -0.06, 0.05, 0.06, BLOOD, 0.2, 13, 20)
trail("tail_stab", "atk_rend_2", (("barb", 1.0, -20.0), ("barb_in", 1.0, 26.0)), -0.05, 0.05, 0.06, VIOLET, 0.18, 17, 26)
trail("tail_slam", "atk_rend_3", (("barb", 1.0, -34.0), ("barb_in", 1.0, 34.0)), -0.1, 0.03, 0.1, PINK, 0.2, 19, 34)
trail("gale_cut", "atk_gale_3", BLADE, -0.11, 0.045, 0.12, VIOLET, 0.22, 23, 34)
