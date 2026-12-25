"""The door Malvok became (rig clip "enter", rig/tools/malvok_enter.py: DOOR holds the times): python -I enter.py <rig.json> <out dir>   (cells of 4.96 pt, pivot = the floor under him; drawn over him)
  enter_door  a cell door of rusted iron, its frame full of driven-in keys, grinds up out of the floor; two eyes light behind the bars; a hot edge comes down through it from the top and both halves
              burst; the pieces hang in the air a beat, turn, and are drawn back into his body"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parents[1] / "rig/tools"))
from fxkit import Frame, save  # noqa: E402
from malvok_enter import DOOR, SECS  # noqa: E402

INK, D, M, L = (20, 15, 22), (42, 36, 42), (72, 64, 68), (108, 96, 92)
R0, R1, R2 = (66, 32, 28), (112, 56, 38), (158, 88, 54)                                          # rust
K0, K1, K2 = (84, 62, 44), (150, 122, 84), (214, 188, 138)                                        # the keys, worn bone and brass
HOT, GOLD, EMBER, RED = (255, 244, 214), (255, 198, 104), (242, 118, 52), (176, 40, 36)
GREY = [(72, 66, 68), (118, 108, 102), (164, 152, 138)]
DW, DH, SLANT = 50, 80, 0.14                                                                      # the door in cells; it faces the hero, so its far side stands a little higher
CX = -8                                                                                           # its middle, cells from his place


def door() -> np.ndarray:
    a = np.zeros((DH, DW, 4), np.uint8); r = np.random.default_rng(4); y, x = np.mgrid[0:DH, 0:DW]
    arch = np.maximum(0, 9 - np.sqrt(np.maximum(0, 81 - ((np.abs(x - 24.5) - 15.5).clip(0)) ** 2)))
    on = y >= arch; a[on] = (*INK, 255); fr = on & ((x < 7) | (x >= DW - 7) | (y < arch + 7)); inn = on & ~fr
    rust = r.random((DH // 3 + 1, DW // 3 + 1)).repeat(3, 0).repeat(3, 1)[:DH, :DW] * .6 + r.random((DH, DW)) * .4
    a[inn] = (*D, 255)
    for k in range(4):                                                                            # four planks of plate, lit on their left edge
        x0 = 7 + k * 9; a[inn & (x == x0)] = (*INK, 255); a[inn & (x == x0 + 1)] = (*L, 255); a[inn & (x > x0 + 1) & (x < x0 + 5)] = (*M, 255)
    a[inn & (rust > .60) & (x % 9 != 7)] = (*R0, 255); a[inn & (rust > .70) & (x % 9 != 7)] = (*R1, 255)
    a[fr] = (*M, 255); a[fr & (rust > .5)] = (*D, 255); a[fr & (rust > .66)] = (*R1, 255); a[fr & (rust > .78)] = (*R2, 255)
    e = on & ~(np.pad(on, 1)[:-2, 1:-1] & np.pad(on, 1)[1:-1, :-2] & np.pad(on, 1)[1:-1, 2:]); a[e] = (*INK, 255); a[on & ((x == 6) | (x == DW - 7) | (np.abs(y - arch - 6.5) < .5)) & (y > arch + 5)] = (*INK, 255); a[(x == 1) & (y > 10)] = (*L, 255)
    for y0 in (17, 44, 68):                                                                       # straps and rivets
        s = inn & (y >= y0) & (y < y0 + 5); a[s] = (*M, 255); a[s & (y == y0)] = (*L, 255); a[s & (y == y0 + 4)] = (*INK, 255); a[s & (rust > .62)] = (*R1, 255)
        for x0 in range(10, DW - 8, 7): a[y0 + 1:y0 + 3, x0:x0 + 2] = (*L, 255); a[y0 + 3, x0:x0 + 2] = (*INK, 255)
    w = (x >= 13) & (x < 37) & (y >= 25) & (y < 39); a[w] = (*INK, 255); a[(w) & ((x == 13) | (x == 36) | (y == 25) | (y == 38))] = (*L, 255)
    for x0 in (17, 22, 27, 32): a[26:38, x0:x0 + 2] = (*M, 255); a[26:38, x0] = (*L, 255)
    def key(cx, cy, dx, dy, n):                                                                   # driven in: the bow outside, the bit in the iron
        put = lambda q, v, c: a.__setitem__((int(np.clip(cy + dy * q + dx * v, 0, DH - 1)), int(np.clip(cx + dx * q - dy * v, 0, DW - 1))), (*c, 255))
        for q in range(-1, n + 1):
            for v in (-2, 2): put(q, v * (1 if q < 4 else .5), INK)
        for q in range(4, n): put(q, 0, K1); put(q, 1, K0)
        for q, v in ((0, -1), (0, 0), (0, 1), (1, -1), (1, 1), (2, -1), (2, 1), (3, 0), (3, -1), (3, 1)): put(q, v, K2 if v < 1 else K1)
        put(n - 1, 1, K1); put(n - 2, 2, K1)
    for i, yy in enumerate(range(14, DH - 6, 9)): key(0 + i % 2, yy, 1, 0, 8 + i % 3); key(DW - 1 - i % 2, yy + 3, -1, 0, 8 + (i + 1) % 3)
    for i, xx in enumerate((12, 19, 26, 33, 39)): key(xx, 1 + i % 2, 0, 1, 8 + i % 2)
    for xx, yy in ((14, 52), (24, 55), (33, 51), (20, 61), (30, 62)): key(xx, yy, 0, 1, 8)
    return a


def main() -> None:
    rig = json.loads(Path(sys.argv[1]).read_text()); import trail_points as tp; to = tp.points(rig, "enter", DOOR["in"] - .04, ("chest", "spine0", "spine1", "spine2", "horn", "sole"))
    pic = door(); r = np.random.default_rng(12); W, H, px, py = 150, 124, 84, 108; n = int(SECS * 60) + 1; fr = []; yy, xx = np.mgrid[0:H, 0:W]; g = pic[..., 3] > 0; Yd, Xd = np.mgrid[0:DH, 0:DW]
    seeds = np.array([(x + r.uniform(-4, 4), y + r.uniform(-4, 4)) for y in (6, 22, 38, 54, 70) for x in (6, 17, 32, 44)]); jag = 2.2 * np.sin(Yd * .55) + 1.3 * np.sin(Yd * 1.3 + 1); left = Xd < 24.5 + jag
    d = np.hypot(Xd[..., None] - seeds[:, 0], (Yd[..., None] - seeds[:, 1]) * .9) + 1000 * (left[..., None] != (seeds[:, 0] < 24.5)); who = d.argmin(-1); where = lambda x, y: (px + CX - DW / 2 + x, py - DH + y - SLANT * (x - DW / 2))
    P = []
    for k, (sx, sy) in enumerate(seeds):
        m = g & (who == k)
        if not m.any(): continue
        my, mx = np.nonzero(m); cx, cy = mx.mean(), my.mean(); sd = -1 if cx < 24.5 else 1; near = 1 - abs(cx - 24.5) / 25
        goal = to[("chest", "spine0", "spine1", "spine2", "horn", "chest", "sole")[k % 7]]; ink = m & ~(np.pad(m, 1)[:-2, 1:-1] & np.pad(m, 1)[2:, 1:-1] & np.pad(m, 1)[1:-1, :-2] & np.pad(m, 1)[1:-1, 2:]); q = pic.copy(); q[~m] = 0; q[ink] = (*INK, 255)
        P.append(dict(pic=q, c=(cx, cy), v=(sd * r.uniform(10, 34) * (.6 + .6 * near) + (cx - 24.5) * .35, r.uniform(-9, 9) + (cy - 46) * .42), w=sd * r.uniform(50, 190), goal=goal, late=r.uniform(0, .07), base=sd))
    chips = [(r.uniform(-3, 3), r.uniform(-76, -4), r.choice((-1, 1)) * r.uniform(40, 170), r.uniform(-110, 40), r.uniform(.15, .42), int(r.integers(0, 3))) for _ in range(46)]; pf = [(s * r.uniform(8, 34), r.uniform(3, 7.5), r.uniform(0, .26), r.uniform(4, 14), r.uniform(6, 16)) for s in (-1, 1) for _ in range(15)]
    noise = r.random((H, W))
    for i in range(n):
        t = i / 60; f = Frame(W, H); a = f.a
        if t < DOOR["burst"]:
            u = min(1., t / DOOR["up"]); up = 1 - (1 - u) ** 1.7; over = 2.0 * math.sin(min(1., max(0., (t - DOOR["up"]) / .10)) * math.pi); jx = (1 if int(t * 40) % 2 else 0) if u < 1 else 0
            if t > DOOR["split"] - .02: jx = (i % 2) * 2 - 1
            ox, oy = where(0, 0); X = np.floor(xx - ox - jx + .5).astype(int); Y = np.floor(yy - (oy + SLANT * 0) + SLANT * X - (1 - up) * (DH + 3) + over + .5).astype(int); ok = (X >= 0) & (X < DW) & (Y >= 0) & (Y < DH); floor = py - SLANT * (xx - px - CX); ok &= yy < np.floor(floor + .5)
            c = np.zeros((H, W, 4), np.uint8); c[ok] = pic[Y[ok], X[ok]]; on = c[..., 3] > 0; a[on] = c[on]
            if t > .30:                                                                           # somebody looks out
                gl = min(1., (t - .30) / .08)
                for ex in (20.5, 27.5):
                    m = on & (np.abs(X - ex) < 2.1 * gl) & (np.abs(Y - 31.5 - (X - ex) * -.25) < 1.1) & ~np.isin(X, (17, 18, 22, 23, 27, 28, 32, 33)[2:4]); a[m] = (*(HOT if gl >= 1 and (X[m] == int(ex)).any() and t > .42 else EMBER), 255)
            s = (t - DOOR["split"]) / (DOOR["burst"] - DOOR["split"])
            if s > 0:                                                                             # the edge comes down through it
                cut = np.abs(X - 24.5 - 2.2 * np.sin(Y * .55) - 1.3 * np.sin(Y * 1.3 + 1)); m = on & (Y < DH * min(1, s * 1.25)); a[m & (cut < 2.6)] = (*EMBER, 255); a[m & (cut < 1.7)] = (*GOLD, 255); a[m & (cut < .9)] = (*HOT, 255)
        else:
            s = t - DOOR["burst"]
            for p in P:
                h = t - DOOR["home"] - p["late"]; e = 1 - math.exp(-7.5 * s); x0, y0 = where(*p["c"]); x, y = x0 + p["v"][0] * e, y0 + p["v"][1] * e + 9 * s * s; ang = p["w"] * e * .55; k = 1.
                y = min(y, py - 2.0)
                if h > 0:
                    q = min(1., h / (DOOR["in"] - DOOR["home"] - .07)); gx, gy = px + p["goal"][0], py + p["goal"][1]; z = q ** 2.2; x, y = x + (gx - x) * z, y + (gy - y) * z; ang += 200 * p["base"] * z; k = 1 - .72 * z
                    if q >= 1:
                        q2 = h - (DOOR["in"] - DOOR["home"] - .07)
                        if q2 < .07: R = 5 - 50 * q2; m = (np.abs(xx + .5 - gx) + 3 * np.abs(yy + .5 - gy) < R) | (np.abs(yy + .5 - gy) + 3 * np.abs(xx + .5 - gx) < R); a[m] = (*(HOT if q2 < .03 else EMBER), 255)
                        continue
                c, s1 = math.cos(math.radians(ang)), math.sin(math.radians(ang)); dx, dy = (xx + .5 - x) / k, (yy + .5 - y) / k; u, v = np.floor(dx * c + dy * s1 + p["c"][0]).astype(int), np.floor(-dx * s1 + dy * c + p["c"][1]).astype(int); ok = (u >= 0) & (u < DW) & (v >= 0) & (v < DH)
                b = np.zeros((H, W, 4), np.uint8); b[ok] = p["pic"][v[ok], u[ok]]; on = b[..., 3] > 0; a[on] = b[on]
                if h > 0 and k > .62 and on.any(): ed = on & ~(np.pad(on, 1)[2:, 1:-1] & np.pad(on, 1)[:-2, 1:-1] & np.pad(on, 1)[1:-1, 2:] & np.pad(on, 1)[1:-1, :-2]); a[ed] = (*(EMBER if h > .05 else RED), 255)      # it knows whose it is: the edges kindle
            for cx, cy, vx, vy, life, kd in chips:
                if s < life: x, y = px + CX + cx + vx * s * (1 - .6 * s), py + cy + vy * s + 170 * s * s; m = (np.abs(xx + .5 - x) < (1.2 if kd else .8)) & (np.abs(yy + .5 - y) < .8); a[m] = (*((HOT if s < .05 else GOLD if s < .12 else EMBER) if kd < 2 else R1), 255)
        for sx, R, t0, rise, blow in pf:                                                          # the stones it comes up through
            for t1 in (t0, DOOR["burst"] + t0 * .2):
                u = (t - t1) / .36
                if not 0 < u < 1: continue
                for q, col in enumerate(GREY):
                    rad = R * (.45 + .55 * min(1, u * 4)) - 1.4 * q
                    if rad < .7: continue
                    x, y = px + CX + sx * (.55 if t1 == t0 else .9) + math.copysign(blow * u, sx), py + 1 - rad * .4 - rise * u * .6 - q; m = ((xx + .5 - x) ** 2 + ((yy + .5 - y) / .62) ** 2 < rad * rad) & (noise > u * 1.2 - .25); a[m] = (*col, 255)
        fr.append(f)
    while not fr[-1].a[..., 3].any(): fr.pop()
    save(Path(sys.argv[2]), "enter_door", fr, 60.0, (px, py))


if __name__ == "__main__": main()
