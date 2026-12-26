"""Valeria's skills as measured cuts (2026-12-26): a thin line is measured on the enemy while everything holds its breath, she cuts faster than the eye, and the wound opens along the line, in heartbeats: python -I trial.py <out dir> [names]. One unit = one cell here, 60 pictures a second."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import fxkit
from fxkit import Frame, save  # noqa: E402
from cuts import SILVER, PALE, STRAW, chip, swept  # noqa: E402
from states import WHITE, GOLD, EMBER, HOT, RED, CRIM, WINE  # noqa: E402
fxkit.Z = 1.0

OPEN = 0.98   # Guillotine Edge: the blow
TOP, FOOT, LEAN = 68, 3, 11.0   # the measured line on the enemy: from TOP cells over the floor down to it, leaning LEAN cells


INK = (12, 10, 16)
SCAR, SUN, STAR = (255, 56, 44), (255, 196, 64), (255, 240, 160)   # her light: scarlet with a gold edge


def dot(f, x, y, col):
    """One cell, whatever part of it (x, y) falls on."""
    x, y = int(math.floor(x)), int(math.floor(y))
    if 0 <= y < f.a.shape[0] and 0 <= x < f.a.shape[1]: f.a[y, x] = (*col, 255)


def line_x(cx, up): return cx + LEAN * (up / TOP - 0.5)


def guill_measure():
    """The line she measures, down through the neck: a point of light runs down and leaves a thread with notches like a rule; the thread beats twice, like a heart, and is gone
    in the picture she strikes in. From 0.40 s of the clip. The origin is on the floor under the enemy."""
    W, H, cx, cy = 48, 104, 24, 98; out = []
    for i in range(25):
        t = i / 60; f = Frame(W, H); u = min(1.0, t / 0.13); low = TOP - (TOP - FOOT) * u * u * (3 - 2 * u)
        beat = max(math.exp(-((t - b) / 0.028) ** 2) * k for b, k in ((0.165, 1.0), (0.225, 0.6), (0.325, 1.0), (0.385, 0.6)))
        for up in range(int(low), TOP):
            x, y = line_x(cx, up), cy - up; e = min(1.0, (TOP - up) / 9, (up - FOOT + 1) / 7)
            if beat > 0.35 and e > 0.5: dot(f, x - 1, y, RED); dot(f, x + 1, y, RED)
            if e >= 1 or up % 2: dot(f, x, y, WHITE)
            if up % 8 == 4 and e >= 1:
                n = 5 if up == 44 else 2 if up % 16 == 4 else 1
                for k in range(1, n + 1): dot(f, x + k, y, WHITE if up == 44 else SILVER)
                if up == 44:
                    for k in range(1, n + 1): dot(f, x - k, y, WHITE)
        if u < 1: f.cross(line_x(cx, low), cy - low, 6, WHITE)
        out.append(f)
    return out, (cx, cy)


def guill_fall():
    """The stroke: a great sickle of bare steel on the sword's real way from behind her head to the stones, its light reaching a third farther than the blade; it burns away from
    its tail in torn threads. The origin is her ground at home."""
    a, b = 0.786, 0.846; S, V, o = swept("guillotine_edge", a, b, 240.0, (0.05, 0.19, 1.36, 1.58), room=14, blade=70.0, wide=lambda u: 0.02 + 0.31 * math.sin(math.pi * min(1.0, u * 0.86 + 0.02)) ** 1.1); L = b - a; H, W = S.shape
    rng = np.random.default_rng(2611); grain = rng.random((H, W)); out = []; run = S / L
    for i in range(12):
        t = i / 60; f = Frame(W * fxkit.Z - 0.5, H * fxkit.Z - 0.5); u = max(0.0, (t - L) / 0.12); lick = 0.5 + 0.5 * np.sin(run * 17 + V * 5 - t * 30) * np.cos(run * 7 + t * 11)
        lit = (S <= t) & (run > u * 1.15 - 0.15) & (V <= 1 - 0.55 * u - 0.30 * lick * min(1.0, u * 2.5 + 0.35)); strand = u > 0.12
        for lim, c in ((1.0, CRIM), (0.82, RED), (0.62, SCAR), (0.36, SUN), (0.24, WHITE)): f.put(lit & (V <= lim), c)
        if strand: f.a[lit & ((V * 7) % 1.0 < 0.55 * u)] = 0
        out.append(f)
    return out, o


def guill_split():
    """What the stroke does to the floor: the stones break open along the line of the sword to far beyond the enemy, slabs stand up on both sides one after the other and fall back, dust runs
    along it; as the wound opens the cleft fills with fire and throws sparks. From the stroke (0.84 s). The origin is on the floor under the enemy."""
    rng = np.random.default_rng(2616); W, H, cx, cy = 176, 66, 74, 54; out = []; q0 = OPEN - 0.84; xs = np.linspace(cx - 50, cx + 92, 48); jag = np.cumsum(rng.uniform(-1.1, 1.1, 48)); jag = (jag - np.linspace(jag[0], jag[-1], 48)) * 0.7
    slab = [(x, (x - xs[0]) / 1100 + rng.uniform(0, 0.02), rng.uniform(70, 210) * (1 - 0.35 * abs(x - cx) / 90), rng.uniform(-22, 22) + (x - cx) * 0.25, rng.uniform(1.6, 5.4), rng.uniform(0.38, 0.72), rng.integers(3)) for x in rng.uniform(xs[9], xs[-1], 14)]
    dust = [(x, (x - xs[0]) / 1100 + rng.uniform(0, 0.04), rng.uniform(-14, 22), rng.uniform(4, 16), rng.uniform(2.5, 6.5)) for x in rng.uniform(xs[0], xs[-1], 40)]
    side = [(rng.uniform(xs[3], xs[-6]), rng.choice((-1, 1)), rng.uniform(5, 15), rng.uniform(-1, 1)) for _ in range(15)]; spit = [(b + rng.uniform(0, 0.03), rng.uniform(xs[4], xs[-8]), rng.uniform(-50, 70), rng.uniform(90, 300) * k, rng.uniform(0.3, 0.6), rng.uniform(1.0, 2.8)) for b, k, n in ((0.0, 1.0, 44), (0.17, 0.7, 24), (0.33, 0.5, 14)) for _ in range(n)]
    for i in range(80):
        t = i / 60; f = Frame(W, H); head = xs[0] + 1500 * t; q = t - q0; k = q / 0.66; shut = max(0.0, (t - 0.95) / 0.38)
        glow = 0.0 if q < 0 else max(0.0, 1 - k) * (1 + 0.3 * max(math.exp(-((q - b) / 0.04) ** 2) for b in (0.02, 0.19, 0.35)))
        for x, sd, ln, sl in side:   # short cracks off the main one
            if x < head:
                f.line(x, cy, x + ln * 0.9, cy + sd * ln * 0.30, 1.6 * (1 - shut), 0.5, (20, 18, 26))
                if glow > 0.25: f.line(x, cy, x + ln * 0.6, cy + sd * ln * 0.20, 1.2 * glow, 0.4, EMBER)
        for m in range(47):
            if xs[m] > head: break
            w = 5.0 * math.sin(math.pi * (m + 1) / 49) ** 0.6 * (1 - shut)
            if w > 0.4:
                f.line(xs[m], cy + jag[m], xs[m + 1], cy + jag[m + 1], w + 1.6, w + 1.6, (92, 88, 100)); f.line(xs[m], cy + jag[m] + 0.8, xs[m + 1], cy + jag[m + 1] + 0.8, w, w, (14, 12, 20))
        for m in range(47):
            w = 5.0 * math.sin(math.pi * (m + 1) / 49) ** 0.6 * (1 - shut)
            if glow > 0.05 and xs[m] < head and w > 0.4:
                for h, c in ((1.0, SCAR), (0.66, SUN), (0.34, WHITE if glow > 0.45 else STAR)): f.line(xs[m], cy + jag[m] + 0.8, xs[m + 1], cy + jag[m + 1] + 0.8, w * glow * h, w * glow * h, c)
        for x, b, v, up, r in dust:
            u = (t - b) / 0.5
            if 0 <= u < 1: e = 1 - (1 - u) ** 2.4; f.disc(x + v * e, cy - 1 - up * e, r * (1 - u) ** 0.7, (132, 126, 136) if u < 0.2 else (96, 92, 104) if u < 0.55 else (66, 64, 76), 0.75)
        for b, x, vx, vy, life, r in spit:
            u = q - b
            if 0 < u < life:
                at = lambda z: (x + vx * z, min(cy + 2, cy - vy * z + 420 * z * z)); f.line(*at(u), *at(max(0.0, u - 0.05)), r * 0.7 * (1 - u / life) + 0.3, 0.4, STRAW if u / life < 0.35 else GOLD if u / life < 0.7 else EMBER)
        for x, b, vy, vx, r, life, c in slab:
            u = t - b
            if 0 <= u < life: chip(f, x + vx * u, min(cy + 3, cy - vy * u + 330 * u * u), r * (1 - 0.75 * (u / life) ** 4), vx * u * 0.12 + x, ((112, 107, 118), (132, 126, 136), (150, 143, 150))[c])
        out.append(f)
    return out, (cx, cy)


def guill_open():
    """The cut opens along the line she measured, all steel and light, no blood: a white cut stands from the floor to the sky, burns as one blade of light that beats three times and
    closes, embers rise when it is over. From the blow.
    The origin is on the floor under the enemy."""
    rng = np.random.default_rng(2613); W, H, cx, cy = 216, 156, 78, 142; out = []; HI = 98; SKY = 138; lean = lambda up: cx + LEAN * (up / TOP - 0.5)
    ember = [(rng.uniform(0.12, 0.45), rng.uniform(-14, 60), rng.uniform(4, 80), rng.uniform(18, 60), rng.uniform(0.3, 0.55), rng.uniform(0, 6.3)) for _ in range(46)]; grain = rng.random((H, W))
    for i in range(60):
        t = i / 60; f = Frame(W, H); up = cy - f.y; mid = cx + LEAN * (up / TOP - 0.5)
        for b, x, y, v, life, ph in ember:
            u = (t - b) / life
            if 0 <= u < 1: dot(f, cx + x + 3 * math.sin(ph + u * 5), cy - y - v * u, STAR if u < 0.25 else SUN if u < 0.55 else SCAR)
        shut = max(0.0, (t - 0.12) / 0.50); beat = 1 + 0.6 * max(math.exp(-((t - b) / 0.03) ** 2) for b in (0.03, 0.18, 0.34)); grown = 1 - (1 - min(1.0, t / 0.04)) ** 2
        if shut < 1:
            half = (HI - FOOT) / 2; v = np.abs(up - FOOT - half) / half / (1 - 0.6 * shut); w = np.where(v < 1, 5.6 * grown * (1 - shut) ** 0.8 * np.clip(1 - v * v, 0, 1) * beat, 0); dx = np.abs(f.x - mid)
            for m, c in ((1.0, SCAR), (0.76, SUN), (0.52, WHITE)): f.put(dx <= np.where(w > 0.4, np.maximum(w * m, 0.51), 0), c)
        if t < 0.10: z = 1 - t / 0.10; f.put((np.abs(f.x - mid) <= (1.6 if t < 0.034 else 0.6)) & (up > -2) & (up < SKY) & ((t < 0.034) | (up > HI * 0.9) & (up < HI + (SKY - HI) * z)), WHITE)
        out.append(f)
    return out, (cx, cy)


DUST = ((30, 25, 30), (56, 47, 48), (92, 77, 69), (138, 116, 94), (196, 170, 132))   # torn earth and sand, dark to lit


def _earth(front):
    """The floor torn up along the cut: plumes of earth and sand that shoot up in a fan, one after the other from her sword to far beyond the enemy, pointed like flames of stone;
    they hang, tear off the floor and rain down; slabs of the floor and clods fly out of them, dust rolls away over the stones. Two sheets, a high one behind the enemy and a low one before
    him. From the blow, the origin on the floor under him."""
    rng = np.random.default_rng(2631 if front else 2630); W, H, cx, cy = 240, (96 if front else 176), 104, (82 if front else 164); g = 620.0; out = []; tall = 0.12 if front else 1.0
    def rise(s, h, hang):   # thrown up by a blast: most of the height in a tenth of a second, a moment's hang, then it falls
        u = min(1.0, max(0.0, s / 0.16)); fall = max(0.0, s - hang); return h * (1 - (1 - u) ** 3) - g * fall * fall / 2
    plumes = []
    for k in range(9 if front else 34):
        x = rng.uniform(-20, 108) if k > 5 else (-18, -6, 8, 26, 48, 76)[k]; near = max(0.0, 1 - abs(x - 12) / 108); h = (46 + 100 * near ** 0.8) * rng.uniform(0.62, 1.05) * (0.13 if front else 1.0)
        plumes.append((h, x, abs(x + 40) / 2600 + rng.uniform(0, 0.025), x * 0.34 + rng.uniform(-12, 12), rng.uniform(5.5, 9.5) * (0.42 if front else 1.0), rng.uniform(0.17, 0.27), [(rng.uniform(-1, 1), rng.uniform(0.75, 1.25), rng.uniform(0, 1)) for _ in range(16)]))
    plumes.sort(key=lambda q: -q[0])
    rock = [(rng.uniform(-22, 104), rng.uniform(0.0, 0.04), rng.uniform(60, 165) * tall ** 0.6, rng.uniform(-60, 60), rng.uniform(1.8, 7.0 if not front else 3.0), rng.uniform(0.16, 0.26), rng.integers(3)) for _ in range(9 if front else 46)]
    sand = [(rng.uniform(-24, 110), rng.uniform(0, 0.05), rng.uniform(40, 175) * tall ** 0.6, rng.uniform(-95, 95), rng.uniform(0.6, 1.5), rng.uniform(0.13, 0.28), rng.integers(3, 5)) for _ in range(34 if front else 190)]
    roll = [(rng.uniform(-22, 100), rng.uniform(0.0, 0.20), rng.uniform(8, 40), rng.uniform(0, 5), rng.uniform(2.5, 5.5), rng.uniform(0.45, 0.85)) for _ in range(30)] if front else []
    for i in range(74):
        t = i / 60; f = Frame(W, H)
        for h, x, d, drift, r0, hang, puffs in plumes:
            s = t - d
            if s <= 0: continue
            y1 = rise(s, h, hang); y0 = max(0.0, rise(s - 0.10, h * 0.80, hang * 0.7)) if s > 0.16 else 0.0   # a spurt: pointed at the tip, its root torn off the floor a moment later
            if y1 < 2 or y1 - y0 < 3: continue
            thin = 1 - 0.75 * min(1.0, max(0.0, (s - 0.16) / 0.42)); curl = drift * min(1.5, 0.35 + s * 2.0); at = lambda y: (cx + x + curl * (y / h) ** 1.5, cy - y); n = 9; pts = [at(y0 + (y1 - y0) * k / n) for k in range(n + 1)]; w = r0 * 1.9 * thin
            for off, m, c in ((0.0, 1.0, 0), (-0.05, 0.80, 1), (-0.15, 0.54, 2), (-0.24, 0.26, 3), (-0.28, 0.10, 4)):
                for k in range(n):
                    a, b = (1 - k / n) ** 0.8, (1 - (k + 1) / n) ** 0.8; root = 1.0 if y0 <= 0 else min(1.0, 0.25 + k / 3); wa, wb = w * m * a * root, w * m * b * min(1.0, root + 0.33 if y0 > 0 else 1.0)
                    if wa > 0.45: f.line(pts[k][0] + off * w, pts[k][1], pts[k + 1][0] + off * w * b, pts[k + 1][1] - 0.6, wa, max(0.4, wb), DUST[c])
            for m, (sw, big, die) in enumerate(puffs[:7]):   # crumbs that come off it
                yy = y0 + (y1 - y0) * (0.25 + 0.75 * die); px_, py_ = at(yy); u = min(1.0, s / 0.3); f.disc(px_ + sw * (w * 0.7 + 9 * u), py_ - 2 * big, (0.7 + 1.3 * big * die) * thin, DUST[1 + m % 3])
        if t < 0.22:   # the light of the cut from below
            n = 1 - t / 0.22; lit = (f.a[..., 3] > 0) & (cy - f.y < (9 if front else 26) * n * (0.7 + 0.3 * np.sin(f.x * 0.5))); warm = (f.a[..., 0] > 80); f.put(lit & warm, SUN); f.put(lit & ~warm, SCAR)
        for x, d, h, vx, r, hang, c in sand:
            s = t - d
            if s > 0:
                y = rise(s, h, hang)
                if y > 0: f.line(cx + x + vx * s, cy - y, cx + x + vx * (s - 0.02), cy - rise(s - 0.02, h, hang), r, r * 0.6, DUST[c])
        for x, d, h, vx, r, hang, c in rock:
            s = t - d
            if s > 0:
                y = rise(s, h, hang)
                if y > -3: chip(f, cx + x + (vx + x * 0.6) * s, cy - y, r * (1 if y > 3 or s < 0.2 else 0.7), vx * s * 0.13 + x, ((112, 107, 118), (132, 126, 136), (138, 122, 110))[c])
        for x, b, v, h, r, life in roll:
            u = (t - b) / life
            if 0 <= u < 1:
                e = 1 - (1 - u) ** 2.2; bx, by, rr = cx + x + (1 if x > 0 else -1) * v * e, cy - 1 - h * e, r * (0.5 + 0.5 * min(1.0, u * 4)) * (1 - u) ** 0.55; f.disc(bx, by, rr, DUST[1], 0.66)
                if u < 0.6: f.disc(bx - 0.2 * rr, by - 0.18 * rr, rr * 0.72, DUST[2], 0.62)
                if u < 0.3: f.disc(bx - 0.3 * rr, by - 0.3 * rr, rr * 0.4, DUST[3], 0.6)
        out.append(f)
    return out, (cx, cy)


def guill_earth(): return _earth(False)


def guill_earth_fore(): return _earth(True)


def guill_gather():
    """While she waits: threads of scarlet and gold light run in from all round, bend and are drawn into the lifted sword, faster and faster, until the picture before she strikes.
    From 0.42 s. The origin is the floor where she stands."""
    rng = np.random.default_rng(2621); W, H, cx, cy = 150, 150, 72, 140; out = []; P = []
    for _ in range(46):
        a, r, life = rng.uniform(0, 6.283), rng.uniform(42, 74), rng.uniform(0.12, 0.22); P.append((rng.uniform(0, 1) ** 0.6 * (0.34 - life * 0.9), a, r, life, rng.uniform(56, 108), rng.choice((-1, 1)) * rng.uniform(0.3, 0.9), rng.uniform(0.8, 2.0)))
    for i in range(23):
        t = i / 60; f = Frame(W, H)
        for b, a, r, life, h, bend, w in P:
            q = (t - b) / life
            if not 0 <= q < 1.25: continue
            tx, ty = cx - 1 - (h - 60) * 0.12, cy - h
            def at(k): k = min(1.0, max(0.0, k)); d = r * (1 - k ** 2.2); return tx + math.cos(a + bend * (1 - k)) * d, ty + math.sin(a + bend * (1 - k)) * d * 0.85
            for k in range(8):
                u = q - 0.034 * k
                if 0 <= u < 1: f.line(*at(u), *at(u - 0.036), w * (1 - k / 9), w * (1 - (k + 1) / 9), WHITE if k < 1 else STAR if k < 3 else SUN if k < 5 else SCAR)
        out.append(f)
    return out, (cx, cy)


def hilt_blow():
    """The hilt goes home: a short dry knock, five splinters of light thrown on past him. The origin is where it lands."""
    rng = np.random.default_rng(2614); W, H, cx, cy = 34, 24, 8, 12; ray = [(a + rng.uniform(-5, 5), rng.uniform(70, 170), rng.uniform(0.09, 0.17)) for a in (-52, -24, -4, 18, 44)]; out = []
    for i in range(12):
        t = i / 60; f = Frame(W, H)
        for a, v, life in ray:
            q = t / life
            if q < 1: c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); r1 = 3 + v * t; r0 = 2 + v * t * q; f.line(cx + c * r0, cy + s * r0, cx + c * r1, cy + s * r1, 0.5, 2.0 * (1 - q), WHITE if q < 0.5 else SILVER)
        if t < 0.07: f.cross(cx, cy, 8 * (1 - t / 0.07) + 1, WHITE)
        out.append(f)
    return out, (cx, cy)


def shade(clip, start, count, late, up, gone_at, size, seed, point=True):
    """The Corrupted form only: what lives in the Pit strikes with her. Her own dark figure, larger than she is, stands up behind her out of her own fire and does what she does `late` seconds
    after her. start = the clip's time of the first picture, up = how long it takes to stand, gone_at = when it falls apart; size = (w, h, x, floor) of the sheet. The origin is the floor where she stands."""
    import json
    rig = Path(sys.argv[1]).resolve().parent / "rig_dark"; old = sys.argv; sys.argv = ["x", str(rig)]; sys.path.insert(0, str(Path(__file__).parents[1] / "rig/tools")); import preview as P; sys.argv = old; import valeria_anims as A
    P.K = 1.0; W, H, ox, gy = size; big = 1.28; gx0, gy0 = (v / P.r["scale"] for v in P.r["ground"]); an = P.r["anims"][clip]; rng = np.random.default_rng(seed); out = []; memo = {}
    grain = rng.random((H, W)); grain = (grain + np.roll(grain, 1, 0) + np.roll(grain, 1, 1)) / 3; grain = (grain - grain.min()) / np.ptp(grain); yy, xx = np.mgrid[0:H, 0:W]
    ys, xs = (gy0 + (yy + 0.5 - gy) * 7 / big).astype(int), (gx0 + (xx + 0.5 - ox) * 7 / big).astype(int)
    for i in range(count):
        t = start + i / 60; at = round(max(start - 0.02, t - late) * 60) / 60; f = Frame(W, H)
        if at not in memo: memo[at] = np.asarray(P.draw(an, at)).astype(int)
        im = memo[at]; ok = (ys >= 0) & (ys < im.shape[0]) & (xs >= 0) & (xs < im.shape[1]); c = im[np.clip(ys, 0, im.shape[0] - 1), np.clip(xs, 0, im.shape[1] - 1)]; on = ok & (np.abs(c - (62, 66, 82)).sum(2) > 14); lum = c.sum(2) / 765
        m = np.eye(3); chain = ["blade"]   # its sword's end is drawn anew: enlarged, the one-cell point of hers would be blunt. Where the sword is, read off the built rig
        while P.P[chain[0]]["parent"]: chain.insert(0, P.P[chain[0]]["parent"])
        tr = {q["part"]: P.samp(q["keys"], at) for q in an["tracks"]}
        for n in chain:
            dx, dy, ro, sx_, sy_ = tr.get(n, (0, 0, 0, 1, 1)); q = math.radians(ro); pp = P.P[P.P[n]["parent"]]["pivot"] if P.P[n]["parent"] else (0, 0)
            m = m @ np.array([[math.cos(q) * sx_, -math.sin(q) * sy_, P.P[n]["pivot"][0] - pp[0] + dx], [math.sin(q) * sx_, math.cos(q) * sy_, P.P[n]["pivot"][1] - pp[1] + dy], [0, 0, 1]])
        q = math.atan2(m[1, 0], m[0, 0]) - math.radians(44.9); k = big / (7 / 6); x, y = 37 + (m[0, 2] - gx0) / 6, 78 + (m[1, 2] - gy0) / 6
        px, py = xx + 0.5 - ox - (x - 37) * k, yy + 0.5 - gy - (y - 78) * k; along, off = px * math.cos(q) + py * math.sin(q), -px * math.sin(q) + py * math.cos(q); L = A.LONG * k; end = (along > 0.62 * L) & point   # not when she holds it by the blade
        half = np.interp(along / L, (0.62, 0.86, 1.06), (3.1, 2.5, 0.3)); on = (on & ~(end & (np.abs(off) < 7))) | (end & (along <= 1.06 * L) & (np.abs(off) <= half)); lum = np.where(end & (np.abs(off) < 7), np.where(np.abs(off) < 0.8, 0.5, 0.0), lum)
        born = (gy - yy) / 120 < (t - start) / up * 1.2 + 0.25 * (grain - 0.5); gone = grain > (t - gone_at) / 0.26; m = on & born & gone
        core = m & np.roll(on, 1, 0) & np.roll(on, -1, 0) & np.roll(on, 1, 1) & np.roll(on, -1, 1)
        f.put(m, (112, 44, 164)); f.put(core, (20, 9, 34)); f.put(core & (lum > 0.30), (54, 20, 92)); f.put(core & (lum > 0.62), (150, 74, 210))
        out.append(f)
    return out, (ox, gy)


def guill_shade(): return shade("guillotine_edge", 0.44, 56, 0.10, 0.24, 1.08, (172, 152, 48, 146), 2615)


def nib_shade(): return shade("crimson_nib", 0.36, 40, 0.06, 0.05, 0.66, (196, 112, 64, 106), 2645)


def nib_needle():
    """Crimson Nib: the thrust drawn on by a needle of light, through the enemy and out behind him, thin as a hair at both ends; it burns away from her side. The origin is the
    spot on his chest."""
    W, H, cx, cy = 176, 28, 74, 14; rng = np.random.default_rng(2641); out = []; bits = [(rng.uniform(-30, 80), rng.uniform(-1, 1), rng.uniform(20, 120), rng.uniform(0.12, 0.3)) for _ in range(16)]
    for i in range(20):
        t = i / 60; f = Frame(W, H); go = min(1.0, t / 0.035); x1 = cx - 20 + 116 * (1 - (1 - go) ** 2); burn = max(0.0, (t - 0.07) / 0.22); x0 = cx - 24 + 108 * burn ** 1.3
        v = (f.x - x0) / max(1.0, x1 - x0); w = 9.6 * np.clip(v, 0, 1) ** 0.55 * np.clip((1 - v) * 3.2, 0, 1) ** 0.8 * (1 - 0.75 * burn); d = np.abs(f.y - cy + 0.5)
        if burn < 1:
            for m, c in ((1.0, SCAR), (0.66, SUN), (0.40, WHITE)): f.put((v > 0) & (v < 1) & (d <= w * m) & (w * m > 0.3), c)
        for x, sd, vx, life in bits:
            u = (t - 0.03) / life
            if 0 < u < 1: f.line(cx + x + vx * t, cy + sd * (2 + 22 * t), cx + x + vx * t - 7 * (1 - u), cy + sd * (2 + 18 * t), 1.0, 0.4, STAR if u < 0.4 else SUN if u < 0.7 else SCAR)
        out.append(f)
    return out, (cx, cy)


def nib_wind():
    """The dash: she is gone from one place and stands in the other. What is left between is a tunnel of torn air, long flat threads of light and dust running after her, longest at the
    height of the sword, and the stones ploughed open under it. From the picture she lets go (0.25 s); the origin is her ground at home."""
    rng = np.random.default_rng(2646); W, H, cx, cy = 146, 70, 36, 62; out = []
    P = [(rng.uniform(0, 0.055), h, rng.uniform(40, 98) * (1.25 - abs(h - 33) / 60), rng.uniform(0.9, 4.0) * (1.2 - abs(h - 33) / 50), rng.uniform(0.10, 0.22), rng.integers(4)) for h in rng.uniform(2, 56, 62)]
    grit = [(rng.uniform(0, 70), rng.uniform(-150, 30), rng.uniform(40, 210), rng.uniform(0.7, 2.2), rng.uniform(0.25, 0.5), rng.integers(2, 5)) for _ in range(110)]
    for i in range(36):
        t = i / 60; f = Frame(W, H); head = 84 * min(1.0, t / 0.055)
        q = max(0.0, 1 - t / 0.5); f.line(cx - 6 + 30 * (1 - q), cy + 1, cx + head, cy + 1, 1.4 * q, 3.0 * q, INK)
        if t < 0.24: k = 1 - t / 0.24; f.line(cx - 2, cy + 1, cx + head, cy + 1, 0.6 * k, 2.2 * k, SCAR); f.line(cx + 8, cy + 1, cx + head, cy + 1, 0.4, 1.1 * k, SUN)
        for b, h, ln, w, life, c in P:
            u = (t - b) / life
            if 0 <= u < 1: x1 = cx - 8 + 84 * min(1.0, (t - b) / 0.05) - 4 * (h % 5); x0 = x1 - ln * (1 - u); f.line(max(cx - 26, x0), cy - h, x1, cy - h, 0.4, w * (1 - u) + 0.3, (WHITE, STAR, SCAR, PALE)[c] if u < 0.6 else (SILVER, SUN, CRIM, PALE)[c])
        for x, vx, vy, r, life, c in grit:
            s = t - 0.02 - x / 1100
            if 0 < s < life: g = lambda z: (cx + x + vx * z, min(cy, cy - vy * z + 300 * z * z)); f.line(*g(max(0.0, s - 0.03)), *g(s), 0.4, r * (1 - 0.5 * s / life), DUST[c])
        out.append(f)
    return out, (cx, cy)


def nib_coil():
    """The breath before it: dust and pebbles lift off the stones and are drawn in under her, a thread of light runs up the drawn back sword's height. From 0.08 s; the origin is her ground."""
    rng = np.random.default_rng(2647); W, H, cx, cy = 92, 54, 44, 48; out = []; P = [(rng.uniform(0, 0.16), rng.choice((-1, 1)) * rng.uniform(16, 40), rng.uniform(0, 26), rng.uniform(0.07, 0.12), rng.uniform(0.7, 1.8), rng.integers(4)) for _ in range(40)]
    peb = [(rng.uniform(-26, 24), rng.uniform(4, 15), rng.uniform(0.7, 1.9), rng.uniform(0, 0.05)) for _ in range(18)]
    for i in range(16):
        t = i / 60; f = Frame(W, H)
        for b, x, h, life, w, c in P:
            u = (t - b) / life
            if 0 <= u < 1: g = lambda k: (cx - 6 + x * (1 - k ** 1.8), cy - 1 - h * (1 - 0.5 * k)); f.line(*g(max(0.0, u - 0.30)), *g(u), 0.4, w, (DUST[4], DUST[3], SUN, SCAR)[c])
        for x, h, r, b in peb:
            u = min(1.0, max(0.0, (t - b) / 0.18))
            if u > 0: chip(f, cx + x, cy - h * u, r, x, (132, 126, 136))
        out.append(f)
    return out, (cx, cy)


def nib_star():
    """Where the point goes in: one hard star, long level arms, gone in a tenth of a second. The origin is the spot on his chest."""
    W, H, cx, cy = 64, 48, 28, 24; out = []
    for i in range(9):
        t = i / 60; f = Frame(W, H); q = t / 0.14; k = (1 - q) ** 0.7
        for a, n, w in ((0, 30, 4.4), (180, 20, 4.4), (90, 21, 3.4), (270, 21, 3.4), (38, 12, 2.2), (142, 10, 2.2), (218, 10, 2.2), (322, 12, 2.2)):
            c, z = math.cos(math.radians(a)), math.sin(math.radians(a)); L = n * (0.55 + 0.45 * min(1.0, t / 0.03)) * k
            for m, col in ((1.0, SCAR), (0.7, SUN), (0.42, WHITE)): f.line(cx, cy, cx + c * L * (0.6 + 0.4 * m), cy + z * L * (0.6 + 0.4 * m), w * k * m, 0.3, col)
        out.append(f)
    return out, (cx, cy)


def nib_gust():
    """The force of it goes on behind him: the stones are scoured in a line from under her sword to far beyond him, sand, grit and small slabs are blown away low and flat, dust rolls after
    them. Behind the enemy; the origin is on the floor under him."""
    rng = np.random.default_rng(2642); W, H, cx, cy = 196, 96, 66, 88; out = []
    grit = [(rng.uniform(-44, 14), rng.uniform(0, 0.05), rng.uniform(140, 620), rng.uniform(-6, 260), rng.uniform(0.6, 2.4), rng.uniform(0.26, 0.6), rng.integers(2, 5)) for _ in range(190)]
    rock = [(rng.uniform(-30, 18), rng.uniform(0, 0.04), rng.uniform(140, 460), rng.uniform(50, 230), rng.uniform(1.2, 3.8), rng.integers(3)) for _ in range(17)]
    puff = [(rng.uniform(-34, 30), rng.uniform(0.0, 0.10), rng.uniform(24, 92), rng.uniform(1, 11), rng.uniform(3, 7.5), rng.uniform(0.3, 0.55)) for _ in range(34)]
    for i in range(48):
        t = i / 60; f = Frame(W, H); k = max(0.0, 1 - t / 0.6); x1 = cx - 44 + 140 * min(1.0, t / 0.08)
        f.line(cx - 44 + 60 * (1 - k), cy + 1, x1, cy + 1, 2.6 * k, 1.2 * k, INK)
        if t < 0.26: q = 1 - t / 0.26; f.line(cx - 40, cy + 1, x1, cy + 1, 1.0 * q, 2.2 * q, SCAR); f.line(cx - 30, cy + 1, x1 - 6, cy + 1, 0.5 * q, 1.2 * q, SUN)
        for x, b, vx, h, r, life in puff:
            u = (t - b) / life
            if 0 <= u < 1:
                e = 1 - (1 - u) ** 2.4; bx, by, rr = cx + x + vx * e, cy - 1 - h * e, r * (0.5 + 0.5 * min(1.0, u * 4)) * (1 - u) ** 0.6; f.disc(bx, by, rr, DUST[1], 0.62)
                if u < 0.55: f.disc(bx - 0.2 * rr, by - 0.15 * rr, rr * 0.7, DUST[2], 0.6)
                if u < 0.25: f.disc(bx - 0.3 * rr, by - 0.25 * rr, rr * 0.4, DUST[3], 0.6)
        for x, b, vx, vy, r, life, c in grit:
            s = t - b
            if 0 < s < life: g = lambda z: (cx + x + vx * z * (1 - 0.4 * z / life), min(cy, cy - vy * z + 300 * z * z)); f.line(*g(max(0.0, s - 0.03)), *g(s), 0.4, r * (1 - 0.5 * s / life), DUST[c])
        for x, b, vx, vy, r, c in rock:
            s = t - b; n = 2 * vy / 760
            if 0 < s < n + 0.12: chip(f, cx + x + vx * min(s, n), min(cy, cy - vy * s + 380 * s * s) if s < n else cy, r * (1 if s < n else 1 - (s - n) / 0.12), vx * s * 0.08 + x, ((112, 107, 118), (132, 126, 136), (138, 122, 110))[c])
        out.append(f)
    return out, (cx, cy)


def nib_bow():
    """The air she pushes before her: it breaks off the point in long swept back edges, above and below, and is thrown wide as she drives on. The origin is the sword's point."""
    W, H, cx, cy = 128, 104, 98, 52; out = []; rng = np.random.default_rng(2648); E = [(sd, a, ln, b) for sd in (-1, 1) for a, ln, b in ((15, 92, 0.0),)]
    bits = [(rng.choice((-1, 1)), rng.uniform(10, 65), rng.uniform(120, 460), rng.uniform(0.10, 0.28), rng.uniform(0.6, 1.8)) for _ in range(44)]
    for i in range(20):
        t = i / 60; f = Frame(W, H)
        for sd, a, ln, b in E:
            u = (t - b) / 0.20
            if 0 <= u < 1:
                go = min(1.0, u * 4); c, z = math.cos(math.radians(a)), math.sin(math.radians(a)); n = [(cx - c * ln * go * v - 34 * u * v, cy + sd * (z * ln * go * v ** 0.86 + (3 + 20 * u) * v)) for v in np.linspace(max(0.0, u * 1.25 - 0.3), 1, 14)]
                for m, col in ((1.0, SCAR), (0.62, SUN), (0.32, WHITE)):
                    for k in range(len(n) - 1):
                        v = k / (len(n) - 1); w = 6.4 * math.sin(math.pi * min(1.0, 0.12 + v * 0.88)) ** 0.8 * (1 - u) ** 0.7 * m
                        if w > 0.4: f.line(*n[k], *n[k + 1], w, w, col)
        for sd, a, v, life, r in bits:
            u = t / life
            if u < 1: c, z = math.cos(math.radians(a)), sd * math.sin(math.radians(a)); d = v * t * (1 - 0.35 * u); f.line(cx - c * max(0, d - 9), cy + z * max(0, d - 9), cx - c * d, cy + z * d, 0.4, r * (1 - u) + 0.3, STAR if u < 0.35 else SUN if u < 0.65 else SCAR)
        out.append(f)
    return out, (cx, cy)


def nib_seal():
    """What is left in him: a coal the size of the sword's point, where it went in. It beats twice like a heart and sinks. The origin is the spot."""
    rng = np.random.default_rng(2643); W, H, cx, cy = 40, 40, 20, 20; out = []; em = [(rng.uniform(0, 6.28), rng.uniform(8, 26), rng.uniform(0.2, 0.36)) for _ in range(16)]
    for i in range(38):
        t = i / 60; f = Frame(W, H); beat = max(math.exp(-((t - b) / 0.035) ** 2) * k for b, k in ((0.10, 1.0), (0.27, 0.8))); sink = min(1.0, max(0.0, (t - 0.36) / 0.14)); z = (3.4 + 4.6 * beat) * (1 - sink); d = np.abs(f.x - cx) + np.abs(f.y - cy) * 0.8
        for m, c in ((1.0, CRIM), (0.74, SCAR), (0.46, SUN), (0.24, WHITE)):
            if z * m > 0.6: f.put(d <= z * m, c)
        for a, v, life in em:
            u = (t - 0.40) / life
            if 0 <= u < 1: dot(f, cx + math.cos(a) * v * u, cy + math.sin(a) * v * u - 9 * u, SUN if u < 0.45 else SCAR)
        out.append(f)
    return out, (cx, cy)


def ham_shade(): return shade("tendon_slice", 0.33, 50, 0.07, 0.05, 0.80, (190, 100, 84, 94), 2655)


def _sweep(a0, a1, rx, ry, rise, seed, back):
    """A cut that goes round her flat over the floor: a slim crescent lying on its side, widest where the sword is, drawn on in three pictures and thinning out from its tail.
    Angles: 0 = toward the enemy, 90 = toward us, 180 = behind her. `rise` lifts its far end. The origin is the floor under her."""
    rng = np.random.default_rng(seed); W, H, cx, cy = 184, 64, 92, 56; out = []; spark = [(rng.uniform(0.15, 1), rng.uniform(60, 300), rng.uniform(10, 120), rng.uniform(0.10, 0.30), rng.uniform(0.6, 1.8)) for _ in range(40)]
    at = lambda v, r=1.0: (cx + rx * r * math.cos(math.radians(a0 + (a1 - a0) * v)), cy - 9 - rise * v * v + ry * r * math.sin(math.radians(a0 + (a1 - a0) * v)))
    for i in range(20):
        t = i / 60; f = Frame(W, H); go = min(1.0, (t + 1 / 60) / 0.055); tail = min(1.0, max(0.0, (t - 0.045) / 0.17)) ** 0.8; fat = (1 - max(0.0, t - 0.05) / 0.22)
        if fat > 0:
            n = np.linspace(tail * go, go, 70)
            for m, col in ((1.0, SCAR), (0.62, SUN), (0.34, WHITE)):
                for k in range(len(n) - 1):
                    v = (n[k] - n[0]) / max(1e-6, n[-1] - n[0]); w = 14.5 * v ** 1.2 * min(1.0, (1.02 - v) * 9) * (0.45 + 0.55 * abs(math.sin(math.radians(a0 + (a1 - a0) * n[k])))) * fat * m
                    if w > 0.45: x, y = at(n[k], 1 - 0.03 * (1 - m)); xx, yy = at(n[k + 1], 1 - 0.03 * (1 - m)); f.line(x, y, xx, yy, w * 0.8, w * 0.8, col)
        for v, sp, up, life, r in spark:
            s = t - 0.05 * v; u = s / life
            if 0 < u < 1:
                x, y = at(v); a = math.radians(a0 + (a1 - a0) * v + (90 if a1 > a0 else -90)); g = lambda z: (x + math.cos(a) * sp * z, min(cy + 3, y + math.sin(a) * sp * 0.15 * z - up * z + 260 * z * z)); f.line(*g(max(0.0, s - 0.03)), *g(s), 0.4, r * (1 - u) + 0.3, WHITE if u < 0.2 else SUN if u < 0.6 else SCAR)
        out.append(f)
    return out, (cx, cy)


def ham_sweep(): return _sweep(196, -8, 68, 9, 0, 2651, False)


def ham_tear(): return _sweep(-14, 206, 80, 9, 26, 2652, True)


def ham_skid():
    """She skids in on her knee: the shin guard ploughs sparks out of the stones and throws sand and a low roll of dust up behind her. From 0.20 s; the origin is her ground at home."""
    rng = np.random.default_rng(2653); W, H, cx, cy = 190, 60, 40, 54; out = []; S = [(rng.uniform(0, 1), rng.uniform(-360, -30), rng.uniform(20, 300), rng.uniform(0.14, 0.50), rng.uniform(0.7, 2.6), rng.integers(6)) for _ in range(160)]
    puff = [(rng.uniform(0, 1), rng.uniform(-40, 12), rng.uniform(2, 12), rng.uniform(2.4, 5.6), rng.uniform(0.25, 0.5)) for _ in range(46)]; wind = [(rng.uniform(4, 40), rng.uniform(0, 0.03), rng.uniform(34, 80), rng.uniform(0.8, 3.0), rng.uniform(0.10, 0.20), rng.integers(4)) for _ in range(30)]; far = 88
    for i in range(40):
        t = i / 60; f = Frame(W, H); go = 1 - (1 - min(1.0, t / 0.10)) ** 1.6; q = max(0.0, 1 - t / 0.5); f.line(cx + 6 + 26 * (1 - q), cy + 1, cx + 6 + far * go, cy + 1, 0.8 * q, 2.4 * q, INK)
        if t < 0.22: k = 1 - t / 0.22; f.line(cx + 6 + far * go * 0.35, cy, cx + 6 + far * go, cy, 0.4, 2.0 * k, SCAR); f.line(cx + 6 + far * go * 0.6, cy, cx + 6 + far * go, cy, 0.4, 1.1 * k, SUN)
        for h, b, ln, w, life, c in wind:
            u = (t - b) / life
            if 0 <= u < 1: x1 = cx + (far - 6) * min(1.0, (t - b) / 0.08); f.line(max(cx - 24, x1 - ln * (1 - u)), cy - h, x1, cy - h, 0.4, w * (1 - u) + 0.3, (WHITE, STAR, SCAR, PALE)[c] if u < 0.6 else (SILVER, SUN, CRIM, PALE)[c])
        for v, vx, h, r, life in puff:
            u = (t - 0.10 * v) / life
            if 0 <= u < 1:
                x, y, rr = cx + 4 + far * v + vx * (1 - (1 - u) ** 2), cy - 1 - h * u, r * min(1.0, 0.5 + u * 3) * (1 - u) ** 0.6; f.disc(x, y, rr, DUST[1], 0.6)
                if u < 0.5: f.disc(x - 0.2 * rr, y - 0.15 * rr, rr * 0.65, DUST[2], 0.6)
        for v, vx, vy, life, r, c in S:
            s = t - 0.10 * v; u = s / life
            if 0 < u < 1: g = lambda z: (cx + 6 + far * v + vx * z, min(cy, cy - vy * z + 340 * z * z)); f.line(*g(max(0.0, s - 0.03)), *g(s), 0.4, r * (1 - 0.6 * u), ((WHITE if u < 0.25 else SUN if u < 0.6 else SCAR) if c < 3 else DUST[c - 1]))
        out.append(f)
    return out, (cx, cy)


def _bite(sd, seed):
    """Where the edge goes through the ankle: one short hard line across it, level, and the stones beside it thrown the way the cut went (sd = 1 away from her, -1 back). Behind the enemy's
    leg nothing stays. The origin is the floor under him."""
    rng = np.random.default_rng(seed); W, H, cx, cy = 150, 54, 75 - 14 * sd, 46; out = []; S = [(rng.uniform(-10, 10), sd * rng.uniform(60, 420), rng.uniform(6, 200), rng.uniform(0.2, 0.5), rng.uniform(0.7, 2.4), rng.integers(1, 5)) for _ in range(230)]
    R = [(rng.uniform(-10, 10), sd * rng.uniform(60, 260), rng.uniform(50, 180), rng.uniform(1.2, 3.4)) for _ in range(18)]
    for i in range(40):
        t = i / 60; f = Frame(W, H); q = max(0.0, 1 - t / 0.17)
        for x, vx, vy, life, r, c in S:
            u = t / life
            if u < 1: g = lambda z: (cx + x + vx * z * (1 - 0.35 * z / life), min(cy, cy - vy * z + 320 * z * z)); f.line(*g(max(0.0, t - 0.03)), *g(t), 0.4, r * (1 - 0.5 * u), DUST[c])
        for x, vx, vy, r in R:
            n = 2 * vy / 760
            if t < n + 0.1: chip(f, cx + x + vx * min(t, n), min(cy, cy - vy * t + 380 * t * t) if t < n else cy, r * (1 if t < n else 1 - (t - n) / 0.1), x + vx * t * 0.08, (132, 126, 136))
        if q > 0:
            for m, col in ((1.0, SCAR), (0.62, SUN), (0.34, WHITE)): L = 38 * (1.15 - 0.4 * q); f.line(cx - L * m, cy - 9 + 1.5 * sd * m, cx, cy - 9, 0.3, 8.0 * q * m, col); f.line(cx, cy - 9, cx + L * m, cy - 9 - 1.5 * sd * m, 8.0 * q * m, 0.3, col)
        out.append(f)
    return out, (cx, cy)


def ham_bite(): return _bite(1, 2656)


def ham_rip(): return _bite(-1, 2657)


def rain_shade(): return shade("bleeding_barrage", 0.28, 76, 0.075, 0.05, 1.16, (200, 128, 66, 122), 2665)


def _slash(p0, c, p1, w, seed, W, H, cx, cy, sparks=44):
    """One stroke seen as a slim crescent: from p0 past c to p1 (cells from the floor under the enemy, up is minus), widest in its last third, drawn on in three pictures, thinning from its tail."""
    rng = np.random.default_rng(seed); out = []; q = lambda v: ((1 - v) ** 2 * p0[0] + 2 * v * (1 - v) * c[0] + v * v * p1[0] + cx, (1 - v) ** 2 * p0[1] + 2 * v * (1 - v) * c[1] + v * v * p1[1] + cy)
    sp = [(rng.uniform(0.3, 1), rng.uniform(80, 420), rng.uniform(-70, 70), rng.uniform(0.10, 0.28), rng.uniform(0.6, 2.0)) for _ in range(sparks)]
    for i in range(18):
        t = i / 60; f = Frame(W, H); go = min(1.0, (t + 1 / 60) / 0.05); tail = min(1.0, max(0.0, (t - 0.045) / 0.17)) ** 0.8; fat = 1 - max(0.0, t - 0.05) / 0.2
        if fat > 0 and tail < go:
            n = np.linspace(tail * go, go, 80)
            for m, col in ((1.0, SCAR), (0.62, SUN), (0.34, WHITE)):
                for k in range(len(n) - 1):
                    v = (n[k] - n[0]) / (n[-1] - n[0]); r = w * v ** 1.2 * min(1.0, (1.02 - v) * 4.5) * fat * m
                    if r > 0.45: f.line(*q(n[k]), *q(n[k + 1]), r, r, col)
        for v, d, e, life, r in sp:
            z = t - 0.05 * v; u = z / life
            if 0 < u < 1:
                x, y = q(v); xx, yy = q(min(1.0, v + 0.02)); L = math.hypot(xx - x, yy - y) or 1.0; ux, uy = (xx - x) / L, (yy - y) / L; g = lambda h: (x + ux * d * h - uy * e * h, min(cy + 2, y + uy * d * h + ux * e * h + 200 * h * h)); f.line(*g(max(0.0, z - 0.03)), *g(z), 0.4, r * (1 - u) + 0.3, WHITE if u < 0.2 else SUN if u < 0.6 else SCAR)
        out.append(f)
    return out, (cx, cy)


def rain_up(): return _slash((-84, -7), (26, 2), (40, -74), 19.0, 2661, 176, 112, 100, 100)


def rain_back(): return _slash((48, -62), (22, -18), (-92, -13), 18.0, 2662, 190, 104, 116, 92)


def rain_level():
    """The last one: level, at the height of the shoulders, right round her and through him, the longest of the three. The origin is the floor under her."""
    rng = np.random.default_rng(2663); W, H, cx, cy = 210, 92, 92, 84; out = []; a0, a1, rx, ry, up = 205.0, -14.0, 92.0, 14.0, 46.0
    at = lambda v, r=1.0: (cx + rx * (0.72 + 0.28 * v) * r * math.cos(math.radians(a0 + (a1 - a0) * v)), cy - up + 7 * (1 - v) + ry * r * math.sin(math.radians(a0 + (a1 - a0) * v)))
    spark = [(rng.uniform(0.4, 1), rng.uniform(100, 460), rng.uniform(-60, 60), rng.uniform(0.12, 0.34), rng.uniform(0.6, 2.0)) for _ in range(54)]
    for i in range(22):
        t = i / 60; f = Frame(W, H); go = min(1.0, (t + 1 / 60) / 0.05); tail = min(1.0, max(0.0, (t - 0.05) / 0.19)) ** 0.75; fat = 1 - max(0.0, t - 0.06) / 0.25
        if fat > 0 and tail < 1:
            n = np.linspace(tail * go, go, 90)
            for m, col in ((1.0, SCAR), (0.62, SUN), (0.36, WHITE)):
                for k in range(len(n) - 1):
                    v = (n[k] - n[0]) / max(1e-6, n[-1] - n[0]); w = 21.0 * v ** 1.5 * min(1.0, (1.02 - v) * 7) * (0.35 + 0.65 * n[k]) * fat * m
                    if w > 0.45: x, y = at(n[k]); xx, yy = at(n[k + 1]); f.line(x, y, xx, yy, w * 0.8, w * 0.8, col)
        for v, sp, vy, life, r in spark:
            s = t - 0.05 * v; u = s / life
            if 0 < u < 1: x, y = at(v); g = lambda z: (x + sp * z, y + vy * z + 160 * z * z); f.line(*g(max(0.0, s - 0.03)), *g(s), 0.4, r * (1 - u) + 0.3, WHITE if u < 0.2 else SUN if u < 0.6 else SCAR)
        out.append(f)
    return out, (cx, cy)


RAIN_CUTS = ((0.0, 34.0, 17.0, -34.0), (0.296, 30.0, 29.0, 28.0), (0.685, 32.0, 42.0, -4.0))   # (after the first blow, half length, height over the floor, slope)


def rain_lines():
    """What the three strokes leave on him: three thin lines, thigh, hip and shoulder, each lit as its blow falls and then only glowing, still shut. A beat after the last they open all at
    once, one hard star of three strokes, and are gone. From the first blow (0.26 s); the origin is the floor under him."""
    W, H, cx, cy = 116, 84, 58, 76; out = []; OPEN = 0.78
    for i in range(61):
        t = i / 60; f = Frame(W, H); w = t - OPEN
        for b, n, up, slope in RAIN_CUTS:
            s = t - b
            if s < 0: continue
            c, z = math.cos(math.radians(slope)), math.sin(math.radians(slope)); x, y = cx, cy - up
            if w < 0:
                k = min(1.0, (s + 1 / 60) / 0.04); L = n * 0.62 * k; hot = s < 0.08; beat = 0.5 + 0.5 * math.sin((t - 0.05) * 26)
                f.line(x - c * L, y - z * L, x, y, 0.3, 3.4 if hot else 1.6 + beat, SCAR); f.line(x, y, x + c * L, y + z * L, 3.4 if hot else 1.6 + beat, 0.3, SCAR); f.line(x - c * L * 0.8, y - z * L * 0.8, x + c * L * 0.8, y + z * L * 0.8, 0.9, 0.9, WHITE if hot or beat > 0.6 else SUN)
            elif w < 0.20:
                q = w / 0.20; L = n * (1.1 + 0.35 * min(1.0, w / 0.04)); fat = 15.0 * (1 - q) ** 0.8
                for m, col in ((1.0, SCAR), (0.66, SUN), (0.38, WHITE)): M = L * (0.7 + 0.3 * m); f.line(x - c * M, y - z * M, x, y, 0.3, fat * m, col); f.line(x, y, x + c * M, y + z * M, fat * m, 0.3, col)
        out.append(f)
    return out, (cx, cy)


def _brick(f, x, y, w, h, a, tone):
    """A broken block of the floor: a cut rectangle turned by `a`, lit from above, one corner gone."""
    c, z = math.cos(a), math.sin(a); u, v = (f.x - x) * c + (f.y - y) * z, -(f.x - x) * z + (f.y - y) * c; body = (np.abs(u) <= w) & (np.abs(v) <= h) & (u + v < (w + h) * 0.78); up = v * c + u * z * 0.4
    f.put(body, tuple(int(k * 0.5) for k in tone)); f.put(body & (np.abs(u) <= w - 0.7) & (np.abs(v) <= h - 0.7), tone); f.put(body & (up < -h * 0.35), tuple(min(255, int(k * 1.28)) for k in tone))


BRICK = ((112, 107, 118), (98, 96, 108), (138, 122, 110), (124, 108, 98))


def _rubble(ways, seed, W, H, cx, cy, many, big, fast, frames=54):
    """The floor and the wall behind him broken out and thrown the way the cut went: blocks, splinters and sand. ways = [(direction in degrees, 0 = away from her, up is minus, spread, x, height)]."""
    rng = np.random.default_rng(seed); out = []; B, G = [], []
    W, H, cx, cy = W + 180, H + 60, cx + 120, cy + 60   # room to fly: no block is cut by the edge of its sheet (pack.py takes the empty border off again)
    for k in range(many):
        a, sp, x, h = ways[k % len(ways)]; d = math.radians(a + rng.normal(0, sp)); v = fast * rng.uniform(0.45, 1.0); B.append((x + rng.uniform(-9, 9), h + rng.uniform(-5, 5), math.cos(d) * v, math.sin(d) * v - 34, rng.uniform(1.4, 4.0) * big, rng.uniform(0.45, 0.7), rng.uniform(0, 3.1), rng.uniform(-13, 13), BRICK[rng.integers(4)]))
    for k in range(many * 7):
        a, sp, x, h = ways[k % len(ways)]; d = math.radians(a + rng.normal(0, sp * 1.2)); v = fast * rng.uniform(0.5, 1.7); G.append((x + rng.uniform(-12, 12), h + rng.uniform(-6, 6), math.cos(d) * v, math.sin(d) * v - 20, rng.uniform(0.6, 2.4), rng.uniform(0.2, 0.55), rng.integers(1, 5)))
    for i in range(frames):
        t = i / 60; f = Frame(W, H)
        for x, h, vx, vy, r, life, c in G:
            u = t / life
            if u < 1: g = lambda z: (cx + x + vx * z * (1 - 0.35 * z / life), min(cy, cy - h + vy * z + 230 * z * z)); f.line(*g(max(0.0, t - 0.035)), *g(t), 0.4, r * (1 - 0.6 * u), DUST[c])
        for x, h, vx, vy, w, flat, a, spin, tone in B:
            y = cy - h + vy * t + 300 * t * t; land = y >= cy - 1; q = (-vy + math.sqrt(max(0.0, vy * vy + 1200 * (h - 1)))) / 600; z = min(t, q); fade = 1.0 if t < q + 0.10 else max(0.0, 1 - (t - q - 0.10) / 0.16)
            if fade > 0: _brick(f, cx + x + vx * z, min(cy - 1, y), w * fade, w * flat * fade, a + spin * z, tone)
        out.append(f)
    return out, (cx, cy)


def rain_spall(): return _rubble([(-48, 9, -34, 2), (-56, 9, -16, 3), (-64, 9, 2, 6), (-70, 8, 14, 12)], 2671, 170, 140, 78, 132, 30, 1.65, 265)


def rain_drag(): return _rubble([(196, 8, 4, 24), (190, 8, -16, 14), (202, 9, -30, 3), (208, 8, -8, 4)], 2672, 210, 96, 164, 88, 28, 1.55, 300)


def rain_break(): return _rubble([(-20, 7, -76, 3), (-27, 8, -46, 3), (-22, 8, -14, 6), (-18, 8, 4, 30), (-46, 9, -20, 3), (-36, 9, 10, 14)], 2673, 220, 130, 112, 122, 54, 1.9, 330, 60)


def lay_shade(): return shade("riposte_cut", 0.17, 54, 0.085, 0.06, 0.78, (196, 124, 74, 118), 2685)


def lay_touch():
    """The sword laid on his shoulder: one small hard spark where the steel comes to rest, then a point of light that grows there while they stand. The origin is that place."""
    rng = np.random.default_rng(2681); W, H, cx, cy = 48, 40, 24, 22; out = []; S = [(math.radians(rng.uniform(-170, -10)), rng.uniform(40, 190), rng.uniform(0.08, 0.2)) for _ in range(14)]
    for i in range(20):
        t = i / 60; f = Frame(W, H)
        for a, v, life in S:
            u = t / life
            if u < 1: d = v * t; f.line(cx + math.cos(a) * d * 0.6, cy + math.sin(a) * d * 0.6, cx + math.cos(a) * d, cy + math.sin(a) * d + 60 * t * t, 0.4, 1.4 * (1 - u) + 0.3, WHITE if u < 0.4 else SUN)
        k = (1 - t / 0.07) if t < 0.07 else 0.25 + 0.55 * (t / 0.32) ** 2 + 0.12 * math.sin(t * 60)
        for a in (0, 90, 180, 270): L = (15 if a % 180 == 0 else 9) * k; f.line(cx, cy, cx + math.cos(math.radians(a)) * L, cy + math.sin(math.radians(a)) * L, 3.2 * k, 0.3, SUN); f.line(cx, cy, cx + math.cos(math.radians(a)) * L * 0.6, cy + math.sin(math.radians(a)) * L * 0.6, 1.8 * k, 0.3, WHITE)
        out.append(f)
    return out, (cx, cy)


def _lay_draw(hot, sun):
    """The whole blade drawn through him as she is flung home: one long stroke, broad where it leaves his shoulder, that runs after her over the field to a hair, and burns away the same way.
    The origin is the floor under him."""
    rng = np.random.default_rng(2682); W, H, cx, cy = 220, 104, 168, 92; out = []; P0, C, P1 = (46, -62), (-6, -22), (-160, -14); q = lambda v: ((1 - v) ** 2 * P0[0] + 2 * v * (1 - v) * C[0] + v * v * P1[0] + cx, (1 - v) ** 2 * P0[1] + 2 * v * (1 - v) * C[1] + v * v * P1[1] + cy)
    sp = [(rng.uniform(0.0, 0.8), rng.uniform(120, 700), rng.uniform(-130, 60), rng.uniform(0.12, 0.40), rng.uniform(0.7, 2.8)) for _ in range(140)]
    for i in range(26):
        t = i / 60; f = Frame(W, H); go = min(1.0, (t + 1 / 60) / 0.075) ** 0.8; tail = min(1.0, max(0.0, (t - 0.12) / 0.24)) ** 1.1; fat = 1 - 0.75 * max(0.0, t - 0.08) / 0.28
        if tail < go and fat > 0:
            n = np.linspace(tail, go, 200)
            for m, col in ((1.0, hot), (0.64, sun), (0.38, WHITE)):
                for k in range(199):
                    v = n[k]; r = 23.0 * min(1.0, v / 0.34) ** 1.1 * (1 - v) ** 0.8 * min(1.0, (go - v) * 7 + 0.10) * fat * m; e = min(199, k + 3)
                    if r > 0.4: f.line(*q(v), *q(n[e]), r, r, col)
        for v, d, e, life, r in sp:
            z = t - 0.07 * v; u = z / life
            if 0 < u < 1: x, y = q(v); g = lambda h: (x - d * h, min(cy + 2, y + (0.22 * d + e) * h + 200 * h * h)); f.line(*g(max(0.0, z - 0.03)), *g(z), 0.4, r * (1 - u) + 0.3, WHITE if u < 0.2 else sun if u < 0.6 else hot)
        out.append(f)
    return out, (cx, cy)


def lay_draw(): return _lay_draw(SCAR, SUN)


def lay_gold(): return _lay_draw((238, 150, 40), (255, 222, 120))


def lay_blocks(): return _rubble([(203, 8, 6, 3), (212, 9, -14, 3), (198, 8, -34, 3), (222, 10, 14, 10), (194, 7, -52, 3)], 2684, 230, 130, 178, 122, 54, 1.95, 400)


def bite_shade(): return shade("twin_fang", 0.17, 70, 0.075, 0.06, 1.00, (190, 152, 70, 146), 2695)


def _fang(root, c, tip, w, seed, W, H, cx, cy, sparks, frames=26):
    """One tooth of light: broad and hard at its root, bent, running out to a needle. It shoots out root first in three pictures, stands for a moment and wears away from the root."""
    rng = np.random.default_rng(seed); out = []; q = lambda v: ((1 - v) ** 2 * root[0] + 2 * v * (1 - v) * c[0] + v * v * tip[0] + cx, (1 - v) ** 2 * root[1] + 2 * v * (1 - v) * c[1] + v * v * tip[1] + cy)
    sp = [(rng.uniform(0.3, 1), rng.uniform(80, 460), rng.uniform(-150, 150), rng.uniform(0.10, 0.32), rng.uniform(0.7, 2.4)) for _ in range(sparks)]
    for i in range(frames):
        t = i / 60; f = Frame(W, H); go = min(1.0, (t + 1 / 60) / 0.05); gone = min(1.0, max(0.0, (t - 0.10) / 0.22)); fat = 1 - 0.8 * gone
        n = np.linspace(gone ** 1.3 * 0.95, go, 150)
        if gone < 1:
            for m, col in ((1.0, SCAR), (0.66, SUN), (0.38, WHITE)):
                for k in range(147):
                    v = n[k]; r = w * (1 - v) ** 0.75 * min(1.0, 0.35 + v * 5) * min(1.0, (go - v) * 7 + 0.05) * fat * m
                    if r > 0.4: f.line(*q(v), *q(n[k + 3]), r, r, col)
        for v, d, e, life, r in sp:
            z = t - 0.05 * v; u = z / life
            if 0 < u < 1:
                x, y = q(v); xx, yy = q(min(1.0, v + 0.02)) if v < 0.98 else q(1.0); L = math.hypot(xx - x, yy - y) or 1.0; ux, uy = (xx - x) / L, (yy - y) / L; g = lambda h: (x + ux * d * h - uy * e * h, min(cy + 2, y + uy * d * h + ux * e * h + 240 * h * h))
                f.line(*g(max(0.0, z - 0.03)), *g(z), 0.4, r * (1 - u) + 0.3, WHITE if u < 0.2 else SUN if u < 0.6 else SCAR)
        out.append(f)
    return out, (cx, cy)


def bite_down(): return _fang((-44, -112), (14, -84), (14, -1), 19.0, 2691, 116, 138, 62, 130, 110)


def bite_up(): return _fang((-14, -1), (34, -52), (24, -140), 24.0, 2692, 140, 160, 52, 150, 170)


# The stones of the two fangs are the same blocks, of the same size and speed, as Bleeding Barrage's and Riposte Cut's (the owner: keep the earth alike from skill to skill).
def bite_crack(): return _rubble([(-24, 8, 10, 3), (204, 8, -10, 3), (-38, 9, 16, 3), (218, 9, -16, 3), (-14, 7, 6, 2)], 2693, 220, 96, 110, 88, 34, 1.65, 270)


def bite_land(): return _rubble([(-20, 8, 16, 3), (200, 8, -16, 3), (-34, 8, 20, 3), (214, 8, -20, 3)], 2697, 200, 80, 100, 72, 22, 1.55, 210, 46)


def bite_blocks(): return _rubble([(-58, 9, 4, 3), (-66, 9, 12, 3), (-50, 9, 20, 6), (-72, 8, -4, 4)], 2694, 180, 150, 76, 142, 38, 1.7, 300)


def gale_shade(): return shade("scarlet_storm", 0.27, 112, 0.085, 0.06, 1.62, (210, 156, 90, 150), 2715)


def _gale_sweep(back, up, rx, seed):
    """One wide level sweep: a flat bow of light round the front of him, thin where it starts and broad where the point runs. back = from him to her. The origin is the floor under her."""
    rng = np.random.default_rng(seed); W, H, cx, cy = 232, 100, 104, 88; out = []; a0, a1 = (-12.0, 200.0) if back else (205.0, -14.0)
    at = lambda v: (cx + rx * (1.0 - 0.28 * v if back else 0.72 + 0.28 * v) * math.cos(math.radians(a0 + (a1 - a0) * v)), cy - up + (9 * v if back else 9 * (1 - v)) + 14.0 * math.sin(math.radians(a0 + (a1 - a0) * v)))
    spark = [(rng.uniform(0.2, 1), rng.uniform(100, 420) * (-1 if back else 1), rng.uniform(-60, 60), rng.uniform(0.12, 0.32), rng.uniform(0.6, 2.0)) for _ in range(90)]
    for i in range(24):
        t = i / 60; f = Frame(W, H); go = min(1.0, (t + 1 / 60) / 0.05); tail = min(1.0, max(0.0, (t - 0.05) / 0.22)) ** 0.75; fat = 1 - max(0.0, t - 0.06) / 0.29
        if fat > 0 and tail < 1:
            n = np.linspace(tail * go, go, 110)
            for m, col in ((1.0, SCAR), (0.62, SUN), (0.36, WHITE)):
                for k in range(len(n) - 1):
                    v = (n[k] - n[0]) / max(1e-6, n[-1] - n[0]); mid = 1 - abs(2 * n[k] - 1) ** 2 if back else 0.35 + 0.65 * n[k]; w = 34.0 * v ** 1.3 * min(1.0, (1.02 - v) * 6) * (0.25 + 0.75 * mid) * fat * m
                    if w > 0.45: x, y = at(n[k]); xx, yy = at(n[k + 1]); f.line(x, y, xx, yy, w * 0.8, w * 0.8, col)
        for v, sp, vy, life, r in spark:
            z = t - 0.05 * v; u = z / life
            if 0 < u < 1: x, y = at(v); g = lambda h: (x + sp * h, y + vy * h + 160 * h * h); f.line(*g(max(0.0, z - 0.03)), *g(z), 0.4, r * (1 - u) + 0.3, WHITE if u < 0.2 else SUN if u < 0.6 else SCAR)
        out.append(f)
    return out, (cx, cy)


def gale_out(): return _gale_sweep(False, 42.0, 100.0, 2701)


def gale_back(): return _gale_sweep(True, 32.0, 100.0, 2702)


def gale_out2(): return _gale_sweep(False, 54.0, 108.0, 2703)


GALE_T = (0.0, 0.294, 0.566, 1.132)   # the blows on the storm's own clock, which starts with the first of them


def _gale_wind(front):
    """The storm about him: torn wisps of wind, each a piece of a flat ring that runs round him and climbs, thin at both ends; dark red ones first, then scarlet, a few with a gold heart, and the
    broken floor carried round among them. Every sweep adds a layer, higher and faster. The far half lies behind him, the near half before him is thinner, so he is always seen. At the last blow it is
    cut from top to bottom: the halves are thrown apart to both sides and thin out. The origin is the floor under him."""
    rng = np.random.default_rng(2711); W, H, cx, cy = 236, 176, 118, 164; out = []; ink, dim_red = (58, 14, 34), (160, 20, 36); L = []; B = []
    for k in range(120):
        lay = 0 if k < 34 else 1 if k < 74 else 2; h = rng.uniform(2, (52, 92, 146)[lay]); L.append((GALE_T[lay] + rng.uniform(0, 0.10), h, rng.uniform(0, 360), rng.uniform(60, 150), rng.uniform(1.8, 6.4), rng.uniform(-5, 5), rng.choice((0, 0, 1, 1, 1, 2, 2, 3)), rng.uniform(0.86, 1.14)))
    for k in range(54): lay = k % 3; B.append((GALE_T[lay] + rng.uniform(0, 0.14), rng.uniform(4, (30, 70, 118)[lay]), rng.uniform(0, 360), rng.uniform(1.4, 3.6) * 1.55, rng.uniform(0.5, 0.8), rng.uniform(0, 6), rng.uniform(-9, 9), BRICK[rng.integers(4)], rng.uniform(0.9, 1.25)))
    turn = lambda t: 540 * t + 400 * max(0.0, t - GALE_T[1]) + 460 * max(0.0, t - GALE_T[2]) + 700 * max(0.0, t - 0.85)
    ring = lambda h: 28 + 0.24 * h + 5 * math.sin(h * 0.07)
    for i in range(86):
        t = i / 60; f = Frame(W, H); cut = max(0.0, t - GALE_T[3]); T = min(t, GALE_T[3]); tight = 1 - 0.36 * min(1.0, max(0.0, (t - 0.80) / 0.30)) ** 1.6; part = 240 * (1 - math.exp(-cut * 5.5)); thin = max(0.0, 1 - cut / 0.30)
        sway = lambda h: 4.0 * math.sin(T * 7 + h * 0.035) * min(1.0, h / 60)
        def at(h, a, r):
            c = math.cos(math.radians(a)); x = cx + sway(h) + ring(h) * tight * r * c; y = cy - h + ring(h) * 0.26 * math.sin(math.radians(a))
            return (x + (part if c > 0 else -part) * (0.45 + h / 170) if cut > 0 else x, y - cut * 60 * (h / 100)), math.sin(math.radians(a)) > 0
        if thin > 0:
            for born, h, a, span, w, tilt, tone, r in L:
                if T < born: continue
                grow = min(1.0, (T - born) / 0.10); hh = h + 10 * (T - born); a1 = a + turn(T) - turn(born) + 90; n = 16; span *= grow * (0.6 + 0.4 * thin); wide = w * thin * (0.62 if front else 1.0); P = [at(hh + tilt * (q / n - 0.5) * 2, a1 - span * q / n, r) for q in range(n + 1)]
                for q in range(n):
                    (p0, s0), (p1, s1) = P[q], P[q + 1]
                    if s0 != front or s1 != front or abs(p1[0] - p0[0]) > 40: continue
                    m = math.sin(math.pi * (q + 0.5) / n) ** 0.7 * wide * (max(0.0, 1 - cut / 0.09) if cut > 0 and p0[0] < cx and hh < 74 else 1.0); col = (ink, dim_red, SCAR, SCAR)[tone]
                    if m > 0.4: f.line(*p0, *p1, m, m, col)
                    if tone >= 2 and m > 1.5: f.line(*p0, *p1, m * 0.45, m * 0.45, SUN if tone == 2 else WHITE)
        for born, h, a, w, flat, ang, spin, tone, r in B:
            if T < born: continue
            hh = h * min(1.0, (T - born) / 0.22); (x, y), near = at(hh, a + (turn(T) - turn(born)) * 0.8, r)
            if cut > 0: y += 330 * cut * cut
            if near == front and y < cy + 3 and not (cut > 0.08 and x < cx and hh < 74): k = 1.0 if cut < 0.20 else max(0.0, 1 - (cut - 0.20) / 0.2); _brick(f, x, y, max(0.3, w * k), max(0.2, w * flat * k), ang + spin * t, tone)
        out.append(f)
    return out, (cx, cy)


def gale_far(): return _gale_wind(False)


def gale_near(): return _gale_wind(True)


def gale_cleave(): return _slash((-62, -152), (6, -92), (28, 5), 42.0, 2704, 180, 176, 96, 164, 230)


def gale_blocks(): return _rubble([(-30, 9, 14, 3), (222, 9, -4, 3), (-50, 9, 20, 3), (236, 9, -6, 3), (-16, 8, 24, 4), (-40, 9, 8, 4)], 2705, 250, 160, 125, 152, 96, 1.95, 490, 60)


def ash_shade(): return shade("scarlet_wave", 0.42, 60, 0.075, 0.05, 1.04, (196, 156, 80, 150), 2755)


_ash = []


def _soot():
    import ash
    if not _ash: _ash.extend(ash.run())
    return ash


def ash_far():
    """The wave of ash (ash.py) behind and about him. From 0.258 s; the origin is the floor under him at home."""
    a = _soot(); return [a.draw(s, Frame) for s in _ash], (a.CX, a.FLOOR)


def ash_near():
    """The thick of it, before him and before her when she comes through."""
    a = _soot(); return [a.draw(s, Frame, True, i / 60) for i, s in enumerate(_ash)], (a.CX, a.FLOOR)


def ash_cut():
    """The whole swing of the sword seen at once: from behind her back over her head and down through him into the stones. Its outer edge is the steel, white and whole; inward it is fire torn into
    threads along the way it went; heaviest where it lands. It is there in two pictures and burns away from its tail. The origin is the floor under him."""
    from scipy.ndimage import gaussian_filter1d
    rng = np.random.default_rng(2752); W, H, cx, cy = 212, 172, 132, 164; ox, oy = -22.0, 42.0; out = []; X, Y = np.meshgrid(np.arange(W) - cx + 0.5, cy - np.arange(H) - 0.5)
    U, V = (X - ox) * 1.20, (Y - oy) * 0.80; lean = math.radians(-14); U, V = U * math.cos(lean) - V * math.sin(lean), U * math.sin(lean) + V * math.cos(lean)   # a tall swing that leans at him, not a ring
    ang = np.degrees(np.arctan2(V, U)); ang = np.where(ang < -110, ang + 360, ang); a0, a1 = 178.0, -58.0; v = (a0 - ang) / (a0 - a1); r = np.hypot(U, V); R = 60 + 12 * np.clip(v, 0, 1) ** 2
    thr = gaussian_filter1d(rng.normal(0, 1, (120, 160)), 9, axis=1); thr /= thr.std(); ins = R - r; n = thr[np.clip(ins * 1.3, 0, 119).astype(int), np.clip(v * 159, 0, 159).astype(int)]
    wide = lambda q, solid=True: 46 * np.clip(q, 0, 1) ** 1.35 * np.clip((1.015 - q) * (11 if solid else 2.6), 0, 1) ** 0.6
    sp = [(rng.uniform(0.35, 1), rng.uniform(-6, 30), rng.uniform(120, 460), rng.uniform(-10, 120), rng.uniform(0.12, 0.32), rng.uniform(0.7, 2.2)) for _ in range(150)]
    for i in range(20):
        t = i / 60; f = Frame(W, H); go = min(1.0, 0.45 + 0.55 * i) if i < 2 else 1.0; tail = min(1.0, max(0.0, (t - 0.05) / 0.24)) ** 0.75; fat = 1 - 0.75 * max(0.0, t - 0.06) / 0.24; torn = 0.10 + 1.0 * max(0.0, t - 0.03) / 0.22
        q = (v - tail * 0.96) / max(0.04, go - tail * 0.96); on = (q > 0) & (q <= 1.0) & (v <= go) & (Y > -2) & ((X > ox) | (Y > 30)); w = wide(np.where(go < 1, q, np.minimum(1.0, 0.25 * q + 0.75 * v)), go >= 1) * np.clip(q * 5, 0, 1) * fat; deep = ins / np.maximum(w, 0.3)
        body = on & (ins > -0.8) & (w > 0.8); e = deep + n * torn * 0.42
        f.put(body & (e < 1.0) & (deep < 1.25), (160, 20, 36)); f.put(body & (e < 0.86) & (deep < 1.1), SCAR); f.put(body & (e < 0.52) & (deep < 0.8), SUN); f.put(body & (e < 0.34) & (deep < 0.55), WHITE)
        for vv, din, d, out_, life, wd in sp:
            z = t - 0.035 * vv; u = z / life
            if 0 < u < 1:
                g = lambda h: (lambda a, rr: (lambda p, q_: (cx + ox + (p * math.cos(lean) + q_ * math.sin(lean)) / 1.20, min(cy + 1.0, cy - oy - (q_ * math.cos(lean) - p * math.sin(lean)) / 0.80 + 160 * h * h)))(rr * math.cos(a), rr * math.sin(a)))(math.radians(a0 + (a1 - a0) * vv) - d * h / 78, 66 - din + out_ * h)
                f.line(*g(max(0.0, z - 0.035)), *g(z), 0.4, wd * (1 - u) + 0.3, WHITE if u < 0.18 else SUN if u < 0.55 else SCAR)
        out.append(f)
    return out, (cx, cy)


def ash_blocks(): return _rubble([(-24, 8, 14, 3), (-36, 8, 20, 3), (-50, 9, 8, 4), (-14, 7, 30, 4), (-64, 9, 14, 3), (-30, 8, 4, 3), (198, 12, -8, 3), (-42, 9, 24, 3)], 2753, 250, 150, 100, 140, 74, 1.95, 480, 60)


def ash_kick():
    """What her boot breaks out of the floor with the ash."""
    return _rubble([(-30, 8, -50, 2), (-44, 9, -46, 3), (-18, 7, -44, 3)], 2756, 210, 110, 90, 102, 18, 1.7, 400)


def brk_shade(): return shade("iron_breaker", 0.805, 36, 0.06, 0.04, 1.12, (200, 140, 84, 134), 2765, False)


def brk_drive():
    """The kick goes through the sword: from the pommel a hard short burst thrown back past her heel, gold light shot down the blade to its point. The origin is the pommel, the blade runs
    off to the right, a little up."""
    rng = np.random.default_rng(2761); W, H, cx, cy = 110, 64, 34, 36; out = []; ux, uy = math.cos(math.radians(-10)), math.sin(math.radians(-10))
    S = [(math.radians(rng.choice((180, 100, -100)) + rng.normal(0, 26)), rng.uniform(120, 420), rng.uniform(0.07, 0.15), rng.uniform(0.7, 1.8)) for _ in range(24)]
    for i in range(16):
        t = i / 60; f = Frame(W, H); u = t / 0.12
        if u < 1:
            for a, ln in ((80, 17), (-100, 17), (118, 11), (-138, 12), (150, 14)):   # the shock stands across the sword
                q = math.radians(a); r = 2.6 * (1 - u); x, y = cx + math.cos(q) * ln * min(1.0, 0.5 + u * 3), cy + math.sin(q) * ln * min(1.0, 0.5 + u * 3); f.line(cx + math.cos(q) * ln * u, cy + math.sin(q) * ln * u, x, y, r, 0.4, SUN); f.line(cx + math.cos(q) * ln * u, cy + math.sin(q) * ln * u, x, y, r * 0.5, 0.2, WHITE)
            go, tail = min(1.0, (i + 1) / 2), max(0.0, (t - 0.03) / 0.09); L = 62.0
            if tail < 1:
                for r, col in ((3.4, SUN), (1.8, WHITE)): f.line(cx + ux * L * tail, cy + uy * L * tail, cx + ux * L * go, cy + uy * L * go, r * (1 - u) * 0.6, r * (1 - u) + 0.3, col)
        for a, v, life, w in S:
            z = t / life
            if z < 1: g = lambda h: (cx + math.cos(a) * v * h * (1 - 0.4 * h / life), cy + math.sin(a) * v * h + 160 * h * h); f.line(*g(max(0.0, t - 0.035)), *g(t), 0.4, w * (1 - z) + 0.3, WHITE if z < 0.25 else SUN if z < 0.6 else EMBER)
        out.append(f)
    return out, (cx, cy)


_HX, _HY = -5.0, 35.0      # where the guard strikes him


def _web(seed):
    """The cracks: branching broken lines out of the place, kept to the size of a man's breast and shoulders. [(points, when it starts 0..1, weight)]."""
    rng = np.random.default_rng(seed); out = []
    def grow(x, y, a, left, at, wt):
        pts = [(x, y)]; go = 0.0; a0 = a
        while left > 0:
            st = rng.uniform(4.0, 9.0); a = a0 + rng.choice((-1, 1)) * rng.uniform(0.25, 0.75); x += math.cos(a) * st; y += math.sin(a) * st * 1.1; left -= st; go += st
            if ((x - 6) / 21) ** 2 + ((y - 40) / 32) ** 2 > 1 or y < 6: break
            pts.append((x, y))
            if wt > 0.6 and rng.random() < 0.55: grow(x, y, a + rng.choice((-1, 1)) * rng.uniform(0.6, 1.1), left * rng.uniform(0.4, 0.7), at + go / 60, wt * 0.62)
        if len(pts) > 1: out.append((pts, at, wt))
    for k in range(6): grow(_HX, _HY, 0.35 + k * 6.283 / 6 + rng.normal(0, 0.22), rng.uniform(30, 50), 0.0, 1.0)
    return out


def brk_web():
    """The armour gives: from where the guard struck, cracks run over him full of gold light, stand there while everything stands still, whiten, and burst. From the blow (0.56 s); it bursts at
    0.16 s of the sheet. The origin is the floor under him."""
    rng = np.random.default_rng(2762); W, H, cx, cy = 190, 120, 60, 110; web = _web(2763); out = []; T = 0.20; IRON = ((58, 54, 66), (84, 80, 94), (112, 107, 118), (138, 122, 110))
    P = []
    for _ in range(34):
        a = rng.uniform(0, 6.283); q = math.sqrt(rng.random()); x, h = 6 + 15 * q * math.cos(a), 40 + 26 * q * math.sin(a); d = math.atan2(h - _HY + 6, x - _HX + 14) + rng.normal(0, 0.25); v = rng.uniform(160, 480); P.append((x, h, abs(math.cos(d)) * v * 1.2 + rng.uniform(-20, 170), math.sin(d) * v * 0.5 + 35, rng.uniform(1.8, 5.2), rng.uniform(0.5, 0.8), rng.uniform(0, 3), rng.uniform(-15, 15), IRON[rng.integers(4)]))
    S = [(rng.uniform(-6, 18), rng.uniform(16, 64), rng.normal(0.22, 0.5), rng.uniform(200, 760), rng.uniform(0.10, 0.34), rng.uniform(0.6, 2.0)) for _ in range(26)]
    for i in range(58):
        t = i / 60; f = Frame(W, H); g = min(1.0, (t + 0.012) / 0.075) ** 0.7 * 1.5; dead = max(0.0, (t - T) / 0.09)
        if dead < 1:
            hot = t > T - 0.034; beat = 0.5 + 0.5 * math.sin(t * 60)
            for m in range(3):
                col = ((30, 10, 22), SUN, WHITE)[m] if not hot else (SUN, WHITE, WHITE)[m]   # a black gap with the light in it
                for pts, at, wt in web:
                    n = len(pts) - 1; far = (g - at) * n / max(0.25, 1 - at) * 1.0; r = (wt * 2.5 + 0.5 + (1.0 if hot else 0), wt * (1.1 + 0.35 * beat), wt * 0.45 * beat + 0.2)[m] * (1 - dead)
                    for k in range(n):
                        u = min(1.0, far - k)
                        if u > 0 and r > 0.3: (x0, y0), (x1, y1) = pts[k], pts[k + 1]; f.line(cx + x0, cy - y0, cx + x0 + (x1 - x0) * u, cy - y0 - (y1 - y0) * u, r, r * (0.8 if k < n - 1 else 0.4), col)
        if t >= T:
            z = t - T
            for x, h, vx, vy, w, flat, a, spin, tone in P:
                y = h + vy * z - 330 * z * z; fade = 1.0 if y > 1.5 and z < 0.5 else 0.0
                if fade: X_, Y_ = cx + x + vx * z * (1 - 0.35 * z), cy - y; _brick(f, X_, Y_, w + 0.7, (w + 0.7) * flat, a + spin * z, SUN if z < 0.13 else EMBER if z < 0.26 else (40, 36, 48)); _brick(f, X_, Y_, w, w * flat, a + spin * z, tone)
            for x, h, d, v, life, w in S:
                u = z / life
                if u < 1: q = lambda e: (cx + x + math.cos(d) * v * e * (1 - 0.4 * e / life), min(cy, cy - h - math.sin(d) * v * e + 190 * e * e)); f.line(*q(max(0.0, z - 0.035)), *q(z), 0.4, w * (1 - u) + 0.3, WHITE if u < 0.07 else SUN if u < 0.55 else EMBER)
        out.append(f)
    return out, (cx, cy)


def _spear(dark):
    """Her sword out of her hands: it flies level into him, stands there and shivers, until she has hold of it again. Her own sword's cells. From 0.262 s; the origin is the floor under him."""
    sys.path.insert(0, str(Path(__file__).parents[1] / "rig/tools")); import sword; from cells64 import OX, OY
    pic = sword.draw(dark); W, H, cx, cy = 146, 62, 100, 56; out = []; yy, xx = np.mgrid[0:H, 0:W]
    for i in range(31):
        t = i / 60; u = min(1.0, t / 0.073); z = t - 0.073; x, h = -90 + 41 * u, 37.4 - 9.4 * u; push = float(np.interp(t, (0.07, 0.098, 0.20, 0.44), (0, 3.2, 1.6, 1.2))) if z > 0 else 0.0
        a = math.radians(-5 - 4.9 * u + (4.4 * math.sin(z * 105) * math.exp(-8 * z) if z > 0 else 0.0)); f = Frame(W, H)
        px, py = x + push + 45.5 * math.cos(math.radians(-9.9)), h + 45.5 * math.sin(math.radians(9.9))   # it shivers about its point once it stands in him
        gx, gy = (px - 45.5 * math.cos(a), py + 45.5 * math.sin(a)) if z > 0 else (x, h)
        dx, dy = xx + 0.5 - cx - gx, yy + 0.5 - cy + gy; q = a + math.radians(44.9); sx, sy = dx * math.cos(q) + dy * math.sin(q), -dx * math.sin(q) + dy * math.cos(q)
        c, r = np.floor(38.3 + 0.0 + OX + sx).astype(int), np.floor(32.6 + OY + sy).astype(int); ok = (c >= 0) & (c < 80) & (r >= 0) & (r < 80); got = np.zeros((H, W, 4), np.uint8); got[ok] = pic[r[ok], c[ok]]
        if z > 0: got[(xx + 0.5 - cx) * 1.0 > px - 3.0] = 0   # the end is in him
        f.a[got[..., 3] > 0] = got[got[..., 3] > 0]; out.append(f)
    return out, (cx, cy)


def brk_spear(): return _spear(False)


def brk_spear_dark(): return _spear(True)


def _through(dark):
    """The end of the sword out of his back, until the plates burst. From the blow (0.74 s); the origin is the floor under him at home, it goes with him."""
    sys.path.insert(0, str(Path(__file__).parents[1] / "rig/tools")); import sword; from cells64 import OX, OY
    pic = sword.draw(dark); W, H, cx, cy = 84, 40, 8, 58; out = []; yy, xx = np.mgrid[0:H, 0:W]; a = math.radians(-9.9)
    for i in range(17):
        t = i / 60; f = Frame(W, H); go = min(1.0, (i + 1) / 2); x = 8.0 + float(np.interp(t, (0, 0.022, 0.075, 0.155, 0.24), (3, 9.2, 15.2, 19.6, 21.6))) + 21 * go; h = 36.5 + 21 * go * 0.174 + (0.6 if i in (3, 4, 7) else 0.0)   # the point
        dx, dy = xx + 0.5 - cx - x, yy + 0.5 - cy + h; q = a + math.radians(44.9); sx, sy = dx * math.cos(q) + dy * math.sin(q), -dx * math.sin(q) + dy * math.cos(q); c, r = np.floor(70.5 + OX + sx).astype(int), np.floor(0.5 + OY + sy).astype(int)
        ok = (c >= 0) & (c < 80) & (r >= 0) & (r < 80) & (dx * math.cos(a) + dy * math.sin(a) > -21 * go); got = np.zeros((H, W, 4), np.uint8); got[ok] = pic[r[ok], c[ok]]; m = got[..., 3] > 0
        if i < 3: got[m, :3] = (255, 250, 244) if i < 2 else (255, 196, 64)
        f.a[m] = got[m]; out.append(f)
    return out, (cx, cy)


def brk_tip(): return _through(False)


def brk_tip_dark(): return _through(True)


def brk_flight():
    """The sword thrown like a spear: threads of torn air along its way, level and long, gone behind it. The origin is her hand as it lets go; it flies to the right."""
    rng = np.random.default_rng(2768); W, H, cx, cy = 130, 30, 6, 14; out = []; T = [(rng.normal(0, 3.6), rng.uniform(0, 0.03), rng.uniform(24, 70), rng.uniform(0.5, 1.9), int(rng.integers(3))) for _ in range(22)]
    for i in range(14):
        t = i / 60; f = Frame(W, H)
        for y, late, ln, r, tone in T:
            head = min(108.0, (t - late + 1 / 60) / 0.073 * 108); u = max(0.0, t - late - 0.05) / 0.13; back = head - ln * (1 - u)
            if t >= late and u < 1 and head > 2: f.line(cx + max(0.0, back), cy + y * (0.5 + u), cx + head, cy + y * 0.8, 0.3, r * (1 - u) + 0.2, ((92, 88, 102), (206, 212, 226), WHITE)[tone])
        out.append(f)
    return out, (cx, cy)


def brk_rush():
    """The charge: she tears a tunnel through the air. Heavy threads of light and dust the whole height of her, a hard core at the sword, and the stones ripped up in a furrow all along her
    way. From the picture she is off (0.70 s); the origin is her ground at home, she starts well behind it."""
    rng = np.random.default_rng(2769); W, H, cx, cy = 178, 88, 62, 78; out = []
    P = [(rng.uniform(0, 0.055), h, rng.uniform(34, 112) * (1.2 - abs(h - 32) / 60), rng.uniform(0.8, 3.6) * (1.2 - abs(h - 32) / 52), rng.uniform(0.09, 0.22), rng.choice(6, p=(0.24, 0.20, 0.26, 0.14, 0.06, 0.10)), rng.uniform(0, 6.283), rng.uniform(0, 26)) for h in np.clip(rng.normal(32, 17, 66), 2, 70)]
    grit = [(q * 118 - 44, q * 0.062, rng.uniform(-190, 20), rng.uniform(60, 330), rng.uniform(0.7, 2.6), rng.uniform(0.28, 0.6), rng.integers(1, 5)) for q in rng.random(170)]
    slab = [(q * 104 - 40, q * 0.062, rng.uniform(-120, 10), rng.uniform(70, 230), rng.uniform(1.6, 4.4), rng.uniform(0.5, 0.75), rng.uniform(0, 3), rng.uniform(-12, 12), int(rng.integers(3))) for q in rng.random(20)]
    for i in range(44):
        t = i / 60; f = Frame(W, H); go = min(1.0, (t + 0.012) / 0.065); head = -50 + 142 * go; q = max(0.0, 1 - t / 0.6)
        f.line(cx - 48 + 60 * (1 - q), cy + 1, cx + head, cy + 1, 2.0 * q, 4.2 * q, INK)
        if t < 0.30: k = 1 - t / 0.30; f.line(cx - 44, cy + 1, cx + head, cy + 1, 0.8 * k, 3.0 * k, SCAR); f.line(cx - 28, cy + 1, cx + head, cy + 1, 0.5, 1.5 * k, SUN)
        for b, h, ln, w, life, c, ph, short in P:
            u = (t - b) / life
            if 0 <= u < 1:   # wide and torn at its tail, drawn together where she is
                x1 = cx - 50 + 142 * min(1.0, (t - b + 0.012) / 0.055) - short; x0 = max(cx - 58, x1 - ln * (1 - u) ** 0.7); n = max(2, int((x1 - x0) / 9)); y = lambda x: cy - 31 - (h - 31) * (0.50 + 0.72 * min(1.0, max(0.0, (cx + 92 - x) / 120))) + 1.3 * math.sin(x * 0.11 + ph) * (0.4 + u)
                col = ((WHITE, STAR, SCAR, SILVER, SUN, CRIM) if u < 0.45 else (SILVER, PALE, CRIM, DUST[3], EMBER, CRIM))[c]
                for m in range(n):
                    q0, q1 = m / n, (m + 1) / n; xa, xb = x0 + (x1 - x0) * q0, x0 + (x1 - x0) * q1; f.line(xa, y(xa), xb, y(xb), 0.25 + w * q0 * (1 - u), 0.25 + w * q1 * (1 - u), col)
        for x, b, vx, vy, r, life, c in grit:
            z = t - b; u = z / life
            if 0 <= u < 1: g = lambda v: (cx + x + vx * v, min(cy, cy - vy * v + 460 * v * v)); f.line(*g(max(0.0, z - 0.035)), *g(z), 0.4, r * (1 - 0.6 * u), DUST[c])
        for x, b, vx, vy, r, life, a, spin, tone in slab:
            z = t - b; u = z / life; y = cy - vy * z + 420 * z * z
            if 0 <= u < 1 and y < cy: _brick(f, cx + x + vx * z, y, r * (1 - 0.3 * u), r * 0.7, a + spin * z, ((92, 86, 92), (120, 112, 112), (74, 70, 80))[tone])
        out.append(f)
    return out, (cx, cy)


def brk_plough():
    """She does not stop: her heels plough the stones while she shoves him along on the sword. Sparks and broken floor are thrown back from under her for as long as it lasts (0.24 s).
    The origin is the floor under her as she strikes; it goes on to the right with her."""
    rng = np.random.default_rng(2770); W, H, cx, cy = 128, 58, 88, 50; out = []
    S = [(b, rng.uniform(-30, -4), math.radians(rng.normal(202, 13)), rng.uniform(140, 520), rng.uniform(0.07, 0.2), rng.uniform(0.7, 2.2), rng.integers(4)) for b in rng.uniform(0, 0.23, 130)]
    B = [(b, rng.uniform(-28, -2), rng.uniform(-190, -40), rng.uniform(60, 190), rng.uniform(1.1, 3.4), rng.uniform(0, 3), rng.uniform(-14, 14), int(rng.integers(3))) for b in rng.uniform(0, 0.2, 26)]
    at = lambda z: 12 * (1 - (1 - min(1.0, z / 0.25)) ** 1.6)
    for i in range(38):
        t = i / 60; f = Frame(W, H); k = max(0.0, 1 - max(0.0, t - 0.2) / 0.3); f.line(cx - 34, cy + 1, cx + at(t), cy + 1, 0.8 * k, 2.8 * k, INK)
        if t < 0.27: f.line(cx - 28, cy + 1, cx + at(t), cy + 1, 0.4, 1.7, SCAR); f.line(cx - 12, cy + 1, cx + at(t), cy + 1, 0.4, 1.1, SUN)
        for b, x, a, v, life, w, c in S:
            z = t - b; u = z / life
            if 0 <= u < 1: g = lambda q: (cx + x + at(b) + math.cos(a) * v * q, min(cy, cy + math.sin(a) * v * q + 300 * q * q)); f.line(*g(max(0.0, z - 0.035)), *g(z), 0.3, w * (1 - u) + 0.3, (WHITE if u < 0.3 else SUN, SUN, SCAR, DUST[4])[c])
        for b, x, vx, vy, r, a, spin, tone in B:
            z = t - b; y = cy - vy * z + 440 * z * z
            if z >= 0 and y < cy: _brick(f, cx + x + at(b) + vx * z, y, r, r * 0.7, a + spin * z, ((92, 86, 92), (120, 112, 112), (74, 70, 80))[tone])
        out.append(f)
    return out, (cx, cy)


def brk_ram():
    """What the blow drives before it: a wall of air is rammed out of his back, flat and torn, and thins away. Behind him; the origin is the place the sword goes in."""
    rng = np.random.default_rng(2771); W, H, cx, cy = 132, 96, 14, 50; out = []
    P = [(rng.uniform(0, 0.05), h, rng.uniform(20, 76) * (1.15 - abs(h) / 44), rng.uniform(1.0, 4.2) * (1.2 - abs(h) / 40), rng.uniform(0.12, 0.27), rng.integers(4)) for h in rng.uniform(-34, 30, 54)]
    for i in range(24):
        t = i / 60; f = Frame(W, H)
        for b, h, ln, w, life, c in P:
            u = (t - b) / life
            if 0 <= u < 1: x = cx + 2 + 104 * (1 - (1 - u) ** 2.2); y = cy + h * (0.65 + 0.5 * u); f.line(max(cx, x - ln * (1 - 0.8 * u)), cy + h * (0.62 + 0.4 * u), min(W - 2, x), y, 0.3, w * (1 - u) + 0.3, (WHITE, SUN, SCAR, PALE)[c] if u < 0.5 else (SILVER, EMBER, CRIM, PALE)[c])
        out.append(f)
    return out, (cx, cy)


def brk_spurt():
    """The point comes through: iron chips and sparks are spat out of his back in a ragged cone. Behind him; the origin is that place."""
    rng = np.random.default_rng(2767); W, H, cx, cy = 130, 90, 12, 40; out = []; IRON = ((58, 54, 66), (92, 88, 102), (112, 107, 118))
    C = [(rng.normal(-0.12, 0.34), rng.uniform(120, 420), rng.uniform(1.0, 3.0), rng.uniform(0.4, 0.8), rng.uniform(0, 3), rng.uniform(-16, 16), IRON[rng.integers(3)]) for _ in range(20)]; S = [(rng.normal(-0.12, 0.26), rng.uniform(240, 860), rng.uniform(0.07, 0.24), rng.uniform(0.8, 2.6)) for _ in range(46)]
    for i in range(30):
        t = i / 60; f = Frame(W, H)
        for a, v, life, w in S:
            z = t / life
            if z < 1: g = lambda h: (cx + math.cos(a) * v * h * (1 - 0.45 * h / life), cy + math.sin(a) * v * h + 150 * h * h); f.line(*g(max(0.0, t - 0.04)), *g(t), 0.4, w * (1 - z) + 0.3, WHITE if z < 0.2 else SUN if z < 0.6 else EMBER)
        for a, v, r, flat, q, spin, tone in C:
            x, y = cx + math.cos(a) * v * t * (1 - 0.5 * t), cy + math.sin(a) * v * t + 260 * t * t
            if y < H - 2 and t < 0.45: _brick(f, x, y, r + 0.6, (r + 0.6) * flat, q + spin * t, SUN if t < 0.09 else (40, 36, 48)); _brick(f, x, y, r, r * flat, q + spin * t, tone)
        out.append(f)
    return out, (cx, cy)


def brk_blocks(): return _rubble([(-20, 8, 16, 3), (-32, 8, 24, 3), (-12, 7, 34, 4), (-44, 9, 10, 3), (-26, 8, 30, 14)], 2764, 230, 120, 70, 112, 56, 1.95, 470, 58)


def brk_stamp(): return _rubble([(-60, 14, 0, 2), (232, 14, -4, 2), (-34, 12, 6, 2)], 2766, 140, 72, 74, 66, 18, 1.6, 270, 38)


def lan_shade(): return shade("crimson_lance", 0.10, 80, 0.05, 0.05, 1.12, (214, 140, 72, 134), 2775)


def _lance(w, seed, tip, reach, front, frames):
    """The air she has thrust at: driven before the point into one long head, narrow in front, torn to threads behind, white where it is hardest. It goes in at his breast (this sheet ends
    there) or comes out of his back as an opening cone (its other half, behind him). The origin is the hole."""
    rng = np.random.default_rng(seed); W, H, cx, cy = 190, 110, 66, 55; out = []; yy, xx = np.mgrid[0:H, 0:W]; x, y = xx + 0.5 - cx, yy + 0.5 - cy
    def grain(sx, sy, k):
        g = np.random.default_rng(seed + k).random((H // sy + 3, 4 * W // sx + 3)); return lambda u, v: _smooth(g, u / sx, v / sy)
    n1, n2 = grain(34, 2, 1), grain(12, 2, 2)
    chips = [(rng.uniform(0, 0.05), rng.normal(0, w * 0.5), rng.uniform(180, 620), rng.normal(0, 60), rng.uniform(0.10, 0.30), rng.uniform(0.7, 2.4), rng.integers(4)) for _ in range(int(w * 5))]
    for i in range(frames):
        t = i / 60; f = Frame(W, H); head = tip + (reach - tip) * min(1.0, (t + 1 / 60) / 0.05); back = head - x; age = max(0.0, (t - 0.05) / (frames / 60 - 0.07))
        q = np.clip((x - tip) / (3.0 - tip), 0, 1)   # its shape stands in space, the head only uncovers it: thin at the point of her sword, broad before him, drawn together into the hole; out of his back it opens
        half = (w * 1.9 * q ** 0.9 * np.maximum(1 - q, 0.03) ** 0.5 + 0.8) if front else (1.6 + w * 0.030 * np.clip(x, 0, 200) ** 1.08); half = half * np.clip(back / (w * 1.6), 0, 1) ** 0.8 * (1 + 0.35 * age)
        n = 0.62 * n1(x - 260 * t + 200, y + 60) + 0.38 * n2(x - 420 * t + 400, y + 60)
        val = np.where((back > 0) & (half > 0.3), 1 - np.abs(y) / np.maximum(half, 0.3), -1.0) + 1.7 * (n - 0.5) - 1.35 * age - 0.25 * np.clip(back / 130, 0, 1)
        side = (x < -3 + 2.2 * np.sign(np.sin(y * 1.9))) if front else (x > -4)
        live = side & (x > tip) & (back > 0)
        for lo, col in ((0.04, CRIM), (0.16, SCAR), (0.34, SILVER), (0.60, WHITE)): f.put(live & (val > lo), col)
        for b, h, v, dr, life, r, c in chips:
            z = t - b; u = z / life
            if 0 <= u < 1:
                g = lambda k: (cx + (tip + 6 if front else 0) + v * k * (1 - 0.4 * k / life), cy + h + dr * k + 120 * k * k); (xa, ya), (xb, yb) = g(max(0.0, z - 0.035)), g(z)
                if not front or xb < cx - 2: f.line(xa, ya, xb, yb, 0.3, r * (1 - u) + 0.3, (WHITE, SILVER, SUN, SCAR)[c])
        out.append(f)
    return out, (cx, cy)


def _smooth(g, u, v):
    u, v = np.clip(u, 0, g.shape[1] - 1.001), np.clip(v, 0, g.shape[0] - 1.001); a, b = u.astype(int), v.astype(int); p, q = u - a, v - b; p, q = p * p * (3 - 2 * p), q * q * (3 - 2 * q)
    return (g[b, a] * (1 - p) + g[b, a + 1] * p) * (1 - q) + (g[b + 1, a] * (1 - p) + g[b + 1, a + 1] * p) * q


def lan_out(): return _lance(7.5, 2777, -50, 84, False, 18)


def lan_in2(): return _lance(17.0, 2778, -44, 118, True, 26)


def lan_out2(): return _lance(17.0, 2778, -44, 118, False, 26)


LAN_JABS = ((0.170, -6.0, -41.0), (0.275, 7.0, -42.0), (0.370, 0.5, -46.0), (0.455, 12.5, -37.0), (0.535, -13.0, -36.0))   # valeria_anims STAB_JABS, and where its edge comes to stand


def _edge(f, grid, x, y, ang, ln, w, t, seed, hot, gone=0.0):
    """One edge of driven air: no solid thing (it looked like crystal, the owner said). A thin white line of steel light with a hard point, and round it air that streams off backwards without rest,
    red, torn into threads, lost at its tail. (x, y) its middle, ang its way (degrees, + = down), ln / w its length and breadth, hot 0 to 1 how white it burns."""
    xx, yy, cx, cy = grid; q = math.radians(ang); dx, dy = xx + 0.5 - cx - x, yy + 0.5 - cy - y; u, v = dx * math.cos(q) + dy * math.sin(q), -dx * math.sin(q) + dy * math.cos(q); p = (ln / 2 - u) / ln; on = (p > 0) & (p < 1); b = np.clip(p, 0, 1)
    v = v + 1.5 * b ** 1.6 * np.sin(b * 8 - t * 34 + seed); g = np.random.default_rng(seed).random((60, 90)); n = 0.6 * _smooth(g, (u + 70 + 250 * t) / 10, v / 1.15 + 28) + 0.4 * _smooth(g, (u + 70 + 380 * t) / 4.5 % 85, v / 0.9 + 30)
    half = w * 1.35 * b ** 0.75 + 0.3; c = 1 - np.abs(v) / half; val = 0.85 * c + 2.0 * (n - 0.5) + 0.10 + 0.30 * hot - 1.05 * b ** 1.7 - 1.3 * gone; live = on & (c > 0)
    for lo, col in ((0.10, CRIM), (0.32, SCAR), (0.66, SILVER)): f.put(live & (val > lo), col)
    core = np.where((p > 0) & (p < 0.80), (1.0 + 0.8 * hot) * np.minimum(b / 0.24, 1) ** 1.2 * np.clip(1 - b / 0.80, 0, 1) ** 0.5, 0.0) * (1 - min(1.0, gone)); core = np.where(p < 0.80, core, 0.0); f.put((np.abs(v) < core + 0.75) & (core > 0.10) & (p > 0.02), SILVER); f.put((np.abs(v) < np.maximum(core, 0.5)) & (core > 0.10), WHITE)


def lan_blades():
    """The five edges: each is thrown off the point of her sword, comes to stand in the air before her and trembles there; as she sinks they are drawn back a little and turn on one spot of him; the sixth
    thrust sends them all, long and white, into it. From 0.16 s; the origin is that spot."""
    W, H, cx, cy = 158, 92, 128, 46; rng = np.random.default_rng(2782); out = []; yy, xx = np.mgrid[0:H, 0:W]; grid = (xx, yy, cx, cy); T0, SEND = 0.16, 0.858
    S = [[(rng.normal(0, 26), rng.uniform(140, 620), rng.uniform(0.05, 0.12), rng.uniform(0.8, 2.6), rng.integers(3)) for _ in range(20)] for _ in LAN_JABS]
    for i in range(46):
        t = T0 + i / 60; f = Frame(W, H)
        for k, (at, a, hx) in enumerate(LAN_JABS):
            z = t - at
            if z < -0.004: continue
            q = math.radians(a); line = lambda x: -3.5 + (x + 117) * math.tan(q); bx = -60.0   # her line of thrust; bx = her sword's point
            for da, v, life, r, c in S[k]:
                u = z / life
                if 0 <= u < 1: d = q + math.radians(da); g = lambda h: (cx + bx + math.cos(d) * v * h * (1 - 0.4 * h / life), cy + line(bx) + math.sin(d) * v * h); f.line(*g(max(0.0, z - 0.03)), *g(max(z, 0.004)), 0.3, r * (1 - u) + 0.3, (WHITE, SILVER, SCAR)[c])
            if z < 0.07:   # the thrust itself: the air torn open along arm and sword, and pressed aside at the point
                u = max(0.0, z) / 0.07
                for off, r, col in ((0.0, 2.6, SCAR), (0.0, 1.3, WHITE), (-3.6, 0.9, SILVER), (3.4, 0.9, SILVER)): f.line(cx + bx - 52 * (1 - u), cy + line(bx - 52 * (1 - u)) + off * (1 + u), cx + bx + 4, cy + line(bx + 4) + off * 0.3, 0.2, r * (1 - u) + 0.2, col)
                for sd in (-1, 1): d = q + math.radians(118 * sd); f.line(cx + bx + 2 + math.cos(d) * 9 * u, cy + line(bx) + math.sin(d) * 9 * u, cx + bx + 2 + math.cos(d) * (6 + 9 * u), cy + line(bx) + math.sin(d) * (6 + 9 * u), 1.8 * (1 - u) + 0.2, 0.3, WHITE)
            go = min(1.0, (z + 1 / 60) / 0.05); go = 1 - (1 - go) ** 2; x = bx + 8 + (hx - bx - 8) * go; y = line(x); aim = math.degrees(math.atan2(-y, 6 - x)); load = min(1.0, max(0.0, (t - 0.60 - 0.02 * k) / 0.16)); load = load * load * (3 - 2 * load)
            tr = math.sin(t * 120 + k * 2) * (0.35 + 0.5 * load); ang = a + (aim - a) * load; x, y = x - 5.0 * load * math.cos(math.radians(ang)), y - 5.0 * load * math.sin(math.radians(ang)) + tr
            fly = (t - SEND - 0.0015 * k) / 0.036
            if fly > 0:
                if fly >= 1.6: continue
                e = min(1.0, fly) ** 1.3; x, y = x + (2 - x) * e, y * (1 - e); _edge(f, grid, x - 8, y - 8 * math.tan(math.radians(ang)), ang, 58, 5.0, t, 3000 + k, 1.0, 0.5 * max(0.0, fly - 1)); continue
            burst = math.exp(-z / 0.05); _edge(f, grid, x, y, ang, 42 + 10 * burst, 4.6 + 1.6 * burst + 0.8 * load, t, 3000 + k, max(burst, load * (0.55 + 0.45 * math.sin(t * 34) ** 2)))
        out.append(f)
    return out, (cx, cy)


def lan_burst():
    """Out of his back: the five have met in him and part again, each on its own way, and thin away. Behind him; from the blow; the origin is the hole."""
    W, H, cx, cy = 128, 104, 14, 52; out = []; yy, xx = np.mgrid[0:H, 0:W]; grid = (xx, yy, cx, cy)
    for i in range(20):
        t = i / 60; f = Frame(W, H)
        for k, a in enumerate((-21, 11, -5, 24, -36)):
            d = 16 + 92 * (1 - math.exp(-(t + 0.012) / 0.07)); _edge(f, grid, d * math.cos(math.radians(a)), d * math.sin(math.radians(a)), a, 62, 6.0, t, 3010 + k, 1.0 - 2 * t, max(0.0, (t - 0.05) / 0.22) * 1.3)
        out.append(f)
    return out, (cx, cy)


def lan_blocks(): return _rubble([(-14, 7, -40, 3), (-22, 8, -22, 3), (-28, 8, 2, 3), (-16, 7, 18, 3), (-38, 9, 12, 3), (-9, 6, 24, 26)], 2780, 240, 120, 80, 112, 48, 1.9, 450, 58)


def har_shade(): return shade("blood_harvest", 0.14, 100, 0.055, 0.06, 1.62, (200, 146, 78, 140), 2795)


HAR = dict(HER=-31.0, HIM=-7.3, HAND=(-17.0, 35.0), WOUND=(-13.0, 36.0), HEART=(-28.0, 40.0), BEATS=(0.090, 0.220, 0.350))   # cells from where he stands at home; the beats counted from the first blow


def _har_tip(dark):
    """The sword through him, out of his back, for as long as she holds him there; light runs along it towards her with each beat. From the first blow (0.47 s) to the kick. The origin is the
    floor where he stands at home."""
    sys.path.insert(0, str(Path(__file__).parents[1] / "rig/tools")); import sword; from cells64 import OX, OY
    pic = sword.draw(dark); W, H, cx, cy = 60, 40, 30, 60; out = []; yy, xx = np.mgrid[0:H, 0:W]; a = math.radians(-9.9); hx, hy = HAR["HAND"]
    for i in range(41):
        t = i / 60; f = Frame(W, H); go = min(1.0, (i + 1) / 2); tx, ty = hx + 46 * math.cos(a) * (0.6 + 0.4 * go) + 0.4 * math.sin(t * 70) * math.exp(-6 * t), hy - 46 * math.sin(a) * (0.6 + 0.4 * go) - min(1.6, t * 3)
        dx, dy = xx + 0.5 - cx - tx, yy + 0.5 - cy + ty; q = a + math.radians(44.9); sx, sy = dx * math.cos(q) + dy * math.sin(q), -dx * math.sin(q) + dy * math.cos(q); c, r = np.floor(70.5 + OX + sx).astype(int), np.floor(0.5 + OY + sy).astype(int)
        ok = (c >= 0) & (c < 80) & (r >= 0) & (r < 80) & (xx + 0.5 - cx > HAR["HIM"] + 8.5); got = np.zeros((H, W, 4), np.uint8); got[ok] = pic[r[ok], c[ok]]; m = got[..., 3] > 0; along = xx - cx
        if i < 3: got[m, :3] = (255, 250, 244)
        for b in HAR["BEATS"]:
            z = (t - b + 0.07) / 0.09
            if 0 <= z < 1: got[m & (np.abs(along - (tx - z * 26)) < 4), :3] = WHITE; got[m & (np.abs(along - (tx - z * 26) - 6) < 3.5), :3] = SCAR
        f.a[m] = got[m]; out.append(f)
    return out, (cx, cy)


def har_tip(): return _har_tip(False)


def har_tip_dark(): return _har_tip(True)


def _har_drain(front):
    """What she marked is hers. Three brands burn through his hide, one a heartbeat; each comes loose as a ribbon of light, sweeps round the two of them, wide and rising, and runs into her breast,
    which beats once as it comes. One half of the way lies before them (front), the other behind. From the first blow (0.47 s); the origin is the floor where he stands at home."""
    W, H, cx, cy = 128, 92, 76, 84; out = []; ax, ay = HAR["HEART"]; him = HAR["HIM"]; M = ((him + 5, 44, 62, 0.4, 1), (him + 9, 33, 118, 3.4, -1), (him + 5, 24, 80, 0.8, 1)); LIFE = 0.31
    S = [[(np.random.default_rng(2796 + 10 * k + m).normal(0, 1.0, 5), np.random.default_rng(2900 + 10 * k + m).uniform(0.4, 1.0), 0.06 * m) for m in range(6)] for k in range(3)]
    def at(k, w, o):
        mx, my, _, ph, way = M[k]; e = w ** 1.35; r = 33.0 * math.sin(math.pi * min(1.0, max(0.0, w))) ** 0.75; a = ph + way * 7.2 * w; mid = -19.0
        x = (mx + (mid - mx) * min(1.0, w * 3)) + (ax - mid) * max(0.0, (w - 0.6) / 0.4) + (r + o[0] * 1.6) * math.cos(a); h = my + (ay - my) * e + (-9.0, 5.0, 3.0)[k] * math.sin(math.pi * w) + (r * 0.24 + o[1]) * -math.sin(a) + o[2] * 1.3 * math.sin(w * 9 + o[3]); return x, h, math.sin(a)
    for i in range(42):
        t = i / 60; f = Frame(W, H); X, Y = lambda x: cx + x, lambda h: cy - h
        for k, (mx, my, tilt, _, _) in enumerate(M):   # the brands: a sword's shape, three strokes
            z = t - HAR["BEATS"][k] + 0.08; g = min(1.0, z / 0.04) if z > 0 else 0.0; dead = max(0.0, (z - 0.10) / 0.10)
            if front and g > 0 and dead < 1:
                q = math.radians(tilt); c, d = math.cos(q), math.sin(q); L = 8.0 * g; r = 1.9 * (1 - dead)
                for col, w in ((CRIM, r + 1.0), (SCAR, r + 0.3), (WHITE, r * 0.6)): f.line(X(mx - c * L), Y(my + d * L), X(mx + c * L), Y(my - d * L), w, w * 0.3, col); f.line(X(mx - c * L * 0.4 - d * 3.4), Y(my + d * L * 0.4 - c * 3.4), X(mx - c * L * 0.4 + d * 3.4), Y(my + d * L * 0.4 + c * 3.4), w * 0.7, w * 0.7, col)
        for k in range(3):
            for m, (o, r, lag) in enumerate(S[k]):
                head = (t - HAR["BEATS"][k] - lag * 0.5) / LIFE; long = 0.42 if m < 2 else 0.26
                if head <= 0 or head - long >= 1: continue
                for n in range(18):
                    w0, w1 = head - long * (1 - n / 18), head - long * (1 - (n + 1) / 18)
                    if w1 <= 0 or w0 >= 1: continue
                    x0, h0, s0 = at(k, max(0.0, w0), o * (0.5 if m == 0 else 1.6)); x1, h1, s1 = at(k, min(1.0, w1), o * (0.5 if m == 0 else 1.6))
                    if (s0 > 0) != front: continue
                    q = (n + 1) / 18; wd = (3.5 if m == 0 else 1.5 * r) * q ** 0.8 * min(1.0, (1.0 - q) * 4.5 + 0.12); col = CRIM if q < 0.35 else SCAR if q < 0.72 or m > 2 else WHITE
                    if m == 0: f.line(X(x0), Y(h0), X(x1), Y(h1), wd + 1.1, wd + 1.2, CRIM if q < 0.7 else SCAR)
                    f.line(X(x0), Y(h0), X(x1), Y(h1), wd, wd + 0.1, col)
        if front:
            for b in HAR["BEATS"]:   # it reaches her heart
                z = (t - b - LIFE + 0.02) / 0.12
                if 0 <= z < 1:
                    for a in (0, 90, 180, 270): q = math.radians(a); L = 11 * (1 - z) ** 0.6; f.line(X(ax), Y(ay), X(ax + math.cos(q) * L), Y(ay + math.sin(q) * L), 2.2 * (1 - z), 0.3, SCAR); f.line(X(ax), Y(ay), X(ax + math.cos(q) * L * 0.55), Y(ay + math.sin(q) * L * 0.55), 1.3 * (1 - z), 0.3, WHITE)
        out.append(f)
    return out, (cx, cy)


def har_drain(): return _har_drain(True)


def har_drain_far(): return _har_drain(False)


def har_tear():
    """He is off the sword: the last of it is torn out of him in rags between the blade and the hole, stretches after him and snaps. From the kick; the origin is the floor where he stands at home."""
    rng = np.random.default_rng(2797); W, H, cx, cy = 124, 64, 40, 66; out = []; hx, hy = HAR["WOUND"]; T = [(rng.normal(0, 3.0), rng.normal(0, 7.0), rng.uniform(0.6, 2.8), rng.uniform(0.09, 0.24), rng.uniform(0.25, 0.8), int(rng.integers(4))) for _ in range(30)]
    flew = lambda t: float(np.interp(t, (0, 0.035, 0.12, 0.27), (0, 25, 42, 45)))
    for i in range(20):
        t = i / 60; f = Frame(W, H)
        for y0, y1, r, life, mid, tone in T:
            u = t / life
            if u >= 1: continue
            xb = hx + flew(t) * (0.45 + 0.6 * mid) + 6 + y1 * 0.5; xa = hx - 4 + y0; snap = max(0.0, (u - 0.35) / 0.65); xm = xa + (xb - xa) * mid; col = (WHITE, SCAR, SCAR, CRIM)[tone] if u < 0.4 else (SCAR, CRIM, CRIM, WINE)[tone]
            f.line(cx + xa + (xm - xa) * snap * 0.2, cy - hy - y0, cx + xm - (xm - xa) * snap, cy - hy - (y0 + y1) / 2 + 30 * t * t, r * (1 - u) + 0.3, 0.3, col); f.line(cx + xm + (xb - xm) * snap, cy - hy - (y0 + y1) / 2 + 30 * t * t, cx + xb, cy - hy - y1 * 0.5, 0.3, r * (1 - u) + 0.3, col)
        out.append(f)
    return out, (cx, cy)


def har_blocks(): return _rubble([(-16, 8, -8, 3), (-28, 8, 4, 3), (-10, 6, 14, 24), (-40, 9, -2, 3), (-22, 8, 22, 3), (-52, 9, 10, 3)], 2798, 250, 140, 90, 132, 62, 1.95, 480, 60)


# Veyr's Judgment (the owner: she goes over him like a wind, only her afterimages and the cuts are left). T = when a cut lands; from, to = cells from the floor where he stands at home; the clip's
# time her afterimage is taken from. The pictures begin at 0.42 s of the clip.
JUD0 = 0.42
JUD_STAR = tuple((-33 + 79 * math.sin(math.radians(a)), -65 - 69 * math.cos(math.radians(a))) for a in (216, 0, 144, 288, 72))   # five points round him, in the order she runs through them: in one breath, without lifting the pen
JUD = tuple((T, JUD_STAR[k], JUD_STAR[(k + 1) % 5], at) for k, (T, at) in enumerate(((0.570, 0.62), (0.720, 0.77), (0.860, 0.91), (0.990, 1.04), (1.330, 1.24))))
JUD_BOX = (206, 178, 150, 168)


def _jud_way(k, u):
    """Where she is on cut k (0 = it begins, 1 = it ends, beyond = the wind runs out), bowed a little, and which way she flies."""
    (_, a, b, _) = JUD[k]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy); w = 0.0; return a[0] + dx * u - dy / L * w, a[1] + dy * u + dx / L * w, (dx / L, dy / L)


def jud_ghosts():
    """Her afterimages: she herself, taken out of the clip, one where a cut ends and a fainter one where it began; each stands for a breath and is then blown apart, along the way she went."""
    rig = Path(sys.argv[1]).resolve().parent / "rig"; old = sys.argv; sys.argv = ["x", str(rig)]; sys.path.insert(0, str(Path(__file__).parents[1] / "rig/tools")); import preview as P; sys.argv = old
    P.K = 1.0; W, H, ox, gy = JUD_BOX; gx0, gy0 = (v / P.r["scale"] for v in P.r["ground"]); an = P.r["anims"]["veyrs_judgment"]; rng = np.random.default_rng(2811); yy, xx = np.mgrid[0:H, 0:W]; out = []; S = []
    grain = rng.random((H, W)); grain = (grain + np.roll(grain, 1, 0) + np.roll(grain, 1, 1)) / 3; grain = (grain - grain.min()) / np.ptp(grain)
    def take(at, x, foot, left):   # her picture at that time of the clip, her place on the floor at x, foot (cells)
        im = np.asarray(P.draw(an, at)).astype(int); q = -1 if left else 1; sx, sy = (gx0 + q * (xx + 0.5 - ox - x) * 6).astype(int), (gy0 + (yy + 0.5 - gy - foot) * 6).astype(int)
        ok = (sy >= 0) & (sy < im.shape[0]) & (sx >= 0) & (sx < im.shape[1]); c = im[np.clip(sy, 0, im.shape[0] - 1), np.clip(sx, 0, im.shape[1] - 1)]; on = ok & (np.abs(c - (62, 66, 82)).sum(2) > 14); return on, c.sum(2) / 765
    S.append((*take(0.425, -31.8, 0, False), 0.42, 0.20, (0.5, -0.87), -31.8, -40, 1.0))
    for k, (T, a, b, at) in enumerate(JUD):
        left = b[0] < a[0]
        for u, born, life, m in ((0.02, T - 0.035, 0.13, 0.55), (0.96, T + 0.03, 0.24, 1.0))[1 if k else 0:] if k < 3 else ((0.93, T + 0.03, 0.34, 1.0),) if k == 3 else ((0.40, T - 0.012, 0.13, 0.55),): x, y, d = _jud_way(k, u); S.append((*take(at, x - (8 if not left else -8), y + 36, left), born, life, d, x, y, m))
    for i in range(62):
        t = JUD0 + i / 60; f = Frame(W, H)
        for on, lum, born, life, d, x, y, m in S:
            u = (t - born) / life
            if not 0 <= u < 1: continue
            far = ((xx - ox - x) * d[0] + (yy - gy - y) * d[1]) / 60; wear = max(0.0, u - 0.30) / 0.70; stay = grain * 0.7 + 0.45 + far * 0.8 > 1.55 * wear + (0.42 if m < 1 else 0.0)   # what trails goes first
            pull = int(round(wear * wear * 9)); o, l = on & stay, lum
            if pull: r = rng.random(H) < 0.65; o = np.where(r[:, None], np.roll(o, (-pull if d[0] > 0 else pull) if abs(d[0]) > 0.3 else 0, 1), o); l = np.where(r[:, None], np.roll(l, (-pull if d[0] > 0 else pull) if abs(d[0]) > 0.3 else 0, 1), l)
            core = o & np.roll(on, 1, 0) & np.roll(on, -1, 0) & np.roll(on, 1, 1) & np.roll(on, -1, 1); new = u * life < 0.034
            f.put(o, WHITE if new else SCAR if u < 0.45 else CRIM)
            for lo, col in ((0.0, (62, 12, 26)), (0.17, (112, 20, 36)), (0.36, (186, 46, 56)), (0.74, SCAR if m < 1 or u > 0.55 else WHITE)): f.put(core & (l >= lo), col)
        out.append(f)
    return out, (ox, gy)


def jud_cuts():
    """Five cuts, five strokes of a star. Each lands whole, a broad straight blade of light with a torn red wake, and stays: a bar of white steel in a red rim. The fifth, the heaviest, closes the star;
    it stands complete and blazing for a moment, then breaks along its strokes and is flung out."""
    W, H, ox, gy = JUD_BOX; rng = np.random.default_rng(2812); out = []; n = 128; rough = [np.convolve(rng.normal(0, 1, n + 8), np.ones(5) / 5, "same")[4:-4] for _ in JUD]; END = 1.330; BREAK = END + 0.15
    chips = [(k, u, *rng.uniform((-60, -60), (60, 60)), rng.uniform(140, 520), rng.uniform(4, 11), rng.uniform(1.0, 3.2), rng.uniform(0.12, 0.30), int(rng.integers(3))) for k in range(5) for u in np.linspace(0.02, 0.98, 21)]; mid = (-33, -65)
    for i in range(82):
        t = JUD0 + i / 60; f = Frame(W, H); layers = ([], [], [])
        for k, (T, *_ ) in enumerate(JUD):
            z = t - T + 0.034; big = 1.75 if k == 4 else 1.0
            if z < 0 or t >= BREAK: continue
            go = min(1.0, (z + 1 / 60) / 0.05); fat = max(0.0, 1 - max(0.0, z - 0.067) / 0.15); last = t - END; blaze = 1.0 if 0 <= last < 0.09 else max(0.0, 1 - (last - 0.09) / 0.09) if last >= 0 else 0.0
            pulse = 0.35 if z > 0.2 and int(z * 60) % 6 < 2 else 0.0; P = [_jud_way(k, -0.12 + 1.24 * go * v / (n - 1)) for v in range(n)]
            for v in range(n - 1):
                (x, y, d), (x1, y1, _) = P[v], P[v + 1]; q = v / (n - 1); lens = min(1.0, math.sin(math.pi * (0.02 + 0.96 * q)) ** 0.55); nx, ny = d[1], -d[0]; a = (ox + x, gy + y, ox + x1, gy + y1)
                if fat > 0:
                    w = 11.0 * big * lens * fat; tear = max(0.0, 1 + 0.5 * rough[k][v]) * w; o = tear * 0.8; layers[0].append((a[0] + nx * o, a[1] + ny * o, a[2] + nx * o, a[3] + ny * o, tear, tear, CRIM if fat < 0.55 else SCAR))
                sharp = min(1.0, 3.2 * q, 3.2 * (1 - q)); r = 6.0 * big * lens * fat + (2.9 * sharp + 4.2 * blaze * sharp + 0.35) + pulse * sharp; e = 0.5 + 1.3 * sharp; layers[1].append((*a, r + e, r + e, SCAR)); layers[2].append((*a, r, r, WHITE))
        for l in layers:
            for a in l: f.line(*a)
        if t >= BREAK:
            z = t - BREAK
            for k, u, jx, jy, sp, L, r, life, tone in chips:
                q = z / life
                if q >= 1: continue
                x, y, d = _jud_way(k, u); dx, dy = x - mid[0], y - mid[1]; m = math.hypot(dx, dy) or 1.0; go = sp * z * (1 - 0.45 * q); px, py = ox + x + (dx / m) * go + jx * z, gy + y + (dy / m) * go + jy * z + 160 * z * z
                f.line(px - d[0] * L * (1 - q), py - d[1] * L * (1 - q), px + d[0] * L * (1 - q), py + d[1] * L * (1 - q), r * (1 - q) + 1.0, 0.4, SCAR); f.line(px - d[0] * L * (1 - q), py - d[1] * L * (1 - q), px + d[0] * L * (1 - q), py + d[1] * L * (1 - q), r * (1 - q), 0.3, (WHITE, WHITE, SUN)[tone] if q < 0.6 else SCAR)
        out.append(f)
    return out, (ox, gy)


def jud_hit():
    """A cut goes through him: a short hard burst across the stroke's own way, once for each."""
    rng = np.random.default_rng(2819); W, H = 108, 108; out = []; R = [(math.radians(a), rng.uniform(20, 52), rng.uniform(1.6, 4.6)) for a in np.arange(0, 360, 20) + rng.uniform(-9, 9, 18)]
    for i in range(10):
        u = i / 10; f = Frame(W, H)
        for a, L, r in R:
            p, q = L * (0.10 + 0.95 * u ** 0.6), L * min(1.0, 0.55 + 0.7 * u ** 0.5); c, d = math.cos(a), math.sin(a)
            if q > p: f.line(54 + c * p, 54 + d * p, 54 + c * q, 54 + d * q, r * (1 - u) + 0.9, 0.4, SCAR); f.line(54 + c * p, 54 + d * p, 54 + c * q, 54 + d * q, r * (1 - u), 0.3, WHITE if u < 0.6 else SUN)
        out.append(f)
    return out, (54, 54)


def jud_wind():
    """The wind she has become: long threads of torn air that run along each cut, go wide at its end and bend round into the next; it dies as she gathers for the last."""
    W, H, ox, gy = JUD_BOX; rng = np.random.default_rng(2813); out = []; way = [(0.43, -32, -34)]
    for k, (T, a, b, _) in enumerate(JUD[:4]): way += [(T - 0.034, *_jud_way(k, 0.0)[:2]), (T, *_jud_way(k, 0.5)[:2]), (T + 0.03, *_jud_way(k, 1.0)[:2]), (T + 0.055, *_jud_way(k, 1.10)[:2])]
    way += [(1.10, JUD_STAR[4][0] - 2, JUD_STAR[4][1])]; TT, XX, YY = map(np.array, zip(*way)); from scipy.interpolate import PchipInterpolator as Pch; fx_, fy_ = Pch(TT, XX), Pch(TT, YY); M = [(rng.normal(0, 5.5), rng.normal(0, 5.5), rng.uniform(-0.02, 0.05), rng.uniform(0.035, 0.085), rng.uniform(0.5, 1.9), int(rng.integers(5))) for _ in range(26)]
    for i in range(48):
        t = JUD0 + i / 60; f = Frame(W, H)
        for ax, ay, lag, long, r, tone in M:
            h = t - lag; old = max(0.0, (t - 1.04) / 0.10)
            if h < 0.43 or old >= 1: continue
            for v in range(12):
                a, b = max(0.43, h - long * (1 - v / 12)), max(0.43, h - long * (1 - (v + 1) / 12)); a, b = min(a, 1.10), min(b, 1.10)
                if b <= a: continue
                q = (v + 1) / 12; f.line(ox + float(fx_(a)) + ax, gy + float(fy_(a)) + ay, ox + float(fx_(b)) + ax, gy + float(fy_(b)) + ay, r * q * (1 - old), r * q * (1 - old), (SILVER, WHITE, SCAR, CRIM, SILVER)[tone] if q > 0.35 else CRIM)
        out.append(f)
    return out, (ox, gy)


def jud_rise(): return _slash((-74, -4), (22, 14), (12, -112), 27.0, 2814, 190, 150, 104, 130, 70)


def jud_lift(): return _rubble([(-78, 10, 4, 3), (-88, 12, -8, 3), (-68, 10, 14, 3), (-96, 10, -2, 4), (-60, 9, 20, 3), (-82, 14, 8, 3)], 2816, 200, 130, 96, 122, 28, 1.75, 270, 40)


def jud_land(): return _rubble([(-26, 10, 14, 3), (206, 10, -14, 3), (-42, 10, 24, 3), (222, 10, -24, 3), (-14, 8, 30, 3), (194, 8, -30, 3), (-62, 10, 10, 3), (242, 10, -10, 3)], 2817, 260, 140, 126, 132, 64, 1.95, 430, 60)


def jud_shade(): return shade("veyrs_judgment", 1.27, 40, 0.04, 0.05, 1.74, (196, 170, 78, 164), 2818)


# Sovereign Execution: the last heartbeat. HEART = how high his heart is (cells over the floor); the line runs out of it to the left, over the whole field, and off the screen.
HEART, BEATS, FLAT, LASTCUT, OPENS = 37, ((0.70, 1.0), (1.10, 0.98), (1.60, 0.88), (2.25, 0.70)), 2.62, 3.30, 3.88


def _ecg(t):
    """The height of the line at the time t: a small rise, the sharp spike of the beat, the round wave after it."""
    y = 0.0
    for b, a in BEATS:
        z = t - b
        y += a * 1.55 * (3.0 * math.exp(-((z + 0.085) / 0.018) ** 2) - 6.0 * math.exp(-((z + 0.020) / 0.007) ** 2) + 40.0 * math.exp(-((z - 0.004) / 0.0085) ** 2) - 13.0 * math.exp(-((z - 0.028) / 0.009) ** 2) + 7.0 * math.exp(-((z - 0.120) / 0.030) ** 2))
    return y


def beat_line():
    """His pulse, drawn out of his heart by a light that never stops: to the left it runs away over the field, beat after beat, slower and slower, then nothing comes any more. The clock is the clip's from 0.30 s."""
    W, H, cx, cy = 200, 112, 186, 80; out = []; V = 150.0
    for i in range(181):
        t = 0.30 + i / 60; f = Frame(W, H); pts = [(x, cy - _ecg(t + (x - cx) / V)) for x in np.arange(cx - V * (t - 0.30), cx + 0.6, 0.5) if x > -1]; still = max(0.0, min(1.0, (t - FLAT) / 0.5))
        for wide, col in ((2.9, CRIM), (1.9, SCAR)):
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]): near = 0.55 + 0.45 * min(1.0, x1 / 90); f.line(x0, y0, x1, y1, wide * near, wide * near, col)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if cx - x1 < 26 or abs(y1 - cy) > 5 or still > 0.6: f.line(x0, y0, x1, y1, 1.15, 1.15, WHITE)
        if pts: r = 2.8 + 0.7 * math.sin(t * 21); f.disc(pts[-1][0], pts[-1][1], r + 1.2, SCAR); f.disc(pts[-1][0], pts[-1][1], r, WHITE)
        out.append(f)
    return out, (cx, cy)


def beat_heart():
    """In his breast, on the beat: it leaps up through his hide, and a second, softer stroke follows."""
    W = H = 92; out = []
    for i in range(16):
        t = i / 60; f = Frame(W, H); a = math.exp(-((t - 0.02) / 0.035) ** 2) + 0.55 * math.exp(-((t - 0.15) / 0.04) ** 2)
        if a > 0.08:
            for k in range(8):
                q = math.radians(k * 45 + 10); L = (38 if k % 2 == 0 else 19) * a; f.line(46, 46, 46 + math.cos(q) * L, 46 + math.sin(q) * L, 2.6 * a, 0.4, SCAR); f.line(46, 46, 46 + math.cos(q) * L * 0.6, 46 + math.sin(q) * L * 0.6, 1.6 * a, 0.3, WHITE)
            f.disc(46, 46, 8.4 * a, CRIM); f.disc(46, 46, 6.6 * a, SCAR); f.disc(46, 46, 4.2 * a, WHITE)
        out.append(f)
    return out, (46, 46)


BEAT_CUTS = ((0.70, (-92, -4), (52, -10), 11.5), (1.10, (54, -28), (-88, -13), 12.0), (1.60, (-94, -34), (54, -26), 13.0), (2.25, (-66, -6), (46, -86), 14.5))


def beat_cuts():
    """Four cuts, from his ankles to his breast, one on each beat. Each is there and gone, and where it went a hair of white steel stays on him: he does not know it yet. When the last one opens they
    all open, from the ankles up."""
    W, H, ox, gy = 168, 122, 104, 108; rng = np.random.default_rng(2831); n = 80; out = []; rough = [np.convolve(rng.normal(0, 1, n + 8), np.ones(5) / 5, "same")[4:-4] for _ in BEAT_CUTS]
    for i in range(226):
        t = 0.60 + i / 60; f = Frame(W, H); L1, L2, L3 = [], [], []
        for k, (T, a, b, big) in enumerate(BEAT_CUTS):
            z = t - T + 0.034; o = t - OPENS - 0.03 * k
            if z < 0 or o > 0.32: continue
            go = min(1.0, (z + 1 / 60) / 0.05); fat = max(0.0, 1 - max(0.0, z - 0.06) / 0.16); wide = max(0.0, 1 - o / 0.32) if o >= 0 else 0.0; dx, dy = b[0] - a[0], b[1] - a[1]; D = math.hypot(dx, dy); nx, ny = dy / D, -dx / D
            for v in range(n - 1):
                q, q1 = go * v / (n - 1), go * (v + 1) / (n - 1); lens = min(1.0, math.sin(math.pi * (0.01 + 0.98 * v / (n - 1))) ** 0.6); p = (ox + a[0] + dx * q, gy + a[1] + dy * q, ox + a[0] + dx * q1, gy + a[1] + dy * q1); body = abs(q - 0.56) < 0.20
                if fat > 0: w = big * lens * fat; tear = max(0.0, 1 + 0.5 * rough[k][v]) * w; h = tear * 0.8; L1.append((p[0] + nx * h, p[1] + ny * h, p[2] + nx * h, p[3] + ny * h, tear, tear, CRIM if fat < 0.5 else SCAR)); L3.append((*p, 0.6 * w, 0.6 * w, WHITE))
                if fat < 0.35 and body and o < 0: L3.append((*p, 1.05, 1.05, WHITE if (v + i // 3) % 23 else SCAR))
                if wide: w = 11.5 * lens * wide; L2.append((*p, w + 1.6, w + 1.6, SCAR)); L3.append((*p, w * 0.75, w * 0.75, WHITE))
        for l in (L1, L2, L3):
            for a in l: f.line(*a)
        out.append(f)
    return out, (ox, gy)


def beat_flat():
    """The line has gone flat, and the flat line is the cut: from one end of the field to the other, through him. White, then its torn red wake; it lies there in the split, and burns off when the field falls to."""
    W, H, ox, cy = 236, 100, 178, 50; rng = np.random.default_rng(2832); out = []; n = 150; up = np.convolve(rng.normal(0, 1, n + 10), np.ones(6) / 6, "same")[5:-5]; dn = np.convolve(rng.normal(0, 1, n + 10), np.ones(6) / 6, "same")[5:-5]
    sp = [(rng.uniform(4, W - 4), rng.choice((-1, 1)), rng.uniform(60, 380), rng.uniform(-60, 240), rng.uniform(0.15, 0.40), rng.uniform(0.8, 2.6), int(rng.integers(3))) for _ in range(190)]
    for i in range(62):
        t = i / 60; f = Frame(W, H); go = min(1.0, (t + 1 / 60) / 0.034); fat = 1.0 if t < 0.10 else max(0.0, 1 - (t - 0.10) / 0.22); o = t - 0.58; blaze = math.exp(-((o - 0.02) / 0.05) ** 2) if o > -0.02 else 0.0; end = max(0.0, 1 - max(0.0, o) / 0.34)
        for v in range(n - 1):
            x0, x1 = W * go * v / (n - 1), W * go * (v + 1) / (n - 1); mid = 1 - 0.55 * abs(x0 - ox) / 178
            for s, r in ((-1, up), (1, dn)):
                h = max(0.0, 1 + 0.6 * r[v]) * mid * (12.0 * fat + 21.0 * blaze)
                if h > 0.4: f.line(x0, cy + s * h * 0.6, x1, cy + s * h * 0.6, h * 0.8, h * 0.8, SCAR if fat > 0.45 or blaze > 0.3 else CRIM)
        for v in range(n - 1): x0, x1 = W * go * v / (n - 1), W * go * (v + 1) / (n - 1); r = (1.3 + 7.5 * fat + 12.0 * blaze) * end; f.line(x0, cy, x1, cy, r + 0.9, r + 0.9, SCAR); f.line(x0, cy, x1, cy, r, r, WHITE)
        for x, s, vy, vx, life, r, tone in sp:
            z = (o if o > 0 else -1); q = z / life
            if 0 <= q < 1: g = lambda h: (x + vx * h, cy + s * vy * h + 260 * h * h); f.line(*g(max(0.0, z - 0.035)), *g(z), 0.4, r * (1 - q) + 0.3, (WHITE, SUN, SCAR)[tone])
        out.append(f)
    return out, (ox, cy)


def beat_blocks(): return _rubble([(-20, 10, 10, 3), (-34, 10, 24, 3), (-50, 12, 0, 4), (-12, 8, 34, 3), (-66, 12, 12, 3), (200, 10, -20, 3), (-28, 10, -10, 3), (218, 10, -34, 3)], 2833, 260, 170, 108, 162, 110, 1.95, 560, 66)


def beat_chips(): return _rubble([(0, 8, 0, 3), (-14, 8, 16, 3), (14, 8, -14, 3), (-28, 8, 4, 3)], 2835, 190, 120, 95, 112, 46, 1.6, 400, 46)


def beat_shade(): return shade("sovereign_execution", 2.98, 76, 0.05, 0.22, 4.06, (190, 146, 70, 140), 2834)

if __name__ == "__main__":
    o = Path(sys.argv[1])
    for make in (guill_measure, guill_fall, guill_split, guill_open, guill_earth, guill_earth_fore, guill_gather, hilt_blow, guill_shade, nib_shade, nib_wind, nib_coil, nib_needle, nib_star, nib_gust, nib_bow, nib_seal, ham_shade, ham_sweep, ham_tear, ham_skid, ham_bite, ham_rip, rain_shade, rain_up, rain_back, rain_level, rain_lines, rain_spall, rain_drag, rain_break, lay_shade, lay_touch, lay_draw, lay_gold, lay_blocks, bite_shade, bite_down, bite_up, bite_crack, bite_land, bite_blocks, gale_shade, gale_out, gale_back, gale_out2, gale_far, gale_near, gale_cleave, gale_blocks, ash_shade, ash_far, ash_near, ash_cut, ash_blocks, ash_kick, brk_shade, brk_drive, brk_spear, brk_spear_dark, brk_tip, brk_tip_dark, brk_flight, brk_rush, brk_plough, brk_ram, brk_spurt, brk_web, brk_blocks, brk_stamp, lan_shade, lan_out, lan_in2, lan_out2, lan_blades, lan_burst, lan_blocks, har_shade, har_tip, har_tip_dark, har_drain, har_drain_far, har_tear, har_blocks, jud_ghosts, jud_cuts, jud_wind, jud_hit, jud_rise, jud_lift, jud_land, jud_shade, beat_line, beat_heart, beat_cuts, beat_flat, beat_blocks, beat_chips, beat_shade):
        if sys.argv[2:] and make.__name__ not in sys.argv[2:]: continue
        fxkit.Z = 7 / 6 if make is guill_fall else 1.0; f, p = make(); save(o, make.__name__, f, 60, p)
