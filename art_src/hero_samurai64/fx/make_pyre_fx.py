"""Thiên Hỏa Phần Thành for the 64 x 64 samurai, in his own pixels (4.963 pt): the katana driven into the stones (sparks, chips, a burning hole),
a burning crack that runs through the floor from the blade to the enemy and pumps fire on each beat, and five eruptions of fire under the enemy,
each bigger than the one before, the last a column that goes up out of sight. No rings, domes or soft glow: tongues, streaks, chips, cracks.
FxFlip sheets; prints the data/karma_fx.json layers for vfx_karma_pyre.

  python -I make_pyre_fx.py <game root> [preview.png]
"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fxkit import PX, RAMP, canvas, put, rim, sheet

GAME = sys.argv[1]
STONE = [(30, 28, 34), (58, 56, 64), (96, 94, 102), (140, 138, 146)]
FR = 1.0 / 30.0                       # one sheet frame per game frame (33 ms)

# timing, seconds from the start of the action (the clip skill_pyre in rig/tools/wip/pyre.py is built on the same numbers)
T_SKY0, T_SKY1 = 0.21, 0.33          # the blade held up to the sky, the fire gathering on it
T_PLANT = 0.37                        # the point goes into the stones
T_VEIN0, T_VEIN1 = 0.39, 0.52         # the crack runs from the blade to the enemy
BEATS = [0.54, 0.66, 0.78, 0.90, 1.08]   # the eruptions (the damage lands with the last: impactMs 1080)
PRESS = [0.39, 0.60, 0.72, 0.84, 1.01]   # he presses the blade deeper: a pulse of fire leaves the blade and runs to the enemy
PULSE = 0.06                          # how long a pulse takes to cross the floor
T_PULL = 1.34                         # he pulls the blade out
T_END = 1.52

# geometry, art px: the hero's feet are at x 35.5 (the floor y 61.5), the point goes in at x 60, the enemy stands 561.6 pt (113.2 px) away
TIP_DX = 24.5
ENEMY_DX = 561.6 / PX
VEIN_LEN = int(round(ENEMY_DX - TIP_DX + 34))   # the crack ends past the enemy's far foot
ERUPT = [   # dx from the enemy's feet, peak height, half span of the tongues
    (-30, 40, 7), (18, 50, 8), (-12, 60, 9), (30, 72, 10), (-2, 130, 20)]
SKY_TSUBA = [(12.9, -55.5), (12.9, -57.0)]   # the tsuba from the hero's feet at T_SKY0 / T_SKY1 (the clip's hold), the blade at -84 deg


def heat_to_img(heat, im, cool=0):
    """Bands of the blood-fire ramp from a heat field (no gradients: five hard bands and a dark rim)."""
    c = np.where(heat > 0.8, 6, np.where(heat > 0.56, 5, np.where(heat > 0.36, 4, np.where(heat > 0.19, 3, 2))))
    c = np.clip(c - cool, 1, 6)
    on = heat > 0.0
    for i in range(1, 7):
        im[on & (c == i)] = (*RAMP[i], 255)


def tongue(heat, cx, base, w0, h, ph, t, level=1.0, amp=None, lean=0.0):
    """One tongue of fire: wide at the root, narrowing to a wavering tip (sways more near the tip); lean = how far (art px) the tip bends sideways."""
    H, W = heat.shape
    if h < 1.0 or w0 < 0.4:
        return
    amp = 0.085 * h if amp is None else amp
    for k in range(int(h) + 1):
        u = k / max(1.0, h)
        sway = amp * u ** 1.4 * math.sin(ph + t * 9.0 + u * 3.4) + 0.4 * amp * u ** 2 * math.sin(ph * 1.7 - t * 13.0 + u * 7.0) + lean * u ** 1.3
        hw = w0 * (1.0 - u) ** 0.7 * (1.0 + 0.14 * math.sin(t * 17.0 + k * 0.42 + ph) + 0.06 * math.sin(k * 1.1 - t * 23.0))
        if hw < 0.35:
            continue
        y = int(base - k)
        if not 0 <= y < H:
            continue
        x0, x1 = max(0, int(cx + sway - hw - 1)), min(W, int(cx + sway + hw + 2))
        xs = np.arange(x0, x1) + 0.5
        d = np.abs(xs - (cx + sway)) / hw
        v = np.where(d <= 1.0, (1.0 - u) ** 1.05 * (1.0 - 0.6 * d) * level, 0.0)
        h0 = heat[y, x0:x1]
        heat[y, x0:x1] = h0 + v - h0 * v


def torn(heat, cx, top, ph, t, n=2, size=1.6, reach=12.0):
    """Pieces that tear off the tip of a tongue and keep rising, small pointed flames that cool and shrink as they go."""
    for j in range(n):
        rise = (t * 55.0 + j * reach / n + ph * 7.0) % reach
        u = rise / reach
        if u > 0.65:
            continue
        bx = cx + 1.8 * math.sin(ph + t * 9.0 + 3.4 + j) + (j - 0.5) * 1.6
        tongue(heat, bx, top - 1.0 - rise, size * (1.0 - 0.5 * u), size * 3.6 * (1.0 - 0.5 * u), ph + j, t, 0.85 - 0.35 * u, amp=0.6)


def chips(im, x0, y0, t, n, seed, spread=40.0, up=110.0):
    """Broken stones thrown up out of the floor (dark grey with a lit top edge), falling back; gone once they land."""
    r = np.random.default_rng(seed)
    for i in range(n):
        vx, vy = float(r.uniform(-spread, spread)), -float(r.uniform(0.45, 1.0) * up)
        x, y = x0 + float(r.uniform(-3, 3)) + vx * t, y0 + vy * t + 700.0 * t * t
        if y > y0 - 1 or t > 0.6:
            continue
        w = 3 if i % 3 == 0 else 2
        for dx in range(w):
            put(im, x + dx, y, STONE[3] if dx == 0 else STONE[2]); put(im, x + dx, y + 1, STONE[1] if dx < w - 1 else STONE[0])


def sparks(im, x0, y0, t, n, seed, spread=70.0, speed=(60.0, 160.0), life=0.3):
    """Short white-hot streaks along their flight, cooling as they slow."""
    r = np.random.default_rng(seed)
    for i in range(n):
        a = math.radians(-90.0 + float(r.uniform(-spread, spread)))
        v = float(r.uniform(*speed))
        lt = life * float(r.uniform(0.6, 1.0))
        if t > lt:
            continue
        x, y = x0 + math.cos(a) * v * t, y0 + math.sin(a) * v * t + 120.0 * t * t
        dx, dy = math.cos(a), math.sin(a) + 240.0 * t / v
        nrm = math.hypot(dx, dy)
        c = 6 if t < 0.4 * lt else 5 if t < 0.7 * lt else 4
        for k in range(3 if t < 0.5 * lt else 2):
            xx, yy = int(round(x - dx / nrm * k)), int(round(y - dy / nrm * k))
            if 0 <= xx < im.shape[1] and 0 <= yy < im.shape[0] and im[yy, xx, 3] == 0:
                im[yy, xx] = (*RAMP[max(3, c - k)], 255)


# ---------------------------------------------------------------- the blade in the stones + the crack through the floor (one sheet, pivot = the point)
VX0, VW, VH, VBASE = 24, 24 + VEIN_LEN + 8, 64, 54     # canvas: the point at (VX0, VBASE)
_R = np.random.default_rng(3)
CRACK_Y = np.clip(np.cumsum(_R.choice([-1, 0, 0, 0, 1], VEIN_LEN + 1)), -1, 1)   # the crack wanders a pixel up and down
BRANCH = [(int(x), int(s)) for x, s in zip(_R.integers(6, VEIN_LEN - 4, 9), _R.choice([-1, 1], 9))]
LICK = np.convolve(_R.uniform(0, 1, VEIN_LEN + 40) ** 1.5, np.ones(3) / 3, "same")


def pulse_at(t, x):
    """How strongly the pulses of fire light the crack at x (art px from the point) at time t."""
    p = 0.0
    for k, t0 in enumerate(PRESS[1:], 1):
        s = (t - t0) / PULSE * VEIN_LEN            # the head of the pulse
        if -20 < s - x < 26 and t >= t0:
            p = max(p, (1.0 if k == 4 else 0.75) * (1.0 - max(0.0, s - x) / 26.0))
    return p


def vein(t):
    im = canvas(VW, VH)
    heat = np.zeros((VH, VW))
    grow = min(1.0, max(0.0, (t - T_VEIN0) / (T_VEIN1 - T_VEIN0))) ** 1.6
    front = grow * VEIN_LEN
    tl = t - BEATS[-1]                      # after the last eruption the crack cools
    cool = 0 if tl < 0.1 else 1 if tl < 0.22 else 2 if tl < 0.32 else 3
    alive = t < T_END - 0.03
    # the crack: a jagged line in the floor, white-hot inside, licked by short tongues (taller where a pulse passes)
    for x in range(int(front) + 1 if alive else 0):
        y = VBASE + 1 + int(CRACK_Y[x])
        p = pulse_at(t, x)
        hot = 0.95 if x > front - 6 and grow < 1.0 else 0.62 + 0.38 * p
        heat[y, VX0 + x] = max(heat[y, VX0 + x], hot)
        heat[y + 1, VX0 + x] = max(heat[y + 1, VX0 + x], 0.3 + 0.2 * p)
        lick = (1.0 + 4.0 * LICK[(x + int(t * 70)) % len(LICK)]) * (1.0 + 2.4 * p) * (0.4 if cool else 1.0)
        if x > front - 8 and grow < 1.0:
            lick += 7.0
        if x % 3 == 0 and lick > 1.5:
            tongue(heat, VX0 + x + 0.5, y, 1.3 + 0.5 * p, lick, x * 0.7, t, 0.75 + 0.3 * p)
    for bx, s in BRANCH:   # short side cracks
        if bx < front - 3 and alive:
            for k in range(1, 5):
                xx, yy = VX0 + bx + s * k, VBASE + 1 + int(CRACK_Y[bx]) + (k + 1) // 2
                if 0 <= xx < VW and yy < VH:
                    heat[yy, xx] = max(heat[yy, xx], 0.45 - 0.07 * k + 0.3 * pulse_at(t, bx))
    # the hole the blade went into: tongues on both sides of the steel, flaring each time he presses
    if T_PLANT <= t < T_PULL + 0.12:
        flare = 0.0
        for t0 in PRESS[1:]:
            if 0 <= t - t0 < 0.12:
                flare = max(flare, 1.0 - (t - t0) / 0.12)
        hole = 1.0 if t < T_PULL else 1.0 - (t - T_PULL) / 0.12
        for cx, w0, h0, ph in ((-3.0, 2.0, 7.0, 0.3), (3.5, 2.2, 9.0, 1.9), (-6.0, 1.4, 4.0, 3.1), (6.5, 1.5, 5.0, 4.2)):
            tongue(heat, VX0 + cx, VBASE, w0 * (1 + 0.4 * flare), h0 * hole * (1.0 + 1.3 * flare) * (1.6 if t < T_PLANT + 0.1 else 1.0), ph, t, 0.95)
        for k in range(-8, 9):   # the stone split either side of the point
            if abs(k) <= 8 * min(1.0, (t - T_PLANT) / 0.07):
                y = VBASE + 1 + (abs(k) // 4) * (1 if k % 2 else 0)
                heat[y, VX0 + k] = max(heat[y, VX0 + k], 0.8 - 0.04 * abs(k))
    heat_to_img(heat, im, cool)
    rim(im, RAMP[1])
    tp = t - T_PLANT
    if 0 <= tp < 0.034:   # the strike: a flat white-hot flash along the floor (a streak, not a ring)
        for k in range(-16, 17):
            put(im, VX0 + k, VBASE, RAMP[6] if abs(k) < 10 else RAMP[5])
            if abs(k) < 8:
                put(im, VX0 + k, VBASE - 1, RAMP[6 if abs(k) < 4 else 5]); put(im, VX0 + k, VBASE + 1, RAMP[5])
        for k in range(-6, 7):
            put(im, VX0 + k // 3, VBASE - 8 + abs(k), RAMP[6] if abs(k) < 3 else RAMP[5])   # and a short spurt straight up
    if 0 <= tp < 0.4:
        sparks(im, VX0, VBASE - 1, tp, 26, 11, 75.0, (70.0, 190.0), 0.36)
        chips(im, VX0, VBASE, tp, 7, 12, 45.0, 120.0)
    tq = t - T_PULL
    if 0 <= tq < 0.3:   # pulled out: a spurt of sparks from the hole
        sparks(im, VX0, VBASE - 1, tq, 14, 13, 30.0, (60.0, 150.0), 0.28)
    for k, t0 in enumerate(PRESS[1:], 1):   # sparks where the pulse reaches the enemy
        ta = t - (t0 + PULSE)
        if 0 <= ta < 0.2:
            sparks(im, VX0 + VEIN_LEN - 30, VBASE, ta, 6 + 3 * k, 20 + k, 50.0, (50.0, 120.0), 0.2)
    # rubble round the steel, in front of it: the stones the point broke (they stay until the end)
    if T_PLANT + 0.03 <= t < T_END - 0.03:
        for dx, dy, c in ((-3, 0, 1), (-2, -1, 2), (-2, 0, 1), (2, 0, 1), (3, -1, 2), (3, 0, 0), (4, 0, 1), (-4, 1, 0), (1, 1, 0), (-1, 1, 0)):
            put(im, VX0 + dx, VBASE + dy, STONE[c])
    return im


# ---------------------------------------------------------------- the blade raised to the sky, catching fire (pivot = the tsuba)
TW, TH, TX0, TY0 = 36, 76, 16, 64
BLADE = (2.3, -21.4)                   # tsuba -> tip at the top of the spring (art px)


def torch(t):
    """The fire gathers on the raised katana: tongues rising off its whole length and past the point, the steel white-hot inside them
    (it ends when the chop starts: the baked smear of the clip takes over)."""
    im = canvas(TW, TH)
    heat = np.zeros((TH, TW))
    g = min(1.0, max(0.0, (t - T_SKY0) / (T_SKY1 - T_SKY0)))
    for i, sb in enumerate((0.25, 0.42, 0.58, 0.74, 0.88, 1.0)):
        rx, ry = TX0 + BLADE[0] * sb, TY0 + BLADE[1] * sb
        h = (8.0 + 24.0 * sb) * (0.35 + 0.65 * g)
        tongue(heat, rx + (i % 2 - 0.5) * 2.0, ry + 2, 2.2 + 1.4 * g, h, i * 1.3, t, 1.0, amp=1.2 + 0.08 * h)
    for k in range(23):   # the steel inside the fire, white-hot
        u = k / 22.0
        x, y = int(TX0 + BLADE[0] * u), int(TY0 + BLADE[1] * u)
        if 0 <= y < TH:
            heat[y, x] = max(heat[y, x], 0.95)
    heat_to_img(heat, im)
    rim(im, RAMP[1])
    sparks(im, TX0 + BLADE[0], TY0 + BLADE[1] - 4, (t - T_SKY0) % 0.12, 5, int(t * 100), 25.0, (40.0, 90.0), 0.12)
    return im


# ---------------------------------------------------------------- the eruptions under the enemy
def erupt_layout(k):
    """Tongues of eruption k (centre offset, root half-width, share of the peak height, phase): the middle one the tallest, gaps between the tips."""
    _dx, h, s = ERUPT[k]
    r = np.random.default_rng(80 + k)
    n = 5 if k < 4 else 7
    out = []
    for i in range(n):
        f = (i / (n - 1)) * 2.0 - 1.0          # -1 .. 1 across the span
        share = 1.0 if i == n // 2 else (1.0 - 0.7 * abs(f) ** 0.9) * float(r.uniform(0.78, 1.0))
        cx = f * s + float(r.uniform(-0.8, 0.8))
        # the side tongues bend their tips in towards the middle: one column, not a fence
        out.append((cx, (2.4 + 0.12 * h ** 0.8) * (1.0 - 0.35 * abs(f)), share, float(r.uniform(0, 6.28)), -cx * (0.3 if k < 4 else 0.55)))
    return out


def erupt_size(k):
    _dx, h, s = ERUPT[k]
    return int(2 * s + 40), int(h * 1.22 + 26)


def envelope(k, tb, t):
    """(height share, width share, heat) of eruption k, tb s after its burst."""
    rest = 0.45 if k < 4 else 0.3
    peak = 2 if k < 4 else 3                # frames at full height (the last one holds longer)
    if tb < 0:
        return 0.1, 0.7, 1.1                # the floor splits: a bright crack, the first licks
    if tb < FR:
        return 0.9, 0.62, 1.1               # the jet: tall and narrow
    if tb < (1 + peak) * FR:
        return 1.0, 0.85, 0.98
    t1 = (1 + peak) * FR
    fall = 0.16 if k < 4 else 0.12
    if tb < t1 + fall:
        u = (tb - t1) / fall
        return 1.0 - (1.0 - rest) * u, 0.85 + 0.15 * u, 0.98 - 0.08 * u
    g = rest
    for t0 in BEATS[k + 1:]:                # every later beat stokes it again
        d = t - t0
        if 0 <= d < 0.16:
            g += 0.22 * (1.0 - d / 0.16) * (1.5 if t0 == BEATS[-1] else 1.0)
    return g * (0.9 + 0.1 * math.sin(t * 21.0 + k)), 1.0, 0.9


def jets(heat, cx0, base, hmax, span, tb, t, seed):
    """The burst: narrow tongues of white fire shooting up past the others."""
    r = np.random.default_rng(seed)
    for i in range(2 + int(span / 12)):
        x = cx0 + float(r.uniform(-span, span)) * 0.5
        tongue(heat, x, base, 1.6 + 0.025 * hmax, hmax * float(r.uniform(0.6, 1.1)) * (1.0 + 2.0 * tb), float(r.uniform(0, 6)), t, 0.85, amp=2.5)


def erupt(k, t):
    """Eruption k at time t (s from the start of the action): the floor splits, a jet of fire, the full tongues with stones thrown up, then it settles
    and keeps burning (flaring again with every later beat) and dies down at the end."""
    W, H = erupt_size(k)
    _dx, hmax, span = ERUPT[k]
    base = H - 8
    cx0 = W / 2
    im = canvas(W, H)
    heat = np.zeros((H, W))
    tb = t - BEATS[k]                       # from the burst
    if tb < -FR - 1e-6:
        return im
    g, wf, lvl = envelope(k, tb, t)
    fade = 1.0 if t < T_END - 0.2 else max(0.0, (T_END - t) / 0.2)
    g *= fade
    if tb >= 0:   # stones thrown up out of the floor (the fire is drawn over them)
        chips(im, cx0, base, tb, 5 + 2 * k if k < 4 else 16, 30 + k, 30.0 + 4 * span, 110.0 + 0.9 * hmax)
    for cx, w0, share, ph, lean in erupt_layout(k):
        h = hmax * share * g
        tongue(heat, cx0 + cx * (0.8 + 0.2 * wf), base, w0 * wf * min(1.0, 0.4 + 0.75 * g), h, ph, t, lvl, lean=lean * min(1.0, g + 0.3))
        if tb > 0.03 and h > 8:
            torn(heat, cx0 + cx, base - h, ph, t, 1 if k < 4 else 2, 0.9 + 0.008 * hmax, 5.0 + 0.12 * hmax)
    if 0 <= tb < 2 * FR:
        jets(heat, cx0, base, hmax, span, tb, t, 60 + k)
    body = max(0.0, 1.0 - max(0.0, tb - 3 * FR) / 0.08) if tb >= FR else 0.0
    if body > 0:   # at the peak the tongues stand on one body of fire (gone as it settles, so it never sits there as a mound)
        tongue(heat, cx0, base, span * 0.8 + 2.0, hmax * 0.45 * body, 1.3 + k, t, lvl * 0.72, amp=1.0)
    for x in range(int(-span - 6), int(span + 7)):   # the split in the floor under it
        xx = int(cx0 + x)
        if 0 <= xx < W:
            heat[base + 1, xx] = max(heat[base + 1, xx], (0.85 if tb < 0.2 else 0.55) * fade * (1.0 - abs(x) / (span + 8)) + 0.2 * fade)
    heat_to_img(heat, im, 0 if fade > 0.6 else 1)
    rim(im, RAMP[1])
    if tb >= 0:
        sparks(im, cx0, base - 4, tb, 10 + 4 * k if k < 4 else 40, 40 + k, 40.0, (80.0 + hmax, 160.0 + 2 * hmax), 0.32)
    if k == 4 and 0.12 < tb < 0.5:   # burning cinders falling back out of the sky over him
        r = np.random.default_rng(99)
        for i in range(30):
            x = cx0 + float(r.uniform(-W / 2 + 2, W / 2 - 2))
            y = float(r.uniform(-30, 20)) + (tb - 0.12) * float(r.uniform(140, 220))
            if 0 <= y < base - 2 and im[int(y), int(x), 3] == 0:
                put(im, x, y, RAMP[5 if i % 3 else 6]); put(im, x, y - 1, RAMP[3])
    return im


def frames_over(fn, t0, t1):
    out, t = [], t0
    while t < t1 - 1e-6:
        out.append((fn(t), int(round(FR * 1000))))
        t += FR
    return out


def main():
    built = {}
    built["pyre64_torch"] = sheet(GAME, "pyre64_torch", frames_over(torch, T_SKY0, T_SKY1 + 1e-3), (TX0, TY0))
    built["pyre64_vein"] = sheet(GAME, "pyre64_vein", frames_over(vein, T_PLANT, T_END), (VX0, VBASE))
    for k in range(5):
        W, H = erupt_size(k)
        built[f"pyre64_erupt{k + 1}"] = sheet(GAME, f"pyre64_erupt{k + 1}", frames_over(lambda t, k=k: erupt(k, t), BEATS[k] - FR, T_END), (W // 2, H - 8))
    p = round(PX, 3)
    layers = [{"fx": "pyre64_torch", "anchor": "hero_ground", "dx": round(SKY_TSUBA[0][0] * PX, 1), "dy": round(SKY_TSUBA[0][1] * PX, 1), "t": T_SKY0,
               "px": p, "z": 34, "to": "hero_ground", "to_dx": round(SKY_TSUBA[1][0] * PX, 1), "to_dy": round(SKY_TSUBA[1][1] * PX, 1), "travel": round(T_SKY1 - T_SKY0, 3)}]
    layers += [{"fx": "pyre64_vein", "anchor": "hero_ground", "dx": round(TIP_DX * PX, 1), "dy": round(-0.5 * PX, 1), "t": T_PLANT, "px": p, "z": 34,
                "shake": 6.0, "shakeT": T_PLANT}]
    for k in range(5):
        layers.append({"fx": f"pyre64_erupt{k + 1}", "anchor": "enemy_ground", "dx": round(ERUPT[k][0] * PX, 1), "dy": 0, "t": round(BEATS[k] - FR, 3),
                       "px": p, "z": 35 + (1 if k == 4 else 0), "shake": [4.0, 5.0, 6.0, 7.0, 13.0][k], "shakeT": BEATS[k]})
    print(json.dumps(layers))
    if len(sys.argv) > 2:
        rows = list(built.values())
        wmax = min(4000, max(r.width for r in rows))
        pv = Image.new("RGBA", (wmax, sum(r.height for r in rows) + 10 * len(rows)), (88, 94, 106, 255))
        y = 0
        for r in rows:
            pv.alpha_composite(r.crop((0, 0, min(r.width, wmax), r.height)), (0, y)); y += r.height + 10
        pv.resize((pv.width * 2, pv.height * 2), Image.NEAREST).save(sys.argv[2])


if __name__ == "__main__":
    main()
