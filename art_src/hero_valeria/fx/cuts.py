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


def spatter(rng, n, cone=(-150, -30), speed=(110, 330), life=(0.30, 0.62)):
    """Drops that go up into the air and come down again."""
    return [(rng.uniform(*cone), rng.uniform(*speed), rng.uniform(*life), rng.uniform(0.9, 2.3), rng.uniform(-10, 10)) for _ in range(n)]


def rain(f, cx, cy, t, group, fall=620.0):
    for a, v, life, r, x in group:
        if 0 < t < life:
            q = math.radians(a); at = lambda s: (cx + x + math.cos(q) * v * s, cy + math.sin(q) * v * s + fall * s * s / 2); u = t / life; (x1, y1), (x0, y0) = at(t), at(max(0.0, t - 0.028))
            f.line(x1, y1, x0, y0, 2 * r * (1 - 0.5 * u) + 1.2, 0.8, WINE); f.line(x1, y1, x0, y0, 2 * r * (1 - 0.6 * u), 0.3, HOT if u < 0.07 else RED if u < 0.6 else CRIM)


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


def judge_white():
    """One pale picture over the field, see-through, and the ghost of one. Drawn ten times as coarse as the rest: it has no detail."""
    out = []
    for alpha in (105, 36): f = Frame(28, 32); f.put(np.ones(f.x.shape, bool), WHITE, alpha); out.append(f)
    return out, (14, 16)


def ribbon(clip, a, b, stop, times, tones, wide, frames, room=24, stay=0.09, fade=0.22, seed=0):
    """The sword's own way between a and b as a burning ribbon, one colour set (edge, core, then inward); extra(f, t, o) may add more before and after it."""
    S, V, o = swept(clip, a, b, stop, times, room=room, wide=wide); L = b - a; grain = grain_of(np.random.default_rng(seed), *size_of(S)); out = []
    for i in range(frames):
        t = i / 60; f = Frame(*size_of(S)[::-1]); u = max(0.0, (t - L - stay) / fade); lit = (S <= t) & (grain > 1.5 * (u * 1.9 - 0.9 * S / L - 0.05)) & (V <= 1 - 0.5 * u)
        idx = np.minimum(4, np.select([V < 0.08, V < 0.22, V < 0.42, V < 0.74], [0, 1, 2, 3], 4) + min(2, int(2.6 * u)))
        for k, col in enumerate(tones): f.put(lit & (idx == k), col)
        out.append(f)
    return out, o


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
    for make in (strike_cut, steel_hit, rush_shades, counter_cut, counter_fell, riposte_cut, rip_arc, scarlet_wave, wave_charge, iron_cut, awake_lash, dash_dust):
        if sys.argv[2:] and make.__name__ not in sys.argv[2:]: continue   # only the named sheets
        fxkit.Z = 1.0 if make.__name__ in LARGER else 7.0 / 6.0; f, p = make(); save(o, make.__name__, f, 60, p)
