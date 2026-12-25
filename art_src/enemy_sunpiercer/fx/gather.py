"""His entrance, sheet enter_ash, 60 fps, one cell = one art px: a drop of fire falls straight down on the stones, ash whirls in round it and builds him from the feet to the hood while the drop climbs inside him; at his chest it opens
into the ring. At THERE the rig takes over (rig/tools/archer_enter.py), the picture is that clip's own pose. Usage: python -I gather.py <vfx dir> <source dir> <rig dir>   (pivot = his place)"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1] / "rig/tools")]
import fxkit  # noqa: E402
from archer_anims import MODULES  # noqa: E402,F401
from archer_enter import ENTER_SEC, THERE  # noqa: E402
from fires import DEEP, F, FIRE, GOLD, RED, WHITE  # noqa: E402

FPS, G = 60, 4; W, H, PX, PY = 250, 186, 128, 176
GREY = [(24, 20, 23), (44, 38, 42), (66, 58, 62), (92, 83, 86)]
SOOT = [(15, 12, 15), (27, 22, 25), (42, 35, 38), (62, 52, 55)]      # the whirl: as dark as his armour
LAND, GROW, TOP = 0.17, 0.24, 0.80            # the drop is down; the first ash holds; the hood is closed


def world(rig: dict, pose: dict, n: str) -> np.ndarray:
    P = {p["name"]: p for p in rig["parts"]}; p = P[n]; q = P[p["parent"]]["pivot"] if p["parent"] else (0, 0); dx, dy, r = pose.get(n, (0, 0, 0)); c, s = math.cos(math.radians(r)), math.sin(math.radians(r)); m = np.array([[c, -s, p["pivot"][0] - q[0] + dx], [s, c, p["pivot"][1] - q[1] + dy], [0, 0, 1]])
    return world(rig, pose, p["parent"]) @ m if p["parent"] else m


def picture(rd: Path) -> tuple:
    """The rig just after THERE, one cell = one art px; which cells are the bow; where the ring and the bow's grip are."""
    rig = json.loads((rd / "rig.json").read_text()); a = rig["anims"]["enter"]; t = THERE + 0.012; pose = {}
    for tr in a["tracks"]:
        ks = [[k[0], *(list(k[1:-1] if isinstance(k[-1], str) else k[1:]) + [0, 0, 0, 1, 1][len(k) - (2 if isinstance(k[-1], str) else 1):])] for k in tr["keys"]]; j = next((i for i in range(1, len(ks)) if t <= ks[i][0]), len(ks) - 1); p, q = ks[max(0, j - 1)], ks[j]; u = min(1.0, max(0.0, (t - p[0]) / max(1e-6, q[0] - p[0]))); pose[tr["part"]] = tuple(p[i] + (q[i] - p[i]) * u for i in (1, 2, 3))
    ox, oy = rig["ground"][0] / G - PX, rig["ground"][1] / G - PY; im = Image.new("RGBA", (W, H)); bow = np.zeros((H, W), bool); at = lambda n, l: (lambda r: (r[0] / G - ox, r[1] / G - oy))(world(rig, pose, n) @ (l[0], l[1], 1))
    for p in sorted(rig["parts"], key=lambda q: q["z"]):
        n = p["name"]
        if n[:2] != "s_": continue
        o = np.eye(3); o[0, 2], o[1, 2] = p["origin"][0] - p["pivot"][0], p["origin"][1] - p["pivot"][1]; m = np.array([[1 / G, 0, -ox], [0, 1 / G, -oy], [0, 0, 1]]) @ world(rig, pose, n) @ o; pic = Image.open(rd / p["texture"]).convert("RGBA").transform((W, H), Image.AFFINE, tuple(np.linalg.inv(m)[:2].flatten()), Image.NEAREST); im.alpha_composite(pic); on = np.array(pic)[..., 3] > 127; bow[on] = n == "s_bow"
    q = np.array(im); q[..., 3] = (q[..., 3] > 127) * 255; return q, bow, at(*rig["fx_points"]["ring"]), at("s_bow", (0, 0))


NET = np.random.default_rng(33).random((64, 21))


def skin(a: np.ndarray, b: np.ndarray, w: int) -> np.ndarray:
    """Smooth noise that comes round again after w steps of a."""
    i, j = np.floor(a).astype(int), np.floor(b).astype(int); u, v = a - i, b - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); q = lambda y, x: NET[y % 64, x % w]
    return (q(j, i) * (1 - u) + q(j, i + 1) * u) * (1 - v) + (q(j + 1, i) * (1 - u) + q(j + 1, i + 1) * u) * v


def main() -> None:
    out = Path(sys.argv[1]); pic, bow, (rx, ry), (bx, by) = picture(Path(sys.argv[3])); rng = np.random.default_rng(21); yy, xx = np.mgrid[0:H, 0:W]; body = pic[..., 3] > 0; lum = pic[..., :3].max(-1).astype(int); grit = rng.random((H, W)); clump = np.kron(rng.random((H // 3 + 1, W // 3 + 1)), np.ones((3, 3)))[:H, :W]
    ys = np.nonzero(body & ~bow)[0]; up = np.clip((PY - yy) / (PY - ys.min()), 0, 1); held = GROW + (TOP - GROW - 0.07) * up ** 0.92 + 0.06 * clump + 0.025 * grit       # when each cell of him holds
    far = np.hypot(xx - bx, yy - by); held[bow] = 0.66 + 0.19 * (far[bow] / max(1.0, far[bow].max())) + 0.02 * clump[bow]                                             # the bow last, out of his fist to its tips
    cells = [(int(y), int(x)) for y, x in zip(*np.nonzero(body)) if rng.random() < (0.5 if not bow[y, x] else 0.18)]; P = []
    for y, x in cells:   # a flake: it comes in along the stones, goes round him as it climbs, and stays
        P.append((y, x, float(held[y, x]), rng.uniform(0.20, 0.36), rng.uniform(0, 2 * math.pi), rng.uniform(50, 116), rng.uniform(3.6, 5.6), rng.uniform(0, 14), int(rng.integers(0, 3)), rng.random() < 0.16, int(rng.choice([0, 1, 2, 3], p=[0.45, 0.25, 0.15, 0.15]))))
    storm = []           # the whirl itself: three torn arms that close in as they climb, all of it gone into him by the time the hood closes
    for _ in range(700):
        arm = int(rng.integers(0, 3)); t0 = rng.uniform(0.02, 0.44); storm.append((t0, min(rng.uniform(0.30, 0.52), 0.84 - t0), arm * 2 * math.pi / 3 + rng.normal(0, 0.34), rng.uniform(66, 118), rng.uniform(5, 13), rng.uniform(14, 112) * (0.45 + 0.55 * t0 / 0.44), int(rng.integers(0, 4)), rng.random() < 0.10, int(rng.choice([1, 2, 3, 4], p=[0.4, 0.3, 0.2, 0.1]))))
    loose = [(rng.uniform(-16, 22), rng.uniform(-104, -20), rng.uniform(-14, 26), rng.uniform(8, 34), rng.uniform(0, 0.06), int(rng.integers(0, 3))) for _ in range(46)]
    sparks = [(math.radians(rng.uniform(-168, -12)), rng.uniform(60, 190), rng.uniform(0.16, 0.36)) for _ in range(20)]; veins = [(a, rng.uniform(16, 34), rng.random(9)) for a in (-2, 24, 66, 118, 158, 183, 208, 332)]; fr = []

    def dot(f, X, Y, c) -> None:
        if 0 <= Y < H and 0 <= X < W: f.a[int(Y), int(X)] = (*c, 255)

    def flake(f, X, Y, tone, big, s, ember, near) -> None:
        c = (FIRE if near > 0.55 else RED) if ember else GREY[min(3, tone + (1 if near > 0.5 else 0))]; dot(f, X, Y, c)
        for ex, ey in ((1, 0), (0, 1), (1, 1))[:big]:
            if (int(s * 15) + int(X)) % 3: ex, ey = ey, -ex
            dot(f, X + ex, Y + ey, c if ember else GREY[max(0, tone - (ey > 0))])
    for i in range(int(1.22 * FPS)):
        t = i / FPS; f = F(W, H); climb = min(1.0, max(0.0, (t - LAND - 0.05) / (TOP + 0.01 - LAND - 0.05))); climb = climb * climb * (3 - 2 * climb); sx = rx; sy = PY - 3 + (ry - PY + 3) * climb
        if LAND <= t < 0.62:   # the stones crack where it struck; fire runs out along the cracks and dies back
            s = t - LAND; g = min(1.0, s / 0.09)
            for a, L, w in veins:
                q = math.radians(a)
                for k in range(int(L * g)):
                    u = k / L; X = rx + math.cos(q) * k * 1.5 + 2.2 * (w[int(u * 8)] - 0.5) * 3; Y = PY - 1 + math.sin(q) * k * 0.34; h = 1.25 - s / 0.45 - u * 0.75
                    if h > 0: dot(f, X, Y, WHITE if h > 0.95 else GOLD if h > 0.75 else FIRE if h > 0.45 else RED if h > 0.2 else DEEP)
        back, fore = [], []
        for y, x, t1, dur, a0, R, w, low, tone, ember, big in P:
            s = t - (t1 - dur)
            if s < 0 or s >= dur: continue
            u = s / dur; e = u ** 1.9; a = a0 - w * u; r = R * (1 - u) ** 0.8; X = rx + (x - rx) * e + math.cos(a) * r; Y = (PY - 1 - low * (1 - u)) * (1 - e) + y * e + math.sin(a) * r * 0.16; (back if math.sin(a) < 0 else fore).append((X, Y, tone, big, s, ember, max(0.0, 1 - math.hypot(X - sx, (Y - sy)) / 34)))
        gust = []
        for t0, dur, a0, R, r1, top, tone, ember, n in storm:
            s = t - t0
            if not 0 <= s < dur: continue
            u = s / dur; a = a0 - 6.4 * t - 2.6 * u; r = R + (r1 - R) * u ** 1.25; X = rx + math.cos(a) * r; Y = PY - 2 - top * u ** 1.15 + math.sin(a) * r * 0.17; gust.append((math.sin(a), X, Y, math.sin(a), tone, ember, n, max(0.0, 1 - math.hypot(X - sx, Y - sy) / 40) * (t >= LAND)))
        def ribbons(side) -> None:   # the whirl as a body: a torn skin of ash turning round him, wider at the top; it stands up past his hood, closes in on him and is gone from the feet upwards
            if not 0.06 < t < 0.84: return
            rise = 1 - (1 - min(1.0, (t - 0.06) / 0.30)) ** 2; shut = max(0.0, (t - 0.44) / 0.40); tall = 128 * rise * (1 - 0.12 * shut); v = (PY + 2 - f.y) / max(8.0, tall)
            R = (20 + 46 * np.clip(v, 0, 1.1) ** 0.9) * (0.70 + 0.30 * rise) * (1 - 0.62 * shut) + 2.5 * np.sin(v * 9 - t * 22); R = R * (0.86 + 0.28 * skin(v * 26 + 9 * t, 0 * v + (3.5 if side else 8.5), 21)); mid = rx + 5 * np.sin(v * 4 - t * 9) * np.clip(v, 0, 1); q = (f.x - mid) / R; inside = (np.abs(q) < 1) & (v > 0) & (v < 1.06)
            th = np.arcsin(np.clip(q, -1, 1)); th = math.pi - th if side else th; k = th / (2 * math.pi) - (1.55 * t + 0.10 * t * t) * 1.5 + 0.85 * v                          # turning, and drawn out aslant as it climbs
            n = 0.66 * skin(k * 7, v * 15 + 3 * t, 7) + 0.34 * skin(k * 21, v * 34 + 5 * t, 21) + 0.16 * np.abs(q) ** 3 + 0.05 * (grit - 0.5)
            thr = (0.55 if side else 0.585) + 0.5 * np.clip((v - 0.80) / 0.26, 0, 1) + 0.9 * np.clip((shut * 1.12 - v) / 0.22, 0, 1) + 0.16 * shut; m = inside & (n > thr); near = (1 - np.hypot(xx - sx, yy - sy) / 40) * (t >= LAND)
            for lim, c in ((0.0, 0), (0.05, 0 if side else 1), (0.13, 1 if side else 2), (0.23, 1 if side else 3)): f.put(m & (n > thr + lim), SOOT[c])
            f.put(m & (near > 0.18) & (n < thr + 0.09), DEEP); f.put(m & (near > 0.36) & (n < thr + 0.12), RED); f.put(m & (near > 0.62) & (n < thr + 0.10), FIRE)
        def blow(side) -> None:   # each a short streak along its way
            for z, X, Y, way, tone, ember, n, near in gust:
                if (z < 0) != side: continue
                c = (GOLD if near > 0.7 else FIRE if near > 0.35 else RED) if ember else GREY[max(0, min(3, tone - (1 if side else 0) + (1 if near > 0.45 else 0)))]
                for k in range(max(1, int(round(n * abs(way))))): dot(f, X - math.copysign(k, way), Y, c if k < 2 or ember is False else DEEP)
        ribbons(True); blow(True)
        for q in back: flake(f, *q)
        if t < THERE + 0.010:   # a frame longer than needed: the rig stands in the same pose under it
            stay = body & (held <= t); f.a[stay] = pic[stay]; glow = np.hypot(xx - sx, (yy - sy) * 0.8); young = t - held
            heat = 1 - glow / 27 + 0.16 * (grit - 0.5) - 0.5 * max(0.0, (t - TOP) / (THERE - TOP))                    # the drop shines through him: embers, no brown
            for lim, dark, lit in ((0.0, (40, 15, 15), DEEP), (0.34, DEEP, RED), (0.62, RED, FIRE)): m = stay & ~bow & (heat > lim); f.put(m, dark); f.put(m & (lum > 74), lit)
            f.put(stay & (young < 0.09) & (grit > 0.35), GREY[2]); f.put(stay & (young < 0.055 + 0.05 * clump) & (clump > 0.35), DEEP); f.put(stay & (young < 0.035) & (grit > 0.45), RED); f.put(stay & (young < 0.02) & (grit > 0.6), FIRE)
            f.put(stay & bow & (young < 0.05), FIRE); f.put(stay & bow & (young < 0.025), GOLD)
        for q in fore: flake(f, *q)
        blow(False); ribbons(False)
        if t < LAND:   # the drop: it falls straight down, faster and faster, a long tail over it
            q = t / LAND; Y = -6 + (PY - 2 + 6) * q ** 1.7; L = 16 + 46 * q; u = (Y - f.y) / L; tail = (u > 0) & (u < 1); wd = 3.6 * np.sqrt(np.clip(1 - u, 0, 1)) * (0.5 + 0.7 * np.roll(grit, 5 * i, 0))
            for lim, c in ((1.0, RED), (0.66, FIRE), (0.36, GOLD)): f.put(tail & (np.abs(f.x - rx) < wd * lim), c)
            b = np.hypot(f.x - rx, (f.y - Y) * 0.8)
            for lim, c in ((4.4, FIRE), (3.5, GOLD), (2.3, WHITE)): f.put(b < lim, c)
        elif t < THERE:   # on the stones, then climbing inside him
            z = 3.6 + 1.6 * max(0.0, 1 - (t - LAND) / 0.1); o = max(0.0, (t - TOP) / (THERE - TOP)); b = np.hypot(f.x - sx, f.y - sy); lick = (np.abs(f.x - sx - 1.2 * np.sin(f.y * 0.5 - t * 40)) < 2.2 * (1 - (sy - f.y) / 11) * (0.5 + grit)) & (f.y < sy) & (f.y > sy - 11)
            if o <= 0:
                f.put(lick, FIRE)
                for lim, c in ((z + 0.9, FIRE), (z, GOLD), (z * 0.62, WHITE)): f.put(b < lim, c)
            else:   # it opens: a bead no more, a ring round a hole
                R = 3.0 + 1.6 * o
                for lim, c in ((2.2, FIRE), (1.4, GOLD), (0.7, WHITE)): f.put(np.abs(b - R) < lim, c)
                f.put(b < R - 1.6, (16, 9, 12))
        s = t - LAND
        if 0 <= s < 0.36:
            for a, v, life in sparks:
                if s < life: X, Y = rx + math.cos(a) * v * s * 0.8, PY - 3 + math.sin(a) * v * s + 330 * s * s; h = 1 - s / life; (dot(f, X, Y, WHITE if h > 0.8 else GOLD if h > 0.55 else FIRE if h > 0.3 else RED), dot(f, X - math.cos(a), Y - math.sin(a), FIRE if h > 0.5 else DEEP)) if Y < PY + 2 else None
        s = t - THERE + 0.03   # the ring catches: a crown of torn tongues leaps out of it, upwards, and is gone; what does not belong to him sifts down
        if 0 <= s < 0.25:
            q = s / 0.25; g = min(1.0, s / 0.05)
            for lim, c in ((1.0, RED), (0.68, FIRE), (0.38, GOLD)):
                for j, (a, L) in enumerate(((-90, 27), (-66, 19), (-114, 20), (-40, 14), (-140, 15), (-12, 9), (-168, 9))):
                    d = math.radians(a); L = L * g * (1 - 0.25 * q); lo = 4.5 + L * 1.1 * max(0.0, q - 0.3); u = (f.x - rx) * math.cos(d) + (f.y - ry) * math.sin(d); v = -(f.x - rx) * math.sin(d) + (f.y - ry) * math.cos(d) + 1.6 * np.sin(u * 0.35 - t * 30 + j * 2)
                    k = np.clip((u - lo) / max(1.0, L), 0, 1); wd = 3.3 * (1 - k) ** 0.8 * (1 - 0.55 * q) * (0.6 + 0.6 * np.roll(grit, 3 * i + 7 * j, 0)); f.put((u > lo) & (k < 1) & (np.abs(v) < wd * lim), c)
            for k in range(14):
                a = math.radians(-160 + 140 * ((k * 0.618) % 1)); v = 90 + 120 * ((k * 0.37) % 1); X, Y = rx + math.cos(a) * (5 + v * s), ry + math.sin(a) * (5 + v * s) + 160 * s * s
                if q < 0.55 + 0.45 * ((k * 0.71) % 1): dot(f, X, Y, GOLD if q < 0.35 else FIRE if q < 0.7 else RED)
        for dx, dy, vx, vy, t0, tone in loose:
            s = t - THERE - t0
            if 0 <= s and dy + vy * s + 260 * s * s < -1 and grit[int(-dy), int(dx) + 30] > s / 0.34 - 0.35: X, Y = rx + dx + vx * s + 1.4 * math.sin(s * 12 + dx), PY + dy + vy * s + 260 * s * s; dot(f, X, Y, RED if s < 0.05 and tone == 0 else GREY[tone]); dot(f, X + 1, Y, GREY[max(0, tone - 1)])
        fr.append(f)
    fxkit.save(out, "enter_ash", fr, FPS, (PX, PY))


main()
