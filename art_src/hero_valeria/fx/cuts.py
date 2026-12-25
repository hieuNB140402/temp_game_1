"""Valeria's cuts: the light her blade leaves, on her own pixel, 60 pictures a second: python -I cuts.py <out dir>"""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import fxkit
from fxkit import Frame, cells, grain_of, save  # noqa: E402
from states import WHITE, STEEL, GREY, GOLD, EMBER, HOT, RED, CRIM, WINE  # noqa: E402
SILVER, PALE = (206, 212, 226), (150, 156, 180)


def crescent(f, cx, cy, a0, a1, r0, r1, fat, cols, sx=1.0, sy=1.0, tilt=0.0, keep=None):
    """A sickle of light from angle a0 to a1 (degrees, screen way, the head at a1) between radius r0 (tail) and r1 (head): thin at both ends.
    cols: (colour, share of the width, shift outward) from the back to the front."""
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); dx, dy = f.x - cx, f.y - cy
    u, v = (dx * c + dy * s) / sx, (-dx * s + dy * c) / sy; r = np.hypot(u, v); a = np.degrees(np.arctan2(v, u)); span = a1 - a0
    k = ((a - a0) * np.sign(span)) % 360 / max(1e-6, abs(span)); on = k <= 1; k = np.clip(k, 0, 1)
    w = fat * np.sin(np.pi * np.clip(k, 0, 1) ** 1.6) ** 0.8; mid = r0 + (r1 - r0) * k
    if keep is not None: on &= keep
    for col, share, out in cols: f.put(on & (np.abs(r - mid - out * w) <= share * w / 2) & (w > 0.35), col)


def sparks(rng, n, cone, speed, life): return [(rng.uniform(*cone), rng.uniform(*speed), rng.uniform(*life)) for _ in range(n)]


def fly(f, cx, cy, t, group, cols, fall=160.0, thick=1.5, floor=None):
    for a, v, life in group:
        if 0.0 < t < life:
            q = math.radians(a); u = t / life
            def at(s):
                y = cy + math.sin(q) * v * s + fall * s * s
                return cx + math.cos(q) * v * s, y if floor is None else min(floor, y)
            f.line(*at(t), *at(max(0.0, t - 0.04)), thick * (1 - 0.5 * u), 0.3, cols[min(len(cols) - 1, int(u * len(cols)))])


def thorns(a, step, seed):
    """0..1 along the angle a: hooked thorns, steep toward the head of the cut, leaning back to its tail."""
    rng = np.random.default_rng(seed); size = rng.uniform(0.25, 1.0, 128); k = np.floor(a / step).astype(int) % 128
    return size[k] * (np.mod(a, step) / step) ** 2.2


def barbed(f, cx, cy, a0, a1, r0, r1, fat, spike, cols, seed, sx=1.0, sy=1.0, keep=None, step=8.0):
    """A crescent whose outer edge tears into thorns. cols: (colour, share of the width, share of the thorns), back to front."""
    dx, dy = (f.x - cx) / sx, (f.y - cy) / sy; r = np.hypot(dx, dy); a = np.degrees(np.arctan2(dy, dx)); span = a1 - a0
    k = ((a - a0) * np.sign(span)) % 360 / max(1e-6, abs(span)); on = k <= 1; k = np.clip(k, 0, 1)
    body = np.sin(np.pi * k ** 1.6) ** 0.8; w = fat * body; mid = r0 + (r1 - r0) * k; th = thorns(k * abs(span), step, seed) * spike * body
    if keep is not None: on = on & keep
    for col, share, hook in cols: f.put(on & (r >= mid - share * w / 2) & (r <= mid + share * w / 2 + hook * th) & (share * w + hook * th > 0.6), col)


def shards(rng, cx, cy, a0, a1, r0, r1, n, born, speed, life):
    """Splinters torn off a cut: they fly outward and along its way."""
    out = []
    for _ in range(n):
        k = rng.random(); a = math.radians(a0 + (a1 - a0) * k); r = r0 + (r1 - r0) * rng.random(); v = rng.uniform(*speed); d = a + rng.uniform(0.3, 1.1)
        out.append((born[0] + (born[1] - born[0]) * k, cx + math.cos(a) * r, cy + math.sin(a) * r, math.cos(d) * v, math.sin(d) * v, rng.uniform(*life), rng.uniform(1.6, 4.2), rng.uniform(1.2, 2.4)))
    return out


def splinter(f, t, group, cols, fall=60.0, drag=2.6):
    for born, x, y, vx, vy, life, l, w in group:
        s = t - born
        if 0 <= s < life:
            u = s / life; e = (1 - math.exp(-drag * s)) / drag; px, py = x + vx * e, y + vy * e + fall * s * s; q = math.hypot(vx, vy) or 1; l2 = l * (1 - 0.5 * u)
            f.line(px, py, px - vx / q * l2, py - vy / q * l2, w * (1 - 0.7 * u), 0.3, cols[min(len(cols) - 1, int(u * len(cols)))])


def strike_cut():
    """Veyr Strike: a silver sickle whose outer edge bleeds crimson thorns; it falls apart in a few splinters. The origin is the hub of the swing."""
    rng = np.random.default_rng(5); W, H, cx, cy = 136, 136, 58.0, 70.0; out = []; grain = grain_of(rng, H, W)
    bits = shards(rng, cx, cy, -80, 48, 40, 46, 14, (0.05, 0.12), (50, 150), (0.18, 0.42))
    for i in range(34):
        t = i / 60; f = Frame(W, H); head = -122 + 168 * min(1.0, (t + 0.006) / 0.040); tail = -122 + 156 * max(0.0, min(1.0, (t - 0.05) / 0.13)) ** 1.2
        u = max(0.0, (t - 0.07) / 0.20)
        if head - tail > 4 and u < 1:
            barbed(f, cx, cy, tail, head, 35, 42, 8.2 * (1 - u) ** 0.8 + 0.5, 6.5 * (1 - u), ((CRIM, 1.05, 1.0), (RED, 0.96, 0.4), (PALE, 0.78, 0.0), (SILVER, 0.56, 0.0), (WHITE, 0.30, 0.0)), 8, 1.06, 0.96, grain > 1.3 * (u - 0.4), 7.0)
        splinter(f, t, bits, (HOT, RED, CRIM, WINE)); out.append(f)
    return out, (cx, cy)


def steel_hit():
    """The blade bites: a white cut burns across the enemy, turns crimson, then splits open along its length and bursts: thorns to both sides, four
    long sparks of steel, gold chips, drops."""
    rng = np.random.default_rng(9); W, H, cx, cy = 104, 100, 48.0, 46.0; out = []; ang = 54.0; ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang)); nx, ny = -uy, ux
    big = [(-30, 190, 0.26), (10, 215, 0.27), (46, 175, 0.26), (-66, 150, 0.24)]; gold = sparks(rng, 9, (-100, 60), (50, 130), (0.2, 0.4)); red = sparks(rng, 16, (-60, 100), (35, 110), (0.22, 0.44))
    spikes = [(rng.uniform(-0.85, 0.85), sgn, rng.uniform(5, 17), rng.uniform(-0.5, 0.5)) for sgn in (-1, 1) for _ in range(11)]
    for i in range(32):
        t = i / 60; f = Frame(W, H); L = 31 * (1 - (1 - min(1.0, (t + 0.012) / 0.05)) ** 2); b = (t - 0.075) / 0.21
        if 0 <= b < 1:   # it opens
            o = (1 - (1 - min(1, b * 2.4)) ** 2); fade = (1 - b) ** 0.8
            for along, sgn, l, lean in spikes:
                l2 = l * o * (1 - 0.55 * max(0, b - 0.4) / 0.6) * (1 - 0.6 * abs(along)); x, y = cx + ux * along * 27, cy + uy * along * 27; ex, ey = x + (nx * sgn + ux * lean) * l2, y + (ny * sgn + uy * lean) * l2
                for w, col in ((4.4, WINE), (3.0, CRIM), (1.4, RED)): f.line(x, y, ex, ey, w * fade, 0.3, col)
        if t < 0.26:
            k = 1.0 if t < 0.075 else max(0.0, 1 - (t - 0.075) / 0.185); hot = t < 0.075
            for w, col in ((5.4, CRIM), (3.8, RED if not hot else SILVER), (2.0, WHITE if t < 0.12 else HOT)):
                f.line(cx, cy, cx + ux * L, cy + uy * L, w * (0.35 + 0.65 * k) * (k > 0.05), 0.3, col); f.line(cx, cy, cx - ux * L, cy - uy * L, w * (0.35 + 0.65 * k) * (k > 0.05), 0.3, col)
        if t < 0.07: f.cross(cx, cy, 11 * (1 - t / 0.09), WHITE)
        fly(f, cx, cy, t, red, (RED, CRIM, WINE), 190, 1.7); fly(f, cx, cy, t - 0.03, gold, (GOLD, GOLD, EMBER), 170, 1.4); fly(f, cx, cy, t, big, (WHITE, WHITE, SILVER, PALE), 60, 2.4)
        out.append(f)
    return out, (cx, cy)


def rush_shades():
    """The dash: three dark red shades of her along the way, each crumbling toward where she came from, and the thread of light her point draws."""
    from PIL import Image
    here = Path(__file__).parent; rng = np.random.default_rng(17); W, H, ox, gy = 172, 106, 48.0, 102.0; out = []; grain = grain_of(rng, H, W); S = []
    for k, (dx, born, life) in enumerate(((10.0, 0.10, 0.22), (38.0, 0.145, 0.22), (64.0, 0.19, 0.22))):
        a = np.asarray(Image.open(here / f"rush_{k}.png")); h, w = a.shape[:2]; y0, x0 = round((gy - 102) / fxkit.Z), round((ox + dx - 45) / fxkit.Z); on = np.zeros((cells(H), cells(W)), bool); tone = np.zeros(on.shape); y1 = max(0, y0); x1 = max(0, x0)
        part = a[y1 - y0:min(h, on.shape[0] - y0), x1 - x0:min(w, on.shape[1] - x0)]; on[y1:y1 + part.shape[0], x1:x1 + part.shape[1]] = part[..., 3] > 0; tone[y1:y1 + part.shape[0], x1:x1 + part.shape[1]] = part[..., :3].mean(2) / 255
        S.append((born, life, on, on & np.roll(on, 1, 0) & np.roll(on, -1, 0) & np.roll(on, 1, 1) & np.roll(on, -1, 1), tone, ox + dx))
    for i in range(30):
        t = i / 60; f = Frame(W, H)
        for k, (born, life, on, inner, tone, mid) in enumerate(S):
            u = (t + 0.09 - born) / life
            if not 0 <= u < 1: continue
            stay = grain * 0.6 + 0.45 + (f.x - mid) / 110.0 > 1.5 * u; al = int((56 + 12 * k) * (1 - 0.6 * u))
            for lo, hi, col in ((0.0, 0.25, (62, 12, 26)), (0.25, 0.5, (112, 20, 36)), (0.5, 1.1, (186, 46, 56))): f.put(inner & stay & (tone >= lo) & (tone < hi), col, al)
            f.put(on & ~inner & stay, CRIM, al + 24)
        out.append(f)
    return out, (ox, gy)


def counter_cut():
    """The counter: one flat cut across, seen edge-on: a long thin sickle of silver with a gold rim (the parry's light still on the steel),
    opening from her side to beyond the enemy and closing the same way. The origin is the hub of the swing."""
    rng = np.random.default_rng(23); W, H, cx, cy = 160, 74, 62.0, 34.0; out = []; grain = grain_of(rng, H, W); sx, sy = 1.32, 0.40
    bits = [(0.03 + 0.05 * rng.random(), cx + rng.uniform(20, 66), cy + rng.uniform(-6, 13), rng.uniform(40, 150), rng.uniform(-46, 24), rng.uniform(0.18, 0.4), rng.uniform(1.6, 4.0), rng.uniform(1.0, 2.0)) for _ in range(16)]
    for i in range(30):
        t = i / 60; f = Frame(W, H); head = -92 + 186 * min(1.0, (t + 0.036) / 0.052); tail = -92 + 170 * max(0.0, min(1.0, (t - 0.055) / 0.12)) ** 1.15; u = max(0.0, (t - 0.075) / 0.19)
        if head - tail > 4 and u < 1:
            barbed(f, cx, cy, tail, head, 40, 47, 13.0 * (1 - u) ** 0.8 + 0.5, 5.0 * (1 - u), ((EMBER, 1.05, 1.0), (GOLD, 0.94, 0.45), (PALE, 0.74, 0.0), (SILVER, 0.52, 0.0), (WHITE, 0.28, 0.0)), 21, sx, sy, grain > 1.3 * (u - 0.4), 8.0)
        splinter(f, t, bits, (WHITE, GOLD, GOLD, EMBER), 40.0); out.append(f)
    return out, (cx, cy)


def counter_fell():
    """The counter from the air: counter_cut's silver sickle with the gold rim, stood up: from over her head down through the enemy to the stones. The origin is her shoulder."""
    rng = np.random.default_rng(29); W, H, cx, cy = 156, 160, 60.0, 84.0; out = []; grain = grain_of(rng, H, W)
    bits = shards(rng, cx, cy, -50, 46, 46, 54, 18, (0.02, 0.07), (50, 170), (0.18, 0.42))
    for i in range(32):
        t = i / 60; f = Frame(W, H); head = -112 + 160 * min(1.0, (t + 0.008) / 0.038); tail = -112 + 146 * max(0.0, min(1.0, (t - 0.055) / 0.13)) ** 1.15; u = max(0.0, (t - 0.08) / 0.20)
        if head - tail > 4 and u < 1:
            barbed(f, cx, cy, tail, head, 45, 53, 11.5 * (1 - u) ** 0.8 + 0.5, 6.0 * (1 - u), ((EMBER, 1.05, 1.0), (GOLD, 0.94, 0.45), (PALE, 0.74, 0.0), (SILVER, 0.52, 0.0), (WHITE, 0.28, 0.0)), 27, 1.04, 1.0, grain > 1.3 * (u - 0.4), 7.5)
        splinter(f, t, bits, (WHITE, GOLD, GOLD, EMBER), 70.0); out.append(f)
    return out, (cx, cy)


def hoop(f, cx, cy, r, sx, w, col, grain=None, cut=0.0):
    """A shock ring seen nearly edge-on (sx = how open it looks)."""
    q = np.hypot((f.x - cx) / sx, f.y - cy); m = np.abs(q - r) <= w / 2 * (0.45 + 0.55 * np.abs(f.y - cy) / max(r, 1))
    f.put(m if grain is None else m & (grain > cut), col)


def nib_point():
    """Crimson Nib: the thrust bursts off the sword's point as a lance of light with the head of a pen nib and goes clean through the enemy in two
    pictures. A ring of pressure stands at the point, a bigger one where it bites; it holds while the blow stops, then is torn out from the tail.
    The origin is the enemy's middle, at the blade's height; the sword's point is 47 cells before it."""
    rng = np.random.default_rng(31); W, H, cx, cy = 164, 84, 86.0, 42.0; out = []; grain = grain_of(rng, H, W)
    bits = [(0.09 + 0.10 * k, cx - 56 + 90 * k, cy + rng.uniform(-4, 4), rng.uniform(80, 230), rng.uniform(-60, 60), rng.uniform(0.16, 0.36), rng.uniform(3.0, 8.0), rng.uniform(1.2, 2.4)) for k in rng.random(26)]
    wind = [(rng.uniform(-52, 6), rng.choice((-1, 1)) * rng.uniform(8, 19), rng.uniform(12, 30), rng.uniform(0.0, 0.05)) for _ in range(11)]
    for i in range(36):
        t = i / 60; f = Frame(W, H); head = -40 + 80 * min(1.0, (t + 0.012) / 0.030) ** 0.9; tail = -58 + 96 * max(0.0, min(1.0, (t - 0.10) / 0.12)) ** 1.6; u = max(0.0, (t - 0.10) / 0.15)
        for x, y, l, born in wind:   # the air torn along with it
            k = (t - born) / 0.13
            if 0 <= k < 1: x0 = cx + x + 46 * k; f.line(x0, cy + y * (1 + 0.25 * k), x0 + l * (1 - k), cy + y * (1 + 0.25 * k), 0.3, 1.8 * (1 - k), PALE if y * y < 170 else CRIM)
        for x, born, r0, r1, life, fat in ((-46, 0.0, 5, 17, 0.17, 4.6), (-7, 0.025, 8, 31, 0.24, 7.6), (24, 0.045, 5, 19, 0.20, 4.4)):
            k = (t - born) / life
            if 0 <= k < 1:
                e = 1 - (1 - k) ** 3; r = r0 + (r1 - r0) * e; w = fat * (1 - k) ** 0.7; c = 1.5 * (k - 0.35)
                hoop(f, cx + x - 5 * e, cy, r, 0.27, w + 1.6, CRIM, grain, c); hoop(f, cx + x - 5 * e, cy, r, 0.27, w, RED if k > 0.3 else SILVER, grain, c); hoop(f, cx + x - 5 * e, cy, r, 0.27, w * 0.45, HOT if k > 0.3 else WHITE, grain, c)
        if head - tail > 2 and u < 1:
            q = head + cx - f.x; L = head - tail; k = np.clip(q / 24.0, 0, 1); neck = 5.4 if i % 2 else 4.6
            body = np.where(q < 24, 10.5 * np.sin(np.pi * 0.5 * k ** 0.85), (10.5 - neck) * np.clip(1 - (q - 24) / 9.0, 0, 1) ** 1.6 + neck)
            w = body * np.clip((L - q) / 30.0, 0, 1) ** 0.5 * (1 - u) ** 0.55; on = (q >= 0) & (q <= L) & (grain > 1.5 * (u - 0.5))
            for col, share in ((WINE, 1.12), (CRIM, 1.0), (RED, 0.82), (PALE, 0.60), (SILVER, 0.5), (WHITE, 0.38)): f.put(on & (np.abs(f.y - cy) <= share * w) & (w > 0.4), col)
            f.put(on & (q > 9) & (q < 25) & (np.abs(f.y - cy) < 0.95) & (w > 4), CRIM)   # the slit of the nib
        splinter(f, t, bits, (WHITE, HOT, RED, CRIM), 40.0)
        if 0.02 < t < 0.13: f.cross(cx - 7, cy, 21 * (1 - (t - 0.02) / 0.13), WHITE)
        out.append(f)
    return out, (cx, cy)


def nib_burst():
    """What the nib drives out of the enemy's back: a fan of crimson thrown the way of the thrust, drops after it. Drawn behind the enemy."""
    rng = np.random.default_rng(37); W, H, cx, cy = 116, 100, 18.0, 44.0; out = []
    fan = [(a + rng.uniform(-3, 3), l, w, rng.uniform(0.0, 0.03), rng.uniform(0.24, 0.36)) for a, l, w in ((-27, 40, 8), (-15, 56, 10), (-5, 74, 13), (5, 66, 12), (15, 54, 10), (27, 38, 8))]
    drops = [(rng.uniform(-42, 30), rng.uniform(90, 260), rng.uniform(0.3, 0.55)) for _ in range(34)]
    for i in range(38):
        t = i / 60; f = Frame(W, H)
        for scale, col in ((1.0, WINE), (0.78, CRIM), (0.5, RED), (0.2, HOT)):
            for a, l, w, born, life in fan:
                k = (t - born) / life
                if 0 <= k < 1:
                    e = 1 - (1 - k) ** 3; q = math.radians(a); r0, r1 = l * max(0.0, k - 0.25) * 1.1, l * e
                    if r1 > r0 + 1: f.line(cx + math.cos(q) * r0, cy + math.sin(q) * r0 + 14 * k * k, cx + math.cos(q) * r1, cy + math.sin(q) * r1 + 14 * k * k, w * 0.35 * scale * (1 - k), w * scale * (1 - k) ** 0.8, col); f.disc(cx + math.cos(q) * r1, cy + math.sin(q) * r1 + 14 * k * k, w * 0.5 * scale * (1 - k) ** 0.8, col)
        fly(f, cx + 6, cy, t - 0.01, drops, (HOT, RED, RED, CRIM, WINE), 230, 2.6); out.append(f)
    return out, (cx, cy)


def nib_scratch():
    """The wound it leaves: one short bright gash across, fading."""
    W, H, cx, cy = 44, 34, 22.0, 17.0; out = []
    for i in range(34):
        s = i / 34; f = Frame(W, H); a = 1 - (1 - min(1.0, s * 8 + 0.3)) ** 2; k = (1 - max(0.0, s - 0.4) / 0.6) ** 0.7; x0, y0 = cx - 11.0, cy + 9.0; x1, y1 = x0 + 23.0 * a, y0 - 18.0 * a; mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        for w, col in ((5.4, CRIM), (3.4, RED), (1.7, WHITE if s < 0.25 else HOT)): f.line(mx, my, x0, y0, w * k, 0.4, col); f.line(mx, my, x1, y1, w * k, 0.4, col)
        out.append(f)
    return out, (cx, cy)


def riposte_cut(gold=False):
    """Riposte Cut: one great level sweep of silver through the enemy, and in him the cut on the same curve, which splits along its length. gold: right after a parry, the light is gold.
    The origin is the enemy's middle at the height of the cut; she stands 45 cells before it."""
    rng = np.random.default_rng(43); W, H, cx, cy = 196, 92, 104.0, 46.0; out = []; grain = grain_of(rng, H, W)
    edge, rim, mid = ((EMBER, GOLD, (255, 226, 150)) if gold else (CRIM, RED, PALE))
    bits = [(0.08 + 0.10 * abs(k), cx + 30 + 48 * k, cy + rng.uniform(-16, 16), rng.uniform(60, 220), rng.uniform(-90, 90), rng.uniform(0.18, 0.40), rng.uniform(3.0, 8.0), rng.uniform(1.2, 2.4)) for k in rng.uniform(-0.9, 0.95, 34)]
    steel = [(a, v, l) for a, v, l in ((-24, 260, 0.26), (-9, 320, 0.28), (12, 300, 0.27), (30, 230, 0.24), (-48, 190, 0.22))]
    for i in range(38):
        t = i / 60; f = Frame(W, H); dx, dy = f.x - cx, f.y - cy
        k = max(0.0, (t - 0.085) / 0.20)   # the sweep: a great flat sickle, open toward her, its belly beyond the enemy
        if k < 1:
            head = -96 + 192 * min(1.0, (t + 0.020) / 0.036); tail = -96 + 176 * max(0.0, min(1.0, (t - 0.080) / 0.13)) ** 1.2
            if head - tail > 4: barbed(f, cx - 46, cy, tail, head, 58, 66, 21.0 * (1 - k) ** 0.8 + 0.5, 6.0 * (1 - k), ((edge, 1.06, 1.0), (rim, 0.95, 0.45), (PALE, 0.80, 0.0), (SILVER, 0.62, 0.0), (WHITE, 0.36, 0.0)), 21, 1.24, 0.40, grain > 1.3 * (k - 0.4), 8.0)
        u = max(0.0, (t - 0.12) / 0.22); R = np.hypot((f.x - cx + 46) / 1.24, dy / 0.40); th = np.degrees(np.arctan2(dy / 0.40, (f.x - cx + 46) / 1.24))
        lo, hi = -78.0, -78 + 156 * max(0.0, min(1.0, (t - 0.020) / 0.034))
        if hi > lo and u < 1:   # the cut it leaves in the enemy, on the sickle's own curve: it splits along its length, one half drawn in, one thrown out
            q = np.clip((th - lo) / (hi - lo), 0, 1); part = 9.0 * u ** 0.6; keep = (th >= lo) & (th <= hi) & (grain > 1.5 * (u - 0.45))
            for sgn in (-1, 1):
                v = R - 48.0 - sgn * part; on = keep & (v * sgn >= -0.8); w = 5.6 * np.sin(np.pi * q ** 0.9) ** 0.7 * (1 - u) ** 0.7
                for col, share in ((edge, 1.25), (rim, 0.92), (WHITE, 0.55)): f.put(on & (np.abs(v) <= share * w) & (w > 0.35), col)
        splinter(f, t, bits, (WHITE, mid if gold else HOT, rim, edge), 50.0); fly(f, cx, cy, t - 0.02, steel, (WHITE, WHITE, mid if gold else SILVER, edge), 40, 2.8)
        if 0.01 < t < 0.13: f.cross(cx, cy, (34 if gold else 22) * (1 - (t - 0.01) / 0.13), (255, 240, 190) if gold else WHITE)
        out.append(f)
    return out, (cx, cy)


def riposte_gold(): return riposte_cut(True)


def rip_arc():
    """The rising cut that lets the wave go: a sickle from the stones behind her, under and up in front, and the sparks her point strikes on the floor.
    The origin is the hub of the swing."""
    rng = np.random.default_rng(51); W, H, cx, cy = 150, 130, 62.0, 66.0; out = []; grain = grain_of(rng, H, W); fl = [(rng.uniform(-62, -8), rng.uniform(60, 190), rng.uniform(0.18, 0.40)) for _ in range(18)]
    for i in range(24):
        t = i / 60; f = Frame(W, H); head = 150 - 200 * min(1.0, (t + 0.006) / 0.052); tail = 150 - 196 * max(0.0, min(1.0, (t - 0.035) / 0.10)); u = max(0.0, (t - 0.06) / 0.14)
        if tail - head > 4 and u < 1: barbed(f, cx, cy, tail, head, 44, 50, 11.0 * (1 - u) ** 0.8 + 0.5, 6.0 * (1 - u), ((CRIM, 1.06, 1.0), (RED, 0.95, 0.45), (PALE, 0.74, 0.0), (SILVER, 0.55, 0.0), (WHITE, 0.32, 0.0)), 33, 1.05, 0.94, grain > 1.3 * (u - 0.4), 8.0)
        fly(f, cx + 2, cy + 44, t - 0.012, fl, (WHITE, GOLD, GOLD, EMBER), 200, 1.8, cy + 45); out.append(f)
    return out, (cx, cy)


WAVE_FLY = 0.17   # seconds from the sword to the enemy


def scarlet_wave():
    """The wave itself: a standing sickle of crimson with a silver core that swells as it flies, two torn echoes behind it, embers streaming off its
    back and dust ripped from the stones under it. It goes through the enemy and flies to pieces behind him. The origin is the enemy's middle."""
    rng = np.random.default_rng(53); W, H, cx, cy = 210, 150, 130.0, 84.0; out = []; grain = grain_of(rng, H, W); X0, gy = cx - 78, cy + 45.0; floor = Frame(W, H).y < gy + 2
    where = lambda t: X0 + (cx - X0) * (max(0.0, t) / WAVE_FLY) ** 1.15
    emb = [(rng.uniform(0.0, 0.26), rng.uniform(-42, 30), -rng.uniform(20, 110), rng.uniform(-50, 10), rng.uniform(0.18, 0.42), rng.uniform(1.5, 3.4)) for _ in range(110)]
    dust = [(rng.uniform(0.0, 0.24), rng.uniform(8, 34), rng.uniform(0.7, 2.2), rng.uniform(0.22, 0.42)) for _ in range(30)]
    burst = [(rng.uniform(-60, 60), rng.uniform(140, 420), rng.uniform(0.20, 0.44)) for _ in range(44)]
    def sickle(f, x, size, fat, cols, keep): crescent(f, x - 27 * size, cy, -74, 74, 40 * size, 40 * size, fat, cols, 0.68, 0.98, -7.0, floor if keep is None else floor & keep)
    for i in range(44):
        t = i / 60; f = Frame(W, H); x = where(min(t, 0.27)); size = 0.80 + 0.82 * min(1.0, t / 0.12); u = max(0.0, (t - 0.215) / 0.12)
        for b, up, r, life in dust:
            k = (t - b) / life
            if 0 <= k < 1: f.disc(where(b) - 12 - 16 * k, gy - up * k, r * (1 - k) + 0.4, (150, 144, 146) if k < 0.3 else (112, 108, 114) if k < 0.65 else (84, 82, 92))
        for b, y, vx, vy, life, l in emb:
            k = (t - b) / life
            if 0 <= k < 1:
                px = where(b) - 16 + 13 * math.cos(y / 34 * 1.3) + vx * k * life * 2; py = cy + y * size + vy * k * life; f.line(px, py, px + l * (1 - 0.5 * k), py - vy * 0.02, 2.0 * (1 - k), 0.4, (HOT, RED, CRIM, WINE)[min(3, int(k * 4))])
        if u < 1:
            for back, al, cut in ((38, 0.95, 0.45), (21, 1.45, 0.16)):
                if t > 0.03: sickle(f, x - back * min(1.0, t / 0.09), size * (0.98 - back * 0.004), 11.0 * al * (1 - u), ((WINE, 1.0, 0.0), (CRIM, 0.6, 0.0)), grain > cut + 0.6 * u)
            sickle(f, x, size, (31.0 + 2 * (i % 2)) * (1 - 0.8 * u), ((WINE, 1.16, 0.0), (CRIM, 1.0, 0.0), (RED, 0.78, 0.04), (PALE, 0.50, 0.12), (SILVER, 0.40, 0.14), (WHITE, 0.24, 0.17)), grain > 1.5 * (u - 0.35))
        s = t - 0.16
        if 0 < s < 0.13: f.cross(cx, cy, 46 * (1 - s / 0.13), WHITE)
        if 0 <= s < 0.24:
            q = s / 0.24; e = 1 - (1 - q) ** 3; g = 1.5 * (q - 0.35); w = 10.0 * (1 - q) ** 0.7
            hoop(f, cx, cy, 12 + 48 * e, 0.36, w + 1.8, CRIM, grain, g); hoop(f, cx, cy, 12 + 48 * e, 0.36, w, RED if q > 0.25 else SILVER, grain, g)
        fly(f, cx, cy, s, burst, (WHITE, HOT, RED, RED, CRIM), 90, 3.0); out.append(f)
    return out, (cx, cy)


def chip(f, x, y, r, turn, col):
    """A splinter of stone: a crooked four-sided flake with a dark edge and a lit side."""
    c, n = math.cos(turn), math.sin(turn); u, v = (f.x - x) * c + (f.y - y) * n, -(f.x - x) * n + (f.y - y) * c; d = np.maximum(np.abs(u) * 0.75 + np.abs(v) * 0.35, np.abs(v) * 1.25 - u * 0.25)
    f.put(d <= r + 0.7, (22, 20, 28)); f.put(d <= r - 0.1, tuple(int(q * 0.66) for q in col)); f.put((d <= r - 0.1) & (f.y < y), col)


def wave_furrow():
    """What the wave ploughs into the floor: a jagged glowing crack that runs with it to beyond the enemy, slabs and grit thrown up along it, then it
    cools. The origin is on the floor under the enemy."""
    rng = np.random.default_rng(57); W, H, cx, gy = 200, 60, 124.0, 46.0; out = []; X0 = cx - 78; n = 27
    where = lambda t: X0 + (cx - X0) * (max(0.0, t) / WAVE_FLY) ** 1.15; when = lambda x: WAVE_FLY * ((x - X0) / (cx - X0)) ** (1 / 1.15) if x > X0 else 0.0
    xs = [X0 + 112 * k / (n - 1) for k in range(n)]; ys = [gy + 3 + rng.uniform(-1.8, 1.8) for _ in xs]; twigs = [(rng.integers(1, n - 1), rng.uniform(-9, 9), rng.choice((-1, 1)) * rng.uniform(2.5, 5)) for _ in range(15)]
    rock = [(x, rng.uniform(-46, 40), rng.uniform(70, 190), rng.uniform(1.3, 3.6), rng.uniform(0.34, 0.62)) for x in (X0 + 108 * rng.random(34))]; spark = [(x, rng.uniform(-30, 30), rng.uniform(40, 130), rng.uniform(0.25, 0.6)) for x in (X0 + 108 * rng.random(34))]
    for i in range(62):
        t = i / 60; f = Frame(W, H)
        for w, cols in ((6.2, (CRIM, CRIM, WINE)), (3.6, (HOT, RED, CRIM)), (1.5, (WHITE, HOT, RED))):
            for a in range(n - 1):
                q = (t - when(xs[a])) / 0.72
                if 0 <= q < 1: k = (1 - q) ** 0.8 * min(1.0, a / 3 + 0.3, (n - a) / 5); f.line(xs[a], ys[a], xs[a + 1] + 0.6, ys[a + 1], w * k, w * k, cols[min(2, int(q * 3))])
            for a, dx, dy in twigs:
                q = (t - when(xs[a]) - 0.02) / 0.55
                if 0 <= q < 1: f.line(xs[a], ys[a], xs[a] + dx, ys[a] + dy, w * 0.6 * (1 - q), 0.3, cols[min(2, int(q * 3))])
        for x, vx, up, r, life in rock:
            s = t - when(x); q = s / life
            if 0 <= q < 1: py = min(gy + 5, gy - up * s + 330 * s * s); chip(f, x + vx * s, py, r * (1 - 0.35 * q), x * 7 + vx * s * 0.12, (150, 143, 150) if r < 2.2 else (112, 107, 118))
        for x, vx, up, life in spark:
            s = t - when(x); q = s / life
            if 0 <= q < 1: py = gy - up * s + 60 * s * s; f.line(x + vx * s, py, x + vx * s, py + 3.5 * (1 - q), 1.6 * (1 - q) + 0.4, 0.4, (HOT, RED, CRIM, WINE)[min(3, int(q * 4))])
        out.append(f)
    return out, (cx, gy)


def wave_charge():
    """Before the cut: crimson light is drawn out of the air onto the low blade. The origin is the middle of the blade."""
    rng = np.random.default_rng(59); W, H, cx, cy = 96, 84, 48.0, 42.0; out = []; ang = math.radians(152.0); ux, uy = math.cos(ang), math.sin(ang)
    P = [(rng.uniform(0, 0.07), rng.uniform(0, 6.283), rng.uniform(22, 44), rng.uniform(-18, 18), rng.uniform(0.07, 0.13)) for _ in range(34)]
    for i in range(10):
        t = i / 60; f = Frame(W, H); g = min(1.0, t / 0.11)
        for w, col in ((8 * g, WINE), (5.5 * g, CRIM), (3.2 * g, RED), (1.2 * g, HOT)): f.line(cx - ux * 4, cy - uy * 4, cx + ux * 21, cy + uy * 21, w, w * 0.3, col); f.line(cx - ux * 4, cy - uy * 4, cx - ux * 19, cy - uy * 19, w, w * 0.3, col)
        for born, a, r, at, life in P:
            q = (t - born) / life
            if 0 <= q < 1:
                bx, by = cx + ux * at, cy + uy * at; d0, d1 = r * (1 - q ** 1.6), r * (1 - max(0.0, q - 0.22) ** 1.6); f.line(bx + math.cos(a) * d0, by + math.sin(a) * d0, bx + math.cos(a) * d1, by + math.sin(a) * d1, 1.9, 0.4, HOT if q > 0.7 else RED if q > 0.35 else CRIM)
        out.append(f)
    return out, (cx, cy)


def bow(f, p0, p1, sag, lo, hi, fat, spike, cols, seed, keep=None):
    """A bent cut from p0 to p1 (sag = how far its middle bulges, to the left of the way), shown from share lo to hi of its length."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy); r = (L * L / 4 + sag * sag) / (2 * abs(sag)); sg = 1 if sag > 0 else -1; nx, ny = dy / L * sg, -dx / L * sg
    hx, hy = (p0[0] + p1[0]) / 2 - nx * (r - abs(sag)), (p0[1] + p1[1]) / 2 - ny * (r - abs(sag)); a0 = math.degrees(math.atan2(p0[1] - hy, p0[0] - hx)); a1 = a0 + (math.degrees(math.atan2(p1[1] - hy, p1[0] - hx)) - a0 + 180) % 360 - 180
    if hi - lo > 0.04: barbed(f, hx, hy, a0 + (a1 - a0) * lo, a0 + (a1 - a0) * hi, r, r, fat, spike, cols, seed, 1.0, 1.0, keep, 200.0 / r)


def tendon_cut(second=False):
    """Tendon Slice, one arm of the V each: the graze runs from the stones up past the enemy's shins, the chop comes down from high in front
    of her to the same point. Bright red, bent, thorned; steel and grit fly where they meet the floor. The origin is that point."""
    rng = np.random.default_rng(67 + second); W, H, cx, cy = 200, 128, 100.0, 104.0; out = []; grain = grain_of(rng, H, W); red = (255, 74, 62)
    path = ((cx - 38, cy - 99), (cx + 1, cy + 3), 9.0) if second else ((cx - 15, cy + 3), (cx + 48, cy - 99), -13.0)
    cone, big = ((-175, -100), 1.25) if second else ((-80, -5), 1.0)
    steel = sparks(rng, int(16 * big), cone, (110, 330 * big), (0.14, 0.34)); drops = sparks(rng, int(20 * big), cone, (50, 210 * big), (0.24, 0.5))
    rock = [(rng.uniform(-90, 90), rng.uniform(60, 190), rng.uniform(1.2, 3.0), rng.uniform(0.3, 0.55), rng.uniform(-8, 20)) for _ in range(12)]
    for i in range(46):
        t = i / 60; f = Frame(W, H); hi = min(1.0, (t + 0.010) / 0.040); stay = 0.05 if second else 0.29; lo = max(0.0, min(1.0, (t - 0.10 - stay) / 0.13)) ** 1.3; u = max(0.0, (t - 0.09 - stay) / 0.20)
        d = t - (0.035 if second else 0.0); k = d / 0.24   # d: since the edge met the floor (the chop first has to come down)
        if 0 <= k < 1:   # the shock along the floor, seen nearly flat
            e = 1 - (1 - k) ** 3; q = np.hypot(f.x - cx - 6, (f.y - cy - 1) / 0.22); w = 4.0 * big * (1 - k)
            f.put((np.abs(q - 8 - 62 * big * e) <= w) & (grain > 1.4 * (k - 0.3)), CRIM); f.put((np.abs(q - 8 - 62 * big * e) <= w * 0.5) & (grain > 1.4 * (k - 0.3)), red if k < 0.5 else RED)
        if u < 1:
            fat = 9.0 * big * (1 - u) ** 0.8 + 0.4
            bow(f, *path, lo, hi, fat, 2.6 * (1 - u), ((CRIM, 1.10, 1.0), (red, 0.80, 0.0), (WHITE, 0.46, 0.0)), 71 + second, grain > 1.4 * (u - 0.45))
        for vx, up, r, life, dx in rock:
            q = d / life
            if 0 <= q < 1: chip(f, cx + dx + vx * d, min(cy + 3, cy - up * d + 330 * d * d), r * (1 - 0.35 * q), vx * t * 0.12 + r * 9, (150, 143, 150) if r < 2 else (112, 107, 118))
        fly(f, cx + 4, cy - 8, d - 0.01, drops, (red, RED, CRIM, WINE), 220, 2.2); fly(f, cx + 4, cy - 6, d, steel, (WHITE, GOLD, GOLD, EMBER), 170, 2.0)
        if 0 <= d < 0.10: f.cross(cx, cy - 10, 17 * big * (1 - d / 0.10), WHITE)
        out.append(f)
    return out, (cx, cy)


def tendon_hook(): return tendon_cut(True)


def tendon_crack(tones=((CRIM, CRIM, WINE), (HOT, RED, CRIM), (WHITE, HOT, RED)), seed=73, far=1.0):
    """The floor gives under the V: glowing cracks run out from its point over the stones and cool. Drawn flat; the origin is the point."""
    rng = np.random.default_rng(seed); W, H, cx, cy = int(190 * far), int(56 * far), int(95 * far), int(28 * far); out = []; arms = []
    for k in range(9):
        a = 6.283 * k / 9 + rng.uniform(-0.25, 0.25); pts = [(0.0, 0.0)]; r = 0.0
        for _ in range(7): r += rng.uniform(8, 14) * far; b = a + rng.uniform(-0.28, 0.28); pts.append((math.cos(b) * r, math.sin(b) * r * 0.27))
        arms.append((pts, rng.uniform(0.75, 1.0), [(j, a + rng.choice((-1, 1)) * rng.uniform(0.6, 1.1), rng.uniform(7, 15)) for j in (2, 4)]))
    for i in range(50):
        t = i / 60; f = Frame(W, H); go = 7 * (1 - (1 - min(1.0, (t + 0.02) / 0.11)) ** 2); k = max(0.0, 1 - max(0.0, t - 0.12) / 0.68) ** 0.7
        for w, cols in zip((3.8, 2.2, 1.0), tones):
            c = cols[0 if t < 0.16 else 1 if t < 0.42 else 2]
            for pts, l, side in arms:
                for j in range(7):
                    if j < go * l: m = min(1.0, go * l - j); (x0, y0), (x1, y1) = pts[j], pts[j + 1]; q = w * k * (1 - j / 8.5); f.line(cx + x0, cy + y0, cx + x0 + (x1 - x0) * m, cy + y0 + (y1 - y0) * m, q, q * 0.85, c)
                for j, a, r in side:
                    if go * l > j + 0.5: x0, y0 = pts[j]; f.line(cx + x0, cy + y0, cx + x0 + math.cos(a) * r, cy + y0 + math.sin(a) * r * 0.27, w * 0.6 * k, 0.3, c)
        out.append(f)
    return out, (cx, cy)


def fang_down(second=False):
    """Twin Fang, one stroke of the X each: steel white with a dark crimson twin trailing it, long and thin. The first waits for the second; where they
    cross gold bursts, then both tear open from the crossing outward. The origin is the crossing, on the enemy's chest."""
    rng = np.random.default_rng(83 + second); W, H, cx, cy = 176, 150, 88.0, 75.0; out = []; grain = grain_of(rng, H, W); steel, lilac = (222, 222, 236), (150, 146, 170)
    P = ((cx - 62, cy + 58), (cx + 40, cy - 62), -11.0) if second else ((cx - 60, cy - 62), (cx + 38, cy + 58), 11.0)
    stay = 0.07 if second else 0.275; run = 0.04; cone = (-75, -15) if second else (20, 80)
    drops = sparks(rng, 26 if second else 14, cone, (90, 330), (0.2, 0.46)); hot = sparks(rng, 34 if second else 10, (0, 360) if second else cone, (110, 360), (0.14, 0.36))
    for i in range(44):
        t = i / 60; f = Frame(W, H); hi = min(1.0, (t + 0.010) / run); d = t - run * 0.5; u = max(0.0, (t - stay - 0.05) / 0.20)
        k = d / 0.26
        if 0 <= k < 1:
            e = 1 - (1 - k) ** 3; w = (6.5 if second else 4.0) * (1 - k); hoop(f, cx, cy, 8 + (62 if second else 36) * e, 0.62, w, GOLD if second and k < 0.45 else RED if k < 0.6 else CRIM, grain, 1.4 * (k - 0.3))
        if u < 1:
            thin = (1 - u) ** 0.8; gap = 1.5 * u; keep = grain > 1.4 * (u - 0.45); (a, b), (c, e2), sag = P; nx, ny = (0.72, 0.72) if second else (-0.72, 0.72)
            for lo, up in (((0.0, hi),) if u <= 0 else ((0.0, 0.5 - 0.42 * u), (0.5 + 0.42 * u, 1.0))):   # it opens at the crossing
                bow(f, (a + nx * 6.5, b + ny * 6.5), (c + nx * 6.5, e2 + ny * 6.5), sag, lo, up, 5.0 * thin + 0.3, 1.8 * thin, ((WINE, 1.10, 1.0), (CRIM, 0.80, 0.0), (RED, 0.36, 0.0)), 85 + second, keep)
                bow(f, (a, b), (c, e2), sag, lo, up, 8.0 * thin + 0.4, 1.4 * thin, ((CRIM, 1.12, 1.0), (lilac, 0.86, 0.0), (steel, 0.66, 0.0), (WHITE, 0.40, 0.0)), 87 + second, keep)
        fly(f, cx, cy, d, drops, (HOT, RED, CRIM, WINE), 240, 2.2); fly(f, cx, cy, d, hot, (WHITE, GOLD, GOLD, EMBER), 150, 2.1)
        if 0 <= d < 0.13:
            z = 1 - d / 0.13; f.cross(cx, cy, (40 if second else 16) * z, GOLD if second else WHITE)
            if second: f.cross(cx, cy, 27 * z, WHITE)
        out.append(f)
    return out, (cx, cy)


def fang_up(): return fang_down(True)


AMBER, STRAW = (150, 74, 26), (255, 226, 140)


def iron_charge():
    """Iron Breaker, the air round the blade while it heats: small flames licking up off the edge behind the climbing light, embers curling in to the hilt.
    Drawn behind her, so the sword itself stays in sight. The origin is the hilt."""
    rng = np.random.default_rng(91); W, H, cx, cy = 100, 104, 50.0, 78.0; out = []; L = 42.0
    lick = []
    for _ in range(64):
        s = rng.uniform(1, L); lick.append((s, 0.02 + s / L * 0.15 + rng.uniform(0, 0.13), rng.choice((-1, 1)), rng.uniform(4, 10), rng.uniform(0.09, 0.17), rng.uniform(0, 6.283)))
    P = [(rng.uniform(0, 0.16), rng.uniform(0.3, 2.84), rng.uniform(24, 44), rng.uniform(0.12, 0.2), rng.choice((-1, 1))) for _ in range(30)]
    for i in range(17):
        t = i / 60; f = Frame(W, H); a = math.radians(-98 - 6 * min(1.0, t / 0.22)); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
        for w, col in ((4.2, AMBER), (3.0, EMBER)):   # a thin rim of heat along what is lit
            e = L * min(1.0, (t + 0.02) / 0.17); f.line(cx, cy, cx + ux * e, cy + uy * e, w, w * 0.6, col)
        for s, born, sd, tall, life, ph in lick:
            q = (t - born) / life
            if 0 <= q < 1:
                bx, by = cx + ux * s + nx * sd * 1.6, cy + uy * s + ny * sd * 1.6; up = tall * (0.5 + q); sway = math.sin(ph + q * 5) * 1.6
                for w, col in ((2.6, AMBER if q > 0.5 else EMBER), (1.5, EMBER if q > 0.6 else GOLD)): f.line(bx + sd * q * 1.4, by - q * 5, bx + sd * 1.6 + sway, by - q * 5 - up * (1 if col != GOLD else 0.7), w * (1 - q) + 0.3, 0.2, col)
        for born, b, r, life, turn in P:
            q = (t - born) / life
            if 0 <= q < 1: g = b + turn * q * 1.5; d = r * (1 - q ** 1.5); f.disc(cx + math.cos(g) * d, cy - 8 + math.sin(g) * d * 0.9, 0.95 if q < 0.7 else 0.7, AMBER if q < 0.3 else EMBER if q < 0.65 else GOLD)
        out.append(f)
    return out, (cx, cy)


def iron_lift():
    """The weight of it on the floor round her feet: grit and small stones come loose and hang, a low ring of dust. The origin is the floor under her."""
    rng = np.random.default_rng(92); W, H, cx, gy = 110, 40, 55.0, 34.0; out = []
    P = [(rng.uniform(-46, 46), rng.uniform(0, 0.10), rng.uniform(26, 70), rng.uniform(0.7, 1.9), rng.uniform(0, 6)) for _ in range(20)]; D = [(rng.choice((-1, 1)), rng.uniform(4, 20), rng.uniform(24, 46), rng.uniform(0, 0.12), rng.uniform(0.8, 1.7)) for _ in range(22)]
    for i in range(24):
        t = i / 60; f = Frame(W, H)
        for sd, x, v, born, r in D:
            q = (t - born) / 0.24
            if 0 <= q < 1: f.disc(cx + sd * (x + v * q), gy + 1 - 3 * q, r * (1 - q) + 0.4, (150, 144, 146) if q < 0.4 else (100, 97, 106))
        for x, born, v, r, turn in P:
            s = t - born
            if s >= 0: y = gy - v * s if s < 0.2 else gy - v * 0.2 + 300 * (s - 0.2) ** 2; 
            if s >= 0 and y <= gy + 0.5: chip(f, cx + x, y, r, turn + s * 3, (150, 143, 150))
        out.append(f)
    return out, (cx, gy)


def size_of(S):
    """A surface's height and width in units."""
    return S.shape[0] * fxkit.Z, S.shape[1] * fxkit.Z


def swept(clip, a, b, stop, times, room=8, blade=None, wide=lambda u: 0.04 + 0.39 * u ** 1.25):
    """The surface a sword sweeps in a clip between the times a and b, taken from the rig itself, on her own ground: for every cell when the edge passed (s) and how
    far in from the point it lies (v, 0 = the point's path, 1 = the inner rim). wide = the ribbon's share of the blade, from the start (0) to the end (1)."""
    sys.path.insert(0, str(Path(__file__).parents[1] / "rig" / "tools"))
    import valeria_anims as A
    from valeria_pose import solve
    blade = blade or A.LONG; k = 1.0; pts = []; n = 900; fn = A.CLIPS[clip][2]
    for i in range(n + 1):
        t = a + (b - a) * i / n; p = fn(t); x, y, r = solve({q: (v[0] * A.GROWN, v[1] * A.GROWN, *v[2:]) if isinstance(v, tuple) else v for q, v in p.items()}).w["blade"]
        go = A.road(t, *times) * (560.0 - stop) / 4.254; pts.append((t, (x - 37 + go) * k, (y - 78) * k, r - 49.9))
    pts = np.array(pts); pts[:, 3] = np.degrees(np.unwrap(np.radians(pts[:, 3])))
    for c in (1, 2, 3): m = np.pad(pts[:, c], 45, mode="edge"); pts[:, c] = np.convolve(m, np.hanning(93)[1:-1] / np.hanning(93).sum(), "valid")   # one flowing line, also where the hands change over
    full = [pts[0]]
    for p, q in zip(pts, pts[1:]):
        m = int(max(abs(q[1] - p[1]), abs(q[2] - p[2]), abs(q[3] - p[3]) * 0.7) * 3) + 1; full += [p + (q - p) * (e + 1) / m for e in range(m)]
    pts = [(t, x, y, math.cos(math.radians(r)) * k, math.sin(math.radians(r)) * k) for t, x, y, r in full]
    tx = [q[1] + q[3] * blade for q in pts]; ty = [q[2] + q[4] * blade for q in pts]
    x0, y0 = min(tx + [q[1] for q in pts]) - room, min(ty) - room; W, H = int(max(tx) - x0 + room), int(max(max(ty), 0) - y0 + room); S = np.full((cells(H), cells(W)), 9.0); V = np.zeros(S.shape)
    for (t, x, y, c, d), px, py in zip(pts, tx, ty):
        w = wide((t - a) / (b - a)) * blade
        for j in range(int(w * 2.5) + 2):
            m = min(w, j / 2.5); cx, cy = int((px - c * m - x0) / fxkit.Z), int((py - d * m - y0) / fxkit.Z)
            if 0 <= cx < S.shape[1] and 0 <= cy < S.shape[0]: S[cy, cx] = t - a; V[cy, cx] = m / w
    return S, V, (-x0, -y0)


def iron_trail():
    """Iron Breaker's stroke: it starts only when the sword starts to fall, over her head, and comes round and down to the stones with it, thin at its
    beginning and broad at the end. It stands whole until the blow has landed, then burns away from its beginning. The origin is her ground at home."""
    a, b = 0.446, 0.514; S, V, o = swept("iron_breaker", a, b, 234.0, (0.33, 0.45, 0.82, 1.04), wide=lambda u: 0.03 + 0.40 * u ** 0.8); L = b - a
    H, W = size_of(S); rng = np.random.default_rng(99); grain = grain_of(rng, H, W); out = []; tint = (WHITE, STRAW, GOLD, EMBER, AMBER)
    ember = [(rng.uniform(0.02, L), rng.uniform(0, 0.8), rng.uniform(-30, 10), rng.uniform(-50, 10), rng.uniform(0.18, 0.4)) for _ in range(46)]
    on = np.argwhere(S < 9)
    for i in range(28):
        t = i / 60; f = Frame(W, H); u = max(0.0, (t - L - 0.05) / 0.26); age = t - S; lit = (S <= t) & (grain > 1.5 * (u * 1.9 - 0.9 * S / L - 0.05)) & (V <= 1 - 0.55 * u)
        cold = np.clip((age / 0.21 + 2.2 * u).astype(int), 0, 2); band = np.select([V < 0.07, V < 0.20, V < 0.46, V < 0.74], [3, 1, 0, 1], 2); idx = np.minimum(4, band + cold)
        for k, col in enumerate(tint): f.put(lit & (idx == k), col)
        for born, v, vx, vy, life in ember:
            q = (t - born) / life
            if 0 <= q < 1:
                j = on[(np.abs(S[on[:, 0], on[:, 1]] - born) + np.abs(V[on[:, 0], on[:, 1]] - v) * 0.05).argmin()]; f.disc((j[1] + 0.5) * fxkit.Z + vx * (t - born), (j[0] + 0.5) * fxkit.Z + vy * (t - born) + 60 * (t - born) ** 2, 1.2 * (1 - q) + 0.4, (STRAW, GOLD, EMBER, AMBER)[min(3, int(q * 4))])
        out.append(f)
    return out, o


def iron_cut():
    """Iron Breaker's blow, where iron_trail comes down: a shock ring that snaps in two and drifts apart, ten long gold sparks, slabs thrown up.
    The origin is where the edge meets the floor."""
    rng = np.random.default_rng(93); W, H, cx, cy = 230, 176, 110.0, 146.0; out = []; grain = grain_of(rng, H, W); oy = cy - 42
    ray = [(math.radians(-172 + 164 * (k + 0.5) / 10 + rng.uniform(-5, 5)), rng.uniform(300, 430), rng.uniform(0.26, 0.40), rng.uniform(13, 20)) for k in range(10)]
    hot = sparks(rng, 34, (-175, -5), (90, 330), (0.18, 0.5)); rock = [(rng.uniform(-150, 150), rng.uniform(90, 270), rng.uniform(1.4, 4.0), rng.uniform(0.4, 0.75), rng.uniform(-14, 18)) for _ in range(26)]
    for i in range(54):
        t = i / 60; f = Frame(W, H); hi = min(1.0, (t + 0.010) / 0.045); d = t - 0.030; u = max(0.0, (t - 0.17) / 0.22); k = d / 0.42
        if 0 <= k < 1:   # the ring: whole, then two halves
            e = 1 - (1 - k) ** 3; r = 10 + 62 * e; w = 8.0 * (1 - k) ** 0.8; part = max(0.0, k - 0.22) * 46
            for sd in (-1, 1):
                q = np.hypot((f.x - cx - sd * part) / 0.66, f.y - oy); far = (f.x - cx) * sd - part - (part * 0.35 + 2.2 * np.sin(f.y * 1.9 + sd) * (part > 0)); half = far > 0; w2 = w * np.clip(0.25 + far / 14, 0.25, 1) if part > 0 else w
                on = half & (f.y < cy + 3) & (grain > 1.5 * (k - 0.45))
                f.put(on & (np.abs(q - r) <= w2), AMBER); f.put(on & (np.abs(q - r) <= w2 * 0.66), GOLD if k < 0.6 else EMBER)
                if k < 0.4: f.put(on & (np.abs(q - r) <= w2 * 0.28), WHITE)
        if 0 <= d < 0.30:   # flat along the stones
            m = d / 0.30; e = 1 - (1 - m) ** 3; q = np.hypot(f.x - cx, (f.y - cy - 1) / 0.2); w = 7.0 * (1 - m); f.put((np.abs(q - 8 - 92 * e) <= w) & (grain > 1.4 * (m - 0.3)), GOLD if m < 0.5 else EMBER)
        for vx, up, r, life, dx in rock:
            q = d / life
            if 0 <= q < 1: chip(f, cx + dx + vx * d, min(cy + 4, cy - up * d + 380 * d * d), r * (1 - 0.3 * q), vx * d * 0.10 + r * 9, (150, 143, 150) if r < 2.4 else (112, 107, 118))
        fly(f, cx, cy - 4, d, hot, (WHITE, GOLD, GOLD, EMBER), 260, 2.2)
        for a, v, life, ln in ray:
            q = d / life
            if 0 <= q < 1: r1 = 8 + v * d * (1 - 0.45 * q); r0 = max(4.0, r1 - ln * (1 - q * 0.6)); f.line(cx + math.cos(a) * r1, cy - 6 + math.sin(a) * r1, cx + math.cos(a) * r0, cy - 6 + math.sin(a) * r0, 3.4 * (1 - q) + 0.5, 0.4, WHITE if q < 0.3 else STRAW if q < 0.6 else GOLD)
        if 0 <= d < 0.34:   # the whole edge lies on the stones and burns its line into them
            m = 1 - d / 0.34
            for w, col in ((5.0, AMBER), (3.2, GOLD), (1.5, WHITE)): f.line(cx - 30, cy - 1.5, cx + 7, cy + 1.0, w * m, w * m * 0.6, col)
        if 0 <= d < 0.09: z = 1 - d / 0.09; f.cross(cx + 4, cy - 6, 22 * z, GOLD); f.cross(cx + 4, cy - 6, 14 * z, WHITE)
        out.append(f)
    return out, (cx, cy)


def iron_crack(): return tendon_crack(((AMBER, AMBER, (74, 40, 26)), (GOLD, EMBER, AMBER), (WHITE, STRAW, GOLD)), 97, 1.25)


def spatter(rng, n, cone=(-150, -30), speed=(110, 330), life=(0.30, 0.62)):
    """Drops that go up into the air and come down again."""
    return [(rng.uniform(*cone), rng.uniform(*speed), rng.uniform(*life), rng.uniform(0.9, 2.3), rng.uniform(-10, 10)) for _ in range(n)]


def rain(f, cx, cy, t, group, fall=620.0):
    for a, v, life, r, x in group:
        if 0 < t < life:
            q = math.radians(a); at = lambda s: (cx + x + math.cos(q) * v * s, cy + math.sin(q) * v * s + fall * s * s / 2); u = t / life; (x1, y1), (x0, y0) = at(t), at(max(0.0, t - 0.028))
            f.line(x1, y1, x0, y0, 2 * r * (1 - 0.5 * u) + 1.2, 0.8, WINE); f.line(x1, y1, x0, y0, 2 * r * (1 - 0.6 * u), 0.3, HOT if u < 0.07 else RED if u < 0.6 else CRIM)


def barrage_stab(PULL=0.185, seed=111, tones=((WINE, 1.25), (CRIM, 1.0), (RED, 0.72), (WHITE, 0.42)), gold=0):
    """Bleeding Barrage, first: the steel goes in at the chest and its force comes out behind the enemy as a short spear of light and blood. When she tears the
    sword out, the blood comes after it, toward her. The origin is the enemy's chest at the sword's height."""
    rng = np.random.default_rng(seed); W, H, cx, cy = 160, 100, 76.0, 52.0; out = []; grain = grain_of(rng, H, W)
    back = spatter(rng, 22, (-50, 14), (150, 360), (0.22, 0.46)); after = spatter(rng, 11, (-150, -100), (90, 210), (0.20, 0.36))
    bits = [(0.0, cx + rng.uniform(8, 18), cy + rng.uniform(-3, 3), rng.uniform(140, 340), rng.uniform(-60, 60), rng.uniform(0.12, 0.26), rng.uniform(4.0, 10.0), rng.uniform(1.0, 2.2)) for _ in range(18)]
    rays = sparks(rng, gold, (-46, 40), (180, 460), (0.10, 0.24))
    for i in range(44):
        t = i / 60; f = Frame(W, H); head = -34 + 88 * min(1.0, (t + 0.014) / 0.030); tail = -34 + 88 * max(0.0, min(1.0, (t - 0.030) / 0.10)) ** 1.2
        for x, born, r, life, fat in ((-8, 0.004, 30, 0.20, 7.0), (18, 0.022, 17, 0.17, 4.6)):   # where it goes in, and where it comes out
            k = (t - born) / life
            if 0 <= k < 1: e = 1 - (1 - k) ** 3; w = fat * (1 - k); hoop(f, cx + x, cy, 4 + r * e, 0.27, w + 1.4, CRIM, grain, 1.5 * (k - 0.35)); hoop(f, cx + x, cy, 4 + r * e, 0.27, w * 0.6, WHITE if k < 0.3 else HOT, grain, 1.5 * (k - 0.35))
        if head - tail > 3:
            q = (f.x - cx - tail) / (head - tail); on = (q >= 0) & (q <= 1); w = 7.4 * np.clip(q, 0, 1) ** 0.6 * np.clip((1 - q) * 3.2, 0, 1) ** 0.9
            for col, share in tones: f.put(on & (np.abs(f.y - cy) <= share * w) & (w > 0.4), col)
        s = t - PULL   # torn out: a thin red thread drawn after the point, breaking into drops
        if 0 <= s < 0.15: k = s / 0.15; x1 = cx - 6 - 52 * min(1.0, s / 0.06); x0 = cx - 4 - 40 * k ** 1.5; f.line(x0, cy, x1, cy + 9 * min(1.0, s / 0.06), 4.6 * (1 - k), 0.6, WINE); f.line(x0, cy, x1, cy + 9 * min(1.0, s / 0.06), 2.8 * (1 - k), 0.4, RED)
        splinter(f, t, bits, (WHITE, HOT, RED, CRIM), 40.0); rain(f, cx + 12, cy, t - 0.015, back); rain(f, cx - 6, cy, s, after)
        if gold: fly(f, cx + 10, cy, t - 0.01, rays, (WHITE, STRAW, GOLD, EMBER), 60, 2.0)
        if t < 0.09: f.cross(cx - 8, cy, 18 * (1 - t / 0.09), WHITE)
        out.append(f)
    return out, (cx, cy)


def barrage_cut():
    """Bleeding Barrage, second: the level cut, drawn the way the sword goes: from her right hip, round in front of her and through the enemy to the far side. A flat
    ring seen from a little above, thin at the hip, broad where it bites. The origin is her own middle at the height of the hips; the enemy stands 56 cells on."""
    rng = np.random.default_rng(113); W, H, cx, cy = 190, 96, 62.0, 52.0; ex = cx + 56; out = []; grain = grain_of(rng, H, W); drops = spatter(rng, 40, (-75, 12), (150, 400), (0.26, 0.56))
    bits = [(0.035, ex + rng.uniform(4, 22), cy + rng.uniform(-6, 8), rng.uniform(140, 360), rng.uniform(-130, 20), rng.uniform(0.14, 0.32), rng.uniform(4.0, 10.0), rng.uniform(1.2, 2.4)) for _ in range(28)]
    for i in range(38):
        t = i / 60; f = Frame(W, H); a0, a1 = 158.0, -52.0; go = min(1.0, (t + 0.018) / 0.046); head = a0 + (a1 - a0) * go; tail = a0 + (a1 - a0) * max(0.0, min(1.0, (t - 0.06) / 0.17)) ** 1.1; k = max(0.0, (t - 0.10) / 0.16)
        e = (t - 0.03) / 0.22
        if 0 <= e < 1: z = 1 - (1 - e) ** 3; w = 6.0 * (1 - e); hoop(f, ex, cy, 6 + 34 * z, 0.32, w + 1.4, CRIM, grain, 1.5 * (e - 0.35)); hoop(f, ex, cy, 6 + 34 * z, 0.32, w * 0.6, WHITE if e < 0.25 else HOT, grain, 1.5 * (e - 0.35))
        if k < 1 and tail - head > 4:
            x, y = f.x - cx, (f.y - cy) / 0.235; r = np.hypot(x, y); th = np.degrees(np.arctan2(y, x)); q = np.clip((a0 - th) / (a0 - a1), 0, 1); on = (th <= tail) & (th >= head) & (grain > 1.4 * (k - 0.35))
            grow = 73.0 + 5.0 * k; shape = np.clip(q * 1.25, 0, 1) ** 1.3 * np.clip((q * (a1 - a0) + a0 - head) / 16.0 if go < 1 else (1 - q) / 0.10, 0, 1) ** 0.7
            tall = np.maximum(0.235, np.abs(np.cos(np.radians(th))) ** 0.7)   # a cut keeps its thickness where the ring turns toward us
            d = (r - grow) * tall; w = 13.0 * shape * (1 - k) ** 0.75
            for col, share in ((WINE, 1.2), (CRIM, 1.0), (RED, 0.74), (HOT, 0.52), (WHITE, 0.36)): f.put(on & (d <= share * w * 0.35) & (d >= -share * w * 0.65) & (w > 0.4), col)
        splinter(f, t, bits, (WHITE, HOT, RED, CRIM), 60.0); rain(f, ex + 6, cy, t - 0.03, drops)
        if 0.012 < t < 0.11: f.cross(ex + 4, cy + 2, 22 * (1 - (t - 0.012) / 0.098), WHITE)
        out.append(f)
    return out, (cx, cy)


def barrage_wave():
    """Bleeding Barrage, third: the blade's own arc, from over her head down to the stones; when the sword stops, the arc goes on without it, through the enemy, and
    breaks up behind. The origin is her right shoulder (the middle of the swing); the enemy stands 50 cells on."""
    rng = np.random.default_rng(117); W, H, cx, cy = 206, 156, 46.0, 88.0; ex, ey = cx + 52, cy + 8.0; out = []; grain = grain_of(rng, H, W); drops = spatter(rng, 56, (-85, 25), (170, 470), (0.32, 0.70)); FREE = 0.045
    bits = [(FREE + 0.055 + 0.05 * abs(k), cx + 60 * math.cos(1.1 * k) + 46, cy + 60 * math.sin(1.1 * k), rng.uniform(140, 380), 110 * k + rng.uniform(-50, 50), rng.uniform(0.18, 0.40), rng.uniform(4.0, 11.0), rng.uniform(1.4, 2.8)) for k in rng.uniform(-1, 1, 46)]
    for i in range(50):
        t = i / 60; f = Frame(W, H); s = max(0.0, t - FREE); off = 54 * min(1.0, s / 0.16) ** 0.75; k = max(0.0, (s - 0.06) / 0.16); a0 = -98.0; head = a0 + 142 * min(1.0, (t + 0.012) / (FREE + 0.006)) ** 1.15; tail = a0 + 40 * min(1.0, s / 0.06)
        for born, r, life, fat in ((FREE, 54, 0.28, 8.5), (FREE + 0.03, 32, 0.22, 4.5)):
            e = (t - born) / life
            if 0 <= e < 1: z = 1 - (1 - e) ** 3; w = fat * (1 - e) ** 0.8; hoop(f, ex + 6 * z, ey, 8 + r * z, 0.34, w + 1.6, CRIM, grain, 1.5 * (e - 0.35)); hoop(f, ex + 6 * z, ey, 8 + r * z, 0.34, w * 0.6, WHITE if e < 0.25 else HOT if e < 0.5 else RED, grain, 1.5 * (e - 0.35))
        if k < 1:
            for lag, fat, cols in ((0.45, 9.0, ((WINE, 1.15, 0.5), (CRIM, 0.7, 0.0))), (1.0, 16.0, ((WINE, 1.20, 1.0), (CRIM, 1.05, 0.5), (RED, 0.80, 0.0), (HOT, 0.56, 0.0), (WHITE, 0.38, 0.0)))):
                if lag < 1 and s <= 0: continue
                barbed(f, cx + off * lag, cy, tail, head, 58, 61, fat * (1 - k) ** 0.75, 3.0 * (1 - k), cols, 118 + int(9 * lag), 1.0, 1.0, grain > 1.4 * (k - 0.35), 9.0)
        splinter(f, t, bits, (WHITE, HOT, RED, CRIM, WINE), 70.0); rain(f, ex + 4, ey, t - FREE, drops)
        if FREE - 0.005 < t < FREE + 0.11: z = 1 - (t - FREE + 0.005) / 0.115; f.cross(ex, ey, 32 * z, HOT); f.cross(ex, ey, 22 * z, WHITE)
        out.append(f)
    return out, (cx, cy)


def lance_gather():
    """Crimson Lance, while she draws it in: streaks of light pulled along the blade's own line into the steel, from ahead and behind, and a spark that grows at the point.
    Drawn behind her. The origin is the middle of the sword as it lies back at her hip."""
    rng = np.random.default_rng(121); W, H, cx, cy = 150, 84, 72.0, 42.0; out = []; tip = cx + 21
    P = [(rng.uniform(0, 0.24), rng.uniform(-0.9, 0.9) + (0 if rng.random() < 0.6 else math.pi), rng.uniform(34, 66), rng.uniform(0.12, 0.20), rng.uniform(-14, 18), rng.uniform(1.0, 2.4)) for _ in range(46)]
    for i in range(18):
        t = i / 60; f = Frame(W, H)
        for born, a, r, life, x, w in P:
            q = (t - born) / life
            if 0 <= q < 1:
                d0, d1 = r * (1 - q ** 1.7), r * (1 - max(0.0, q - 0.22) ** 1.7); col = WINE if q < 0.25 else CRIM if q < 0.5 else RED if q < 0.78 else HOT
                f.line(cx + x + math.cos(a) * d0, cy + math.sin(a) * d0 * 0.42, cx + x + math.cos(a) * d1, cy + math.sin(a) * d1 * 0.42, w * (0.4 + q), 0.3, col)
        g = max(0.0, (t - 0.10) / 0.24)
        if g > 0: z = 5 + 11 * min(1.0, g) + (2.0 if i % 4 < 2 else 0.0); f.cross(tip, cy, z, RED); f.cross(tip, cy, z * 0.68, HOT); f.disc(tip, cy, 1.0 + 2.2 * min(1.0, g), WHITE)
        out.append(f)
    return out, (cx, cy)


LANCE_T2 = 0.255


def lance_cast():
    """Crimson Lance: a long spear of silver light with dark crimson edges leaves the sword's point, runs through the enemy and stands there from her sword to behind his
    back, gold rays breaking off its head; then the whole shaft is drawn into the head. The origin is the enemy's middle at the sword's height; her point is 50 cells before it."""
    rng = np.random.default_rng(123); W, H, cx, cy = 196, 92, 90.0, 46.0; out = []; grain = grain_of(rng, H, W); X0, X1 = -52.0, 42.0
    wind = [(rng.uniform(-50, 30), rng.choice((-1, 1)) * rng.uniform(7, 20), rng.uniform(16, 40), rng.uniform(0.0, 0.06)) for _ in range(16)]; drops = spatter(rng, 22, (-60, 20), (150, 360), (0.22, 0.46))
    bits = [(0.02 + rng.uniform(0, 0.02), cx + rng.uniform(-8, 6), cy + rng.uniform(-5, 5), rng.uniform(-260, -90) if rng.random() < 0.5 else rng.uniform(140, 320), rng.uniform(-150, 150), rng.uniform(0.14, 0.32), rng.uniform(4.0, 9.0), rng.uniform(1.0, 2.2)) for _ in range(30)]
    for i in range(30):
        t = i / 60; f = Frame(W, H); go = min(1.0, (t + 0.014) / 0.034); head = X0 + (X1 - X0) * go + 2.2 * math.sin(t * 60) * (go >= 1); draw = max(0.0, min(1.0, (t - LANCE_T2 + 0.055) / 0.055)); tail = X0 + (X1 + 4 - X0) * draw ** 1.4
        for x, y, l, born in wind:
            k = (t - born) / 0.15
            if 0 <= k < 1: x0 = cx + x + 52 * k; f.line(x0, cy + y * (1 + 0.3 * k), x0 + l * (1 - k), cy + y * (1 + 0.3 * k), 0.3, 1.9 * (1 - k), HOT if y * y < 150 else CRIM)
        for x, born, r, life, fat in ((X0 + 2, 0.0, 17, 0.20, 5.2), (-10, 0.012, 34, 0.26, 8.0), (14, 0.026, 21, 0.20, 5.0)):
            k = (t - born) / life
            if 0 <= k < 1: e = 1 - (1 - k) ** 3; w = fat * (1 - k) ** 0.8; hoop(f, cx + x, cy, 4 + r * e, 0.28, w + 1.6, CRIM, grain, 1.5 * (k - 0.35)); hoop(f, cx + x, cy, 4 + r * e, 0.28, w * 0.6, WHITE if k < 0.25 else HOT if k < 0.5 else RED, grain, 1.5 * (k - 0.35))
        q = head + cx - f.x; L = max(1.0, head - tail)   # q = how far behind the point
        if head > tail:
            calm = min(1.0, max(0.0, (t - 0.05) / 0.12)); run = np.sin((f.x - cx) * 0.33 - t * 95) * (0.5 + 0.5 * calm)
            leaf = np.where(q < 10, 6.8 * np.clip(q / 10, 0, 1) ** 0.9, np.where(q < 26, 6.8 - 4.6 * np.clip((q - 10) / 16, 0, 1) ** 0.75, 2.4 + 0.5 * run - 0.5 * calm))
            w = np.maximum(0, leaf) * np.clip((L - q) / 12.0, 0, 1) ** 0.6; on = (q >= 0) & (q <= L); d = np.abs(f.y - cy)
            for col, share, add in ((WINE, 1.0, 1.4), (CRIM, 1.0, 0.7), (RED, 0.84, 0.0), (SILVER, 0.64, 0.0), (WHITE, 0.40, 0.0)): f.put(on & (d <= share * w + add * np.clip(q / 4, 0, 1) * np.clip((L - q) / 8, 0, 1)) & (w > 0.4), col)
            f.put(on & (q > 8) & (q < 19) & (d < 0.55), CRIM)   # the rib of the spearhead
            for y0 in (-1, 1): f.put(on & (q > 6) & (q < 25) & (np.abs(d - w) < 0.9) & ((f.y - cy) * y0 > 0), GOLD)
        if go >= 1 and t < LANCE_T2 + 0.02:   # gold rays off the head
            sw = 0.6 + 0.4 * abs(math.sin(t * 47)); hx = cx + head - 3
            for a, l in ((0, 24), (28, 17), (-28, 17), (58, 12), (-58, 12), (100, 9), (-100, 9)): b = math.radians(a + 5 * math.sin(t * 40 + a)); g = l * (sw if a % 56 else 1.3 - 0.5 * sw); f.line(hx + math.cos(b) * 5, cy + math.sin(b) * 5, hx + math.cos(b) * (5 + g), cy + math.sin(b) * (5 + g), 2.6, 0.3, GOLD); f.line(hx + math.cos(b) * 5, cy + math.sin(b) * 5, hx + math.cos(b) * (5 + g * 0.55), cy + math.sin(b) * (5 + g * 0.55), 1.4, 0.3, WHITE)
        splinter(f, t, bits, (WHITE, HOT, RED, CRIM), 40.0); rain(f, cx + 8, cy, t - 0.03, drops)
        if t < 0.11: f.cross(cx - 6, cy, 26 * (1 - t / 0.11), WHITE)
        out.append(f)
    return out, (cx, cy)


def lance_burst():
    """Crimson Lance, second: what the head has drawn in goes off right behind the enemy's back, so he stands dark before it. Drawn behind him. The origin is his middle."""
    rng = np.random.default_rng(127); W, H, cx, cy = 200, 160, 74.0, 82.0; bx = cx + 25; out = []; grain = grain_of(rng, H, W)
    rays = [(rng.uniform(0, 360), rng.uniform(34, 74), rng.uniform(3.0, 8.0), rng.uniform(0, 0.02), rng.uniform(0.16, 0.30)) for _ in range(30)]; drops = spatter(rng, 50, (-170, 0), (150, 430), (0.3, 0.68)); gold = sparks(rng, 44, (0, 360), (140, 420), (0.18, 0.46))
    puff = [(rng.uniform(0, 360), rng.uniform(16, 44), rng.uniform(2.0, 5.5), rng.uniform(0.0, 0.06), rng.uniform(0.28, 0.50)) for _ in range(30)]
    for i in range(48):
        t = i / 60; f = Frame(W, H)
        for a, d, r, born, life in puff:   # dark red smoke, the last to go
            k = (t - 0.05 - born) / life
            if 0 <= k < 1: b = math.radians(a); e = 1 - (1 - k) ** 2; f.disc(bx + math.cos(b) * d * e, cy + math.sin(b) * d * e * 0.9 - 12 * k * k, r * (1 - k) ** 0.8, WINE if k < 0.35 else (58, 14, 34))
        for scale, col in ((1.0, CRIM), (0.74, RED), (0.46, HOT), (0.24, WHITE)):
            for a, l, w, born, life in rays:
                k = (t - born) / life
                if 0 <= k < 1: b = math.radians(a); e = 1 - (1 - k) ** 3; r0, r1 = l * max(0.0, k - 0.2) * 1.15, l * e; r1 > r0 + 1 and f.line(bx + math.cos(b) * r0, cy + math.sin(b) * r0, bx + math.cos(b) * r1, cy + math.sin(b) * r1, w * scale * (1 - k), w * 0.25 * scale * (1 - k), col)
        for born, r, life, fat, c1, c2 in ((0.0, 66, 0.30, 10.0, CRIM, HOT), (0.035, 46, 0.26, 6.0, EMBER, GOLD)):
            k = (t - born) / life
            if 0 <= k < 1: e = 1 - (1 - k) ** 3; w = fat * (1 - k) ** 0.8; hoop(f, bx, cy, 8 + r * e, 0.86, w + 2, c1, grain, 1.5 * (k - 0.35)); hoop(f, bx, cy, 8 + r * e, 0.86, w * 0.6, WHITE if k < 0.2 else c2, grain, 1.5 * (k - 0.35))
        c = 1 - t / 0.13
        if c > 0: f.disc(bx, cy, 27 * c, HOT); f.disc(bx, cy, 21 * c, WHITE); f.cross(bx, cy, 38 * c, GOLD); f.cross(bx, cy, 27 * c, WHITE)
        rain(f, bx, cy, t - 0.01, drops); fly(f, bx, cy, t, gold, (WHITE, STRAW, GOLD, EMBER), 170, 2.4)
        out.append(f)
    return out, (cx, cy)


PITCH = (30, 10, 22)


def harvest_fell():
    """Blood Harvest, first: one wide arc from over her head to the stones, black at its back, red within, white only at the edge. It stays where the blade went and
    burns away from its beginning. The origin is her right shoulder, the middle of the swing; the enemy stands 43 cells on."""
    rng = np.random.default_rng(131); W, H, cx, cy = 150, 156, 40.0, 82.0; ex = cx + 44; out = []; grain = grain_of(rng, H, W); drops = spatter(rng, 40, (-80, 20), (150, 400), (0.28, 0.6))
    bits = [(0.05, ex + rng.uniform(-4, 6), cy + 10 + rng.uniform(-5, 5), 260 * math.cos(a) * rng.uniform(0.5, 1.2), 260 * math.sin(a) * rng.uniform(0.5, 1.2), rng.uniform(0.14, 0.30), rng.uniform(3.0, 7.0), rng.uniform(1.0, 2.0)) for a in rng.uniform(-1.1, 0.9, 20)]
    for i in range(38):
        t = i / 60; f = Frame(W, H); a0 = -112.0; head = a0 + 158 * min(1.0, (t + 0.012) / 0.052) ** 1.15; k = max(0.0, (t - 0.13) / 0.20); tail = a0 + 120 * k; e = (t - 0.045) / 0.26
        if 0 <= e < 1: z = 1 - (1 - e) ** 3; w = 8.0 * (1 - e) ** 0.8; hoop(f, ex, cy + 14, 8 + 46 * z, 0.34, w + 1.6, WINE, grain, 1.5 * (e - 0.35)); hoop(f, ex, cy + 14, 8 + 46 * z, 0.34, w * 0.6, HOT if e < 0.3 else RED, grain, 1.5 * (e - 0.35))
        if k < 1:
            r = np.hypot(f.x - cx, f.y - cy); th = np.degrees(np.arctan2(f.y - cy, f.x - cx)); q = np.clip((th - a0) / 158.0, 0, 1); on = (th >= tail) & (th <= head) & (grain > 1.4 * (k - 0.35))
            w = 15.0 * np.sin(np.pi * np.clip(q, 0, 1) ** 1.25) ** 0.7 * (1 - k) ** 0.7 * np.clip((head - th) / 10.0, 0.15, 1); d = 64.0 - r   # d = how far in from the edge
            for lo, hi, col in ((-0.8, 1.0, PITCH), (0.0, 0.94, WINE), (0.0, 0.60, CRIM), (0.0, 0.38, RED), (0.0, 0.22, HOT), (0.0, 0.13, WHITE)): f.put(on & (d >= lo) & (d <= hi * w) & (w > 0.5), col)
        splinter(f, t, bits, (WHITE, HOT, RED, CRIM, WINE), 90.0); rain(f, ex, cy + 8, t - 0.045, drops)
        if 0.04 < t < 0.14: f.cross(ex, cy + 10, 26 * (1 - (t - 0.04) / 0.10), WHITE)
        out.append(f)
    return out, (cx, cy)


def harvest_reap():
    """Blood Harvest, second: the hooked blade is hauled home: a sickle opens behind the enemy, hollow side to her, and is drawn through him to her side, the blood
    after it. The origin is the enemy's middle at the height of the waist."""
    rng = np.random.default_rng(133); W, H, cx, cy = 150, 96, 92.0, 50.0; out = []; grain = grain_of(rng, H, W); drops = spatter(rng, 26, (-205, -140), (150, 430), (0.24, 0.56))
    wind = [(rng.uniform(-16, 16), rng.uniform(20, 46), rng.uniform(0.0, 0.05), rng.uniform(-22, 10)) for _ in range(15)]
    for i in range(34):
        t = i / 60; f = Frame(W, H); go = min(1.0, max(0.0, (t - 0.014) / 0.075)); x = 16 - 62 * go ** 1.3; k = max(0.0, (t - 0.095) / 0.14); wide = min(1.0, (t + 0.02) / 0.03)
        for y, l, born, x0 in wind:
            q = (t - born) / 0.17
            if 0 <= q < 1: xx = cx + 18 + x0 - 74 * q ** 0.8; f.line(xx, cy + y * (1 - 0.35 * q), xx + l * (1 - q), cy + y * (1 - 0.2 * q), 0.3, 2.0 * (1 - q), HOT if abs(y) < 6 else CRIM)
        if k < 1:
            for lag, fat, cols in ((12, 6.0, ((WINE, 1.1, 0.0), (CRIM, 0.6, 0.0))), (0, 10.5, ((PITCH, 1.40, 0.0), (WINE, 1.15, 0.0), (CRIM, 0.92, 0.0), (RED, 0.68, 0.0), (HOT, 0.46, 0.0), (WHITE, 0.30, 0.0)))):
                if lag and not 0 < go < 1: continue
                barbed(f, cx + x + lag - 20, cy, -74 * wide, 74 * wide, 34, 34, fat * (1 - k) ** 0.8, 0.0, cols, 134, 1.0, 0.72, grain > 1.4 * (k - 0.35))
        rain(f, cx - 4, cy, t - 0.03, drops)
        if 0.01 < t < 0.11: f.cross(cx, cy, 24 * (1 - (t - 0.01) / 0.10), WHITE)
        out.append(f)
    return out, (cx, cy)


def harvest_motes():
    """What she has reaped: beads of red light leave the enemy, sway, and are drawn faster and faster to the middle of her raised sword, each with its thread; the steel
    flashes as they come in. The origin is her ground at home; the enemy stands 132 cells on."""
    rng = np.random.default_rng(137); W, H, ox, gy = 186, 112, 26.0, 104.0; out = []
    P = [(rng.uniform(0, 0.17), ox + 131 + rng.uniform(-16, 16), gy - 40 + rng.uniform(-26, 22), 4.0 + 26 * u, 58 + 27 * u, rng.uniform(0.26, 0.38), rng.uniform(-30, 26), rng.uniform(1.3, 2.7)) for u in rng.uniform(0.0, 1.0, 40)]
    for i in range(44):
        t = i / 60; f = Frame(W, H)
        for born, x0, y0, tx, ty, life, bend, r in P:
            q = (t - born) / life
            if 0 <= q < 1:
                def at(u): e = max(0.0, u) ** 2.1; return x0 + (ox + 12 + tx - x0) * e, y0 + (gy - ty - y0) * e + bend * math.sin(math.pi * e) - 5 * math.sin(math.pi * min(1.0, u * 2.5))
                pts = [at(q - 0.022 * j) for j in range(6)]
                for j, (p, n) in enumerate(zip(pts, pts[1:])): f.line(*p, *n, r * (1 - j / 6), r * (1 - (j + 1) / 6), CRIM)
                f.disc(*pts[0], r + 0.5, RED); f.disc(*pts[0], r * 0.55, WHITE if q > 0.6 else HOT)
            elif 1 <= q < 1.35: z = 1 - (q - 1) / 0.35; f.cross(ox + 12 + tx, gy - ty, 7 * z, HOT)
        out.append(f)
    return out, (ox, gy)


def guill_hang():
    """Guillotine Edge, the hang: small flames lick back along the burning sword and embers are pulled up after her from the floor. Drawn behind her. The origin is the hilt."""
    rng = np.random.default_rng(141); W, H, cx, cy = 120, 150, 60.0, 62.0; out = []; L = 42.0
    lick = [(rng.uniform(1, L), 0.03 + rng.uniform(0, 0.22), rng.choice((-1, 1)), rng.uniform(5, 12), rng.uniform(0.09, 0.17), rng.uniform(0, 6.283)) for _ in range(80)]
    P = [(rng.uniform(0, 0.2), rng.uniform(-34, 34), rng.uniform(50, 86), rng.uniform(0.14, 0.24), rng.uniform(0.8, 1.8)) for _ in range(30)]
    for i in range(12):
        t = i / 60; f = Frame(W, H); a = math.radians(-104 - 7 * min(1.0, t / 0.22)); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
        for s, born, sd, tall, life, ph in lick:
            q = (t - born * (0.4 + s / L)) / life
            if 0 <= q < 1:
                bx, by = cx + ux * s + nx * sd * 1.4, cy + uy * s + ny * sd * 1.4; up = tall * (0.5 + q); sway = math.sin(ph + q * 5) * 2.0 - 2.0 * q
                for w, col in ((3.0, CRIM), (2.0, RED if q < 0.6 else CRIM), (1.0, HOT if q < 0.5 else RED)): f.line(bx + sd * q, by - q * 5, bx + sd * 1.4 + sway, by - q * 5 - up * (0.65 if w == 1.0 else 1.0), w * (1 - q) + 0.3, 0.2, col)
        for born, x, y, life, r in P:
            q = (t - born) / life
            if 0 <= q < 1: e = q ** 1.6; yy = y * (1 - e); f.line(cx + x * (1 - 0.8 * e), cy + yy, cx + x * (1 - 0.8 * max(0.0, q - 0.14) ** 1.6), cy + y * (1 - max(0.0, q - 0.14) ** 1.6), r * (1 - 0.4 * q), 0.3, CRIM if q < 0.35 else RED if q < 0.7 else GOLD)
        out.append(f)
    return out, (cx, cy)


def guill_arc():
    """Guillotine Edge's stroke along the sword's real way, from over her head in the air down to the stones: dark crimson, its outer edge on fire. The flames run on
    for a moment after the steel has passed. The origin is her ground at home."""
    a, b = 0.605, 0.674; S, V, o = swept("guillotine_edge", a, b, 240.0, (0.06, 0.22, 1.08, 1.29), room=20, wide=lambda u: 0.04 + 0.38 * min(1.0, u * 1.15) ** 0.8); L = b - a
    H, W = size_of(S); rng = np.random.default_rng(143); grain = grain_of(rng, H, W); out = []; all_ = np.argwhere(S < 9)
    ember = [(all_[rng.integers(len(all_))], rng.uniform(0.0, 0.14), rng.uniform(-26, 40), rng.uniform(-110, -20), rng.uniform(0.2, 0.5)) for _ in range(54)]
    for i in range(38):
        t = i / 60; f = Frame(W, H); u = max(0.0, (t - L - 0.07) / 0.24); lit = (S <= t) & (grain > 1.5 * (u * 1.9 - 0.9 * S / L - 0.05)) & (V <= 1 - 0.5 * u); cold = min(2, int(2.6 * u))
        q = S / L * 11.0; lick = 0.5 + 0.25 * np.sin(q * 1.9 - t * 46) + 0.25 * np.sin(q * 3.7 + t * 31 + V * 3)   # the inner side burns: long soft tongues along the way of the cut
        lit = lit & (V <= 0.52 + 0.48 * lick)
        idx = np.minimum(4, np.select([V < 0.05, V < 0.13, V < 0.18 + 0.10 * lick, V < 0.32 + 0.22 * lick, V < 0.46 + 0.40 * lick], [2, 0, 1, 2, 3], 4) + cold)
        for k, col in enumerate((WHITE, HOT, RED, CRIM, WINE)): f.put(lit & (idx == k), col)
        for (y, x), late, vx, vy, life in ember:
            q = (t - S[y, x] - late) / life
            if 0 <= q < 1: d = q * life; f.disc((x + 0.5) * fxkit.Z + vx * d, (y + 0.5) * fxkit.Z + vy * d, 1.3 * (1 - q) + 0.4, (GOLD, HOT, RED, CRIM)[min(3, int(q * 4))])
        out.append(f)
    return out, o


def guill_slam():
    """Guillotine Edge comes down: a narrow fountain of gold sparks straight up out of the floor, a low wall of dust and slabs running out both ways, two flat rings
    over the stones, one ring in the air. The origin is on the floor under the enemy."""
    rng = np.random.default_rng(147); W, H, cx, cy = 236, 206, 112.0, 178.0; out = []; grain = grain_of(rng, H, W)
    jet = [(rng.uniform(-0.02, 0.06), rng.uniform(-104, -76), rng.uniform(240, 620), rng.uniform(0.24, 0.52), rng.uniform(8, 22), rng.uniform(1.4, 3.6), rng.uniform(-6, 6)) for _ in range(74)]
    rock = [(sd * rng.uniform(20, 190), rng.uniform(90, 300), rng.uniform(1.4, 4.4), rng.uniform(0.4, 0.8), sd * rng.uniform(2, 24)) for sd in (-1, 1, 1) for _ in range(6)]; hot = sparks(rng, 36, (-168, -12), (90, 330), (0.18, 0.5))
    dust = [(rng.choice((-1, 1)), rng.uniform(0, 12), rng.uniform(50, 100), rng.uniform(0, 0.06), rng.uniform(2.5, 7.5), rng.uniform(2, 13)) for _ in range(44)]
    for i in range(54):
        t = i / 60; f = Frame(W, H)
        for sd, x, v, born, r, up in dust:
            q = (t - born) / 0.44
            if 0 <= q < 1: e = 1 - (1 - q) ** 2.4; f.disc(cx + sd * (x + v * e), cy - 1 - up * e, r * (1 - q) ** 0.8, (132, 126, 134) if q < 0.25 else (98, 94, 104) if q < 0.6 else (74, 72, 84))
        for born, r, life, w0 in ((0.0, 104, 0.32, 8.0), (0.05, 70, 0.28, 5.0)):
            m = (t - born) / life
            if 0 <= m < 1: e = 1 - (1 - m) ** 3; q = np.hypot(f.x - cx, (f.y - cy - 1) / 0.19); w = w0 * (1 - m); keep = grain > 1.4 * (m - 0.3); f.put((np.abs(q - 8 - r * e) <= w) & keep, CRIM); f.put((np.abs(q - 8 - r * e) <= w * 0.6) & keep, HOT if m < 0.35 else RED)
        k = t / 0.32
        if k < 1: e = 1 - (1 - k) ** 3; w = 6.5 * (1 - k) ** 0.8; hoop(f, cx, cy - 40, 8 + 60 * e, 0.62, w + 1.6, CRIM, grain, 1.5 * (k - 0.35)); hoop(f, cx, cy - 40, 8 + 60 * e, 0.62, w * 0.6, WHITE if k < 0.25 else HOT if k < 0.5 else RED, grain, 1.5 * (k - 0.35))
        for vx, up, r, life, dx in rock:
            q = t / life
            if q < 1: chip(f, cx + dx + vx * t, min(cy + 4, cy - up * t + 400 * t * t), r * (1 - 0.3 * q), vx * t * 0.10 + r * 9, (150, 143, 150) if r < 2.4 else (112, 107, 118))
        for born, a, v, life, ln, w, dx in jet:
            q = (t - born) / life
            if 0 <= q < 1: s = t - born; r1 = v * s * (1 - 0.5 * q); r0 = max(0.0, r1 - ln * (1 - 0.5 * q)); b = math.radians(a); f.line(cx + dx + math.cos(b) * r1, cy + math.sin(b) * r1, cx + dx + math.cos(b) * r0, cy + math.sin(b) * r0, w * (1 - 0.7 * q), 0.3, WHITE if q < 0.25 else STRAW if q < 0.5 else GOLD if q < 0.8 else EMBER)
        fly(f, cx, cy - 4, t, hot, (WHITE, GOLD, GOLD, EMBER), 280, 2.2)
        if t < 0.34:
            m = 1 - t / 0.34
            for w, col in ((5.0, CRIM), (3.2, HOT), (1.5, WHITE)): f.line(cx - 34, cy - 1.5, cx + 7, cy + 1.0, w * m, w * m * 0.6, col)
        if t < 0.10: z = 1 - t / 0.10; f.cross(cx, cy - 8, 27 * z, GOLD); f.cross(cx, cy - 8, 18 * z, WHITE)
        out.append(f)
    return out, (cx, cy)


def guill_crack(): return tendon_crack(((EMBER, CRIM, WINE), (GOLD, HOT, RED), (WHITE, STRAW, GOLD)), 149, 1.35)


STEEL_RED = ((WINE, 0.92), (CRIM, 0.76), (SILVER, 0.50), (WHITE, 0.30))


def storm_stab1(): return barrage_stab(0.045, 151, STEEL_RED, 12)


def storm_stab2(): return barrage_stab(0.065, 152, STEEL_RED, 16)


def storm_rise():
    """Scarlet Storm, third: the ribbon the sword leaves on its way from the stones up through the enemy to over her head, silver at the edge and dark red within; blood,
    gold and chips are carried up with it. The origin is her ground at home."""
    a, b = 0.487, 0.572; S, V, o = swept("scarlet_storm", a, b, 266.0, (0.08, 0.195, 0.98, 1.20), room=26, wide=lambda u: 0.015 + 0.25 * math.sin(math.pi * u ** 0.9) ** 0.85); L = b - a
    H, W = size_of(S); rng = np.random.default_rng(153); grain = grain_of(rng, H, W); out = []; ex, ey = o[0] + (560.0 / 4.254) - 4, o[1] - 34
    up = spatter(rng, 40, (-118, -58), (210, 480), (0.30, 0.62)); ray = sparks(rng, 26, (-112, -56), (200, 520), (0.14, 0.34)); rock = [(rng.uniform(-60, 90), rng.uniform(110, 280), rng.uniform(1.2, 3.2), rng.uniform(0.35, 0.6), rng.uniform(-10, 14)) for _ in range(12)]
    bits = [(0.02 + 0.05 * k, ex + rng.uniform(-6, 12), ey + 18 - 60 * k, rng.uniform(-30, 120), rng.uniform(-420, -170), rng.uniform(0.14, 0.32), rng.uniform(4.0, 10.0), rng.uniform(1.2, 2.4)) for k in rng.uniform(0, 1, 26)]
    for i in range(38):
        t = i / 60; f = Frame(W, H); u = max(0.0, (t - L - 0.09) / 0.22); e = (t - 0.028) / 0.24
        for vx, v, r, life, dx in rock:
            q = t / life
            if q < 1: chip(f, ex + dx - 14 + vx * t, min(o[1] + 4, o[1] - v * t + 400 * t * t), r * (1 - 0.3 * q), vx * t * 0.10 + r * 9, (150, 143, 150) if r < 2.0 else (112, 107, 118))
        if 0 <= e < 1: z = 1 - (1 - e) ** 3; w = 7.5 * (1 - e) ** 0.8; hoop(f, ex, ey - 16, 8 + 38 * z, 0.36, w + 1.6, CRIM, grain, 1.5 * (e - 0.35)); hoop(f, ex, ey - 16, 8 + 38 * z, 0.36, w * 0.6, WHITE if e < 0.3 else HOT, grain, 1.5 * (e - 0.35))
        lit = (S <= t) & (grain > 1.5 * (u * 1.9 - 0.9 * S / L - 0.05)) & (V <= 1 - 0.55 * u); idx = np.minimum(4, np.select([V < 0.06, V < 0.26, V < 0.42, V < 0.72], [1, 0, 1, 2], 3) + min(2, int(2.6 * u)))
        for k, col in enumerate((WHITE, SILVER, RED, CRIM, WINE)): f.put(lit & (idx == k), col)
        splinter(f, t, bits, (WHITE, SILVER, RED, CRIM), 60.0); rain(f, ex, ey, t - 0.03, up); fly(f, ex, ey + 6, t - 0.028, ray, (WHITE, STRAW, GOLD, EMBER), 200, 2.2)
        if 0.024 < t < 0.13: z = 1 - (t - 0.024) / 0.106; f.cross(ex, ey, 26 * z, HOT); f.cross(ex, ey, 18 * z, WHITE)
        out.append(f)
    return out, o


def storm_wave():
    """Scarlet Storm, last: the level cut goes round from her right hip as the sword does, and where the steel stops the ring does not: it runs on outward over half
    the field, thin and bright, through the enemy, with a darker one after it. The origin is her middle at the height of the hips; the enemy stands 54 cells on."""
    rng = np.random.default_rng(157); W, H, cx, cy = 310, 150, 92.0, 66.0; ex = cx + 54; out = []; grain = grain_of(rng, H, W); drops = spatter(rng, 60, (-80, 20), (180, 500), (0.30, 0.70)); a0, a1 = 160.0, -58.0
    ray = sparks(rng, 44, (-48, 30), (220, 620), (0.16, 0.42)); bits = [(0.04 + rng.uniform(0, 0.07), ex + rng.uniform(0, 26), cy + rng.uniform(-10, 12), rng.uniform(200, 520), rng.uniform(-150, 60), rng.uniform(0.18, 0.40), rng.uniform(4.0, 12.0), rng.uniform(1.2, 2.8)) for _ in range(46)]
    x, y = np.meshgrid((np.arange(cells(W)) + 0.5) * fxkit.Z - cx, ((np.arange(cells(H)) + 0.5) * fxkit.Z - cy) / 0.235); R = np.hypot(x, y); TH = np.degrees(np.arctan2(y, x)); tall = np.maximum(0.235, np.abs(np.cos(np.radians(TH))) ** 0.7); Q = np.clip((a0 - TH) / (a0 - a1), 0, 1)
    for i in range(48):
        t = i / 60; f = Frame(W, H); go = min(1.0, (t + 0.016) / 0.048); head = a0 + (a1 - a0) * go
        for born, r, life, fat in ((0.03, 58, 0.30, 9.0), (0.065, 36, 0.24, 5.0)):
            e = (t - born) / life
            if 0 <= e < 1: z = 1 - (1 - e) ** 3; w = fat * (1 - e) ** 0.8; hoop(f, ex + 8 * z, cy, 8 + r * z, 0.34, w + 1.6, CRIM, grain, 1.5 * (e - 0.35)); hoop(f, ex + 8 * z, cy, 8 + r * z, 0.34, w * 0.6, WHITE if e < 0.25 else HOT if e < 0.5 else RED, grain, 1.5 * (e - 0.35))
        for late, fat, far, cols in ((0.035, 9.0, 84.0, ((WINE, 1.15), (CRIM, 0.7))), (0.0, 15.0, 122.0, ((WINE, 1.22), (CRIM, 1.05), (RED, 0.80), (SILVER, 0.60), (WHITE, 0.40)))):
            s = max(0.0, t - 0.036 - late); k = max(0.0, (s - 0.11) / 0.20)
            if k >= 1 or (late and s <= 0): continue
            run = far * min(1.0, s / 0.28) ** 0.8; tail = a0 - 92 * min(1.0, s / 0.12); on = (TH <= tail) & (TH >= head) & (grain > 1.4 * (k - 0.3))
            shape = np.clip(Q * 1.3, 0, 1) ** 1.2 * (np.clip((TH - head) / 14.0, 0, 1) if go < 1 else np.clip((1 - Q) / 0.14, 0, 1)) ** 0.7 * np.clip((tail - TH) / 26.0, 0, 1) ** 0.6
            d = (R - 74.0 - run) * tall; w = fat * shape * (1 - k) ** 0.7
            for col, share in cols: f.put(on & (d <= share * w * 0.35) & (d >= -share * w * 0.65) & (w > 0.4), col)
        splinter(f, t, bits, (WHITE, SILVER, HOT, RED, CRIM), 70.0); rain(f, ex + 4, cy, t - 0.035, drops); fly(f, ex, cy, t - 0.03, ray, (WHITE, STRAW, GOLD, GOLD, EMBER), 90, 2.6)
        if 0.026 < t < 0.15: z = 1 - (t - 0.026) / 0.124; f.cross(ex + 2, cy, 34 * z, GOLD); f.cross(ex + 2, cy, 24 * z, WHITE)
        out.append(f)
    return out, (cx, cy)


def judge_gather():
    """Veyr's Judgment, while she waits: red and gold light runs down the sword from its point behind her to the hilt, stones and dust hang about her feet, and the
    steel flashes. Drawn behind her. The origin is the hilt at her hip; the sword lies back and a little down."""
    rng = np.random.default_rng(161); W, H, cx, cy = 150, 90, 92.0, 40.0; out = []; a = math.radians(163); ux, uy = math.cos(a), math.sin(a)
    P = [(rng.uniform(0, 0.13), rng.uniform(4, 40), rng.uniform(0, 6.283), rng.uniform(24, 52), rng.uniform(0.09, 0.15), rng.uniform(1.0, 2.2), rng.random() < 0.35) for _ in range(46)]
    for i in range(13):
        t = i / 60; f = Frame(W, H)
        for born, s, b, r, life, w, gold in P:
            q = (t - born) / life
            if 0 <= q < 1:
                d0, d1 = r * (1 - q ** 1.7), r * (1 - max(0.0, q - 0.22) ** 1.7); x, y = cx + ux * s, cy + uy * s; cols = (AMBER, EMBER, GOLD, STRAW) if gold else (WINE, CRIM, RED, HOT)
                f.line(x + math.cos(b) * d0, y + math.sin(b) * d0 * 0.6, x + math.cos(b) * d1, y + math.sin(b) * d1 * 0.6, w * (0.4 + q), 0.3, cols[min(3, int(q * 4))])
        if i in (9, 11): z = 17; f.cross(cx + ux * 45, cy + uy * 45, z, GOLD); f.cross(cx + ux * 45, cy + uy * 45, z * 0.66, WHITE)
        out.append(f)
    return out, (cx, cy)


def judge_level():
    """Veyr's Judgment, first: the level cut goes round with the sword; what it left across the enemy does not fade: it hangs there, a hair of silver with a red rim,
    a glint running on it, until the verdict. The origin is her middle at the hips; the enemy stands 54 cells on."""
    rng = np.random.default_rng(163); W, H, cx, cy = 172, 96, 70.0, 50.0; ex = cx + 54; out = []; grain = grain_of(rng, H, W); a0, a1 = 160.0, -56.0; N = 46
    x, y = np.meshgrid((np.arange(cells(W)) + 0.5) * fxkit.Z - cx, ((np.arange(cells(H)) + 0.5) * fxkit.Z - cy) / 0.235); R = np.hypot(x, y); TH = np.degrees(np.arctan2(y, x)); tall = np.maximum(0.235, np.abs(np.cos(np.radians(TH))) ** 0.7)
    drops = spatter(rng, 24, (-70, 10), (140, 360), (0.22, 0.46)); bits = [(0.035, ex + rng.uniform(4, 22), cy + rng.uniform(-6, 8), rng.uniform(140, 360), rng.uniform(-120, 20), rng.uniform(0.12, 0.26), rng.uniform(4.0, 9.0), rng.uniform(1.0, 2.0)) for _ in range(20)]
    for i in range(N):
        t = i / 60; f = Frame(W, H); go = min(1.0, (t + 0.018) / 0.044); head = a0 + (a1 - a0) * go; tail = a0 - 64 *max(0.0, min(1.0, (t - 0.05) / 0.12)) ** 1.1; hang = max(0.0, min(1.0, (t - 0.07) / 0.11)); e = (t - 0.03) / 0.22
        if 0 <= e < 1: z = 1 - (1 - e) ** 3; w = 6.0 * (1 - e); hoop(f, ex, cy, 6 + 34 * z, 0.32, w + 1.4, CRIM, grain, 1.5 * (e - 0.35)); hoop(f, ex, cy, 6 + 34 * z, 0.32, w * 0.6, WHITE if e < 0.25 else HOT, grain, 1.5 * (e - 0.35))
        lo = head if go < 1 else a1 + (6.0 - a1) * hang; q = np.clip((tail - TH) / 34.0, 0, 1) ** 0.8 * np.clip((TH - lo) / 16.0, 0, 1) ** 0.7; swell = 1 + 0.9 * max(0.0, (i - N + 6) / 6); w = (9.0 * (1 - hang) + (5.0 + 0.7 * math.sin(t * 40)) * hang) * q * swell
        d = (R - 74.0) * tall; on = (TH <= tail) & (TH >= lo); glint = np.abs(TH - (100 - ((t - 0.18) * 330) % 190)) < 9
        for col, share in ((WINE, 1.25), (CRIM, 1.05), (RED, 0.80), (SILVER, 0.58), (WHITE, 0.34 if hang < 1 else 0.12)): f.put(on & (d <= share * w * 0.4) & (d >= -share * w * 0.6) & (w > 0.4), col)
        if hang >= 1: f.put(on & glint & (np.abs(d) <= 0.42 * w), WHITE)
        splinter(f, t, bits, (WHITE, SILVER, RED, CRIM), 60.0); rain(f, ex + 6, cy, t - 0.03, drops)
        if 0.012 < t < 0.10: f.cross(ex + 4, cy + 2, 20 * (1 - (t - 0.012) / 0.088), WHITE)
        out.append(f)
    return out, (cx, cy)


def judge_slant():
    """Veyr's Judgment, second: the sword's own way down from over her head. The part that crossed the enemy hangs there like the first one. The origin is her ground at home."""
    a, b = 0.650, 0.697; S, V, o = swept("veyrs_judgment", a, b, 266.0, (0.335, 0.408, 0.85, 1.01), room=22, wide=lambda u: 0.015 + 0.27 * math.sin(math.pi * u ** 0.9) ** 0.85); L = b - a; H, W = size_of(S); N = 32
    rng = np.random.default_rng(167); grain = grain_of(rng, H, W); out = []; ex, ey = o[0] + 560.0 / 4.254, o[1] - 36; drops = spatter(rng, 28, (-60, 30), (140, 380), (0.24, 0.50)); u = S / L
    bits = [(0.03, ex + rng.uniform(-8, 12), ey + rng.uniform(-14, 18), rng.uniform(80, 260), rng.uniform(-60, 240), rng.uniform(0.12, 0.28), rng.uniform(4.0, 9.0), rng.uniform(1.0, 2.0)) for _ in range(22)]
    for i in range(N):
        t = i / 60; f = Frame(W, H); hang = max(0.0, min(1.0, (t - L - 0.02) / 0.11)); swell = max(0.0, (i - N + 6) / 6); e = (t - 0.035) / 0.24
        if 0 <= e < 1: z = 1 - (1 - e) ** 3; w = 7.0 * (1 - e) ** 0.8; hoop(f, ex, ey, 8 + 38 * z, 0.34, w + 1.6, CRIM, grain, 1.5 * (e - 0.35)); hoop(f, ex, ey, 8 + 38 * z, 0.34, w * 0.6, WHITE if e < 0.3 else HOT, grain, 1.5 * (e - 0.35))
        lim = (1 - 0.52 * hang + 0.4 * swell) * (1 - hang * (1 - np.clip((u - 0.42 * hang) / 0.22, 0, 1) ** 0.7)); lit = (S <= t) & (V <= lim) & (u >= 0.42 * hang); v = V / np.maximum(lim, 0.01)
        idx = np.select([v < 0.10, v < 0.34, v < 0.52, v < 0.78], [1, 0 if hang < 1 else 1, 2, 3], 4); glint = np.abs(u - 0.42 - ((t - 0.15) * 2.0) % 1.0) < 0.06
        for k, col in enumerate((WHITE, SILVER, RED, CRIM, WINE)): f.put(lit & (idx == k), col)
        if hang >= 1: f.put(lit & glint & (v < 0.55), WHITE)
        splinter(f, t, bits, (WHITE, SILVER, RED, CRIM), 60.0); rain(f, ex, ey, t - 0.03, drops)
        if 0.024 < t < 0.12: z = 1 - (t - 0.024) / 0.096; f.cross(ex, ey, 24 * z, HOT); f.cross(ex, ey, 16 * z, WHITE)
        out.append(f)
    return out, o


def judge_bloom():
    """Veyr's Judgment, the verdict: both cuts go off at once. A flower of light opens round the enemy, dark red with gold inside, petals rounded, and breaks into falling
    petals; a ring runs before it, and gold flies. The origin is the enemy's middle."""
    rng = np.random.default_rng(173); W, H, cx, cy = 260, 216, 130.0, 112.0; out = []; grain = grain_of(rng, H, W); x, y = np.meshgrid((np.arange(cells(W)) + 0.5) * fxkit.Z - cx, (np.arange(cells(H)) + 0.5) * fxkit.Z - cy); R = np.hypot(x, y); TH = np.arctan2(y, x)
    ray = sparks(rng, 60, (-180, 180), (160, 560), (0.18, 0.52)); drops = spatter(rng, 60, (-170, -10), (180, 460), (0.34, 0.74))
    leaf = [(rng.uniform(0, 6.283), rng.uniform(60, 250), rng.uniform(0.40, 0.80), rng.uniform(2.0, 4.6), rng.uniform(-9, 9), rng.uniform(0, 6.283), rng.choice(3)) for _ in range(42)]
    for i in range(52):
        t = i / 60; f = Frame(W, H); k = t / 0.30
        if k < 1: e = 1 - (1 - k) ** 3; w = 9.0 * (1 - k) ** 0.8; q = np.abs(R - 12 - 92 * e); keep = grain > 1.5 * (k - 0.35); f.put(keep & (q <= w * 0.55), CRIM); f.put(keep & (q <= w * 0.32), GOLD if k < 0.5 else EMBER); f.put(keep & (q <= w * 0.14), WHITE if k < 0.4 else GOLD)
        for late, size, broad, n, turn, cols in ((0.0, 96.0, 15.0, 8, 0.20, (WINE, CRIM, RED, HOT, GOLD)), (0.035, 56.0, 8.0, 8, 0.20 + math.pi / 8, (AMBER, EMBER, GOLD, STRAW, GOLD))):   # pointed petals, bent the way it turns
            s = t - late; m = s / 0.36
            if not 0 <= m < 1: continue
            e = 1 - (1 - m) ** 3.4; L = size * (0.12 + 0.88 * e)
            for b in range(n):
                a = turn + 0.5 * e + 6.2832 * b / n; u = (x * math.cos(a) + y * math.sin(a)) / L; v = -x * math.sin(a) + y * math.cos(a) - 0.20 * L * np.clip(u, 0, 1) ** 2
                half = broad * (0.45 + 0.55 * e) * (1 - 0.45 * m) * np.sin(np.pi * np.clip(u, 0, 1) ** 0.85) ** 0.9; q = np.abs(v) / np.maximum(half, 0.01); on = (u > max(0.03, 1.5 * (m - 0.32))) & (u < 1) & (half > 0.5) & (q <= 1) & (grain > 1.5 * (m - 0.45))
                f.put(on, cols[2]); f.put(on & (q < 0.80), cols[1]); f.put(on & (q < 0.80) & (u < 0.45), cols[0]); f.put(on & (v < 0) & (q > 0.62), cols[3]); f.put(on & (np.abs(v) < 0.75) & (u > 0.12) & (u < 0.80), cols[4])
        for a, v, life, r, spin, ph, c in leaf:   # petals come down
            q = (t - 0.05) / life
            if 0 <= q < 1: g = 1 - (1 - q) ** 2; px, py = cx + math.cos(a) * v * 0.42 * g + 5 * math.sin(ph + q * 7), cy + math.sin(a) * v * 0.32 * g + 52 * q * q; b = ph + spin * q; l = r * (1 - 0.5 * q); f.line(px - math.cos(b) * l, py - math.sin(b) * l * 0.6, px + math.cos(b) * l, py + math.sin(b) * l * 0.6, l * 0.7, 0.4, ((HOT, RED, CRIM), (RED, CRIM, WINE), (GOLD, EMBER, AMBER))[c][min(2, int(q * 3))])
        rain(f, cx, cy, t - 0.01, drops); fly(f, cx, cy, t, ray, (WHITE, STRAW, GOLD, GOLD, EMBER), 120, 2.4)
        if t < 0.10: z = 1 - t / 0.10; f.cross(cx, cy, 58 * z, GOLD); f.cross(cx, cy, 42 * z, WHITE); f.disc(cx, cy, 13 * z, GOLD); f.disc(cx, cy, 10 * z, WHITE)
        out.append(f)
    return out, (cx, cy)


def judge_white():
    """One pale picture over the field, see-through, and the ghost of one. Drawn ten times as coarse as the rest: it has no detail."""
    out = []
    for alpha in (105, 36): f = Frame(28, 32); f.put(np.ones(f.x.shape, bool), WHITE, alpha); out.append(f)
    return out, (14, 16)


REIGN_ROAD = (0.375, 0.445, 1.66, 1.88)


def reign_line():
    """Sovereign Execution, first: one level line, red and white, from where she stood to past the edge of the screen: the air itself parts along it and closes again.
    The origin is the enemy's chest at the sword's height."""
    rng = np.random.default_rng(181); W, H, cx, cy = 262, 96, 158.0, 48.0; out = []; grain = grain_of(rng, H, W); back = spatter(rng, 34, (-46, 14), (170, 460), (0.26, 0.56)); ray = sparks(rng, 26, (-26, 26), (240, 620), (0.12, 0.32))
    for i in range(42):
        t = i / 60; f = Frame(W, H); x0, x1 = 2.0, 260.0; head = x0 + (x1 - x0) * min(1.0, (t + 0.02) / 0.048); k = max(0.0, (t - 0.16) / 0.36); tail = x0 + 120 * max(0.0, (t - 0.10) / 0.42) ** 1.3
        for x, born, r, life, fat in ((-8, 0.020, 44, 0.26, 9.0), (16, 0.040, 26, 0.22, 6.0)):
            e = (t - born) / life
            if 0 <= e < 1: z = 1 - (1 - e) ** 3; w = fat * (1 - e); hoop(f, cx + x, cy, 4 + r * z, 0.28, w + 1.6, CRIM, grain, 1.5 * (e - 0.35)); hoop(f, cx + x, cy, 4 + r * z, 0.28, w * 0.6, WHITE if e < 0.3 else HOT, grain, 1.5 * (e - 0.35))
        if k < 1:
            q = np.clip((f.x - tail) / (cx + 10 - tail), 0, 1) ** 1.6 * np.clip((x1 + 14 - f.x) / 90.0, 0, 1) ** 0.7; w = (7.0 if t < 0.05 else 5.4) * q * (1 - k) ** 0.8 + 0.5 * (q > 0.02); on = (f.x <= head) & (f.x >= tail) & (grain > 1.4 * (k - 0.4)); d = np.abs(f.y - cy)
            for col, share in ((WINE, 1.35), (CRIM, 1.05), (RED, 0.78), (HOT, 0.55), (WHITE, 0.36)): f.put(on & (d <= np.maximum(share * w, 0.6 * (share > 0.7))), col)
        rain(f, cx + 12, cy, t - 0.03, back); fly(f, cx + 8, cy, t - 0.03, ray, (WHITE, HOT, GOLD, EMBER), 60, 2.2)
        if 0.012 < t < 0.13: z = 1 - (t - 0.012) / 0.118; f.cross(cx - 4, cy, 30 * z, HOT); f.cross(cx - 4, cy, 21 * z, WHITE)
        out.append(f)
    return out, (cx, cy)


def ribbon(clip, a, b, stop, times, tones, wide, frames, room=24, stay=0.09, fade=0.22, seed=0):
    """The sword's own way between a and b as a burning ribbon, one colour set (edge, core, then inward); extra(f, t, o) may add more before and after it."""
    S, V, o = swept(clip, a, b, stop, times, room=room, wide=wide); L = b - a; grain = grain_of(np.random.default_rng(seed), *size_of(S)); out = []
    for i in range(frames):
        t = i / 60; f = Frame(*size_of(S)[::-1]); u = max(0.0, (t - L - stay) / fade); lit = (S <= t) & (grain > 1.5 * (u * 1.9 - 0.9 * S / L - 0.05)) & (V <= 1 - 0.5 * u)
        idx = np.minimum(4, np.select([V < 0.08, V < 0.22, V < 0.42, V < 0.74], [0, 1, 2, 3], 4) + min(2, int(2.6 * u)))
        for k, col in enumerate(tones): f.put(lit & (idx == k), col)
        out.append(f)
    return out, o


def reign_rise():
    """Sovereign Execution, second: the sword's way up, dark red with a gold edge. The origin is her ground at home."""
    return ribbon("sovereign_execution", 0.732, 0.817, 254.0, REIGN_ROAD, (GOLD, WHITE, RED, CRIM, WINE), lambda u: 0.015 + 0.30 * math.sin(math.pi * u ** 0.9) ** 0.85, 30, seed=183)


def reign_moon():
    """... and what leaves the sword at the top of that stroke: a half moon, dark red, rimmed with gold, that climbs through the enemy and out of the top of the screen,
    blood and gold drawn up after it. The origin is the enemy's middle."""
    rng = np.random.default_rng(185); W, H, cx, cy = 170, 260, 85.0, 214.0; out = []; grain = grain_of(rng, H, W); up = spatter(rng, 50, (-116, -60), (260, 620), (0.30, 0.66)); ray = sparks(rng, 34, (-108, -72), (300, 760), (0.16, 0.42))
    for i in range(40):
        t = i / 60; f = Frame(W, H); e = (t - 0.01) / 0.26
        if 0 <= e < 1: z = 1 - (1 - e) ** 3; w = 8.0 * (1 - e) ** 0.8; q = np.hypot(f.x - cx, (f.y - cy) / 0.34); f.put((np.abs(q - 8 - 50 * z) <= w * 0.9) & (grain > 1.5 * (e - 0.35)), CRIM); f.put((np.abs(q - 8 - 50 * z) <= w * 0.5) & (grain > 1.5 * (e - 0.35)), GOLD if e < 0.4 else EMBER)
        for late, fat, cols in ((0.045, 9.0, ((WINE, 1.1), (CRIM, 0.6))), (0.0, 19.0, ((EMBER, 1.10), (GOLD, 1.0), (WINE, 0.86), (CRIM, 0.74), (RED, 0.52), (HOT, 0.32), (WHITE, 0.18)))):
            s = t - late; k = max(0.0, (s - 0.22) / 0.20)
            if s < 0 or k >= 1: continue
            r = 34.0 + 22.0 * min(1.0, s / 0.16) ** 0.6; mid = cy + 26 - 660 * s ** 1.15; x, y = f.x - cx, (f.y - mid) / 0.82; R = np.hypot(x, y); th = np.degrees(np.arctan2(y, x)) + 90; w = fat * np.clip(1 - (np.abs(th) / 78.0) ** 2, 0, 1) ** 0.8 * (1 - k) ** 0.7; d = r - R; on = (np.abs(th) < 78) & (grain > 1.4 * (k - 0.35))
            for col, share in cols: f.put(on & (d >= -0.22 * share * w) & (d <= 0.78 * share * w) & (w > 0.5), col)
        rain(f, cx, cy, t - 0.02, up); fly(f, cx, cy, t - 0.02, ray, (WHITE, STRAW, GOLD, EMBER), 120, 2.3)
        if t < 0.10: z = 1 - t / 0.10; f.cross(cx, cy, 28 * z, GOLD); f.cross(cx, cy, 19 * z, WHITE)
        out.append(f)
    return out, (cx, cy)


def reign_fall():
    """Sovereign Execution, third: the sword's way down out of the leap. The origin is her ground at home."""
    return ribbon("sovereign_execution", 1.285, 1.354, 254.0, REIGN_ROAD, (GOLD, WHITE, GOLD, RED, CRIM), lambda u: 0.03 + 0.34 * min(1.0, u * 1.15) ** 0.8, 32, seed=187)


def reign_pillar():
    """... and the sky after it: a shaft of light as slim as a blade, down on the enemy from above the screen, gold lightning running round it into the floor. It narrows to a thread and goes out.
    The origin is on the floor under the enemy."""
    rng = np.random.default_rng(189); W, H, cx, cy = 180, 330, 90.0, 306.0; out = []; grain = grain_of(rng, H, W); ray = sparks(rng, 40, (-172, -8), (120, 420), (0.18, 0.5)); mote = [(rng.uniform(0, 0.2), rng.uniform(-16, 16), rng.uniform(20, 280), rng.uniform(60, 170), rng.uniform(0.2, 0.42), rng.uniform(0.8, 1.9)) for _ in range(46)]
    def bolt(seed, spread):
        g = np.random.default_rng(seed); x = cx + g.uniform(-14, 14); y = -4.0; pts = [(x, y)]
        while y < cy: y = min(cy, y + g.uniform(13, 30)); x = cx + (x - cx) * 0.55 + g.uniform(-spread, spread) * (0.35 + 0.65 * (1 - y / cy)); pts.append((x if y < cy else cx + g.uniform(-34, 34), y))
        return pts
    for i in range(46):
        t = i / 60; f = Frame(W, H); low = cy * min(1.0, (t + 0.018) / 0.040); k = max(0.0, (t - 0.12) / 0.26)
        if k < 1:
            y = f.y / cy; w = 11.5 * (0.72 + 0.28 * y) * (1 - k) ** 1.2 * (1 + 0.06 * np.sin(f.y * 0.5 - t * 90)); on = (f.y <= low) & (grain > 1.4 * (k - 0.5)); d = np.abs(f.x - cx)
            for col, share in ((WINE, 1.28), (CRIM, 1.12), (RED, 0.92), (GOLD, 0.70), (STRAW, 0.52), (WHITE, 0.40)): f.put(on & (d <= share * w), col)
        if 0.02 <= t < 0.42:
            for n in range(3 if t < 0.2 else 2 if t < 0.32 else 1):
                pts = bolt(1000 + (i // 3) * 7 + n, 30); thick = 2.4 * (1 - max(0.0, t - 0.14) / 0.30)
                for wd, col in ((thick + 1.6, EMBER), (thick, GOLD), (thick * 0.45, WHITE)):
                    for (xa, ya), (xb, yb) in zip(pts, pts[1:]): f.line(xa, ya, xb, yb, wd, wd * 0.9, col)
        for born, x, h, v, life, r in mote:
            q = (t - born) / life
            if 0 <= q < 1: f.disc(cx + x * (1 + q), cy - h * 0.8 - v * q * life * 1.6, r * (1 - q) + 0.35, (WHITE, GOLD, EMBER)[min(2, int(q * 3))])
        for born, r, life, w0 in ((0.0, 82, 0.34, 7.5), (0.06, 54, 0.30, 5.0)):
            m = (t - born) / life
            if 0 <= m < 1: e = 1 - (1 - m) ** 3; q = np.hypot(f.x - cx, (f.y - cy - 1) / 0.19); w2 = w0 * (1 - m); f.put((np.abs(q - 6 - r * e) <= w2) & (grain > 1.4 * (m - 0.3)), EMBER); f.put((np.abs(q - 6 - r * e) <= w2 * 0.6) & (grain > 1.4 * (m - 0.3)), GOLD if m < 0.5 else CRIM)
        fly(f, cx, cy - 4, t, ray, (WHITE, STRAW, GOLD, EMBER), 260, 2.3); out.append(f)
    return out, (cx, cy)


def sword_at(clip, stop, times):
    """Where the sword is in a clip: at(t) -> hilt x, y on her own ground at home (cells) and its slope (degrees, + = down)."""
    sys.path.insert(0, str(Path(__file__).parents[1] / "rig" / "tools"))
    import valeria_anims as A
    from valeria_pose import solve
    fn = A.CLIPS[clip][2]
    def at(t):
        x, y, a = solve({q: (v[0] * A.GROWN, v[1] * A.GROWN, *v[2:]) if isinstance(v, tuple) else v for q, v in fn(t).items()}).w["blade"]
        return x - 37 + A.road(t, *times) * (560.0 - stop) / 4.254, y - 78, a - 49.9
    return at


GREAT = 106.0   # how long the great sword of light is, from the guard, in cells: from over her head at home it comes down across the whole field


def great_sword(f, x, y, slope, L, w, t, burn=0.0, grain=None):
    """The light that has gathered on the blade: a sword as broad as w, L long, its edges on fire. burn 0..1: it goes out."""
    a = math.radians(slope); c, s = math.cos(a), math.sin(a); u = ((f.x - x) * c + (f.y - y) * s) / L; v = -(f.x - x) * s + (f.y - y) * c; q = np.clip(u, 0, 1)
    half = w * (0.62 + 0.38 * np.sin(np.pi * q ** 0.8)) * np.clip((1 - q) / 0.26, 0, 1) ** 0.75 * np.clip(0.30 + q / 0.10, 0, 1); fire = 1 + 0.17 * np.sin(q * L * 0.115 - t * 34 + 1.3 * np.sign(v)) + 0.09 * np.sin(q * L * 0.21 - t * 47 + 2.6 * np.sign(v)); on = (u > 0.015) & (u < 1)
    if burn > 0: on &= grain > 1.4 * (burn - 0.15); half = half * (1 - 0.7 * burn)
    for col, share, wild in ((PITCH, 1.52, 1.0), (WINE, 1.38, 1.0), (CRIM, 1.16, 0.9), (RED, 0.90, 0.6), (HOT, 0.62, 0.3), (WHITE, 0.38, 0.0)): f.put(on & (np.abs(v) <= share * half * (1 + wild * (fire - 1))) & (half > 0.3), col)


def reign_aura():
    """Sovereign Execution, fourth, the gather: her sword over her head in both hands, light and blood drawn in from the whole field, and the glow on the blade grows until
    it is a sword three times as long, on fire. Rings run in over the stones to her feet. Drawn behind her. The origin is her ground at home."""
    A0, N = 1.985, 39; at = sword_at("sovereign_execution", 254.0, REIGN_ROAD); rng = np.random.default_rng(193); W, H, ox, oy = 316, 236, 158.0, 204.0; out = []; grain = grain_of(rng, H, W)
    P = [(rng.uniform(0, 0.48), rng.uniform(0.1, 1.0), rng.uniform(0, 6.283), rng.uniform(72, 168), rng.uniform(0.14, 0.26), rng.uniform(1.3, 3.0), rng.random() < 0.3) for _ in range(210)]; E = [(rng.uniform(0, 0.5), rng.uniform(-120, 120), rng.uniform(140, 380), rng.uniform(0.28, 0.55), rng.uniform(1.4, 3.8)) for _ in range(110)]
    for i in range(N):
        t = i / 60; f = Frame(W, H); x, y, sl = at(A0 + t); x += ox; y += oy; g = min(1.0, t / 0.56); L = 55 + (GREAT - 55) * (1 - (1 - g) ** 2.2); a = math.radians(sl)
        for n in range(4):
            m = (t - 0.13 * n) / 0.30
            if 0 <= m < 1: r = 146 * (1 - m ** 1.5) + 8; q = np.hypot(f.x - ox, (f.y - oy) / 0.18); wd = 2.4 + 6.4 * m; f.put((np.abs(q - r) <= wd) & (grain > 0.55 - m), CRIM); f.put((np.abs(q - r) <= wd * 0.5) & (grain > 0.55 - m), RED if m < 0.6 else HOT)
        for born, s, b, r, life, wd, gold in P:
            q = (t - born) / life
            if 0 <= q < 1:
                bx, by = x + math.cos(a) * L * s, y + math.sin(a) * L * s; d0, d1 = 7 + r * (1 - q ** 1.7), 7 + r * (1 - max(0.0, q - 0.13) ** 1.7); cols = (AMBER, EMBER, GOLD, STRAW) if gold else (WINE, CRIM, RED, HOT)
                f.line(bx + math.cos(b) * d0, by + math.sin(b) * d0 * 0.8, bx + math.cos(b) * d1, by + math.sin(b) * d1 * 0.8, wd * (0.4 + q), 0.3, cols[min(3, int(q * 4))])
        for born, ex, v, life, r in E:
            q = (t - born) / life
            if 0 <= q < 1: f.disc(ox + ex * (1 - 0.4 * q), oy - v * q * life, r * (1 - q) + 0.35, (GOLD, HOT, RED, CRIM)[min(3, int(q * 4))])
        for n in range(3):   # shock rings that fall in on the sword
            m = (t - 0.08 - 0.15 * n) / 0.24
            if 0 <= m < 1: r = 92 * (1 - m ** 1.6) + 4; hoop(f, x + math.cos(a) * L * 0.45, y + math.sin(a) * L * 0.45, r, 0.62, 2.0 + 4.0 * m, CRIM, grain, 0.55 - m); hoop(f, x + math.cos(a) * L * 0.45, y + math.sin(a) * L * 0.45, r, 0.62, 1.0 + 2.0 * m, RED if m < 0.6 else HOT, grain, 0.55 - m)
        great_sword(f, x, y, sl, L, 2.0 + 4.7 * g ** 1.3 + 0.6 * math.sin(t * 60) * g, t)
        if g > 0.35:   # gold light winds up the blade, one long thread before it and one behind
            for n, sd in ((0, 1), (1, -1)):
                pts = [(x + math.cos(a) * L * u - math.sin(a) * sd * (5 + 9 * g) * math.sin(u * 8.5 - t * 26), y + math.sin(a) * L * u + math.cos(a) * sd * (5 + 9 * g) * math.sin(u * 8.5 - t * 26)) for u in np.linspace(0.04, 0.92, 26)]
                front = [math.cos(u * 8.5 - t * 26) * sd > 0 for u in np.linspace(0.04, 0.92, 26)]
                for wd, col in ((2.8, EMBER), (1.5, GOLD)):
                    for q in range(25):
                        if front[q]: f.line(*pts[q], *pts[q + 1], wd, wd * 0.95, col)
        out.append(f)
    return out, (ox, oy)


def reign_crush():
    """... and the blow: the great sword comes over and down across the whole field onto the enemy, the sky torn open behind it; it lies on the stones from her knee to past his feet,
    and a wall of fire, slabs and gold goes up along its whole length. The origin is her ground at home; the enemy stands 132 cells on."""
    A0, HIT = 2.655, 2.745; at = sword_at("sovereign_execution", 254.0, REIGN_ROAD); rng = np.random.default_rng(197); W, H, ox, oy = 262, 226, 44.0, 200.0; out = []; grain = grain_of(rng, H, W); D = HIT - A0
    path = [at(A0 + D * k / 60) for k in range(61)]; lay = lambda x, y, sl: min(sl, math.degrees(math.asin(max(-1.0, min(1.0, (4.0 - y) / GREAT)))))   # it does not go into the floor
    S = np.full((cells(H), cells(W)), 9.0); V = np.zeros(S.shape); full = []
    for k in range(60):
        (xa, ya, sa), (xb, yb, sb) = path[k], path[k + 1]; m = int(abs(sb - sa) * 2.2 + abs(xb - xa) + abs(yb - ya)) + 1; full += [((k + j / m) / 60 * D, xa + (xb - xa) * j / m, ya + (yb - ya) * j / m, sa + (sb - sa) * j / m) for j in range(m)]
    for tt, x, y, sl in full:
        a = math.radians(lay(x, y, sl)); wide = GREAT * (0.03 + 0.20 * min(1.0, tt / D * 1.2))
        for j in range(int(wide * 2)):
            px, py = int((ox + x + math.cos(a) * (GREAT - j / 2)) / fxkit.Z), int((oy + y + math.sin(a) * (GREAT - j / 2)) / fxkit.Z)
            if 0 <= px < S.shape[1] and 0 <= py < S.shape[0]: S[py, px] = tt; V[py, px] = j / 2 / wide
    ex = ox + 132.0; wall = [(rng.uniform(26, 168), rng.uniform(0, 0.05), rng.uniform(30, 78), rng.uniform(0.20, 0.42), rng.uniform(4.0, 9.0), rng.uniform(-6, 9), rng.random() < 0.3) for _ in range(76)]
    rock = [(rng.uniform(30, 170), rng.uniform(-70, 120), rng.uniform(120, 420), rng.uniform(1.4, 5.0), rng.uniform(0.4, 0.85)) for _ in range(44)]; ray = sparks(rng, 80, (-165, -15), (160, 640), (0.2, 0.6)); drops = spatter(rng, 60, (-120, -20), (200, 520), (0.34, 0.7))
    for i in range(44):
        t = i / 60; f = Frame(W, H); s = t - D; x, y, sl = at(A0 + min(t, D)); burn = max(0.0, min(1.0, (s - 0.10) / 0.22)); u = max(0.0, (s - 0.03) / 0.24)
        if u < 1:
            lit = (S <= t) & (grain > 1.5 * (u * 1.9 - 0.9 * S / D - 0.05)) & (V <= 1 - 0.5 * u); idx = np.minimum(4, np.select([V < 0.06, V < 0.18, V < 0.40, V < 0.72], [1, 0, 1, 2], 3) + min(2, int(2.6 * u)))
            for k, col in enumerate((WHITE, HOT, RED, CRIM, WINE)): f.put(lit & (idx == k), col)
        if s >= 0:
            for born, r, life, w0 in ((0.0, 126, 0.40, 9.0), (0.07, 86, 0.34, 6.0)):
                m = (s - born) / life
                if 0 <= m < 1: e = 1 - (1 - m) ** 3; q = np.hypot(f.x - ex, (f.y - oy - 1) / 0.18); w = w0 * (1 - m); keep = grain > 1.4 * (m - 0.3); f.put((np.abs(q - 8 - r * e) <= w) & keep, CRIM); f.put((np.abs(q - 8 - r * e) <= w * 0.6) & keep, GOLD if m < 0.35 else RED)
            for px, born, tall, life, w, lean, gold in wall:
                q = (s - born - abs(px - 132) * 0.0004) / life
                if 0 <= q < 1:
                    near = 0.55 + 0.75 * math.exp(-((px - 128) / 34.0) ** 2); g = tall * near * math.sin(math.pi * min(1.0, q ** 0.6 * 0.95 + 0.05)); by = oy + 3
                    for share, col in ((1.0, AMBER if gold else WINE), (0.76, EMBER if gold else CRIM), (0.50, GOLD if gold else RED), (0.26, WHITE if q < 0.4 else HOT)):   # round tongues, not needles
                        for j in range(14): f.disc(ox + px + lean * j / 13 + 1.8 * math.sin(t * 30 + px + j * 0.5) * j / 13, by - g * (0.55 + 0.45 * share) * j / 13, w * 0.8 * share * (1 - 0.8 * j / 13) * (1 - 0.7 * q), col)
        if burn < 1 and (s >= -0.004 or sl < -50): great_sword(f, ox + x, oy + y, lay(x, y, sl), GREAT, 7.0 * (1.35 if 0 <= s < 0.05 else 1.0), t, burn, grain)
        if s >= 0:
            for px, vx, up, r, life in rock:
                q = s / life
                if 0.04 + 0.0006 * (px % 40) < s and q < 1: chip(f, ox + px + vx * s, min(oy + 6, oy - up * s + 460 * s * s), r * (1 - 0.3 * q), vx * s * 0.1 + r * 9, (150, 143, 150) if r < 2.6 else (112, 107, 118))
            rain(f, ex, oy - 30, s, drops); fly(f, ex, oy - 6, s, ray, (WHITE, STRAW, GOLD, GOLD, EMBER), 260, 2.6)
            if s < 0.12: z = 1 - s / 0.12; f.cross(ex, oy - 26, 58 * z, GOLD); f.cross(ex, oy - 26, 41 * z, WHITE)
        out.append(f)
    return out, (ox, oy)


def reign_marks():
    """Before the last blow: the blood left on the enemy wakes, five small seals one after the other, beating quicker as the point of the sword finds the air. The origin is the enemy's middle."""
    W, H, cx, cy = 80, 84, 40.0, 42.0; out = []; P = ((-13, -13), (12, -16), (-4, 1), (15, 8), (-11, 17))
    for i in range(16):
        t = i / 60; f = Frame(W, H)
        for n, (x, y) in enumerate(P):
            q = (t - 0.03 * n) / 0.10
            if q <= 0: continue
            r = (4.6 if q < 1 else 3.4 + 1.1 * math.sin(t * 60 + n)) * min(1.0, q * 1.6); d = np.abs(f.x - cx - x) + np.abs(f.y - cy - y) * 0.72
            for col, share in ((WINE, 1.45), (CRIM, 1.15), (RED, 0.80), (HOT if q > 1 else WHITE, 0.42)): f.put(d <= share * r, col)
        out.append(f)
    return out, (cx, cy)


def reign_cross():
    """Sovereign Execution, the end: every Mark goes off in two huge strokes across the enemy, black at the heart, red at the edge; they stand for a breath, then the
    halves of each part, and all of it goes up in blood, embers and gold. The origin is the enemy's middle."""
    rng = np.random.default_rng(191); W, H, cx, cy = 300, 280, 150.0, 146.0; out = []; grain = grain_of(rng, H, W); ray = sparks(rng, 90, (-180, 180), (180, 760), (0.18, 0.60)); drops = spatter(rng, 110, (-175, -5), (200, 640), (0.36, 0.86))
    ash = [(rng.uniform(0, 6.283), rng.uniform(20, 120), rng.uniform(0.02, 0.22), rng.uniform(0.35, 0.75), rng.uniform(1.0, 3.2), rng.uniform(30, 110)) for _ in range(90)]
    strokes = ((math.radians(43), 0.0, 128.0), (math.radians(137), 0.045, 128.0))
    for i in range(60):
        t = i / 60; f = Frame(W, H); k = max(0.0, (t - 0.24) / 0.26); m = (t - 0.05) / 0.34
        if 0 <= m < 1:
            e = 1 - (1 - m) ** 3; w = 10.0 * (1 - m) ** 0.8; q = np.abs(np.hypot(f.x - cx, f.y - cy) - 14 - 112 * e); keep = grain > 1.5 * (m - 0.35); f.put(keep & (q <= w * 0.55), WINE); f.put(keep & (q <= w * 0.36), RED if m < 0.5 else CRIM); f.put(keep & (q <= w * 0.14), GOLD if m < 0.6 else EMBER)
        for a, born, half in strokes:
            s = t - born
            if s < -0.008 or k >= 1: continue
            u = ((f.x - cx) * math.cos(a) + (f.y - cy) * math.sin(a)) / half; v = -(f.x - cx) * math.sin(a) + (f.y - cy) * math.cos(a); head = -1 + 2 * min(1.0, (s + 0.012) / 0.040); part = 17 * k ** 0.7
            body = 12.5 * np.clip(1 - np.abs(u) ** 1.7, 0, 1) ** 0.85 * (1 + 0.5 * math.exp(-s * 30)) * (1 - 0.55 * k); on = (u <= head) & (np.abs(u) < 1) & (grain > 1.5 * (k - 0.30)); d = np.abs(np.abs(v) - part) if k > 0 else np.abs(v); body = body * (0.55 if k > 0 else 1.0)
            for col, share in ((CRIM, 1.32), (HOT if s < 0.10 else RED, 1.14), (CRIM, 0.90), (WINE, 0.70), (PITCH if s > 0.035 else WHITE, 0.50)): f.put(on & (d <= share * body) & (body > 0.4), col)
        for a, r0, born, life, r, rise in ash:
            q = (t - 0.05 - born) / life
            if 0 <= q < 1: g = 1 - (1 - q) ** 2; f.disc(cx + math.cos(a) * r0 * (0.3 + 0.9 * g), cy + math.sin(a) * r0 * 0.8 * (0.3 + 0.9 * g) - rise * q * q * 0.6, r * (1 - q) + 0.35, (GOLD, HOT, RED, CRIM, WINE)[min(4, int(q * 5))])
        rain(f, cx, cy, t - 0.045, drops); fly(f, cx, cy, t - 0.045, ray, (WHITE, STRAW, GOLD, GOLD, EMBER), 140, 2.7)
        if 0.03 < t < 0.17: z = 1 - (t - 0.03) / 0.14; f.cross(cx, cy, 64 * z, GOLD); f.cross(cx, cy, 45 * z, WHITE)
        out.append(f)
    return out, (cx, cy)


VIOLET, DUSK = (138, 62, 178), (70, 28, 96)


def tongue(f, x, y, tall, w, lean, t, seed, col, n=14):
    """A round lick of fire: foot at x, y, swaying, thin at the top."""
    if tall < 1 or w < 0.4: return
    k = (y - f.y) / tall; q = np.clip(k, 0, 1); mid = x + lean * q + (1.2 + 0.5 * w) * np.sin(t * 19 + seed + q * 4.6) * q
    f.put((k >= -0.04) & (k <= 1) & (np.abs(f.x - mid) <= w * np.minimum(1.0, 0.55 + q * 5) * (1 - q) ** 0.75), col)


def awake_veins():
    """Ashen Awakening, while she kneels: the stones split from the sword's point, red light creeps out along the cracks and runs back to the steel, black vapour with a red heart
    climbs out of them round her and leans in to her; motes of ash and violet go up. Drawn behind her. The origin is her ground at home; the point stands 26 cells on."""
    rng = np.random.default_rng(211); W, H, ox, gy = 170, 130, 80.0, 114.0; px = ox + 26.6; out = []; arms = []
    for k in range(11):
        a = math.radians(k * 360 / 11 + rng.uniform(-13, 13)); L = rng.uniform(30, 62) * (1.0 if math.cos(a) < 0.4 else 0.62); pts = [(px, gy + 1)]
        for j in range(1, 8): r = L * j / 7; pts.append((px + math.cos(a) * r + rng.uniform(-2.4, 2.4), gy + 1 + math.sin(a) * r * 0.20 + rng.uniform(-0.9, 0.9)))
        arms.append((pts, rng.uniform(0, 0.10)))
    V = [(rng.uniform(0.10, 0.74), ox + rng.uniform(-38, 44), gy + rng.uniform(-3, 6), rng.uniform(26, 70), rng.uniform(2.8, 5.4), rng.uniform(0.28, 0.46), rng.uniform(0, 6)) for _ in range(34)]
    M = [(rng.uniform(0.05, 0.80), ox + rng.uniform(-52, 58), gy + rng.uniform(-4, 8), rng.uniform(70, 190), rng.uniform(0.3, 0.6), rng.uniform(0.8, 1.9), rng.random()) for _ in range(74)]
    for i in range(56):
        t = i / 60; f = Frame(W, H); gone = max(0.0, (t - 0.80) / 0.13)
        for wd, cols in ((4.2, (WINE, WINE)), (2.4, (CRIM, RED)), (1.0, (RED, HOT))):
            for pts, late in arms:
                g = max(0.0, min(1.0, (t - late) / 0.34)) * 7
                for j in range(7):
                    if g <= j: break
                    u = min(1.0, g - j); (xa, ya), (xb, yb) = pts[j], pts[j + 1]; hot = (t * 9 + j) % 7 < 2.4; f.line(xa, ya, xa + (xb - xa) * u, ya + (yb - ya) * u, wd * (1 - 0.09 * j) * (1 - 0.6 * min(1, gone)), wd * (1 - 0.09 * (j + 1)) * (1 - 0.6 * min(1, gone)), cols[1 if hot else 0])
        for born, x, y, tall, w, life, s in V:
            q = (t - born) / life
            if 0 <= q < 1:
                z = math.sin(math.pi * q ** 0.7); lean = (ox + 4 - x) * 0.55 * q
                for share, col in ((1.0, WINE), (0.74, PITCH), (0.30, CRIM if s < 3 else DUSK)): tongue(f, x, y - 10 * q, tall * z * (0.6 + 0.4 * share), w * share * z, lean, t, s, col, 12)
        for born, x, y, v, life, r, kind in M:
            q = (t - born) / life
            if 0 <= q < 1: f.disc(x + (ox + 6 - x) * 0.4 * q, y - v * q * life, r * (1 - 0.7 * q) + 0.3, VIOLET if kind < 0.28 else (HOT if q < 0.3 else RED if q < 0.65 else CRIM))
        out.append(f)
    return out, (ox, gy)


def awake_pillar():
    """... and the turn: black fire goes up from the stones round her to the top of the screen, white at its heart for the moment she changes in it, then torn open from the
    middle; rings run out over the floor, slabs, embers and violet ash hang in the air. Before her. The origin is her ground at home."""
    rng = np.random.default_rng(213); W, H, ox, gy = 220, 236, 110.0, 214.0; out = []; grain = grain_of(rng, H, W); ray = sparks(rng, 54, (-158, -22), (160, 560), (0.18, 0.5)); rock = [(rng.uniform(-26, 26), rng.uniform(-150, 150), rng.uniform(110, 360), rng.uniform(1.4, 4.4), rng.uniform(0.4, 0.8)) for _ in range(30)]
    edge = [(sd, rng.uniform(0, 0.06), rng.uniform(18, 40), rng.uniform(44, 128), rng.uniform(4.5, 8.0), rng.uniform(0.30, 0.52), rng.uniform(0, 6)) for sd in (-1, 1) for _ in range(8)]
    ash = [(rng.uniform(0.02, 0.24), rng.uniform(-60, 60), rng.uniform(-150, -6), rng.uniform(-24, 24), rng.uniform(-46, 6), rng.uniform(0.4, 0.85), rng.uniform(0.8, 2.2), rng.random()) for _ in range(80)]
    for i in range(58):
        t = i / 60; f = Frame(W, H); up = min(1.0, (t + 0.018) / 0.05); open_ = max(0.0, (t - 0.15) / 0.20)
        for born, r, life, w0 in ((0.0, 98, 0.44, 8.5), (0.06, 66, 0.36, 5.5)):
            m = (t - born) / life
            if 0 <= m < 1: e = 1 - (1 - m) ** 3; q = np.hypot(f.x - ox, (f.y - gy - 1) / 0.18); w = w0 * (1 - m); keep = grain > 1.4 * (m - 0.3); f.put((np.abs(q - 12 - r * e) <= w) & keep, WINE); f.put((np.abs(q - 12 - r * e) <= w * 0.6) & keep, HOT if m < 0.25 else RED)
        if open_ < 1:
            y = (gy + 3 - f.y) / 226.0; d = np.abs(f.x - ox - 3.0 * np.sin(y * 9 - t * 30)); half = (27.0 + 4.0 * np.sin(y * 13 - t * 44 + np.sign(f.x - ox)) + 2.2 * np.sin(y * 27 - t * 61)) * (1 - 0.32 * np.clip(y, 0, 1)) + 9.0 * np.exp(-y * 16); half = half * np.clip((up * 1.12 - y) / 0.12, 0, 1) ** 0.6
            hole = (34.0 * open_ ** 0.8) if open_ > 0 else -1.0; on = (y >= 0) & (half > 0.8) & (d >= hole + 3.0 * np.sin(y * 21 - t * 50)) & (grain > 1.5 * (open_ - 0.45)); white = max(0.0, 1 - t / 0.10)
            for share, col in ((1.0, WINE), (0.93, CRIM), (0.84, RED), (0.75, CRIM), (0.68, PITCH)): f.put(on & (d <= half * share), col)
            f.put(on & (d <= half * 0.68) & (np.sin(y * 34 - t * 74 + f.x * 0.42) > 0.72), DUSK)
            if white > 0:
                for share, col in ((0.60, RED), (0.50, HOT), (0.40, WHITE)): f.put(on & (d <= half * share * (0.35 + 0.65 * white ** 0.5)), col)
        for sd, born, x, tall, w, life, s in edge:   # licks that break away from the pillar
            q = (t - born) / life
            if 0 <= q < 1:
                z = math.sin(math.pi * min(1.0, 0.16 + 0.84 * q ** 0.75))
                for share, col in ((1.0, WINE), (0.80, CRIM), (0.56, PITCH), (0.22, RED)): tongue(f, ox + sd * (x + 20 * q), gy + 3 - 14 * q, tall * z * (0.7 + 0.3 * share), w * share * z, sd * 12 * q, t, s, col, 16)
        for x, vx, v, r, life in rock:
            q = t / life
            if q < 1: chip(f, ox + x + vx * t, min(gy + 5, gy - v * t + 440 * t * t), r * (1 - 0.3 * q), vx * t * 0.1 + r * 9, (120, 112, 124) if r < 2.4 else (84, 78, 92))
        fly(f, ox, gy - 6, t, ray, (WHITE, HOT, RED, CRIM), 240, 2.4)
        for born, x, y, vx, vy, life, r, kind in ash:
            q = (t - born) / life
            if 0 <= q < 1: f.disc(ox + x + vx * q, gy + y + vy * q, r * (1 - q) + 0.3, VIOLET if kind < 0.3 else CRIM if kind < 0.65 else RED if q < 0.5 else WINE)
        out.append(f)
    return out, (ox, gy)


def awake_lash():
    """... and the first cut of the other one: the sword comes down from over her head, black and red. The origin is her ground at home."""
    return ribbon("ashen_awakening", 1.555, 1.630, 560.0, (5.0, 5.1, 5.2, 5.3), (HOT, WHITE, RED, CRIM, PITCH), lambda u: 0.02 + 0.26 * math.sin(math.pi * u ** 0.9) ** 0.85, 30, seed=217)


def dash_dust():
    """Kicked off the stones by a foot that pushes away: dust thrown back (to the left) and a few low streaks."""
    rng = np.random.default_rng(13); W, H, cx, gy = 48, 22, 40.0, 18.0; out = []
    P = [(rng.uniform(-3, 3), -rng.uniform(8, 34), rng.uniform(1, 9), rng.uniform(0.55, 1.4), rng.uniform(0.22, 0.42)) for _ in range(20)]
    for i in range(26):
        t = i / 60; f = Frame(W, H)
        for x, vx, up, r, life in P:
            u = t / life
            if u < 1: f.disc(cx + x + vx * (1 - (1 - u) ** 2), gy - up * u, r * (1 - u) + 0.35, (150, 144, 146) if u < 0.3 else (112, 108, 114) if u < 0.65 else (84, 82, 92))
        out.append(f)
    return out, (cx, gy)


# Drawn one unit a cell: their radius or length is the sword's, which is a third longer than the one they were first drawn for (judge_white has no pixel of its own).
LARGER = ("strike_cut", "counter_cut", "counter_fell", "barrage_cut", "barrage_wave", "storm_wave", "judge_level", "harvest_fell", "iron_charge", "guill_hang", "judge_gather", "rip_arc", "wave_charge", "lance_gather", "judge_white")

if __name__ == "__main__":
    o = Path(sys.argv[1])
    for make in (strike_cut, steel_hit, rush_shades, counter_cut, counter_fell, nib_point, nib_burst, nib_scratch, riposte_cut, riposte_gold, rip_arc, scarlet_wave, wave_furrow, wave_charge, tendon_cut, tendon_hook, tendon_crack, fang_down, fang_up, iron_charge, iron_lift, iron_trail, iron_cut, iron_crack, barrage_stab, barrage_cut, barrage_wave, lance_gather, lance_cast, lance_burst, harvest_fell, harvest_reap, harvest_motes, guill_hang, guill_arc, guill_slam, guill_crack, storm_stab1, storm_stab2, storm_rise, storm_wave, judge_gather, judge_level, judge_slant, judge_bloom, judge_white, reign_line, reign_rise, reign_moon, reign_fall, reign_pillar, reign_aura, reign_crush, reign_marks, reign_cross, awake_lash, dash_dust):
        if sys.argv[2:] and make.__name__ not in sys.argv[2:]: continue   # only the named sheets
        fxkit.Z = 1.0 if make.__name__ in LARGER else 7.0 / 6.0; f, p = make(); save(o, make.__name__, f, 60, p)
