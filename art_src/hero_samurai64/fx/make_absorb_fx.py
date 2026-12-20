"""Tàn Tro Hấp Thụ for the 64 x 64 samurai, in his own pixels (4.963 pt): the katana held out at the enemy, the Nghiệp Hỏa torn off its body in one
stream of fire per stack absorbed, running in to the point and along the steel, gathered on the upright blade when he yanks it back, run down
the steel into his chest, then the heal: warm gold fire flaring up his body (behind him) with sparks and ash rising (in front). No rings, domes
or soft glow: tongues, streams, streaks, sparks. The blade positions come from the clip (rig/tools/clips/absorb.py, else wip/absorb.py).
FxFlip sheets; prints the data/karma_fx.json layers for vfx_karma_absorb.

  python -I make_absorb_fx.py <game root> [preview.png]
"""
import importlib.util, json, math, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fxkit import PX, RAMP, canvas, put, rim, sheet

GAME = sys.argv[1]
HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "rig" / "tools"
FR = 1.0 / 30.0                       # one sheet frame per game frame (33 ms)
# warm gold for the heal (dark rim -> white)
HEAL = [(54, 26, 8), (122, 64, 14), (196, 120, 30), (240, 178, 56), (255, 222, 120), (255, 246, 200), (255, 255, 240)]
ASH = [(70, 66, 66), (128, 122, 118), (186, 180, 172), (232, 228, 220)]

# timing, seconds from the start of the action (the clip skill_absorb is built on the same numbers)
T_SUMMON = 0.20                       # the point is on him: his Nghiệp Hỏa flares up where it will be torn out
T_TEAR = [0.27, 0.32, 0.37]           # stream k tears off his body ...
TRAVEL = 0.12                         # ... and reaches the point this much later
T_RELEASE = [0.605, 0.615, 0.625]     # the yank: the streams let go of him ...
T_IN = 0.685                          # ... and are pulled in to the point
T_TORCH = (0.70, 0.80)                # all the fire on the upright blade
T_DRINK = (0.80, 0.865)               # it runs down the steel into his hands and chest
T_HEAL = 0.88                         # the impact (impactMs 880): the heal flares up his body
T_END = 1.45

# geometry, art px from the hero's ground point (y down); the enemy stands 561.6 pt (113.2 px) away
ENEMY_DX = 561.6 / PX
ROOTS = [(-8.0, -38.0), (-15.0, -56.0), (-5.0, -19.0)]   # where each stream is torn out of the enemy (from its ground point)
BOW = [1.5, 4.0, -2.0]                # how far each stream's middle bows up (+) or down (-)
WIDTH = [2.2, 1.8, 1.8]                # half width of each stream's hot core
DROP = [3.4, 2.9, 2.9]                 # root half width of the chunks of fire riding it


def load_clip():
    if not (TOOLS / "clips" / "absorb.py").exists() and not os.environ.get("RIG_EXTRA_CLIPS"):
        os.environ["RIG_EXTRA_CLIPS"] = str(TOOLS / "wip" / "absorb.py")
    argv = sys.argv
    sys.argv = ["build_rig64.py", str(HERE.parent / "source"), str(HERE / "_unused"), "6"]
    spec = importlib.util.spec_from_file_location("rig64", TOOLS / "build_rig64.py")
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    sys.argv = argv
    b.W0 = b.fk({})
    return b, b.anims()["skill_absorb"]["_vals"]


RIG, VALS = load_clip()
GROUND = np.array([35.5, 61.5])


def blade(t, f=1.0):
    """A point of the katana (0 = tsuba, 1 = tip) at time t, art px from his ground point."""
    return RIG.blade_at(RIG.sample(VALS, t), f) - GROUND


# ---------------------------------------------------------------- heat field helpers (hard bands, no gradients)
def bands(heat, im, ramp, cool=0):
    c = np.where(heat > 0.8, 6, np.where(heat > 0.56, 5, np.where(heat > 0.36, 4, np.where(heat > 0.19, 3, 2))))
    c = np.clip(c - cool, 1, 6)
    on = heat > 0.0
    for i in range(1, 7):
        im[on & (c == i)] = (*ramp[i], 255)


def tongue(heat, cx, base, w0, h, ph, t, level=1.0, amp=None, lean=0.0):
    """One tongue of fire: wide at the root, narrowing to a wavering tip; lean = how far (art px) the tip bends sideways."""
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
        if x1 <= x0:
            continue
        xs = np.arange(x0, x1) + 0.5
        d = np.abs(xs - (cx + sway)) / hw
        v = np.where(d <= 1.0, (1.0 - u) ** 1.05 * (1.0 - 0.6 * d) * level, 0.0)
        h0 = heat[y, x0:x1]
        heat[y, x0:x1] = h0 + v - h0 * v


def dtongue(heat, bx, by, dx, dy, w0, h, ph, t, level=1.0, amp=None, bend=0.0):
    """A tongue of fire from (bx, by) along the unit direction (dx, dy), h long, wide and hot at the root, narrowing to a wavering tip;
    bend = how far (art px) the tip curls to the normal side (-dy, dx): up for a flame pointing at the samurai's back, right for one pointing up."""
    H, W = heat.shape
    if h < 1.0 or w0 < 0.4:
        return
    amp = 0.085 * h if amp is None else amp
    nx, ny = -dy, dx
    r = w0 + abs(amp) + abs(bend) + 2.0
    xs, ys = (bx, bx + dx * h), (by, by + dy * h)
    x0, x1 = max(0, int(min(xs) - r)), min(W, int(max(xs) + r) + 1)
    y0, y1 = max(0, int(min(ys) - r)), min(H, int(max(ys) + r) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
    qx, qy = X - bx, Y - by
    u = (qx * dx + qy * dy) / h
    uc = np.clip(u, 0.0, 1.0)
    v = qx * nx + qy * ny
    sway = amp * uc ** 1.4 * np.sin(ph + t * 9.0 + uc * 3.4) + 0.4 * amp * uc ** 2 * np.sin(ph * 1.7 - t * 13.0 + uc * 7.0) + bend * uc ** 1.3
    hw = w0 * (1.0 - uc) ** 0.7 * (1.0 + 0.14 * np.sin(t * 17.0 + uc * h * 0.42 + ph))
    d = np.abs(v - sway) / np.maximum(hw, 1e-3)
    val = np.where((u >= -0.6 / h) & (u <= 1.0) & (d <= 1.0) & (hw >= 0.35), (1.0 - uc) ** 1.05 * (1.0 - 0.6 * d) * level, 0.0)
    h0 = heat[y0:y1, x0:x1]
    heat[y0:y1, x0:x1] = h0 + val - h0 * val


def blob(heat, x, y, r, level):
    """A hot knot of radius r (the head of a stream, the fire on the point)."""
    H, W = heat.shape
    for yy in range(max(0, int(y - r - 1)), min(H, int(y + r + 2))):
        for xx in range(max(0, int(x - r - 1)), min(W, int(x + r + 2))):
            d = math.hypot(xx + 0.5 - x, yy + 0.5 - y) / max(0.5, r)
            if d <= 1.0:
                heat[yy, xx] = max(heat[yy, xx], level * (1.0 - 0.55 * d))


def sparks(im, x0, y0, t, n, seed, ang, spread, speed, life, grav=120.0, ramp=RAMP):
    """Short white-hot streaks along their flight (direction ang degrees, y down), cooling as they slow."""
    r = np.random.default_rng(seed)
    for i in range(n):
        a = math.radians(ang + float(r.uniform(-spread, spread)))
        v = float(r.uniform(*speed))
        lt = life * float(r.uniform(0.6, 1.0))
        if t > lt or t < 0:
            continue
        x, y = x0 + math.cos(a) * v * t, y0 + math.sin(a) * v * t + grav * t * t
        dx, dy = math.cos(a), math.sin(a) + 2.0 * grav * t / v
        nrm = math.hypot(dx, dy)
        c = 6 if t < 0.4 * lt else 5 if t < 0.7 * lt else 4
        for k in range(3 if t < 0.5 * lt else 2):
            xx, yy = int(round(x - dx / nrm * k)), int(round(y - dy / nrm * k))
            if 0 <= xx < im.shape[1] and 0 <= yy < im.shape[0] and im[yy, xx, 3] == 0:
                im[yy, xx] = (*ramp[max(3, c - k)], 255)


def ease_in(u):
    return u * u


def ease_io(u):
    return u * u * (3 - 2 * u)


def clamp01(u):
    return min(1.0, max(0.0, u))


# ---------------------------------------------------------------- the streams (one sheet per stream, pivot = his ground point)
SX0, SY0 = 8, 92                       # his ground point in the canvas
SW, SH = int(ENEMY_DX + 30 + SX0), 100


def root_of(k):
    return np.array([ENEMY_DX + ROOTS[k][0], ROOTS[k][1]])


def path(k, t, s):
    """The point at s (0 = the enemy, 1 = the katana's point) of stream k at time t: a bowed curve that whips like a rope."""
    a, b = root_of(k), blade(min(t, T_IN + 0.02), 1.0) + np.array([1.0, 0.0])
    d = b - a
    n = np.array([d[1], -d[0]]) / max(1e-6, np.linalg.norm(d))   # the normal pointing up
    if n[1] > 0:
        n = -n
    c = (a + b) / 2 + n * BOW[k] * 2.0
    p = (1 - s) ** 2 * a + 2 * (1 - s) * s * c + s * s * b
    wave = 1.2 * math.sin(math.pi * s) * math.sin(2 * math.pi * 1.3 * s - t * 15.0 + 0.7 * k)
    return p + n * wave


def span(k, t):
    """(tail, head) of stream k along its path at time t."""
    head = ease_io(clamp01((t - T_TEAR[k]) / TRAVEL))
    tail = ease_in(clamp01((t - T_RELEASE[k]) / (T_IN - T_RELEASE[k])))
    return tail, head


def tangent(k, t, s):
    """Unit direction of stream k at s, towards the samurai."""
    d = path(k, t, min(1.0, s + 0.02)) - path(k, t, max(0.0, s - 0.02))
    return d / max(1e-6, float(np.linalg.norm(d)))


def stream(k, t):
    im = canvas(SW, SH)
    heat = np.zeros((SH, SW))
    o = np.array([SX0, SY0])
    rt = root_of(k) + o
    tail, head = span(k, t)
    # his Nghiệp Hỏa flares up where it will be torn out (tongues rising off his body), then is ripped out sideways towards the samurai
    # (the wound), and dies when it lets go
    if T_SUMMON <= t < T_RELEASE[k] + 0.1:
        if t < T_TEAR[k]:
            g = 0.35 + 0.65 * clamp01((t - T_SUMMON) / (T_TEAR[k] - T_SUMMON))
            for j, (dx, dy, h0, w0) in enumerate(((0.0, 0.0, 15.0, 3.1), (-2.5, 4.0, 10.0, 2.4), (2.5, -3.5, 11.0, 2.4), (1.0, 7.5, 7.0, 1.9))):
                tongue(heat, rt[0] + dx, rt[1] + dy + 2, w0, h0 * g, j * 1.7 + k, t, 0.95, lean=-0.3 * h0 * g)
        else:
            g = 1.0 + 0.18 * math.sin(t * 40.0 + k) if t < T_RELEASE[k] else 1.0 - (t - T_RELEASE[k]) / 0.1
            dv = tangent(k, t, 0.0) if t < T_RELEASE[k] else np.array([-1.0, 0.0])
            for j, (dx, dy, h0, w0, up) in enumerate(((0.0, 0.0, 20.0, 3.6, 0.15), (1.5, -5.0, 14.0, 2.6, 0.7), (1.0, 5.0, 12.0, 2.5, 0.35),
                                                      (3.0, -1.5, 9.0, 2.0, 1.1))):
                ux, uy = dv[0], dv[1] - up                   # sucked out towards him, the fire still rising
                nrm = math.hypot(ux, uy)
                dtongue(heat, rt[0] + dx, rt[1] + dy, ux / nrm, uy / nrm, w0 * min(1.0, 0.4 + g), h0 * g, j * 1.9 + k, t, 1.0, amp=1.5, bend=-1.5)
    # the stream: a hot core from the wound to the point, and chunks of fire riding it towards him, each a fat white-hot head with its
    # tail streaming back; a few tongues rise off the top and tear away
    if head > 0 and tail < 1:
        L = sum(np.linalg.norm(path(k, t, (i + 1) / 40) - path(k, t, i / 40)) for i in range(40))
        n = max(8, int(L * (head - tail) / 0.6))
        for i in range(n + 1):
            s = tail + (head - tail) * i / n
            p = path(k, t, s) + o
            w = WIDTH[k] * (0.85 + 0.3 * math.sin(2 * math.pi * (s * 5.0 - t * 11.0) + k))
            if tail > 0:
                w *= 0.4 + 0.6 * clamp01((s - tail) / 0.15)
            blob(heat, p[0], p[1], w, 0.95)
        nd = 7
        for j in range(nd):
            s = ((j + 0.31 * k) / nd + t * 1.9) % 1.0
            if not tail + 0.06 < s < head - 0.02:
                continue
            p = path(k, t, s) + o
            dv = -tangent(k, t, s)
            nz = 0.5 + 0.5 * math.sin(j * 2.3 + k * 1.7)
            dtongue(heat, p[0], p[1], dv[0], dv[1], DROP[k] * (0.8 + 0.35 * nz), (11.0 + 8.0 * nz) * (0.6 + 0.4 * min(1.0, s * 3.0)), j * 1.3 + k, t, 1.0,
                    amp=1.3, bend=-1.6)
        if head < 1.0:                           # racing out: a fireball head with a long tail
            p = path(k, t, head) + o
            dv = -tangent(k, t, head)
            dtongue(heat, p[0] + dv[0] * -2, p[1] + dv[1] * -2, dv[0], dv[1], DROP[k] * 1.35, 24.0, 0.7 + k, t, 1.0, amp=1.5, bend=-2.0)
        for j in range(5):                       # tongues rising off it, trailing back towards the enemy, their tips torn off
            s = ((j + 0.5 + 0.23 * k) / 5.0 + t * 1.9) % 1.0
            if not tail + 0.08 < s < head - 0.08:
                continue
            p = path(k, t, s) + o
            nz = 0.5 + 0.5 * math.sin(j * 3.1 + k)
            h = (5.0 + 5.0 * nz) * (0.85 + 0.25 * math.sin(t * 19.0 + j))
            tongue(heat, p[0], p[1] - WIDTH[k] * 0.5, 1.5 + 0.4 * nz, h, j * 0.9 + k, t, 0.85, lean=0.6 * h)
            rise = (t * 40.0 + j * 3.0) % 9.0
            if rise < 6.0:
                blob(heat, p[0] + 0.6 * h + rise * 0.8, p[1] - WIDTH[k] - h - 1.0 - rise, 0.9 - 0.08 * rise, 0.5)
    bands(heat, im, RAMP)
    rim(im, RAMP[1])
    # sparks: torn out of his body, at the point when the head arrives, and where it lets go
    sparks(im, rt[0] - 2, rt[1], t - T_TEAR[k], 20, 10 + k, 185.0, 45.0, (70.0, 170.0), 0.3, 40.0)
    tp = blade(min(t, T_IN), 1.0) + o
    sparks(im, tp[0], tp[1], t - (T_TEAR[k] + TRAVEL), 14, 20 + k, -120.0, 70.0, (50.0, 130.0), 0.24, 140.0)
    sparks(im, rt[0], rt[1], t - T_RELEASE[k], 16, 30 + k, 180.0, 70.0, (40.0, 140.0), 0.28, 60.0)
    if 0 <= t - T_TEAR[k] < 2 * FR:              # the tear: a white-hot spurt out of him towards the samurai (a streak, not a ring)
        ln = 12 if t - T_TEAR[k] < FR else 7
        for x in range(-ln, 2):
            put(im, rt[0] + x, rt[1], RAMP[6]); put(im, rt[0] + x, rt[1] - 1, RAMP[5 if x > -ln + 3 else 4]); put(im, rt[0] + x, rt[1] + 1, RAMP[5 if x > -ln + 3 else 4])
    return im


# ---------------------------------------------------------------- the fire on the blade, gathered and drunk (pivot = his ground point)
BX0, BY0 = 14, 104
BW, BH = 84, 112


def blade_fire(n, t):
    """The streams run along the steel from the point to the hilt and the fire grows as each arrives (n streams), trails the yank, stands as a
    torch on the upright blade, then runs down into his hands and chest."""
    im = canvas(BW, BH)
    heat = np.zeros((BH, BW))
    o = np.array([BX0, BY0])
    arrived = sum(1 for k in range(n) if t >= T_TEAR[k] + TRAVEL)
    power = 0.55 + 0.25 * max(0, arrived - 1) + 0.12 * (n - 1) * (1.0 if t >= T_TORCH[0] else 0.0)
    ts, tp = blade(t, 0.0) + o, blade(t, 1.0) + o
    ts0, tp0 = blade(t - FR, 0.0) + o, blade(t - FR, 1.0) + o
    t0 = T_TEAR[0] + TRAVEL
    if t < t0 or t >= T_DRINK[1] + FR:
        return im
    if t < T_TORCH[0]:
        lit = ease_io(clamp01((t - t0) / 0.14))        # how far the fire has run down the steel from the point
        lo, hi = 1.0 - lit, 1.0
    elif t < T_DRINK[0]:
        lo, hi = 0.0, 1.0
    else:
        u = clamp01((t - T_DRINK[0]) / (T_DRINK[1] - T_DRINK[0]))
        lo, hi = 0.0, 1.0 - ease_in(u)                   # drunk: the top of the fire runs down to the tsuba
    torch = 1.0 if T_TORCH[0] <= t < T_DRINK[0] else 0.0
    for i in range(23):                                  # the steel inside the fire, white-hot
        f = i / 22.0
        if lo - 0.02 <= f <= hi + 0.02:
            p = ts + (tp - ts) * f
            if 0 <= int(p[1]) < BH and 0 <= int(p[0]) < BW:
                heat[int(p[1]), int(p[0])] = max(heat[int(p[1]), int(p[0])], 0.95)
    nt = 9
    drink = clamp01((t - T_DRINK[0]) / (T_DRINK[1] - T_DRINK[0])) if t >= T_DRINK[0] else 0.0
    for j in range(nt):                                  # tongues rising off the lit part of the blade
        f = lo + (hi - lo) * (j + 0.5) / nt
        p = ts + (tp - ts) * f
        q = ts0 + (tp0 - ts0) * f
        vx = float(p[0] - q[0])                          # the blade's motion this frame: the fire trails it
        nz = 0.5 + 0.5 * math.sin(j * 2.3 + 0.7)
        if torch or drink > 0:                           # the upright blade: wide tongues leaning out to both sides, taller towards the point
            side = 1.0 if j % 2 else -1.0
            h = (8.0 + 14.0 * f) * power * (0.85 + 0.2 * math.sin(t * 19.0 + j)) * (1.0 - 0.75 * drink)
            w0 = (1.8 + 0.6 * power) * (1.0 - 0.4 * drink)
            lean = side * (3.0 + 5.0 * f) * power * (1.0 - drink) - 7.0 * drink   # drunk: sucked in towards his chest
            lvl = 0.78
        else:
            h = (4.0 + 7.0 * nz) * power * (0.8 + 0.3 * math.sin(t * 21.0 + j))
            w0 = 1.3 + 0.7 * power
            lean = -0.8 * vx - 0.12 * h
            lvl = 0.95
        tongue(heat, p[0], p[1] + 1, w0, h, j * 1.3, t, lvl, amp=0.8 + 0.06 * h, lean=lean)
    if torch:                                            # past the point, the tallest, its tip tearing off
        h = 30.0 * power * (0.9 + 0.1 * math.sin(t * 17.0))
        tongue(heat, tp[0], tp[1] + 3, 2.4 + 0.8 * power, h, 4.1, t, 0.92, amp=2.0)
        for j in range(3):
            rise = (t * 60.0 + j * 5.0) % 14.0
            if rise < 10.0:
                tongue(heat, tp[0] + 2.0 * math.sin(t * 9.0 + j * 2.0) + (j - 1) * 2.5, tp[1] - h - rise, 1.8 * (1 - 0.05 * rise), 6.0 * (1 - 0.05 * rise),
                       j, t, 0.8 - 0.04 * rise, amp=0.6)
    if t < T_TORCH[0]:                                   # the knot of fire on the point where the streams come in
        blob(heat, tp[0], tp[1], 1.8 + 0.5 * arrived, 1.0)
    if t >= T_DRINK[0]:                                  # the knot sliding down the steel into his hands
        p = ts + (tp - ts) * hi
        blob(heat, p[0], p[1], 2.6, 1.0)
    bands(heat, im, RAMP)
    rim(im, RAMP[1])
    for k in range(n):
        sparks(im, tp[0], tp[1], t - (T_TEAR[k] + TRAVEL), 8, 50 + k, -100.0, 60.0, (40.0, 100.0), 0.2, 120.0)
    if torch:
        sparks(im, tp[0], tp[1] - 24, (t - T_TORCH[0]) % 0.1, 8, int(t * 100), -90.0, 35.0, (40.0, 100.0), 0.1, 40.0)
    return im


# ---------------------------------------------------------------- the heal: gold fire flaring up his body (behind him) + sparks and ash (in front)
HX0, HY0 = 40, 162
HW, HH = 84, 170
CHEST = np.array([7.0, -33.0])         # where the fire goes into him (his chest, from his ground point)


def heal_back(n, t):
    """Warm gold fire flaring up his body, behind him: tall tongues shoot up from his feet past his head (the middle ones tallest, their tips
    leaning in over him, gaps between them), then the whole fire leaves the floor and rises up him and away, shrinking, its tips torn off
    (n stacks: taller, more tongues)."""
    im = canvas(HW, HH)
    heat = np.zeros((HH, HW))
    tb = t - T_HEAL
    if tb < 0 or tb > 0.42:
        return im
    top = 76.0 + 12.0 * n
    lay = [(-14.0, 0.52, 2.3, 0.9, 0.00), (-6.5, 0.86, 2.7, 2.6, 0.03), (1.5, 1.0, 3.0, 4.1, 0.0), (9.0, 0.8, 2.7, 0.3, 0.02), (16.0, 0.5, 2.2, 5.2, 0.05),
           (-21.0, 0.32, 1.8, 1.5, 0.06), (22.0, 0.3, 1.8, 4.6, 0.04)][:3 + 2 * n] if n < 3 else \
          [(-14.0, 0.52, 2.3, 0.9, 0.00), (-6.5, 0.86, 2.7, 2.6, 0.03), (1.5, 1.0, 3.0, 4.1, 0.0), (9.0, 0.8, 2.7, 0.3, 0.02), (16.0, 0.5, 2.2, 5.2, 0.05),
           (-21.0, 0.32, 1.8, 1.5, 0.06), (22.0, 0.3, 1.8, 4.6, 0.04)]
    grow = ease_io(clamp01(tb / 0.09))                    # up his body in three frames
    if tb < 0.12:                                         # a ragged bed of short flames at his feet while it shoots up
        for j in range(9):
            dx = -16.0 + j * 4.0
            h = (4.0 + 6.0 * (0.5 + 0.5 * math.sin(j * 2.1 + 0.4))) * grow * (1.0 - tb / 0.12)
            tongue(heat, HX0 + 2.0 + dx, HY0, 1.9, h, j * 1.1, t, 0.62, amp=0.8, lean=-dx * 0.08)
    for j, (dx, share, w0, ph, late) in enumerate(lay):
        u = clamp01((tb - 0.1 - late) / 0.24)            # then it leaves the floor and rises away, shrinking
        lift = (u ** 1.3) * (top * share * 0.9 + 30.0)
        h = top * share * grow * (1.0 - 0.92 * u) * (0.88 + 0.12 * math.sin(t * 23.0 + ph))
        if u >= 1.0:
            continue
        cx, ww = HX0 + 2.0 + dx * (1.0 - 0.3 * u), 1.2 * w0 * (1.0 - 0.45 * u)
        tongue(heat, cx, HY0 - lift, ww, h, ph, t, 0.88 - 0.2 * u, amp=1.4 + 0.03 * h, lean=-dx * 0.22)
        if lift > 1.0:                                    # off the floor its root closes to a point under it: a flame torn loose, not a bar
            dtongue(heat, cx, HY0 - lift, 0.0, 1.0, ww, min(9.0, 0.3 * h + 2.0), ph, t, 0.7 - 0.2 * u, amp=0.5)
        v = (tb - 0.06 - late) / 0.3                      # its tip tears off and keeps rising
        if 0 <= v < 1 and share > 0.6:
            y = HY0 - lift - top * share * 0.8 - v * (22.0 + 12.0 * share)
            tongue(heat, HX0 + 2.0 + dx * 0.6 + 1.5 * math.sin(ph + v * 6.0), y, (2.0 + 0.3 * n) * (1.0 - 0.5 * v), 11.0 * (1.0 - 0.45 * v),
                   ph, t, 0.8 - 0.3 * v, amp=1.2)
    bands(heat, im, HEAL)
    rim(im, HEAL[0])
    return im


def heal_front(n, t):
    """In front of him: the fire going into his chest (a white-hot star of streaks), quick streaks running up his body, gold sparks, then ash rising."""
    im = canvas(HW, HH)
    o = np.array([HX0, HY0])
    c = CHEST + o
    tf = t - (T_DRINK[1] - 0.01)
    if 0 <= tf < 4 * FR:                               # the star at the chest: vertical and level spikes, no ring
        big = tf < 2 * FR
        lv, lh = (14 + 3 * n, 9 + 2 * n) if big else (9 + 2 * n, 6 + n)
        for k in range(-lv, lv + 1):                    # the spikes taper: two pixels thick near the middle, gold at the ends
            col = HEAL[6] if abs(k) < lv * 0.45 else HEAL[5] if abs(k) < lv * 0.75 else HEAL[3]
            put(im, c[0], c[1] + k, col)
            if abs(k) < lv * 0.55:
                put(im, c[0] + 1, c[1] + k, HEAL[5] if abs(k) > 2 else HEAL[6])
        for k in range(-lh, lh + 1):
            col = HEAL[6] if abs(k) < lh * 0.45 else HEAL[5] if abs(k) < lh * 0.75 else HEAL[3]
            put(im, c[0] + k, c[1], col)
            if abs(k) < lh * 0.55:
                put(im, c[0] + k, c[1] + 1, HEAL[5] if abs(k) > 2 else HEAL[6])
        if big:
            for k in range(-3, 4):
                put(im, c[0] + k, c[1] + k, HEAL[5]); put(im, c[0] + k, c[1] - k, HEAL[5])
    tb = t - T_HEAL
    if tb >= 0:
        sparks(im, o[0] + 2, o[1] - 8, tb, 10 + 4 * n, 70, -90.0, 30.0, (80.0, 180.0), 0.45, -30.0, HEAL)
        sparks(im, o[0] + 2, o[1] - 44, tb - 0.05, 10 + 4 * n, 71, -90.0, 45.0, (40.0, 110.0), 0.4, -20.0, HEAL)
        r = np.random.default_rng(90)                   # ash: grey flakes and embers drifting up (Tàn Tro)
        for i in range(14 + 6 * n):
            t0 = float(r.uniform(0.05, 0.25))
            u = tb - t0
            life = float(r.uniform(0.3, 0.5))
            if not 0 <= u < life:
                continue
            x = o[0] + float(r.uniform(-16, 18)) + 2.0 * math.sin(u * 9.0 + i)
            y = o[1] - float(r.uniform(14, 60)) - u * float(r.uniform(30, 70))
            col = ASH[int(r.integers(1, 4))] if i % 3 else HEAL[4]
            put(im, x, y, col)
            if i % 4 == 0:
                put(im, x + 1, y, ASH[1])
    return im


def frames_over(fn, t0, t1):
    out, t = [], t0
    while t < t1 - 1e-6:
        out.append((fn(t), int(round(FR * 1000))))
        t += FR
    return out


def grid(t):
    """A sheet starts on a game frame (FR steps from the action start): its layer is then started half a frame early (a Timer fires on the
    first frame at or past its delay), so sheet frame j shows on game frame start / FR + j, together with the rig clip."""
    return math.floor(t / FR + 1e-6) * FR


def main():
    built = {}
    s0, b0, h0, f0 = grid(T_SUMMON), grid(T_TEAR[0] + TRAVEL - FR), grid(T_HEAL), grid(T_DRINK[1] - 0.01)
    for k in range(3):
        built[f"absorb64_stream{k + 1}"] = sheet(GAME, f"absorb64_stream{k + 1}", frames_over(lambda t, k=k: stream(k, t), s0, T_IN + 2 * FR), (SX0, SY0))
    for n in (1, 2, 3):
        built[f"absorb64_blade{n}"] = sheet(GAME, f"absorb64_blade{n}", frames_over(lambda t, n=n: blade_fire(n, t), b0, T_DRINK[1] + 2 * FR), (BX0, BY0))
        built[f"absorb64_heal{n}"] = sheet(GAME, f"absorb64_heal{n}", frames_over(lambda t, n=n: heal_back(n, t), h0, T_HEAL + 0.42), (HX0, HY0))
        built[f"absorb64_lift{n}"] = sheet(GAME, f"absorb64_lift{n}", frames_over(lambda t, n=n: heal_front(n, t), f0, T_END), (HX0, HY0))
    p = round(PX, 3)
    lead = FR / 2
    layers = []
    for k in range(3):   # one stream per stack absorbed (FxLayers: minStacks)
        layers.append({"fx": f"absorb64_stream{k + 1}", "anchor": "hero_ground", "t": round(s0 - lead, 3), "px": p, "z": 34 + k, "minStacks": k + 1,
                       "shake": 3.0 + k, "shakeT": T_TEAR[k]})
    for n in (1, 2, 3):   # the fire gathered and the heal: one sheet per count absorbed (1, 2, 3+)
        rng = {"minStacks": n} if n == 3 else {"minStacks": n, "maxStacks": n}
        layers.append({"fx": f"absorb64_blade{n}", "anchor": "hero_ground", "t": round(b0 - lead, 3), "px": p, "z": 37, **rng, "shake": 5.0, "shakeT": T_RELEASE[0]})
        layers.append({"fx": f"absorb64_heal{n}", "anchor": "hero_ground", "t": round(h0 - lead, 3), "px": p, "behind": "hero", **rng, "shake": 4.0 + n, "shakeT": T_HEAL})
        layers.append({"fx": f"absorb64_lift{n}", "anchor": "hero_ground", "t": round(f0 - lead, 3), "px": p, "z": 38, **rng})
    print(json.dumps(layers))
    if len(sys.argv) > 2:
        rows = list(built.values())
        wmax = min(4000, max(r.width for r in rows))
        pv = Image.new("RGBA", (wmax, sum(r.height for r in rows) + 10 * len(rows)), (88, 94, 106, 255))
        y = 0
        for r in rows:
            pv.alpha_composite(r.crop((0, 0, min(r.width, wmax), r.height)), (0, y)); y += r.height + 10
        pv.save(sys.argv[2])


if __name__ == "__main__":
    main()
