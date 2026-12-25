"""The Gargoyle comes in, 60 fps: python -I waking.py <rig dir> <out dir>   (after build_gargoyle.py: it draws the pose the clip "enter" starts in)
  statue   the stone figure on its block, one picture: it stands there while the hero comes in
  waking   twice something strikes the shell from inside: it jolts, cracks run out of the chest and glow for a moment; then it bursts, the pieces of that very
           picture fly off him, fall, lie and wear away, and the ash he was walled in with blows out
Pivot = the ground under him, as the rig's own."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1] / "rig" / "tools")]
import gargoyle_anims as ga  # noqa: E402
import gargoyle_pose as vp  # noqa: E402
from fxkit import INK, Frame, save  # noqa: E402
from rigpic import RigPic  # noqa: E402

RIG, OUT = Path(sys.argv[1]), Path(sys.argv[2])
W, H, PX, PY = 150, 108, 74.0, 92.0
STONE = [(52, 56, 64), (90, 94, 100), (130, 132, 134), (172, 170, 164)]
GLOW, HOT, ASH = (222, 120, 44), (255, 206, 120), [(74, 72, 76), (110, 106, 106), (150, 144, 140)]
BREAK, JOLTS, SECS = ga.WAKES, (0.12, 0.32), 1.2
r = np.random.default_rng(41)


def shell() -> np.ndarray:
    pic = RigPic(RIG, vp)
    a = pic.draw(pic.pose_at("enter", 0.0), W, H, PX, PY)
    m = a[..., 3] > 0
    fat = m.copy()
    for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): fat |= np.roll(m, d, ax)
    lum = a[..., :3].astype(float).mean(-1)
    q = np.searchsorted(np.quantile(lum[m], [0.30, 0.58, 0.84]), lum)
    out = np.zeros((H, W, 4), np.uint8)
    out[fat] = (*INK, 255)
    for i, c in enumerate(STONE): out[m & (q == i)] = (*c, 255)
    # the block under his feet: a lit upper edge, a chipped corner, a seam
    x0, x1, y0 = int(PX) - 27, int(PX) + 25, int(PY) - 5
    for y in range(y0, y0 + 10):
        for x in range(x0 - (y > y0 + 6) * 3, x1 + (y > y0 + 6) * 3):
            if y == y0 and (x < x0 + 3 or x > x1 - 3): continue
            c = STONE[3] if y == y0 or y == y0 + 7 else STONE[2] if y in (y0 + 1,) else STONE[1] if y < y0 + 6 else STONE[0] if y in (y0 + 6, y0 + 9) else STONE[1]
            if y in (y0 + 3, y0 + 4) and (x * 7 + y * 3) % 23 == 0: c = STONE[0]
            out[y, x] = (*c, 255)
    return out


SHELL = shell()
MASK = SHELL[..., 3] > 0
yy, xx = np.mgrid[0:H, 0:W]
CHEST = (PX - 2.0, PY - 34.0)


def crack(x: float, y: float, a: float, n: int) -> list:
    out = []
    for i in range(n):
        a += r.normal(0, 0.5)
        x, y = x + math.cos(a), y + math.sin(a)
        if not (0 <= int(x) < W and 0 <= int(y) < H and MASK[int(y), int(x)]): break
        out.append((int(x), int(y), i))
        if i > 6 and r.uniform() < 0.09: out += [(p, q, i + k) for p, q, k in crack(x, y, a + r.choice([-1, 1]) * 1.1, n // 3)]
    return out


FIRST = [crack(*CHEST, a, 17) for a in (-2.0, 0.3, 2.3)]
SECOND = [crack(*CHEST, a, 46) for a in (-2.6, -1.5, -0.5, 0.8, 1.6, 2.7)]
seeds = [(x, y) for x, y in ((r.uniform(20, W - 20), r.uniform(10, H - 8)) for _ in range(900)) if MASK[int(y), int(x)]][:40]
WHO = np.argmin([(xx - x) ** 2 + (yy - y) ** 2 for x, y in seeds], 0)


def pieces() -> list:
    out = []
    for i in range(len(seeds)):
        m = MASK & (WHO == i)
        if m.sum() < 5: continue
        cx, cy = xx[m].mean(), yy[m].mean()
        dx, dy = cx - CHEST[0], cy - CHEST[1]
        d = math.hypot(dx, dy) + 1e-6
        v = r.uniform(70, 150)
        low = cy > PY - 7
        vel = (dx / d * v * (0.35 if low else 1.0) + r.uniform(-12, 12), (dy / d * v * 0.5 - r.uniform(40, 95)) * (0.25 if low else 1.0))
        if not low and abs(dx) < 14: vel = ((1 if dx >= 0 else -1) * r.uniform(75, 120), vel[1])     # aside, never down across his face
        a = SHELL.copy()
        a[~m] = 0
        out.append((a, cx, cy, vel, r.uniform(-9, 9) * (0.2 if low else 1.0), PY + r.uniform(0, 7), max(1.0, (yy[m].max() - yy[m].min()) / 2.6)))
    return out


PIECES = pieces()
BLOW = [(r.uniform(-1, 1), r.uniform(0, 1), r.uniform(3, 8), r.uniform(0, 0.08), r.uniform(0.3, 0.55)) for _ in range(34)]
GRIT = [(r.uniform(-22, 22), r.uniform(-52, -12), JOLTS[k % 2] + r.uniform(0, 0.06)) for k in range(22)]
NOISE = r.uniform(0, 1, (H, W))


def lump(f: Frame, p: tuple, t: float) -> None:
    a, cx, cy, (vx, vy), w, floor, half = p
    g = 460.0
    land = (-vy + math.sqrt(max(0.0, vy * vy + 2 * g * max(0.0, floor - half - cy)))) / g
    u = min(t, land)
    x = cx + vx * u + vx * 0.10 * (1 - math.exp(-9 * max(0.0, t - land)))
    y = cy + vy * u + g * u * u / 2
    q = w * u
    c, s = math.cos(q), math.sin(q)
    i = np.floor((f.x - x) * c + (f.y - y) * s + cx).astype(int)
    j = np.floor(-(f.x - x) * s + (f.y - y) * c + cy).astype(int)
    ok = (i >= 0) & (j >= 0) & (i < W) & (j < H)
    b = np.zeros_like(f.a)
    b[ok] = a[j[ok], i[ok]]
    m = b[..., 3] > 0
    worn = max(0.42, land + 0.06)     # only what lies there wears away
    if t > worn: m &= NOISE > (t - worn) / 0.2
    f.a[m] = b[m]


def waking() -> list:
    fr = []
    for k in range(int(SECS * 60)):
        f, t = Frame(W, H), k / 60
        if t < BREAK - 1e-6:
            sh = 0
            for n, j in enumerate(JOLTS):
                if 0 <= t - j < 0.10: sh = [1, 1, -1, -1, 1, 0][int((t - j) * 60) % 6] * (1 + n)
            f.a = np.roll(SHELL, sh, 1).copy()
            for group, j in ((FIRST, JOLTS[0]), (SECOND, JOLTS[1])):
                for line in group:
                    for x, y, i in line:
                        if t - j < i * 0.0026 or t < j: continue
                        age = t - j - i * 0.0026
                        last = t > BREAK - 0.06
                        f.a[y, (x + sh) % W] = (*(HOT if last or age < 0.035 else GLOW if age < 0.11 else INK), 255)
            for x, y, t0 in GRIT:
                q = t - t0
                if 0 < q < 0.4 and y + 230 * q * q < 2: f.put((np.abs(f.x - PX - x) < 0.6) & (np.abs(f.y - PY - y - 230 * q * q) < 0.6), STONE[2])
        else:
            q = t - BREAK
            for n, c in enumerate(ASH):
                for sx, up, R, t0, life in BLOW:
                    u = (q - t0) / life
                    if not 0 < u < 1: continue
                    rad = R * (0.5 + 0.7 * min(1.0, u * 3)) - n * 1.7
                    if rad < 0.7: continue
                    e = 1 - (1 - u) ** 2.6
                    x, y = PX + sx * (9 + 52 * e), PY - 4 - up * 44 * (0.6 + 0.4 * e) - n * 0.8
                    f.put(((f.x - x) ** 2 + ((f.y - y) / 0.75) ** 2 <= rad * rad) & (NOISE > u * 1.3 - 0.25), c)
            # he is seen through the middle of it: the ash is blown aside, not over his face
            hole = ((f.x - PX) / 30) ** 2 + ((f.y - PY + 34) / 34) ** 2 < 1 if q > 0.05 else np.zeros((H, W), bool)
            f.put(hole, (0, 0, 0), 0)
            for p in PIECES: lump(f, p, q)
        fr.append(f)
    return fr


one = Frame(W, H)
one.a = SHELL.copy()
save(OUT, "statue", [one], 10.0, (PX, PY), True)
save(OUT, "waking", waking(), 60.0, (PX, PY))
