"""Wick Flick's effect, drawn new for the owner (2026-12-22, "Tạo lại hiệu ứng đòn đánh"), 60 steps a second, native pixels, hard edges:
  wick_draw    embers and thin licks of flame spiral into the flame she draws in
  wick_flash   a fan of flame thrown off the finger tips
  wick_comet   the bolt: a burning drop, white hot in front, tongues streaming off it and embers falling behind (17 frames, its whole flight)
  glide_wisp   (the dodge) a thin wake of flame on the stones where she glided back
  ward_pane    (the parry) the shield her flame throws up: a tall pane of violet fire in a gold rim, a moon in it; struck at 0.085 s, it rings and burns away
  moon_form    (the counter) embers of the burnt shield run together into a crescent blade before her palm
  moon_fly     the blade on its way, a sheaf of flame dragged behind it
  moon_cut     it goes through the enemy: a bright edge, then flame and embers thrown on
  ash_wind     (the defeat) what the ash leaves of her, taken up by the wind in ribbons of gold, crimson and violet
  charm_trail_high / _low   (Moonmark Bolt) the thread of light each crystal draws along its bent way: violet with a gold heart, sparks falling off it
  whip_over / _under   (Cinder Lash) her palm flame drawn out into a whip: it unrolls, cracks on the enemy at 0.1 s, then burns up along its length
  leash        (Searing Shackle) the thread of flame from her palm to the chains' crossing: thrown out slack, pulled taut, trembling, it parts at 0.35 s
  mirror_form  (Mirror of the Vigil) her palm flame flies out before her hand and sets, facet by facet, into the mirror (0.15 s to the beam at 0.417)
  wick_burst   it bursts open on the enemy: tongues of flame thrown on in its direction, a thin crescent moon, embers that rise and go out
Usage: python -I wick.py <out folder>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from smooth import write  # noqa: E402

INK = [(54, 13, 93), (95, 21, 157), (133, 32, 224), (157, 45, 241), (197, 79, 255), (230, 142, 255), (252, 219, 255), (255, 254, 249)]
CUT = [0.1, 0.2, 0.32, 0.44, 0.56, 0.68, 0.8, 0.92]
TAU = math.tau


def paint(v):
    o = np.zeros(v.shape + (4,), np.uint8)
    for c, k in zip(INK, CUT):
        o[v >= k] = c + (255,)
    return o


def grid(w, h, c):
    y, x = np.mgrid[0:h, 0:w]
    return x + 0.5 - c[0], y + 0.5 - c[1]


def dot(o, x, y, k, big=False):
    """One ember, k 1 (hot) .. 0 (out)."""
    if k <= 0:
        return
    c = INK[min(7, 1 + int(k * 6.9))] + (255,)
    x, y = int(math.floor(x)), int(math.floor(y))
    for i, j in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)) if big else ((0, 0),):
        if 0 <= y + j < o.shape[0] and 0 <= x + i < o.shape[1]:
            o[y + j, x + i] = c if (i, j) == (0, 0) or not big else INK[max(1, int(k * 5))] + (255,)


def sm(a, b, v):
    u = np.clip((v - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def draw(n=11):
    fr = []
    for i in range(n):
        t = i / (n - 1)
        o = np.zeros((44, 44, 4), np.uint8)
        for a in range(9):
            u = t * 1.35 - (a % 3) * 0.16
            if not 0 < u < 1:
                continue
            for q in range(7):                       # each a short curved lick, its head first
                w = u - q * 0.035
                if w <= 0:
                    continue
                r, th = 20 * (1 - w) ** 1.25, a * TAU / 9 + 0.5 * (a % 2) + 2.3 * w
                if r > 2.5:
                    dot(o, 22 + r * math.cos(th), 22 + 0.85 * r * math.sin(th), (0.5 + 0.5 * u) * (1 - q / 7))
        fr.append(o)
    return fr, (22, 22)


def flash(n=9):
    x, y = grid(46, 40, (12, 20))
    r, th = np.hypot(x, y), np.arctan2(y, x)
    fr = []
    for i in range(n):
        t = i / (n - 1)
        v = np.zeros_like(x)
        for a, l, w in ((-0.62, 15, 0.13), (-0.3, 22, 0.12), (0.0, 30, 0.1), (0.28, 21, 0.12), (0.6, 13, 0.14)):
            front, back = l * (1 - (1 - t) ** 2.2), l * 1.05 * t ** 1.3
            along = np.clip((r - back) / max(front - back, 0.5), 0, 1)
            bend = a + 0.12 * np.sin(r * 0.35 - t * 5 + a * 7)
            v = np.maximum(v, (1 - np.abs(th - bend) / (w + 0.9 / np.maximum(r, 1))) * (r > back) * (r < front) * (0.55 + 0.6 * along * (1 - 0.5 * t)))
        fr.append(paint(v))
    return fr, (12, 20)


def comet(n=17):
    W, H, c = 66, 28, (52, 14)
    x, y = grid(W, H, c)
    u = -x                                            # behind the head
    fr = []
    for i in range(n):
        p = TAU * i / 12
        L = min(46.0, 5 + 4.4 * i)                    # the tail starts at the finger tips: no longer than the way it has flown
        mid = np.clip(u, 0, 60) / 50 * (2.6 * np.sin(u * 0.24 - p) + 1.2 * np.sin(u * 0.47 - 2 * p + 1))
        half = np.where(u < 0, 5.4 * np.clip(1 + u / 8.5, 0, 1) ** 0.7, 5.4 * np.clip(1 - u / L, 0, 1) ** 1.25)
        lick = 1 + np.clip(u, 0, 14) / 14 * (0.42 * np.sin(u * 0.62 - 3 * p + np.sign(y - mid) * 1.3) + 0.2 * np.sin(u * 1.15 - 5 * p))
        d = np.abs(y - mid) / np.maximum(half * lick, 0.35)
        v = (1 - d ** 1.15) * (1.15 - 0.75 * np.clip(u, 0, L) / L) * (1 - 0.75 * np.clip(-u / 8, 0, 1) ** 1.5)
        v[(half <= 0.4)] = 0
        o = paint(v)
        for k in range(8):                            # embers shaken off
            q = (i / 12 + k * 0.377) % 1
            if 42 * q > L - 4:
                continue
            dot(o, c[0] - 6 - 42 * q, c[1] + (-1) ** k * (2.5 + 1.1 * (k % 4)) * (0.4 + q) + 4 * q * q, 0.95 - q)
        fr.append(o)
    return fr, c


def burst(n=28):
    S, c = 84, (38, 44)
    x, y = grid(S, S, c)
    r, th = np.hypot(x, y), np.arctan2(y, x)
    rng = np.random.default_rng(12)
    pet = [(a, l, w) for a, l, w in ((-0.05, 38, 0.17), (-0.5, 33, 0.2), (0.42, 31, 0.2), (-1.0, 28, 0.2), (0.95, 23, 0.2), (-1.6, 24, 0.2), (1.6, 15, 0.22), (-2.3, 17, 0.2), (2.4, 13, 0.24), (3.1, 15, 0.2))]
    emb = [(rng.uniform(-2.6, 1.0), rng.uniform(16, 40), rng.uniform(0.55, 1.0), rng.random() < 0.3) for _ in range(22)]
    fr = []
    for i in range(n):
        t = i / (n - 1)
        v = np.zeros_like(x)
        # the crescent: a thin moon opening upwards, its horns first to go
        q = 1 - (1 - min(1, t / 0.6)) ** 2.5
        R = 9 + 19 * q
        if t < 0.72:
            inner = np.hypot(x - R * 0.2, y + R * 0.13)
            moon = np.minimum(R - r, inner - R * 0.93) / max(R * 0.13, 1)
            v = np.maximum(v, np.clip(moon, 0, 1) * (1.0 - 0.75 * sm(0.1, 0.72, t)) * (moon > 0.12 + 0.75 * sm(0.4, 0.72, t)))
        for k, (a, l, w) in enumerate(pet):
            s = min(1, t / 0.62)
            front, back = l * (1 - (1 - s) ** 3), l * 1.02 * s ** 2.1
            along = np.clip((r - back) / max(front - back, 0.6), 0, 1)
            bend = a + 0.16 * np.sin(r * 0.3 - s * 6 + k * 2.1) * np.clip(r / 10, 0, 1)
            dth = np.abs((th - bend + math.pi) % TAU - math.pi)
            wide = (w * np.sin(np.pi * np.clip(along, 0.02, 0.98)) ** 0.6 + 0.05) * (1 - 0.45 * s)
            v = np.maximum(v, (1 - dth / wide) * (r > back) * (r < front) * (1.3 - 0.75 * s))
        if t < 0.2:                                    # the white hot heart
            h = 1 - t / 0.2
            v = np.maximum(v, np.clip(1.25 - r / (1.5 + 5.5 * h), 0, 1.1))
            v = np.maximum(v, 1.0 * (np.minimum(np.abs(x), np.abs(y)) < 0.8) * (np.maximum(np.abs(x), np.abs(y)) < 5 + 15 * (1 - h) * 2.0 * h + 6 * h))
        o = paint(v)
        for a, sp, life, big in emb:
            u = t / life
            if 0.05 < u < 1:
                d = sp * (1 - (1 - u) ** 2.4)
                dot(o, c[0] + d * math.cos(a) + 1.6 * math.sin(u * 9 + sp), c[1] + d * math.sin(a) * 0.9 - 7 * u * u, 1 - u, big and u < 0.45)
        fr.append(o)
    return fr, c


def wisp(n=30):
    W, H, c = 78, 26, (50, 21)
    x, y = grid(W, H, c)
    fr = []
    for i in range(n):
        s = i / 60
        lead = -21 * (1 - 2 ** (-10 * min(1, (s + 0.017) / 0.13)))       # she is gone this far back
        rear = 9 - 28 * sm(0.1, 0.46, np.float64(s))                    # the wake goes out from where she stood
        half = max((rear - lead) / 2, 0.01)
        up = -(y + 0.9 * np.sin(x * 0.31 + 0.6))                         # the stones are not a ruler
        q = x - 0.8 * np.clip(up, 0, 9)                                  # the licks lean after her wake
        span = np.sqrt(np.clip(1 - ((q - (lead + rear) / 2) / (half + 2)) ** 2, 0, 1)) * (rear > lead)
        lick = 0.5 + 0.42 * np.sin(q * 0.62 + s * 24) + 0.32 * np.sin(q * 1.21 - s * 39 + 1)
        tall = span * 7.2 * np.clip(lick, 0, 1.1) * (1 - 0.55 * sm(0.12, 0.5, np.float64(s)))
        v = np.where((up >= -0.5) & (up < tall) & (tall > 0.9), 0.98 - 0.85 * np.clip(up, 0, 99) / np.maximum(tall, 0.3), 0)
        v *= (0.7 + 0.3 * span) * (1 - 0.45 * sm(0.2, 0.5, np.float64(s)))
        o = paint(v)
        for k in range(9):
            t0 = 0.03 + 0.035 * k
            q = (s - t0) / 0.24
            if 0 < q < 1:
                dot(o, c[0] + 4 - 2.7 * k + 5 * q * (1 if k % 2 else 0.3), c[1] - 3 - (9 + 3 * (k % 3)) * q, 0.95 * (1 - q))
        fr.append(o)
    return fr, c


GOLD = [(120, 62, 20), (201, 137, 70), (232, 180, 87), (251, 221, 144), (255, 250, 226)]


def ward(n=33):
    W, H, c = 72, 84, (28, 42)
    x, y = grid(W, H, c)
    hit = (2, 4)                                       # where the blade comes in
    fr = []
    for i in range(n):
        s = i / 60
        up = 1 - (1 - min(1, (s + 0.017) / 0.08)) ** 2.4   # it opens out of her palm
        k = max(0.0, s - 0.085)                         # since the blow
        out = float(sm(0.2, 0.52, np.float64(s)))
        rx, ry = 9.5 * up * (1 + 0.1 * math.exp(-k * 14) * (k > 0)), 25 * up
        dx = -2.2 * math.exp(-k * 11) * (k > 0)         # it gives under the blow
        X, Y = x - dx * (1 - (Y0(y) / 26) ** 2), y + 9 * (1 - up)
        e = np.hypot(X / rx, Y / ry)
        o = np.zeros((H, W, 4), np.uint8)
        fire = 0.5 + 0.25 * np.sin(Y * 0.55 + s * 30 + X * 0.5) + 0.25 * np.sin(Y * 0.23 - X * 0.9 + s * 21)
        burnt = fire * 0.6 + 0.4 * (Y / ry * 0.5 + 0.5) < out * 1.25      # it goes from the top down, in licks
        body = (e < 0.96) & ~burnt
        wave = X + 1.5 * np.sin(Y * 0.3 + s * 24) * np.clip(1 - np.abs(X) / rx, 0, 1)
        vein = np.abs(np.sin(wave * 0.62 + 0.8)) < 0.16
        rise = np.sin(Y * 0.36 + s * 34 + np.round(wave / 5) * 2.1)
        gx, gy = (x - c[0] - 0.5).astype(int), (y - c[1] - 0.5).astype(int)
        net, thick = (gx + gy) % 2 == 0, ~((gx % 2 == 0) & (gy % 2 == 0))       # solid pixels only (the rig's own layer knows no half transparency): a net to see through
        o[body & net & (e > 0.35)] = INK[0] + (255,)
        o[body & (e > 0.6) & net] = INK[1] + (255,)
        o[body & (e > 0.76) & thick] = INK[2] + (255,)
        o[body & vein & (rise > 0.35)] = INK[3] + (255,)
        o[body & vein & (rise > 0.8)] = INK[5] + (255,)
        R = 9.5 * up
        moon = (np.hypot(X / 0.5, Y + 2) < R) & (np.hypot((X - 2.1) / 0.5, Y + 3.4) > R * 0.93) & ~burnt     # the crescent in the pane
        o[moon] = GOLD[3] + (255,)
        o[moon & (np.hypot((X - 2.1) / 0.5, Y + 3.4) < R * 1.12)] = GOLD[4] + (255,)
        d = (e - 1) * rx * np.where(np.abs(Y) > ry * 0.8, 2.0, 1.0)
        rim = (np.abs(d) < 0.62) & ~burnt
        o[rim] = GOLD[2] + (255,)
        o[rim & (X < 0)] = GOLD[1] + (255,)
        o[(d >= 0.62) & (d < 1.5) & (e < 1.4) & ~burnt] = INK[0] + (255,)
        run = np.arctan2(Y / ry, X / rx)
        o[rim & (np.cos(run * 1 - s * 26) > 0.86)] = GOLD[4] + (255,)                                   # a light runs round the rim
        if k > 0 and k < 0.3:                            # the blow rings through the pane and out into the air
            r = np.hypot((x - hit[0]) / 0.5, y - hit[1])
            a = r - (4 + 95 * k)
            o[(np.abs(a) < 1.6 - 3 * k) & (e < 0.9) & ~burnt] = INK[7] + (255,)
            f = np.hypot((x - hit[0]) / 0.62, y - hit[1]) - (8 + 30 * (1 - math.exp(-k * 9)))
            o[(np.abs(f) < 1.1 - 3.6 * k) & (x > hit[0] + 3) & (e > 1.12)] = INK[5] + (255,)
        for q in range(16):                              # what is left goes up as embers
            t0 = 0.2 + 0.017 * q
            u = (s - t0) / 0.2
            if 0 < u < 1:
                a = q * 2.4
                dot(o, c[0] + 8.5 * math.cos(a) + 5 * u, c[1] + 21 * math.sin(a) * 0.9 - 9 * u, 0.95 * (1 - u))
        fr.append(o)
    return fr, c


def Y0(y):
    return np.clip(y, -26, 26)


def blade(x, y, R, thick, lo=-1.35, hi=1.35):
    """A crescent whose edge looks at the enemy: 0 .. 1.1 across it, the outer edge hottest; lo / hi cut its horns (angles)."""
    X = x / 0.72
    r, th = np.hypot(X, y), np.arctan2(y, X)
    w = thick * np.clip(np.cos(np.clip((th - (lo + hi) / 2) / max((hi - lo) / 2, 0.01), -1, 1) * np.pi / 2), 0, 1) ** 0.7
    q = (r - (R - w)) / np.maximum(w, 0.01)
    return np.where((q > 0) & (q <= 1) & (w > 0.55) & (th > lo) & (th < hi), 0.34 + 0.8 * np.clip(q, 0, 1) ** 1.3, 0)


def moon_form(n=9):
    W, c = 76, (34, 38)
    x, y = grid(W, W, c)
    fr = []
    for i in range(n):
        t = i / (n - 1)
        g = float(sm(0.15, 1, np.float64(t)))
        o = paint(blade(x + 9, y, 24, 10.5 * g, -1.4 * g, 1.4 * g) if g > 0.05 else np.zeros_like(x))
        for k in range(30):                          # the shield's embers come in from all over
            t0 = (k * 0.618) % 1 * 0.45
            u = (t - t0) / 0.5
            if 0 < u < 1:
                a = k * 2.4
                th = -1.25 + 2.5 * ((k * 0.37) % 1)
                ex, ey = -9 + 0.72 * 21 * math.cos(th), 21 * math.sin(th)
                v = 1 - (1 - u) ** 2 if u < 0.5 else u
                sx, sy = 8 + 13 * math.cos(a), 27 * math.sin(a)
                for q in range(3):
                    w = max(0.0, u - 0.07 * q) ** 1.6
                    dot(o, c[0] + sx + (ex - sx) * w, c[1] + sy + (ey - sy) * w, (0.45 + 0.5 * u) * (1 - q / 3))
        fr.append(o)
    return fr, c


def moon_fly(n=7):
    W, H, c = 96, 64, (72, 32)
    x, y = grid(W, H, c)
    fr = []
    for i in range(n):
        s = i / 60
        L = 10 + 8.5 * i
        v = np.zeros_like(x)
        edge = 0.72 * np.sqrt(np.clip(24.5 ** 2 - y ** 2, 0, None)) - 9        # the blade's edge on this row
        back = edge - 4 - x
        rows = 0.5 + 0.5 * np.sin((y + 1.6 * np.sin(x * 0.13 + i * 0.9)) * 0.98 + 1.5 * np.sin(y * 0.37))
        far = L * np.clip(1 - (y / 25) ** 2, 0, 1) * (0.25 + 0.75 * rows)
        v = np.where((back > 0) & (back < far) & (np.abs(y) < 23), (0.8 - 0.62 * back / np.maximum(far, 1)) * (rows > 0.8), 0)
        v = np.maximum(v, blade(x + 9, y, 24.5, 11))
        fr.append(paint(v))
    return fr, c


def moon_cut(n=30):
    W, H, c = 124, 92, (36, 48)
    x, y = grid(W, H, c)
    r, th = np.hypot(x, y), np.arctan2(y, x)
    rng = np.random.default_rng(5)
    emb = [(rng.uniform(-24, 24), rng.uniform(14, 46), rng.uniform(-10, 14), rng.uniform(0.5, 1), rng.random() < 0.35) for _ in range(26)]
    lick = [(-26, 22, 0.0), (-17, 34, 0.7), (-8, 27, 1.9), (0, 42, 2.6), (8, 30, 3.9), (17, 36, 4.4), (25, 20, 5.2)]
    fr = []
    for i in range(n):
        t = i / (n - 1)
        q = 1 - (1 - min(1, t / 0.55)) ** 3
        go = 46 * q                                  # the blow throws him back: the blade stays with him
        v = np.zeros_like(x)
        if t < 0.62:                                  # the blade itself goes on through him, thinner and thinner
            v = blade(x + 9 - go, y, 25 + 7 * q, 11 * (1 - q) + 1.2 * (t < 0.5), -1.35 + 0.35 * q, 1.35 - 0.35 * q) * (1 - 0.35 * t)
        for y0, l, ph in lick:                        # flame torn off along the whole cut
            s = min(1, t / 0.7)
            a, b = l * 1.02 * s ** 2.2 - 6 + 22 * q, l * (1 - (1 - s) ** 3) - 4 + 22 * q
            mid = y0 * (1 + 0.25 * s) + 2.2 * np.sin(x * 0.2 - s * 7 + ph) - 3 * s * s
            u = np.clip((x - a) / max(b - a, 0.5), 0, 1)
            w = 3.6 * np.sin(np.pi * np.clip(u, 0.02, 0.98)) ** 0.7 * (1 - 0.5 * s)
            v = np.maximum(v, (1 - np.abs(y - mid) / np.maximum(w, 0.4)) * (x > a) * (x < b) * (1.25 - 0.75 * s))
        if t < 0.3:                                   # where it went in: one hot line, gone at once
            h = 1 - t / 0.3
            X = x + 0.72 * 25 - 0.72 * np.sqrt(np.clip(32 ** 2 - y ** 2, 0, None)) + 2
            v = np.maximum(v, 1.0 * (np.abs(X) < 0.4 + 1.5 * h * np.clip(1 - np.abs(y) / 32, 0, 1)) * (np.abs(y) < 14 + 18 * h))
        o = paint(v)
        for y0, sp, vy, life, big in emb:
            u = t / life
            if 0.04 < u < 1:
                d = 1 - (1 - u) ** 2.2
                dot(o, c[0] - 2 + 14 * q + sp * d, c[1] + y0 + vy * d - 6 * u * u, 1 - u, big and u < 0.4)
        fr.append(o)
    return fr, c


ASH = [[(120, 62, 20), (201, 137, 70), (253, 232, 157), (255, 250, 226)], [(83, 9, 41), (150, 20, 72), (212, 33, 104), (252, 137, 185)], [(54, 13, 93), (95, 21, 157), (139, 34, 234), (230, 142, 255)]]


def ash_wind(n=72):
    """Starts with the ash (0.55 s into the clip); the ash front climbs 62 px in about 0.44 s."""
    W, H, c = 124, 152, (30, 146)
    rng = np.random.default_rng(21)
    half = lambda h: 7 if h < 27 else 11 if h < 52 else 14
    bits = []
    for k in range(210):
        h = 2 + 62 * (k + rng.random()) / 210
        bits.append((rng.uniform(-half(h), half(h)), h, h / 62 * 0.44 + rng.uniform(-0.03, 0.08), rng.uniform(0.5, 0.85), k % 3, rng.uniform(0.7, 1.25), rng.random() < 0.16))
    fr = []
    for i in range(n):
        s = i / 60
        o = np.zeros((H, W, 4), np.uint8)
        for x0, h, t0, life, col, k, big in bits:
            for q in range(4):                            # a short tail: seen together they draw the ribbon
                u = (s - t0 - q * 0.013) / life
                if not 0 < u < 1:
                    continue
                w = u ** 1.55
                lane = (col - 1) * 5.5                     # each colour keeps to its own lane of the wind
                x = c[0] + x0 * (1 - 0.8 * w) + 66 * w * k
                y = c[1] - h * (1 - 0.35 * w) - 72 * w - 11 * w * math.sin(5.2 * w + col * 2.1 + s * 3) + lane * min(1, 2 * w)
                e = (1 - u) ** 0.6 * (1 - 0.22 * q)
                p = ASH[col][min(3, int(e * 4.4))]
                for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)) if big and u < 0.5 and q == 0 else ((0, 0),):
                    X, Y = int(x) + a, int(y) + b
                    if 1 <= X < W - 1 and 1 <= Y < H - 1:
                        o[Y, X] = p + (255,)
        fr.append(o)
    return fr, c


THREAD = [[(54, 13, 93), (95, 21, 157), (157, 45, 241), (230, 142, 255), (255, 254, 249)], [(90, 44, 18), (173, 112, 64), (232, 180, 87), (253, 232, 157), (255, 254, 249)]]


def trail(a, b, arc, travel=0.17, hue=0, after=14):
    """The way FxFlip carries a crystal: a .. b (screen units from her ground), bent up by arc; drawn in its own place, the pivot at a."""
    ax, ay, bx, by, k = 0, 0, (b[0] - a[0]) / 4.963, (b[1] - a[1]) / 4.963, arc / 4.963
    way = lambda u: (bx * u, by * u - k * 4 * u * (1 - u))
    ys = [way(q / 60)[1] for q in range(61)]
    c = (8, int(12 - min(ys)))
    W, H = int(bx + 18), int(c[1] + max(ys) + 14)
    rng = np.random.default_rng(3 + hue)
    sp = [(rng.uniform(0.06, 0.95), rng.uniform(-3, 3), rng.uniform(-5, 9), rng.uniform(0.1, 0.2)) for _ in range(20)]
    L = int(math.hypot(bx, by) * 1.6)
    fr = []
    for i in range(int(travel * 60) + after):
        t = (i + (1.2, 1.8, 2.4)[min(i, 2)]) / 60                                # the sheet shows a little later than the crystal moves
        o = np.zeros((H, W, 4), np.uint8)
        head = min(1.0, t / travel)
        old = max(0.0, t - travel) / (after / 60)
        for ring in (1, 0):                               # the rim first, the heart over it
            for q in range(L + 1):
                u = q / L
                age = (t - u * travel)                     # seconds since the crystal went by
                if u > head - 0.02 or age > 0.2:
                    continue
                e = (1 - age / 0.2) * (1 - 0.6 * old)
                x, y = way(u)
                X, Y = int(c[0] + x), int(c[1] + y)
                if ring:
                    if e > 0.3:
                        col = THREAD[hue][1 if e < 0.65 else 2]
                        for dy in ((1,) if e < 0.6 else (-1, 1)):
                            if 0 <= Y + dy < H:
                                o[Y + dy, X] = col + (255,)
                elif e > 0.12 or q % 3:
                    o[Y, X] = THREAD[1 - hue if 0.35 < e < 0.7 else hue][min(4, int(e * 5.4))] + (255,)
        for u0, y0, vy, life in sp:
            w = (t - u0 * travel) / (life + 0.08)
            if 0.1 < w < 1:
                x, y = way(u0)
                X, Y = int(c[0] + x), int(c[1] + y + y0 + vy * w)
                if 0 <= Y < H:
                    o[Y, X] = THREAD[1 - hue][int(4 * (1 - w))] + (255,)
        fr.append(o)
    return fr, c


def trail_high():
    return trail((-117, -405), (550, -205), 50)


def trail_low():
    return trail((114, -280), (550, -205), -30, hue=1)


ROSE = [(83, 9, 41), (150, 20, 72), (212, 33, 104), (240, 74, 140), (252, 137, 185), (255, 192, 218), (255, 230, 240), (255, 254, 249)]


def whip(side, ramp, n=17, hit=6):
    """From her palm to the enemy's chest (89 px off, 9 down). side -1: swung over, 1: swung under."""
    W, H, c = 124, 92, (8, 44)
    EX, EY = 92, 9
    rng = np.random.default_rng(11 + side)
    emb = [(rng.uniform(0.1, 1), rng.uniform(-14, 14), rng.uniform(-12, 5), rng.uniform(0.5, 1)) for _ in range(34)]
    ray = [(rng.uniform(-1.2, 1.2), rng.uniform(9, 19)) for _ in range(7)]
    x, y = grid(W, H, c)
    fr = []
    for i in range(n):
        g = min(1.0, (i + 1) / hit)
        a = max(0.0, (i + 1 - hit) / (n - hit))              # after the crack, 0 .. 1
        reach = 1 - (1 - g) ** 1.7
        bow = 36 * (1 - g) ** 0.8 * math.sin(math.pi * min(1, g + 0.12))
        v = np.zeros((H, W))
        N = 260
        for q in range(N):
            u = q / (N - 1)
            px = EX * u * reach
            curl = 13 * (1 - g) * max(0.0, (u - 0.55) / 0.45) ** 2            # the end lags behind and rolls over
            py = EY * u * reach + side * (bow * math.sin(math.pi * u ** 0.8) + curl * 1.6) + (3.2 + 2.6 * a) * math.sin(TAU * (1.6 * u - 0.09 * i)) * u * (1 - 0.45 * u) * (0.5 + 0.5 * g)
            px -= curl
            w = (3.3 * (1 - u) ** 0.6 + 1.0) * (1 - a) ** 0.7
            burn = 1.0 - 1.15 * a + 0.12 * u * (1 - a) - (0.55 * a if math.sin(q * 0.21 + i * 1.3) > 0.2 else 0)
            if w < 0.3 or burn < 0.1:
                continue
            X, Y = c[0] + px, c[1] + py
            r = int(w + 2)
            y0, y1, x0, x1 = max(0, int(Y) - r), min(H, int(Y) + r + 1), max(0, int(X) - r), min(W, int(X) + r + 1)
            d = np.hypot(x[y0:y1, x0:x1] + c[0] - X, y[y0:y1, x0:x1] + c[1] - Y)
            v[y0:y1, x0:x1] = np.maximum(v[y0:y1, x0:x1], np.where(d <= w, burn * (1.08 - 0.95 * (d / w) ** 0.8), 0))
            if q % 23 == (i * 5) % 23 and u > 0.08 and g > 0.4:                # tongues of flame licking up off it
                for k in range(int(4 + 3 * math.sin(q))):
                    X2, Y2 = int(X - k * 0.9), int(Y - w - k * 0.8)
                    if 0 <= X2 < W and 0 <= Y2 < H:
                        v[Y2, X2] = max(v[Y2, X2], burn * (0.7 - 0.12 * k))
        if 0 <= i + 1 - hit < 6:                              # the crack
            k = (i + 1 - hit) / 6
            for th, l in ray:
                for q in range(int(l * (0.4 + 0.6 * k)), int(l * (0.4 + 0.6 * k)) + int(6 * (1 - k)) + 1):
                    X2, Y2 = int(c[0] + EX + q * math.cos(th)), int(c[1] + EY + q * math.sin(th))
                    if 1 <= X2 < W - 1 and 1 <= Y2 < H - 1:
                        v[Y2, X2] = max(v[Y2, X2], 1.05 - 0.6 * k)
            ax, ay = np.abs(x - EX), np.abs(y - EY)
            v = np.maximum(v, 1.15 * (np.minimum(ax, ay) * 5 + np.maximum(ax, ay) < 13 * (1 - k)))
        o = np.zeros((H, W, 4), np.uint8)
        for col, k in zip(ramp, CUT):
            o[v >= k] = col + (255,)
        for u, dx, dy, life in emb:
            w = a / life
            if 0.05 < w < 1:
                X2, Y2 = int(c[0] + EX * u + dx * w), int(c[1] + EY * u + dy * w)
                o[Y2, X2] = ramp[max(1, int(7 * (1 - w)))] + (255,)
        fr.append(o)
    return fr, c


def whip_over():
    return whip(-1, ROSE)


def whip_under():
    return whip(1, INK)


def leash(n=38, tight=7, cut=21):
    W, H, c = 104, 60, (6, 16)
    EX, EY = 90, 23
    rng = np.random.default_rng(8)
    emb = [(rng.uniform(0.02, 1), rng.uniform(-9, 9), rng.uniform(-9, 6), rng.uniform(0.5, 1)) for _ in range(26)]
    fr = []
    for i in range(n):
        o = np.zeros((H, W, 4), np.uint8)
        reach = 1 - (1 - min(1, (i + 1) / 5)) ** 1.8
        sag = 13 * (1 - min(1, max(0, i - 2) / (tight - 2))) if i < tight else 0
        gone = max(0.0, (i - cut) / (n - cut - 1))
        pts = {}
        for q in range(260):
            u = q / 259
            if u > reach or (gone and abs(u - 0.55) < 0.62 * gone ** 0.6):       # it parts in its middle and both ends burn back
                continue
            x = EX * u
            ph = i * 0.25
            ring = math.exp(-0.09 * max(0, i - tight)) if i >= tight else 0.5
            y = EY * u + (sag + 3.5 + 0.8 * math.sin(ph * 0.8)) * math.sin(math.pi * u) + (2.4 * ring + 0.9) * math.sin(math.pi * u) ** 0.7 * math.sin(math.tau * 1.25 * u - ph * 1.7) * min(1, reach * 1.2)
            y += 3 * gone * math.sin(9 * u + i)
            run = 1 - ((u + i * 0.09) % 0.34) / 0.34                              # light running home to her hand
            k = (0.55 + 0.5 * run ** 3) * (1 - 0.8 * gone)
            pts[(int(c[0] + x), int(c[1] + y))] = k
        for (X, Y), k in pts.items():
            if k > 0.72:
                for dy in (-1, 1):
                    if (X, Y + dy) not in pts and 0 <= Y + dy < H:
                        o[Y + dy, X] = INK[2 if k > 0.9 else 1] + (255,)
        for (X, Y), k in pts.items():
            o[Y, X] = INK[min(7, max(1, int(k * 7.4)))] + (255,)
        for u, dx, dy, life in emb:
            w = gone / life
            if 0.02 < w < 1:
                dot(o, c[0] + EX * u + dx * w, c[1] + EY * u + dy * w + 5 * w * w, 1 - w)
        fr.append(o)
    return fr, c


def mirror_form(n=17):
    """The finished mirror is the kit's own picture (fx12/mirror, its first frame); only how it comes to be is drawn."""
    from PIL import Image
    m = np.asarray(Image.open("fx12/mirror/sheet.png").convert("RGBA"))[:, :33]
    H, W, c = 72, 72, (43, 36)
    px, py = int(c[0] - 16.5), int(c[1] - 24.5)
    full = np.zeros((H, W, 4), np.uint8)
    full[py:py + m.shape[0], px:px + 33] = m
    x, y = grid(W, H, c)
    rng = np.random.default_rng(14)
    # how late each cell sets: from the heart outwards, in coarse facets, the halo last
    far = np.abs(x) / 9.5 + np.abs(y) / 18.0
    facet = np.repeat(np.repeat(rng.uniform(0, 0.22, (H // 3 + 1, W // 3 + 1)), 3, 0), 3, 1)[:H, :W]
    late = far * 0.8 + facet
    fr = []
    for i in range(n):
        t = i / (n - 1)
        o = np.zeros((H, W, 4), np.uint8)
        u = min(1.0, t / 0.36)                                      # the flame's way out of the palm (-21, -5), a low bow
        fx, fy = -21 * (1 - u), -5 * (1 - u) - 4 * math.sin(math.pi * u)
        g = float(sm(0.3, 0.92, np.float64(t))) * 1.75
        on = (late < g) & (full[..., 3] > 0)
        o[on] = full[on]
        rim = on & (late > g - 0.2) & (far < 1.15)                   # still hot where it has just set
        o[rim] = INK[7] + (255,)
        rim2 = on & (late > g - 0.36) & (late <= g - 0.2) & (far < 1.15)
        o[rim2] = INK[5] + (255,)
        if t < 0.5:                                                 # the drop of flame, its tongues behind it
            r = 5.2 * (1 - 0.9 * float(sm(0.36, 0.5, np.float64(t))))
            for q in range(6):
                w = max(0.0, u - 0.14 * q)
                bx, by = -21 * (1 - w), -5 * (1 - w) - 4 * math.sin(math.pi * w)
                d = np.hypot((x - bx) / 1.1, y - by + 1.4 * q * 0.5 * math.sin(i + q))
                v = np.clip(1.05 - d / max(0.6, r * (1 - q / 6.5)), 0, 1) * (1 - q / 10)
                k = paint(v)
                put = (k[..., 3] > 0) & ((o[..., 3] == 0) | (q == 0))
                o[put] = k[put]
        for k in range(22):                                         # embers run after it and into the mirror
            t0 = 0.05 + (k * 0.618) % 1 * 0.6
            v = (t - t0) / 0.3
            if 0 < v < 1:
                a = k * 2.4
                sx, sy = (-21 + 4 * math.cos(a), -5 + 6 * math.sin(a)) if k % 2 else (21 * math.cos(a), 27 * math.sin(a))
                ex, ey = 6 * math.cos(a * 1.7), 13 * math.sin(a * 1.7)
                w = v ** 1.5
                dot(o, c[0] + sx + (ex - sx) * w, c[1] + sy + (ey - sy) * w - 3 * math.sin(math.pi * v), 0.4 + 0.6 * v)
        fr.append(o)
    return fr, c


if __name__ == "__main__":
    out = sys.argv[1]
    for name, f, loop in (("wick_draw", draw, False), ("wick_flash", flash, False), ("wick_comet", comet, False), ("wick_burst", burst, False), ("glide_wisp", wisp, False), ("ward_pane", ward, False),
                          ("moon_form", moon_form, False), ("moon_fly", moon_fly, False), ("moon_cut", moon_cut, False), ("ash_wind", ash_wind, False), ("charm_trail_high", trail_high, False), ("whip_over", whip_over, False), ("whip_under", whip_under, False), ("leash", leash, False), ("mirror_form", mirror_form, False), ("charm_trail_low", trail_low, False)):
        fr, pv = f()
        edge = [i for i, a in enumerate(fr) if max(a[0, :, 3].max(), a[-1, :, 3].max(), a[:, 0, 3].max(), a[:, -1, 3].max())]
        write(f"{out}/{name}", fr, 1000 / 60, {"image": "sheet.png", "loop": loop, "pivot": list(pv)})
        print(name, len(fr), "TOUCHES THE EDGE %s" % edge if edge else "clear of the edge")
