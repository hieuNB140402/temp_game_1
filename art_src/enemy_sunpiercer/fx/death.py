"""His end, sheet ash_fall: the drop of the sun climbs out of his chest and the ash that was his body sifts down. The first frame is the rig's own picture at ASH_AT (archer_states.py). Usage: python -I death.py <vfx dir> <source dir> <rig dir>"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1] / "rig/tools")]
import fxkit  # noqa: E402
from archer_states import ASH_AT  # noqa: E402
from fires import DEEP, F, FIRE, GOLD, RED, WHITE  # noqa: E402

FPS, N, G = 30, 52, 4; W, H, PX, PY = 150, 150, 74, 140
GREY = [(24, 20, 23), (44, 38, 42), (66, 58, 62), (92, 83, 86)]


def world(rig: dict, pose: dict, n: str) -> np.ndarray:
    P = {p["name"]: p for p in rig["parts"]}; p = P[n]; q = P[p["parent"]]["pivot"] if p["parent"] else (0, 0); dx, dy, r = pose.get(n, (0, 0, 0)); c, s = math.cos(math.radians(r)), math.sin(math.radians(r)); m = np.array([[c, -s, p["pivot"][0] - q[0] + dx], [s, c, p["pivot"][1] - q[1] + dy], [0, 0, 1]])
    return world(rig, pose, p["parent"]) @ m if p["parent"] else m


def picture(rd: Path) -> tuple:
    """The rig just before ASH_AT, one cell = one art px, and where its ring is; which cells are the bow."""
    rig = json.loads((rd / "rig.json").read_text()); a = rig["anims"]["defeated"]; t = ASH_AT - 0.004; pose = {}
    for tr in a["tracks"]:
        ks = [[k[0], *(list(k[1:-1] if isinstance(k[-1], str) else k[1:]) + [0, 0, 0, 1, 1][len(k) - (2 if isinstance(k[-1], str) else 1):])] for k in tr["keys"]]; j = next((i for i in range(1, len(ks)) if t <= ks[i][0]), len(ks) - 1); p, q = ks[max(0, j - 1)], ks[j]; u = min(1.0, max(0.0, (t - p[0]) / max(1e-6, q[0] - p[0]))); pose[tr["part"]] = tuple(p[i] + (q[i] - p[i]) * u for i in (1, 2, 3))
    shown = [k[1] for k in a["swap"]["d_str_0"] if k[0] <= t][-1]; ox, oy = rig["ground"][0] / G - PX, rig["ground"][1] / G - PY; im = Image.new("RGBA", (W, H)); bow = np.zeros((H, W), bool)
    for p in sorted(rig["parts"], key=lambda q: q["z"]):
        n = p["name"]
        if n[:2] != "d_" or n == "d_arrow" or (n.startswith("d_str_") and n != shown): continue
        o = np.eye(3); o[0, 2], o[1, 2] = p["origin"][0] - p["pivot"][0], p["origin"][1] - p["pivot"][1]; m = np.array([[1 / G, 0, -ox], [0, 1 / G, -oy], [0, 0, 1]]) @ world(rig, pose, n) @ o; pic = Image.open(rd / p["texture"]).convert("RGBA").transform((W, H), Image.AFFINE, tuple(np.linalg.inv(m)[:2].flatten()), Image.NEAREST); im.alpha_composite(pic); on = np.array(pic)[..., 3] > 127; bow[on] = n == "d_bow" or n.startswith("d_str_")
    q = np.array(im); q[..., 3] = (q[..., 3] > 127) * 255; part, loc = rig["fx_points"]["ring_d"]; r = world(rig, pose, part) @ (loc[0], loc[1], 1); return q, bow, (r[0] / G - ox, r[1] / G - oy)


def main() -> None:
    out = Path(sys.argv[1]); pic, bow, (rx, ry) = picture(Path(sys.argv[3])); rng = np.random.default_rng(12); yy, xx = np.mgrid[0:H, 0:W]; body = pic[..., 3] > 0; lum = pic[..., :3].max(-1).astype(int)
    grit = rng.random((H, W)); clump = np.kron(rng.random((H // 3 + 1, W // 3 + 1)), np.ones((3, 3)))[:H, :W]; d = np.hypot(xx - rx, (yy - ry) * np.where(yy > ry, 1.15, 0.85)); let = 0.10 + d / 78 * 0.62 + 0.16 * clump + 0.05 * grit; let[bow] = 0.62 + 0.30 * (np.abs(yy - ry)[bow] / 60) + 0.14 * clump[bow]
    cells = [(int(y), int(x)) for y, x in zip(*np.nonzero(body & (rng.random((H, W)) < 0.5)))]; cells.sort(key=lambda c: let[c]); heap = np.zeros(W, int); P = []
    for y, x in cells:   # each flake: when it lets go, how the draught carries it, where it comes to rest
        vx, vy = rng.uniform(-3, 20), rng.uniform(-16, 4); g = rng.uniform(95, 170); fall = max(0, PY - y); tf = (-vy + math.sqrt(vy * vy + 2 * g * fall)) / g; X = int(np.clip(x + vx * tf + rng.normal(0, 3), 1, W - 2)); near = min((X - 1, X, X + 1), key=lambda q: heap[q]); rest = heap[near] < 7 * max(0.0, 1 - abs(near - PX - 6) / 42) and rng.random() < 0.5; ly = PY - 1 - heap[near] if rest else None
        if rest: heap[near] += 1
        P.append((y, x, float(let[y, x]), vx, vy, g, tf, near, ly, int(rng.integers(0, 3)), rng.random() < 0.13, int(rng.choice([0, 1, 2, 3], p=[0.5, 0.2, 0.15, 0.15]))))
    fr = []
    for i in range(N):
        t = i / FPS; f = F(W, H); stay = body & (let > t); f.a[stay] = pic[stay]; q = min(1.0, t / 1.35); dy = 82 * (q ** 1.45); dx = 3.0 * math.sin(q * 5.2) * q; sx, sy = rx + dx, ry - dy; glow = np.hypot(xx - sx, yy - sy); shine = math.sin(math.pi * min(1.0, 0.18 + q * 0.95)) if t < 1.35 else 0.0
        for lim, k in ((30, 1.18), (19, 1.4)): m = stay & (glow < lim * shine); f.a[..., :3][m] = np.clip(pic[..., :3][m] * np.array([k, 1 + (k - 1) * 0.55, 1.0]) + np.array([18, 6, 0]) * (k - 1) * 3, 0, 255)
        f.put(stay & (let < t + 0.10 * clump), DEEP); f.put(stay & (let < t + 0.055 * clump) & (grit > 0.25), RED); f.put(stay & (let < t + 0.03) & (grit > 0.72), FIRE)
        for y, x, t0, vx, vy, g, tf, lx, ly, tone, ember, big in P:
            s = t - t0
            if s < 0: continue
            if s < tf:
                u = s / tf; X, Y = x + (lx - x) * u + 1.2 * math.sin(s * 9 + x), y + vy * s + g * s * s / 2; c = (GOLD if s < 0.06 else FIRE if s < 0.16 else RED if s < 0.34 else GREY[1]) if ember else (RED if s < 0.05 else GREY[tone + (1 if glow[min(H - 1, max(0, int(Y))), min(W - 1, max(0, int(X)))] < 24 * shine else 0)])
                if ly is None and u > 0.55 + 0.4 * grit[y, x]: continue
                if 0 <= Y < H and 0 <= X < W: f.a[int(Y), int(X)] = (*c, 255)
                if big and u < 0.8:   # a flake of two or three cells, turning over as it falls
                    for ex, ey in ((1, 0), (0, 1), (1, 1))[:big]:
                        if (int(s * 14) + x) % 3: ex, ey = ey, -ex
                        if 0 <= Y + ey < H and 0 <= X + ex < W: f.a[int(Y + ey), int(X + ex)] = (*(c if ember else GREY[max(0, tone - (ey > 0))]), 255)
            elif ly is not None:
                a = s - tf; f.a[ly, lx] = (*((FIRE if a < 0.08 else RED if a < 0.3 + 0.5 * grit[y, x] else GREY[0]) if ember else GREY[min(2, tone)] if ly <= PY - heap[lx] else GREY[max(0, tone - 1)]), 255)
        if t < 1.35:   # the drop of the sun: a bead of light, the fire it trails, a little less of it the higher it gets
            z = 3.4 * (1 - max(0.0, q - 0.55) / 0.45 * 0.85) * min(1.0, 0.62 + t * 3); L = 5 + 13 * math.sin(math.pi * min(1, q * 1.05)); u = (f.y - sy) / max(1.0, L); w = z * np.sqrt(np.clip(1 - u, 0, 1)) * (0.45 + 0.75 * np.roll(grit, 2 * i, 0)); tail = (u > 0) & (u < 1); o = np.abs(f.x - sx - 1.7 * np.sin(f.y * 0.4 + i * 0.7) * np.clip(u, 0, 1)) / np.maximum(0.1, w)
            for lim, c in ((1.0, RED), (0.72, FIRE), (0.4, GOLD)): f.put(tail & (o < lim), c)
            b = np.hypot(f.x - sx, (f.y - sy) * np.where(f.y < sy, 0.72, 1.0))
            for lim, c in ((z + 0.7, FIRE), (z, GOLD), (z * 0.62, WHITE)): f.put(b < lim, c)
        else:   # and it goes out: two last sparks
            for k in range(3):
                s = t - 1.35
                if s < 0.16 + 0.05 * k: f.put((np.floor(f.x) == math.floor(rx + 3 * math.sin(5.2) + (k - 1) * 9 * s)) & (np.floor(f.y) == math.floor(ry - 82 - 10 * s + 34 * s * k)), GOLD if s < 0.07 else RED)
        fr.append(f)
    fxkit.save(out, "ash_fall", fr, FPS, (PX, PY))


main()
