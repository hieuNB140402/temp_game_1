"""Malvok's weapon trails, painted from the rig itself: python -I trail.py <rig dir> <out dir> [names]
Every frame (60 fps) shows where the edge has been in the last moments, so the trail sits on the blade whatever the clip does. One cell = 4 rig px.
Pivot = the rig point "knee" (on the stones under him). Frame 0 is LEAD s before the blow. Run it again after changing a clip.
  cleave_arc  Heavy Cleave: over the head and down into the stones
  claw_rake   Quick Claw and the Ripper Combo's first blow: four fingers straight down from over his shoulder
  rip_arc     Ripper Combo 2: the cleaver ripped along the floor and up over his head
  fall_arc    Ripper Combo 3: the leaping chop
  enter_arc   the chop that opens his own door (rig clip "enter")"""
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
GORE = [(74, 16, 26), (168, 36, 38), (246, 128, 66), (255, 240, 212)]
STEEL = [(56, 40, 44), (134, 98, 88), (214, 188, 166), (255, 250, 238)]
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
    if n == "claw_back": sx = 1.0            # hidden while a drawn hand is in its place, but it still leads the trail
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


BLADE = (("tip", 1.0), ("tip", 0.5))
trail("cleave_arc", "atk_cleave", BLADE, -0.11, 0.005, 0.1, GORE, 0.2, 5)
CLAWS = [(("claw", 1.12, o), ("claw", 0.9, o)) for o in (-30, -10, 10, 30)]
BONE = [(82, 18, 28), (166, 40, 42), (226, 150, 112), (255, 246, 228)]
trail("claw_rake", "atk_claw", CLAWS, -0.075, 0.03, 0.08, BONE, 0.18, 9, 16)
trail("rip_arc", "atk_ripper_2", BLADE, -0.085, 0.075, 0.09, GORE, 0.2, 11)

trail("fall_arc", "atk_ripper_3", BLADE, -0.1, 0.005, 0.1, GORE, 0.2, 13)
trail("enter_arc", "enter", BLADE, -0.11, 0.005, 0.1, GORE, 0.2, 21) if "enter" in rig["anims"] else None   # through the door he comes out of (enter.py)
HORNS = [(("horn", 1.06, o), ("horn", 0.72, o)) for o in (-14, 14)]
trail("horn_arc", "atk_horn", HORNS, -0.03, 0.12, 0.03, BONE, 0.18, 17, 18)
W, PX = 130, 24.0                            # behind him: the sheet lies to the right
TAIL = (("tail", 1.4, 0), ("tail_mid", 0.6, 0))
trail("tail_arc", "atk_tailwhip", TAIL, -0.09, 0.05, 0.1, GORE, 0.18, 19, 18)
