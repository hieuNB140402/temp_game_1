"""Địa Ngục Xung Kích for the 64 x 64 samurai, in his own pixels (4.96 pt): the ground burns along his dash, and the level cut opens on the enemy
a beat after he has passed through it, armour plates thrown on forward. FxFlip sheets; prints the data/karma_fx.json layers for vfx_karma_rush.

  python -I make_rush_fx.py <game root> [preview.png]
"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fxkit import PX, RAMP, STEEL, GOLD, canvas, put, rim, sheet

GAME = sys.argv[1]


GW, GH = 30, 38            # one patch of burning ground (art px), pivot on the stones in the middle
GROW = [0.3, 0.7, 1.0, 1.0, 0.96, 0.9, 0.82, 0.72, 0.6, 0.46, 0.32, 0.18]
# the tongues of one patch: centre x, base half-width, full height, sway phase
# three layouts, so the patches along his path never repeat as a fence
TONGUES = {"a": [(15.0, 4.2, 30.0, 0.0), (9.5, 3.4, 20.0, 1.7), (20.5, 3.6, 23.0, 3.1), (5.0, 2.6, 12.0, 4.4), (25.0, 2.8, 14.0, 5.6), (12.5, 2.4, 15.0, 2.4)],
           "b": [(11.0, 3.8, 21.0, 0.9), (19.0, 3.4, 17.0, 2.6), (6.0, 2.6, 11.0, 4.0), (24.5, 2.6, 9.0, 5.1), (15.0, 2.4, 13.0, 3.3)],
           "c": [(17.0, 4.6, 34.0, 1.2), (10.0, 3.2, 16.0, 3.8), (23.0, 3.0, 19.0, 0.4), (5.5, 2.4, 9.0, 2.9), (13.5, 2.2, 22.0, 5.0)]}


def ground(frame, variant="a"):
    """Fire caught on the stones where he passed: a few tongues, wide and white-hot at the root, narrowing to wavering red tips that tear off
    and rise, over a glowing scorch; it flares, burns, and sinks back to embers (12 frames)."""
    im = canvas(GW, GH)
    g = GROW[frame]
    base = GH - 3
    heat = np.zeros((GH, GW))
    for cx, w0, h0, ph in TONGUES[variant]:
        h = h0 * g * (0.88 + 0.12 * math.sin(frame * 1.9 + ph * 2.0))
        for k in range(int(h) + 1):
            u = k / max(1.0, h)
            sway = 2.2 * u ** 1.4 * math.sin(ph + frame * 1.15 + u * 3.2)
            hw = w0 * (1.0 - u) ** 0.75 * (1.0 + 0.18 * math.sin(frame * 2.3 + k * 0.9 + ph))
            if hw < 0.35:
                continue
            y = base - k
            for x in range(GW):
                d = abs(x + 0.5 - (cx + sway)) / hw
                if d <= 1.0:
                    heat[y, x] = max(heat[y, x], (1.0 - u) ** 0.8 * (1.0 - 0.55 * d) * (0.75 + 0.25 * g))
        # the tip tears off into a blob or two that keep rising
        for j in range(2):
            rise = (frame * 2.6 + j * 5.0 + ph * 3.0) % 9.0
            by = base - h - 1.5 - rise
            bx = cx + 2.2 * math.sin(ph + frame * 1.15 + 3.2) + (j - 0.5) * 1.2
            if 0 <= by < GH and g > 0.25 and rise < 7.5:
                for dx, dy in ((0, 0), (1, 0), (0, -1)) if j == 0 else ((0, 0),):
                    xx, yy = int(bx + dx), int(by + dy)
                    if 0 <= xx < GW and 0 <= yy < GH:
                        heat[yy, xx] = max(heat[yy, xx], 0.22 - 0.02 * rise)
    for y in range(GH):
        for x in range(GW):
            v = heat[y, x]
            if v <= 0.0:
                continue
            c = 6 if v > 0.72 else 5 if v > 0.5 else 4 if v > 0.32 else 3 if v > 0.17 else 2
            put(im, x, y, RAMP[c])
    rim(im, RAMP[1])
    r = np.random.default_rng(40 + frame + 13 * ord(variant))
    for x in range(3, GW - 3):   # the stones glow under it, then go dark
        edge = 1.0 - abs(x - GW / 2) / (GW / 2)
        c = 4 if (edge > 0.4 and g > 0.6) else 3 if g > 0.3 else 2
        put(im, x, base + 1, RAMP[c]); put(im, x, base + 2, RAMP[max(1, c - 2)])
    for _ in range(int(3 + 6 * (1 - g))):   # embers lifting off as it dies
        put(im, r.uniform(3, GW - 3), base - r.uniform(2, 34 * (1.1 - g)), RAMP[int(r.integers(4, 7))])
    return im


W, H = 212, 120
CX, CY = 122, 60            # the enemy; the cut runs from his home (X0) to where he brakes (X1)
X0, X1 = -112, 28
ANG = math.radians(-2.0)   # level: the cut he drew flat as he passed
DIR = np.array([math.cos(ANG), math.sin(ANG)])
NOR = np.array([-DIR[1], DIR[0]])


_R = np.random.default_rng(5)
_FLAME = np.convolve(_R.uniform(0, 1, 200) ** 2, np.ones(3) / 3, "same")   # uneven tongue heights along the cut, smoothed


def tongue(a, frame):
    i = int(a + 100 + frame * 3) % 200   # the tongues crawl back along the cut as it burns
    j = int(a + 100 - frame * 2) % 200
    return max(0.0, 1.6 * _FLAME[i] + 0.8 * _FLAME[j] - 0.35)


def cut_line(im, x0, x1, half, gap=0.0, shift=0, tongues=0.0, frame=0):
    """The cut: a level band from x0 to x1 (art px along the line from the centre), `half` thick each side, opened by `gap`."""
    for y in range(H):
        for x in range(W):
            q = np.array([x + 0.5 - CX, y + 0.5 - CY])
            a, n = float(q @ DIR), float(q @ NOR)
            if not (x0 <= a <= x1):
                continue
            taper = min(1.0, (a - x0) / 10.0, (x1 - a) / 14.0)
            hw = half * taper
            d = abs(n) - gap
            if d < 0:
                continue
            lick = 0.0
            if n < 0 and tongues > 0:
                lick = tongues * tongue(a, frame)
            if d <= hw + lick:
                v = d / max(0.5, hw)
                c = 6 if v < 0.35 else 5 if v < 0.7 else 4 if v < 1.0 else 3 if v < 1.6 else 2
                put(im, x, y, RAMP[max(1, c + shift)])


def shards(im, frame, n=12):
    r = np.random.default_rng(11)
    for i in range(n):
        a0 = float(r.uniform(-40, 10))
        vx, vy = float(r.uniform(5.0, 11.0)), float(r.uniform(-5.0, 4.0))
        t = frame - 2
        if t < 0:
            return
        x = CX + a0 + vx * t
        y = CY + vy * t + 0.9 * t * t
        col = STEEL[3] if i % 3 else GOLD[2]
        dark = STEEL[1] if i % 3 else GOLD[1]
        big = i % 2 == 0
        for dx, dy in ((0, 0), (1, 0)) + (((0, 1), (1, 1)) if big else ()):
            put(im, x + dx, y + dy, col if dy == 0 else dark)


def sparks(im, frame):
    r = np.random.default_rng(29 + frame)
    for _ in range(26):
        a = float(r.uniform(-10, 30)) + frame * 6
        n = float(r.normal(0, 3 + frame))
        p = np.array([CX, CY]) + DIR * a + NOR * n
        ln = int(r.integers(2, 5))
        for k in range(ln):
            q = p + DIR * k
            put(im, q[0], q[1], RAMP[6 - min(3, k + frame - 2)])


def line(frame):
    """0 to 5: the thin cut drawn behind him as he goes through (60 a second, along the dash's own curve); 6 to 11: it hangs in the air, uncertain, until he sheathes."""
    im = canvas(W, H)
    if frame < 6:
        u = min(1.0, (0.24 + (frame + 1) / 60.0 - 0.14) / 0.2)
        cut_line(im, X0 - 2, X0 + (X1 - X0) * 2 ** (10 * (u - 1)), 0.8 + 0.1 * frame)
    else:
        cut_line(im, X0 - 2, X1, 1.2 if frame % 2 else 0.9, shift=-1 if frame in (7, 9) else 0)
    return im


def cut(frame):
    """He has sheathed: the line flares, falls apart in two halves, burns and cools."""
    im = canvas(W, H)
    if frame == 2:
        cut_line(im, X0 - 2, X1, 3.4); rim(im); sparks(im, frame); shards(im, frame)
    else:
        k = frame - 3   # opens, burns, cools
        S2 = 2.0   # the opened cut is twice the first size (the owner's ask)
        cut_line(im, X0 - 2, X1, S2 * max(0.8, 2.8 - 0.35 * k), gap=S2 * min(2.5, 1.0 + 0.5 * k), shift=-min(4, k), tongues=S2 * max(0.0, 5.0 - 0.9 * k), frame=frame)
        if k < 3:
            rim(im)
        if k < 2:
            sparks(im, frame)
        shards(im, frame)
        r = np.random.default_rng(70 + frame)
        for _ in range(24 if k >= 1 else 0):
            a = float(r.uniform(X0 + 8, X1 - 6))
            p = np.array([CX, CY]) + DIR * a - NOR * float(8 + k * 4 + r.uniform(0, 10))
            put(im, p[0], p[1], RAMP[int(r.integers(3, 6))])
    return im


def main():
    built = {}
    for v in "abc":
        built["rush64_ground_" + v] = sheet(GAME, "rush64_ground_" + v, [(ground(f, v), ms) for f, ms in enumerate((35, 40, 45, 50, 50, 50, 55, 55, 60, 60, 60, 60))], (GW // 2, GH - 3))
    built["rush64_line"] = sheet(GAME, "rush64_line", [(line(f), 17 if f < 6 else 108) for f in range(12)], (CX, CY))
    built["rush64_cut"] = sheet(GAME, "rush64_cut", [(cut(f), ms) for f, ms in zip(range(2, 9), (40, 50, 60, 70, 80, 90, 100))], (CX, CY))
    # the burning ground is dropped under his feet by the game as he dashes (DashTrail, data/skills.json "dashFire")
    layers = []
    layers.append({"fx": "rush64_cut", "anchor": "enemy_chest", "dx": -10, "dy": 10, "t": 0.87, "px": round(PX, 3), "z": 35})
    layers.append(dict(layers[0], fx="rush64_line", t=0.24))
    print(json.dumps(layers))
    if len(sys.argv) > 2:
        rows = list(built.values())
        wmax = max(r.width for r in rows)
        pv = Image.new("RGBA", (wmax, sum(r.height for r in rows) + 10), (150, 160, 170, 255))
        y = 0
        for r in rows:
            pv.alpha_composite(r, (0, y)); y += r.height + 10
        pv.resize((pv.width * 3, pv.height * 3), Image.NEAREST).save(sys.argv[2])


if __name__ == "__main__":
    main()
