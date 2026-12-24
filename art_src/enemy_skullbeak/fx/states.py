"""The Skullbeak's state effects (60 fps, on its own pixel): python -I states.py <out dir>   (assets/sprites/vfx/enemy_skullbeak)
  feather_puff  a blow tears plumes loose: dark blood and a gust of black feathers driven back past the body (0.75 s)
  stun_crows    three small crows wheeling over the hanging skull, red eyed, the far ones behind (1.6 s loop)
  dust_puff     dust, grit and shaken feathers as the body crashes down (0.7 s)
  lift_gust     the wings press the air flat over the stones as it throws itself up (0.55 s)
  feather_fall  the death: the body comes apart into black feathers and smoke that whirl up and away (1.3 s)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from plume import COAL, DUST, INK, NIGHT, RED, SHEEN, SLATE, Pic, save, smoke_tex  # noqa: E402

OUT = Path(sys.argv[1])
FPS = 60.0


class Flock:
    """Feathers thrown from a place, slowed by the air, then rocking down like leaves."""

    def __init__(self, r, n, at, spread, ang, speed, size, drag=5.0, fall=34.0, lift=0.0, t0=(0.0, 0.0)):
        self.f = [dict(x=at[0] + r.uniform(-spread[0], spread[0]), y=at[1] + r.uniform(-spread[1], spread[1]), a=math.radians(r.uniform(*ang)), v=r.uniform(*speed),
                       L=r.uniform(*size), ph=r.uniform(0, 6.28), w=r.uniform(4.5, 7.5), a0=r.uniform(0, 360), sp=r.choice([-1, 1]) * r.uniform(200, 460), t0=r.uniform(*t0),
                       bend=r.uniform(-3.4, 3.4), s=i, tone=int(r.random() < 0.4)) for i, _ in enumerate(range(n))]
        self.drag, self.fall, self.lift = drag, fall, lift

    def draw(self, p: Pic, t: float, life: float, floor: float = 1e9) -> None:
        for f in self.f:
            u = t - f["t0"]
            if u < 0 or u > life: continue
            d = f["v"] * (1 - math.exp(-self.drag * u)) / self.drag
            sway = math.sin(f["w"] * u + f["ph"]) * min(1.0, u * 2.5)
            x, y = f["x"] + d * math.cos(f["a"]) + 5 * sway, f["y"] + d * math.sin(f["a"]) + self.fall * u * u * 0.9 - self.lift * u
            spin = f["a0"] + f["sp"] * (1 - math.exp(-3.5 * u)) / 3.5
            k = min(1.0, (life - u) / 0.16)      # they thin out to a quill, never fade
            on = y >= floor - 1
            p.feather(x, min(y, floor), spin if not on else (0 if math.cos(math.radians(spin)) > 0 else 180), f["L"] * (0.7 + 0.3 * k), max(2.6, f["L"] * 0.44 * k), f["bend"] + 1.6 * sway,
                      (math.cos(f["w"] * 0.8 * u + f["ph"]) * 0.75 + 0.25 * (1 if f["s"] % 2 else -1)) if not on else 0.6, f["tone"], seed=f["s"])


def feather_puff() -> None:
    r = np.random.default_rng(5)
    W, H, cx, cy = 132, 104, 44, 50
    fl = Flock(r, 15, (cx, cy), (7, 11), (-62, 38), (110, 330), (13, 22))
    dr = [(math.radians(r.uniform(-55, 30)), r.uniform(90, 230), r.uniform(1.4, 3.0)) for _ in range(13)]
    tex = smoke_tex(128, 160, 9, 2)
    bl = [(r.uniform(-8, 8), r.uniform(-14, 14), math.radians(r.uniform(-40, 30)), r.uniform(60, 150), r.uniform(6, 12)) for _ in range(9)]
    fr = []
    for k in range(45):
        p, t = Pic(W, H), k / FPS
        u = t / 0.5
        if u < 1: p.puff([(cx + x + v * (1 - math.exp(-6 * t)) / 6 * math.cos(a), cy + y + v * (1 - math.exp(-6 * t)) / 6 * math.sin(a) - 8 * u, R * (0.5 + 0.8 * min(1, u * 2.4))) for x, y, a, v, R in bl],
                         tex, (t * 90, -t * 30), 0.1 + 0.75 * u, (INK, COAL, NIGHT))
        fl.draw(p, t, 0.74)
        for a, v, w in dr:
            if t > 0.42: break
            vx, vy = v * math.cos(a), v * math.sin(a) + 420 * t
            p.drop(cx + v * math.cos(a) * t, cy + v * math.sin(a) * t + 210 * t * t, vx, vy, w * (1 - t / 0.5))
        fr.append(p)
    save(OUT, "feather_puff", fr, FPS, (cx, cy))


def crow(p: Pic, x: float, y: float, flap: float, near: bool, left: bool) -> None:
    """A crow on the wing, 13 to 15 px across: flap -1 (down) .. 1 (up)."""
    s, g = (1.15 if near else 0.85), (-1 if left else 1)
    body, light = (INK, SHEEN) if near else (COAL, SLATE)
    for sd in (-1, 1):
        ex, ey = x + sd * 8.0 * s, y - flap * 5.5 * s
        mx, my = x + sd * 4.2 * s, y - (flap * 0.55 + 0.4) * 4.6 * s
        p.stroke([(x, y, 3.0 * s), (mx, my, 3.2 * s), (ex, ey, 1.0)], body)
        p.stroke([(x + sd * 1.0, y - 0.8, 1.0), (mx, my - 1.0, 1.2), (ex, ey, 0.8)], light)
        for q in (0.55, 0.8, 1.0):
            p.stroke([(x + (ex - x) * q, y + (ey - y) * q, 1.2), (x + (ex - x) * q - g * 1.0, y + (ey - y) * q + 2.8 * s, 0.8)], body)
    p.stroke([(x - g * 5.0 * s, y + 1.6 * s, 2.4 * s), (x, y, 3.8 * s), (x + g * 4.0 * s, y - 1.0 * s, 3.0 * s)], body)
    p.stroke([(x + g * 4.6 * s, y - 0.8 * s, 1.6), (x + g * 7.2 * s, y + 0.2 * s, 0.8)], (168, 150, 118))
    p.dot(x + g * 4.0 * s, y - 1.6 * s, 1.0, RED)


def stun_crows() -> None:
    n, fr = 96, []
    for k in range(n):
        p = Pic(84, 46)
        for s, c, q in sorted((math.sin(math.tau * (k / n + q / 3)), math.cos(math.tau * (k / n + q / 3)), q) for q in range(3)):
            crow(p, 42 + 30 * c, 23 + 8.0 * s + 1.6 * math.sin(math.tau * (2 * k / n + q / 3)), math.sin(math.tau * (6 * k / n + q * 0.37)), s > -0.25, s > 0)
        fr.append(p)
    save(OUT, "stun_crows", fr, FPS, (42, 23), True)


def dust_puff() -> None:
    r = np.random.default_rng(3)
    W, H, cx, fy = 176, 62, 88, 56
    tex = smoke_tex(96, 192, 8, 7)
    pf = [(sg, r.uniform(14, 74), r.uniform(2, 15), r.uniform(7, 13), r.uniform(0, 0.06)) for sg in (-1, 1) for _ in range(11)]
    gr = [(r.uniform(-60, 60), r.uniform(-120, 120), r.uniform(60, 170), r.choice([1.0, 2.0, 2.0])) for _ in range(20)]
    fl = Flock(r, 12, (cx, fy - 8), (52, 5), (-150, -30), (90, 220), (12, 18), 4.5, 60)
    fr = []
    for k in range(48):
        p, t = Pic(W, H), k / FPS
        bl = []
        for sg, d, h, R, t0 in pf:
            u = (t - t0) / 0.62
            if 0 < u < 1: bl.append((cx + sg * (12 + d * (1 - (1 - u) ** 3)), fy - 2 - h * u, R * (0.35 + 0.85 * min(1.0, u * 2.2))))
        if bl: p.puff(bl, tex, (t * 40, -t * 26), 0.05 + 0.85 * max(0.0, t / 0.62 - 0.12), DUST)
        for x0, vx, vy, s in gr:
            y = fy - vy * t + 260 * t * t
            if y < fy + 1 and t < 0.6: p.dot(cx + x0 + vx * t, y, s, DUST[1] if s < 2 else (28, 28, 38))
        fl.draw(p, t, 0.76, fy)
        p.a[fy + 3:] = 0
        fr.append(p)
    save(OUT, "dust_puff", fr, FPS, (cx, fy))


def lift_gust() -> None:
    r = np.random.default_rng(8)
    W, H, cx, fy = 190, 54, 95, 46
    tex = smoke_tex(64, 200, 7, 4)
    pf = [(sg, r.uniform(24, 84), r.uniform(0, 9), r.uniform(4, 9)) for sg in (-1, 1) for _ in range(13)]
    ln = [(sg, r.uniform(10, 40), r.uniform(-9, 3), r.uniform(18, 40), r.uniform(0, 0.12)) for sg in (-1, 1) for _ in range(6)]
    fl = Flock(r, 9, (cx, fy - 6), (40, 4), (-160, -20), (110, 240), (11, 16), 4.5, 40)
    fr = []
    for k in range(36):
        p, t = Pic(W, H), k / FPS
        u = min(1.0, t / 0.55)
        p.puff([(cx + sg * (8 + d * (1 - (1 - u) ** 2.6)), fy - 1 - h * u, R * (0.4 + 0.8 * min(1, u * 2))) for sg, d, h, R in pf], tex, (t * 60, 0), 0.05 + 0.95 * u ** 1.3, DUST)
        for sg, d, h, L, t0 in ln:
            q = (t - t0) / 0.26
            if 0 < q < 1:
                a, b = cx + sg * (d + 60 * q), cx + sg * (d + 60 * q + L * math.sin(math.pi * q))
                p.stroke([(a, fy + h, 0.8), ((a + b) / 2, fy + h - 2.5, 1.6), (b, fy + h - 6 * q, 0.8)], SHEEN)
        fl.draw(p, t, 0.58, fy)
        fr.append(p)
    save(OUT, "lift_gust", fr, FPS, (cx, fy))


def feather_fall() -> None:
    r = np.random.default_rng(11)
    W, H, cx, fy = 208, 168, 104, 156
    tex = smoke_tex(192, 224, 11, 9)
    fl = []
    for i in range(74):
        x = r.uniform(-78, 78)
        top = 30 * max(0.0, 1 - abs(x) / 80) + 6
        fl.append(dict(x=x, y=-r.uniform(2, top), t0=max(0.0, 0.62 * (1 - (r.uniform(0, top) / 36)) * r.uniform(0.5, 1.0)), rise=r.uniform(56, 142), sw=r.uniform(8, 26), w=r.uniform(3.2, 6.0),
                       ph=r.uniform(0, 6.28), L=r.uniform(13, 23), a0=r.uniform(0, 360), sp=r.choice([-1, 1]) * r.uniform(120, 420), tone=int(r.random() < 0.35), s=i, dr=r.uniform(-26, 40)))
    bl = [(r.uniform(-66, 66), r.uniform(-20, -2), r.uniform(20, 70), r.uniform(8, 16), r.uniform(0, 0.4)) for _ in range(22)]
    fr = []
    for k in range(78):
        p, t = Pic(W, H), k / FPS
        sm = []
        for x, y, v, R, t0 in bl:
            u = (t - t0) / 0.8
            if 0 < u < 1: sm.append((cx + x * (1 - 0.35 * u) + 6 * math.sin(5 * t + x), fy + y - v * u, R * (0.4 + 0.8 * min(1, 2 * u)) * (1 - 0.3 * u)))
        if sm: p.puff(sm, tex, (t * 30, -t * 90), 0.1 + 0.7 * max(0.0, (t - 0.45) / 0.8), (INK, COAL, NIGHT))
        for f in fl:
            u = (t - f["t0"]) / 0.68
            if u <= 0 or u >= 1: continue
            e = u * u * (3 - 2 * u)
            x = cx + f["x"] * (1 - 0.45 * e) + f["sw"] * e * math.sin(f["w"] * t * 1.6 + f["ph"]) + f["dr"] * e
            y = fy + f["y"] - f["rise"] * (0.35 * u + 0.65 * u * u)
            k1 = min(1.0, u * 7, (1 - u) * 4.5)
            p.feather(x, y, f["a0"] + f["sp"] * u * 0.7, f["L"] * (0.6 + 0.4 * k1), max(2.6, f["L"] * 0.44 * k1), 3.0 * math.sin(f["w"] * t + f["ph"]), math.cos(6.0 * t + f["ph"]), f["tone"], seed=f["s"])
        p.a[fy + 4:] = 0
        fr.append(p)
    save(OUT, "feather_fall", fr, FPS, (cx, fy))


if __name__ == "__main__":
    pick = sys.argv[2:]
    for fn in (feather_puff, stun_crows, dust_puff, lift_gust, feather_fall):
        if not pick or fn.__name__ in pick: fn()
