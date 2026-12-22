"""Bất Diệt Hỏa Thân for the 64 x 64 samurai, in his own pixels (4.963 pt). The cast: the point driven into the stones (a flat white-hot streak,
sparks, chips), the fire climbing out of the hole up the planted blade into his hand, a pulse of it running up the sword arm, across the chest
and out along the thrown arm, his shoulders and arms catching, the stones under him igniting, and a blaze rising off his back, at its height
with the impact (the buff lands). The lasting state: a few small tongues burning on his shoulders and back (they follow the rig's joints in the
game, data/karma_fx.json "role": "burn"). A parry that burns the enemy: the tongues on him flare, a lash of fire leaves him and goes off in the
attacker's face. No rings, domes or soft glow: tongues, streaks, chips, sparks.
FxFlip sheets; prints the data/karma_fx.json layers for vfx_karma_body.

  python -I make_body_fx.py <game root> [preview.png]
"""
import importlib.util, json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fxkit import PX, RAMP, canvas, put, rim, sheet

GAME = sys.argv[1]
STONE = [(30, 28, 34), (58, 56, 64), (96, 94, 102), (140, 138, 146)]
FR = 1.0 / 30.0
G = 6                                   # rig px per art px (the rig's joint offsets below are in rig px)

# timing, s from the start of the action (the clip skill_body in rig/tools/wip/body.py is built on these numbers)
T_PLANT = 0.43                          # the point goes into the stones
T_CLIMB0, T_CLIMB1 = 0.47, 0.57         # the fire climbs the blade from the point to his hand
T_PULSE0, T_PULSE1 = 0.57, 0.70         # it runs up the sword arm, across the chest and out along the thrown arm
T_CATCH = 0.62                          # his shoulders and arms catch, the stones under him ignite, the blaze starts off his back
T_PEAK = 0.89                           # the impact (340 + windupMs 1150 - 600 ms): the buff and the stance land; the blaze is at its height
T_SET_END = 0.97                        # he leaves the set pose (the fire drawn on him must be gone)
T_PULL = 1.03                           # he pulls the sword out of the stones
T_END = 1.25

# geometry, art px of the rig (the hero's feet are at (35.5, 61.5), the floor), measured on the clip's set pose (0.60 - 0.89 s)
POINT = (54.0, 61.5)                    # the point in the stones, the blade straight up from it
HAND_Y = 36.4                           # the sword hand on the hilt
POMMEL_Y = 31.0
# The points of the fire on him, each on a part of the rig (art px from its joint), so the fire goes with him while he folds over and springs open.
PATH_ON = [('forearm_l', -7.72, 3.02), ('upper_arm_l', 3.46, 4.31), ('torso', 8.87, -11.5), ('torso', 4.33, -9.04), ('torso', -2.64, -9.69), ('torso', -8.6, -12.04),
           ('upper_arm_r', -4.37, 4.23), ('forearm_r', 4.29, 4.31), ('forearm_r', 7.28, 6.37)]
LICKS_ON = [   # small tongues on him: root, root half-width, height, phase; the arm ones come as the pulse passes
    (('forearm_l', -2.81, 1.36), 1.3, 4.0, 0.3), (('upper_arm_l', 3.62, -1.91), 1.6, 5.5, 1.1), (('torso', 6.6, -14.4), 1.2, 3.5, 2.2), (('torso', -6.3, -15.99), 1.6, 5.0, 2.9),
    (('torso', -9.99, -15.43), 1.4, 4.5, 4.0), (('upper_arm_r', -4.82, 3.54), 1.2, 4.0, 4.8), (('forearm_r', 2.5, 3.9), 1.2, 3.5, 5.5), (('head', 0.53, -15.47), 1.4, 4.0, 0.9)]
BACK_ON, BACK_AT = ('torso', -5.21, -5.17), (31.0, 36.0)      # the blaze's roots go with his back (measured with his back at BACK_AT)
LAG = 0.033        # rig time - layer time (as in make_guard_fx.py)


def _rig():
    here = Path(__file__).resolve().parent
    argv, sys.argv = sys.argv, ["build_rig64.py", str(here.parent / "source"), "unused", "6"]
    spec = importlib.util.spec_from_file_location("rig64", here.parent / "rig" / "tools" / "build_rig64.py")
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    sys.argv = argv
    b.W0 = b.fk({})
    return b, b.anims()["skill_body"]["_vals"]


B, VALS = _rig()


def on_him_at(t, points):
    """Where points [(part, x, y)] are at time t (art px of the rig)."""
    v = B.sample(VALS, max(0.0, t + LAG))
    w = B.fk(v, v["_root"][:2])
    return [tuple(float(c) for c in (w[n] @ np.array([x, y, 1.0]))[:2]) for n, x, y in points]


def heat_to_img(heat, im, cool=0):
    """Bands of the blood-fire ramp from a heat field (no gradients: five hard bands and a dark rim)."""
    c = np.where(heat > 0.8, 6, np.where(heat > 0.56, 5, np.where(heat > 0.36, 4, np.where(heat > 0.19, 3, 2))))
    c = np.clip(c - cool, 1, 6)
    on = heat > 0.0
    for i in range(1, 7):
        im[on & (c == i)] = (*RAMP[i], 255)


def tongue(heat, cx, base, w0, h, ph, t, level=1.0, amp=None, lean=0.0, period=None, fall=1.05, wave=3.4, bulb=False):
    """One tongue of fire: wide at the root, narrowing to a wavering tip (sways more near the tip); lean = how far (art px) the tip bends
    sideways. period: the flicker repeats every `period` s (a loop), else the free-running flicker of make_pyre_fx.py; fall: how fast the heat
    drops towards the tip (lower = hot further up, for the big tongues); bulb: a teardrop profile (round at the root, widest a third of
    the way up, a long point), for the small tongues on him."""
    H, W = heat.shape
    if h < 1.0 or w0 < 0.4:
        return
    amp = 0.085 * h if amp is None else amp
    if period:   # whole cycles per period, so frame N == frame 0
        q = 2.0 * math.pi * t / period
        f1, f2, f3, f4 = q, -2.0 * q, 3.0 * q, -4.0 * q
    else:
        f1, f2, f3, f4 = t * 9.0, -t * 13.0, t * 17.0, -t * 23.0
    for k in range(int(h) + 1):
        u = k / max(1.0, h)
        sway = amp * u ** 1.4 * math.sin(ph + f1 + u * wave) + 0.4 * amp * u ** 2 * math.sin(ph * 1.7 + f2 + u * 2.0 * wave) + lean * u ** 1.3
        prof = (1.0 - u) ** 0.9 * (0.7 + 1.6 * u) if bulb else (1.0 - u) ** 0.7
        hw = w0 * prof * (1.0 + 0.14 * math.sin(f3 + k * 0.42 + ph) + 0.06 * math.sin(k * 1.1 + f4))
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
        v = np.where(d <= 1.0, (1.0 - u) ** fall * (1.0 - 0.6 * d) * level, 0.0)
        h0 = heat[y, x0:x1]
        heat[y, x0:x1] = h0 + v - h0 * v


def ray(heat, x0, y0, ang, w0, length, ph, t, curl=0.0, level=1.0, fall=0.9):
    """A tongue thrown out along a direction (deg, 0 = +x, -90 = up) from (x0, y0): wide and white at the origin, pointed at the end,
    wavering; curl bends its end upwards (art px) as fire does once it slows."""
    H, W = heat.shape
    if length < 1.0:
        return
    a = math.radians(ang)
    d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    for k in range(int(length * 2) + 1):
        u = k / max(1.0, length * 2)
        c = np.array([x0, y0]) + d * (u * length) + n * (0.14 * length * u ** 1.3 * math.sin(ph + t * 11.0 + u * 6.0)) + np.array([0.0, -curl * u ** 2])
        hw = w0 * (1.0 - u) ** 0.8 * (0.75 + 1.0 * u) * (1.0 + 0.12 * math.sin(t * 17.0 + k * 0.5 + ph))
        if hw < 0.35:
            continue
        for yy in range(max(0, int(c[1] - hw - 1)), min(H, int(c[1] + hw + 2))):
            for xx in range(max(0, int(c[0] - hw - 1)), min(W, int(c[0] + hw + 2))):
                q = math.hypot(xx + 0.5 - c[0], yy + 0.5 - c[1]) / hw
                if q <= 1.0:
                    v = (1.0 - u) ** fall * (1.0 - 0.55 * q) * level
                    heat[yy, xx] = heat[yy, xx] + v - heat[yy, xx] * v


def torn(heat, cx, top, ph, t, n=2, size=1.6, reach=12.0, period=None, lean=0.0):
    """Pieces that tear off the tip of a tongue and keep rising, small pointed flames that cool and shrink as they go."""
    for j in range(n):
        if period:
            rise = ((t / period + j / n + ph * 0.13) % 1.0) * reach
        else:
            rise = (t * 55.0 + j * reach / n + ph * 7.0) % reach
        u = rise / reach
        if u > 0.65:
            continue
        bx = cx + 1.8 * math.sin(ph + 3.4 + j + (2 * math.pi * t / period if period else t * 9.0)) + (j - 0.5) * 1.6 + lean * u
        tongue(heat, bx, top - 1.0 - rise, size * (1.0 - 0.5 * u), size * 3.0 * (1.0 - 0.5 * u), ph + j, t, 0.95 - 0.3 * u, amp=0.6, period=period)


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


def sparks(im, x0, y0, t, n, seed, spread=70.0, speed=(60.0, 160.0), life=0.3, aim=-90.0, grav=120.0):
    """Short white-hot streaks along their flight, cooling as they slow."""
    r = np.random.default_rng(seed)
    for i in range(n):
        a = math.radians(aim + float(r.uniform(-spread, spread)))
        v = float(r.uniform(*speed))
        lt = life * float(r.uniform(0.6, 1.0))
        if t > lt:
            continue
        x, y = x0 + math.cos(a) * v * t, y0 + math.sin(a) * v * t + grav * t * t
        dx, dy = math.cos(a), math.sin(a) + 2.0 * grav * t / v
        nrm = math.hypot(dx, dy)
        c = 6 if t < 0.4 * lt else 5 if t < 0.7 * lt else 4
        for k in range(3 if t < 0.5 * lt else 2):
            xx, yy = int(round(x - dx / nrm * k)), int(round(y - dy / nrm * k))
            if 0 <= xx < im.shape[1] and 0 <= yy < im.shape[0] and im[yy, xx, 3] == 0:
                im[yy, xx] = (*RAMP[max(3, c - k)], 255)


def frames_over(fn, t0, t1):
    out, t = [], t0
    while t < t1 - 1e-6:
        out.append((fn(t), int(round(FR * 1000))))
        t += FR
    return out


def pulse(t, t0, dur=0.12):
    """1 at t0 falling to 0 over dur (a beat)."""
    return max(0.0, 1.0 - (t - t0) / dur) if t >= t0 else 0.0


# ---------------------------------------------------------------- the point in the stones and the fire climbing the blade (behind nothing: in front, z 34)
PO = (32, 18)                            # canvas origin (art px)
PW, PH = 44, 48
PX0, PB = int(POINT[0] - PO[0]), int(POINT[1] - PO[1])   # the blade's x in the canvas, the floor row


def plant(t):
    im = canvas(PW, PH)
    heat = np.zeros((PH, PW))
    tp = t - T_PLANT
    alive = 1.0 if t < T_PULL - 0.02 else max(0.0, 1.0 - (t - (T_PULL - 0.02)) / 0.08)
    on_blade = 1.0 if t < T_SET_END - 0.03 else max(0.0, 1.0 - (t - (T_SET_END - 0.03)) / 0.04)   # gone before the sword moves
    flare = pulse(t, T_PEAK, 0.14)
    # the hole: tongues either side of the steel, big when the point goes in, then burning on
    for cx, w0, h0, ph in ((-2.5, 1.9, 6.0, 0.3), (2.5, 2.1, 7.5, 1.9), (-5.5, 1.3, 3.5, 3.1), (5.5, 1.4, 4.0, 4.2)):
        h = h0 * alive * (1.7 if tp < 0.1 else 1.0) * (1.0 + 0.8 * flare)
        tongue(heat, PX0 + cx, PB, w0 * (1.0 + 0.3 * flare), h, ph, t, 0.95)
    # the climb: a white-hot front runs up the blade from the stones to the hand, tongues licking up behind it; then the whole blade burns
    if t >= T_CLIMB0 and on_blade > 0:
        u = min(1.0, (t - T_CLIMB0) / (T_CLIMB1 - T_CLIMB0))
        front = (POINT[1] - POMMEL_Y + 1.0) * u ** 1.4
        for i, k in enumerate(np.arange(1.5, front, 2.6)):
            near_front = k > front - 5 and u < 1.0
            h = (4.0 + 2.5 * math.sin(i * 1.7 + t * 11.0) ** 2) * (1.0 + 0.6 * flare) * on_blade * (1.5 if near_front else 1.0)
            tongue(heat, PX0 + (0.9 if i % 2 else -0.9), PB - k, 1.3 + (0.5 if near_front else 0.0) + 0.3 * flare, h, i * 0.9, t, 0.9, amp=0.7)
        for k in range(int(front * on_blade) + 1):   # the steel inside the fire, white-hot
            heat[PB - k, int(PX0)] = max(heat[PB - k, int(PX0)], 0.95 if k > front - 4 else 0.7)
        if u < 1.0:   # the head of the climb
            tongue(heat, PX0, PB - front + 2, 2.4, 6.0, 0.5, t, 1.0, amp=0.5)
        else:
            torn(heat, PX0, PB - front, 0.7, t, 2, 1.2, 8.0)
    heat_to_img(heat, im)
    rim(im, RAMP[1])
    if 0 <= tp < 0.034:   # the strike: a flat white-hot flash along the floor (a streak, not a ring) and a short spurt up the steel
        for k in range(-17, 18):
            put(im, PX0 + k, PB, RAMP[6] if abs(k) < 11 else RAMP[5])
            if abs(k) < 8:
                put(im, PX0 + k, PB - 1, RAMP[6 if abs(k) < 4 else 5]); put(im, PX0 + k, PB + 1, RAMP[5])
        for k in range(2, 12):
            put(im, PX0 - 1, PB - k, RAMP[6]); put(im, PX0 + 1, PB - k, RAMP[5 if k > 6 else 6])
    if 0 <= tp < 0.4:
        sparks(im, PX0, PB - 1, tp, 24, 11, 70.0, (70.0, 190.0), 0.36)
        chips(im, PX0, PB, tp, 7, 12, 45.0, 120.0)
    tq = t - T_PULL
    if 0 <= tq < 0.25:   # pulled out: a spurt of sparks from the hole
        sparks(im, PX0, PB - 1, tq, 14, 13, 30.0, (60.0, 150.0), 0.24)
    if 0 <= t - T_PEAK < 0.2:   # the impact: sparks up the blade
        sparks(im, PX0, PB - 18, t - T_PEAK, 10, 14, 35.0, (50.0, 120.0), 0.22)
    if T_PLANT <= t < T_PULL + 0.05:   # the stone split either side of the point, and the rubble round the steel
        for k in range(-8, 9):
            if abs(k) <= 8 * min(1.0, tp / 0.07) and im[PB + 1, PX0 + k, 3] == 0:
                put(im, PX0 + k, PB + 1, RAMP[4] if abs(k) < 4 else RAMP[3])
        for dx, dy, c in ((-3, 0, 1), (-2, -1, 2), (-2, 0, 1), (2, 0, 1), (3, -1, 2), (3, 0, 0), (4, 0, 1), (-4, 1, 0), (1, 1, 0), (-1, 1, 0)):
            if im[PB + dy, PX0 + dx, 3] == 0:
                put(im, PX0 + dx, PB + dy, STONE[c])
    return im


# ---------------------------------------------------------------- the fire takes him: the pulse along the arms and chest, the licks on him, the stones under him (in front, z 34)
TO = (0, -2)
TW, TH = 64, 68
GROUND = [(13.0, 2.6, 8.0, 0.3), (19.5, 1.6, 4.0, 1.7), (25.0, 2.2, 6.5, 2.9), (31.5, 2.8, 9.0, 4.4), (38.0, 1.7, 4.5, 5.2), (43.5, 2.4, 7.0, 0.9),
          (49.0, 1.6, 3.5, 3.6), (58.5, 2.0, 5.5, 2.2)]   # x, half-width, height, phase: separate tongues across his stance, gaps between


def _path_pts(t):
    path = on_him_at(t, PATH_ON)
    pts, acc = [np.array(path[0], float)], [0.0]
    for a, b in zip(path, path[1:]):
        a, b = np.array(a, float), np.array(b, float)
        n = max(1, int(np.linalg.norm(b - a) * 2))
        for k in range(1, n + 1):
            p = a + (b - a) * k / n
            acc.append(acc[-1] + float(np.linalg.norm(p - pts[-1])))
            pts.append(p)
    return pts, acc




def take(t):
    PPTS, PACC = _path_pts(t)
    LICKS = [(q, w0, h0, ph) for q, (_, w0, h0, ph) in zip(on_him_at(t, [l[0] for l in LICKS_ON]), LICKS_ON)]
    im = canvas(TW, TH)
    heat = np.zeros((TH, TW))
    flare = pulse(t, T_PEAK, 0.14)
    on_him = 1.0 if t < T_SET_END - 0.05 else max(0.0, (T_SET_END - t) / 0.05)
    # the licks on him: each lights when the pulse has passed its root, flares at the impact, gone when he moves
    head = (t - T_PULSE0) / (T_PULSE1 - T_PULSE0) * PACC[-1] if t >= T_PULSE0 else -1.0
    for (rx, ry), w0, h0, ph in LICKS:
        k = int(np.argmin([np.hypot(p[0] - rx, p[1] - ry) for p in PPTS]))
        lit = PACC[k] <= head or t >= T_CATCH + 0.04 or ph == 0.9
        if not lit or on_him <= 0 or t < T_CATCH - 0.03:
            continue
        g = min(1.0, (t - T_CATCH + 0.03) / 0.06)
        tongue(heat, rx - TO[0], ry - TO[1], w0, h0 * g * on_him * (1.0 + 0.7 * flare), ph, t, 0.92, amp=0.6, lean=-0.8)
    # the stones under him: a row of short tongues across his stance (short in front of him: the tall fire is the blaze behind)
    ig = min(1.0, max(0.0, (t - T_CATCH) / 0.08))
    die = 1.0 if t < T_PEAK + 0.06 else max(0.0, 1.0 - (t - T_PEAK - 0.06) / 0.28)
    for x, w0, h0, ph in GROUND:
        h = h0 * ig * die * (1.0 + 0.6 * flare) * (0.9 + 0.1 * math.sin(t * 15.0 + ph))
        tongue(heat, x - TO[0], 61.5 - TO[1], w0, h, ph, t, 0.9 if die > 0.5 else 0.7, lean=-1.0)
    heat_to_img(heat, im, 0 if die > 0.4 else 1)
    rim(im, RAMP[1])
    # the pulse: a white-hot head running along the path with a cooling tail
    if 0.0 <= head <= PACC[-1] + 14:
        for p, a in zip(PPTS, PACC):
            d = head - a
            if 0 <= d < 14:
                c = 6 if d < 3 else 5 if d < 7 else 4 if d < 11 else 3
                put(im, p[0] - TO[0], p[1] - TO[1], RAMP[c])
                if d < 3:
                    put(im, p[0] - TO[0], p[1] - TO[1] - 1, RAMP[5])
    if T_CATCH <= t < T_CATCH + 0.3:   # embers off the floor as it catches
        sparks(im, 35.5 - TO[0], 60 - TO[1], t - T_CATCH, 16, 21, 60.0, (40.0, 110.0), 0.3, grav=-40.0)
    return im


# ---------------------------------------------------------------- the blaze off his back (behind him: z 0, drawn before the hero)
BO = (-20, -50)
BW, BH = 90, 116
# roots (art px), half-width, peak height, lean of the tip (art px, back = -x), phase: a blaze blown back off his back and shoulders (the roots
# are inside his silhouette, so the fire is seen coming off him), lower tongues off the stones behind his back foot; gaps between the tips
BLAZE = [((27.0, 34.0), 6.0, 58.0, -13.0, 0.2), ((35.0, 31.0), 4.8, 46.0, -10.0, 1.4), ((42.0, 34.0), 3.6, 30.0, -7.0, 2.6),
         ((22.0, 44.0), 5.0, 44.0, -12.0, 3.3), ((15.0, 58.0), 4.0, 30.0, -10.0, 5.0), ((7.0, 61.0), 2.8, 16.0, -7.0, 2.0),
         ((48.0, 46.0), 2.6, 16.0, -5.0, 4.1), ((31.0, 38.0), 3.0, 36.0, -6.0, 5.6), ((19.0, 36.0), 3.2, 40.0, -15.0, 4.6),
         ((38.0, 30.0), 2.4, 24.0, -4.0, 3.9), ((11.0, 50.0), 2.6, 24.0, -12.0, 1.0)]


def blaze_env(t):
    """height share of the blaze: rises from the catch, at its height round the impact, sinks away after it."""
    if t < T_CATCH:
        return 0.0
    if t < T_PEAK - 0.03:
        u = (t - T_CATCH) / (T_PEAK - 0.03 - T_CATCH)
        return 0.2 + 0.6 * u ** 1.3
    if t < T_PEAK + 0.06:
        return 1.0
    return max(0.0, 1.0 - (t - T_PEAK - 0.06) / 0.3) ** 1.3


def blaze(t):
    im = canvas(BW, BH)
    heat = np.zeros((BH, BW))
    g = blaze_env(t)
    tb = t - T_PEAK
    kick = 1.0 + 0.25 * pulse(t, T_PEAK, 0.1)   # the impact: the blaze jumps
    back = on_him_at(t, [BACK_ON])[0]
    for (rx, ry), w0, h0, lean, ph in BLAZE:
        if ry < 45:   # off his back; the low ones stand on the stones
            rx, ry = rx + back[0] - BACK_AT[0], ry + back[1] - BACK_AT[1]
        h = h0 * g * kick * (0.92 + 0.08 * math.sin(t * 19.0 + ph))
        tongue(heat, rx - BO[0], ry - BO[1], w0 * min(1.0, 0.5 + 0.6 * g), h, ph, t, 1.0, amp=0.09 * h, lean=lean * min(1.0, g + 0.25), fall=0.55 + 0.3 * (1.0 - g), wave=6.0)
        if h > 14 and t > T_CATCH + 0.05:
            torn(heat, rx - BO[0] + lean * 0.95, ry - BO[1] - h, ph, t, 1, 0.8 + 0.012 * h0, 5.0 + 0.12 * h0, lean=lean * 0.25)
    heat_to_img(heat, im, 0 if g > 0.55 else 1 if g > 0.25 else 2)
    rim(im, RAMP[1])
    if 0 <= tb < 0.45:   # sparks thrown up at the impact, falling back
        sparks(im, 30 - BO[0], 22 - BO[1], tb, 30, 31, 45.0, (110.0, 230.0), 0.42, aim=-105.0, grav=160.0)
    if 0.12 < tb < 0.5:   # cinders drifting down out of it as it sinks
        r = np.random.default_rng(32)
        for i in range(14):
            x = float(r.uniform(0, 50)) - BO[0]
            y = float(r.uniform(-10, 25)) - BO[1] + (tb - 0.12) * float(r.uniform(60, 120))
            if 0 <= y < BH and 0 <= x < BW and im[int(y), int(x), 3] == 0:
                put(im, x, y, RAMP[5 if i % 3 else 6]); put(im, x, y - 1, RAMP[3])
    return im


# ---------------------------------------------------------------- the lasting fire: small tongues on his shoulders and back (loops; the game keeps them on the joints)
LOOP_N, LOOP_MS = 16, 50
LOOP_T = LOOP_N * LOOP_MS / 1000.0
BURN = {   # name: (canvas w, h, main half-width, main height, side tongue (dx, half-width, height) or None, phase)
    "a": (14, 24, 2.0, 11.0, (-2.4, 1.2, 5.0), 0.0),
    "b": (12, 20, 1.7, 9.0, (2.0, 1.0, 4.0), 2.1),
    "c": (16, 28, 2.6, 16.0, (2.8, 1.4, 7.0), 4.0)}


def burn_shape(w, h, w0, h0, side, ph, f, boost=1.0, extra=0.0):
    """one of the tongues on him (a loop of LOOP_N frames); boost > 1 makes it jump (the flare), extra adds two tongues either side."""
    im = canvas(w, h)
    heat = np.zeros((h, w))
    t = f * LOOP_MS / 1000.0
    base = h - 3
    cx = w / 2.0
    tongue(heat, cx, base, w0 * min(1.25, boost ** 0.3), h0 * boost, ph, t, 0.97, amp=0.9 + 0.1 * h0 * (boost - 1.0), lean=-1.2 * boost, period=LOOP_T,
           bulb=True, fall=0.9)
    if side:
        tongue(heat, cx + side[0], base + 1, side[1], side[2] * boost * (0.8 + 0.2 * math.sin(2 * math.pi * t / LOOP_T * 2 + ph)), ph + 1.7, t, 0.85,
               amp=0.6, period=LOOP_T, bulb=True)
    if extra > 0:
        for dx, hh, p2 in ((-3.2, 0.62, 2.4), (3.4, 0.5, 4.1)):
            tongue(heat, cx + dx, base + 1, w0 * 0.75, h0 * hh * extra, ph + p2, t, 0.9, amp=0.8, lean=-1.6 * extra, period=LOOP_T, bulb=True)
    torn(heat, cx - 0.8, base - h0 * boost, ph, t, 2, 1.0, 7.0, period=LOOP_T, lean=-1.5)
    heat_to_img(heat, im)
    rim(im, RAMP[1])
    q = (t / LOOP_T + ph * 0.1) % 1.0   # an ember drifting off now and then
    if q < 0.5:
        put(im, cx - 2.0 - 4.0 * q + math.sin(q * 9.0), base - h0 * boost - 2 - 14.0 * q, RAMP[5 if q < 0.3 else 4])
    return im


def burn(name, f):
    w, h, w0, h0, side, ph = BURN[name]
    return burn_shape(w, h, w0, h0, side, ph, f)


FLARE_K = [1.5, 1.9, 2.0, 1.85, 1.65, 1.45, 1.3, 1.18, 1.08, 1.0]
FLARE_X = [1.2, 1.7, 1.8, 1.6, 1.35, 1.1, 0.8, 0.5, 0.25, 0.0]


def flare_size(name):
    w, h, w0, h0 = BURN[name][:4]
    return w + 10, int(h0 * 2.1) + 10


def flare(name, f):
    """a parry burned the enemy: the tongue jumps up with two more beside it, and settles back (one shot, 10 frames)"""
    w, h, w0, h0, side, ph = BURN[name]
    fw, fh = flare_size(name)
    return burn_shape(fw, fh, w0, h0, side, ph, f * 3, FLARE_K[f], FLARE_X[f])


# ---------------------------------------------------------------- the burn a parry sets off: the lash that leaves him, the fire going off in the attacker's face
LW, LH = 30, 14
LX, LY = 24, 7


def lash(f):
    """a short comet of fire flying at the enemy: a white-hot head, tongues trailing back off it."""
    im = canvas(LW, LH)
    heat = np.zeros((LH, LW))
    for k in range(18):
        x = LX - k
        hw = 2.6 * (1.0 - k / 18.0) ** 0.8
        for yy in range(LH):
            d = abs(yy + 0.5 - LY - 0.25 * k * math.sin(f * 1.3 + k * 0.5) * 0.4) / max(0.4, hw)
            if d <= 1.0:
                heat[yy, x] = max(heat[yy, x], (1.0 - k / 18.0) * (1.0 - 0.5 * d))
    for k in (3, 7, 11):   # licks off the top of the tail
        tongue(heat, LX - k - 0.5, LY - 1, 1.1, 3.5 - 0.15 * k, k + f, f * 0.033, 0.7, amp=0.5, lean=-2.0)
    heat_to_img(heat, im)
    rim(im, RAMP[1])
    put(im, LX, LY, RAMP[6]); put(im, LX + 1, LY, RAMP[6]); put(im, LX, LY - 1, RAMP[6]); put(im, LX, LY + 1, RAMP[5])
    return im


KW, KH = 76, 80
KX, KY = 18, 50     # the hit point on his face (pivot); the hero is to the left
# the fan of the burst: direction (deg, 0 = away from the hero, -90 = up), root half-width, length at full
FAN = [(-74.0, 2.2, 24.0), (-49.0, 2.8, 34.0), (-27.0, 3.0, 38.0), (-8.0, 2.6, 30.0), (14.0, 2.0, 20.0), (-98.0, 1.6, 14.0), (33.0, 1.6, 12.0)]
CLING = [(-3.0, 3.0, 2.6, 18.0), (3.0, -3.0, 2.8, 22.0), (9.0, 2.0, 2.4, 16.0), (14.0, -4.0, 2.0, 13.0), (5.0, 7.0, 2.2, 12.0), (-1.0, -8.0, 1.8, 11.0),
         (19.0, 4.0, 1.8, 9.0)]   # where the fire clings on him after the burst: offset from the hit point, half-width, height


def backfire(f):
    """the fire goes off in his face: a flash of straight white-hot streaks, the burst thrown out of the hit point away from the hero (up and
    over him), sparks thrown on, then the fire clinging to him in tongues that climb and die (they stand on him at different heights)."""
    t = f * FR
    im = canvas(KW, KH)
    heat = np.zeros((KH, KW))
    burst = [0.0, 0.7, 1.0, 1.0, 0.85, 0.6, 0.35, 0.15, 0.0][min(f, 8)]
    for k, (ang, w0, ln) in enumerate(FAN):
        if burst > 0:
            ray(heat, KX, KY, ang, w0 * (0.6 + 0.4 * burst), ln * burst * (1.0 + 0.15 * (f >= 3)), k * 1.1, t, curl=4.0 * max(0, f - 2), level=0.88, fall=1.15)
    cling = [0.0, 0.0, 0.3, 0.6, 0.85, 1.0, 1.0, 0.92, 0.8, 0.68, 0.56, 0.45, 0.35, 0.26, 0.18, 0.1, 0.05, 0.0][min(f, 17)]
    for k, (dx, dy, w0, hh) in enumerate(CLING):
        if cling > 0:
            tongue(heat, KX + dx, KY + dy, w0 * min(1.0, 0.5 + cling), hh * cling, k * 1.3, t, 0.95, lean=1.5 + 0.1 * dx, bulb=True, fall=0.85)
            if hh * cling > 7 and f > 4:
                torn(heat, KX + dx + 1.5, KY + dy - hh * cling, k * 1.3, t, 1, 1.2, 8.0, lean=2.0)
    heat_to_img(heat, im, 0 if f < 9 else 1 if f < 13 else 2)
    rim(im, RAMP[1])
    if f == 0:   # the flash: straight white-hot streaks, the long one along the line of the lash (a star of lines, no ring)
        for k in range(-22, 23):
            put(im, KX + k, KY, RAMP[6] if abs(k) < 14 else RAMP[5])
            if abs(k) < 9:
                put(im, KX + k, KY - 1, RAMP[6 if abs(k) < 5 else 5]); put(im, KX + k, KY + 1, RAMP[5])
        for k in range(-12, 13):
            put(im, KX, KY + k, RAMP[6] if abs(k) < 6 else RAMP[5])
        for k in range(-7, 8):
            put(im, KX + k, KY - k, RAMP[5]); put(im, KX + k, KY + k, RAMP[5])
    if f >= 1:
        sparks(im, KX + 2, KY, t - FR, 28, 51, 55.0, (120.0, 260.0), 0.36, aim=-35.0, grav=140.0)
    return im


def main():
    built = {}
    built["body64_plant"] = sheet(GAME, "body64_plant", frames_over(plant, T_PLANT, T_PULL + 0.1), (35.5 - PO[0], 61.5 - PO[1]))
    built["body64_take"] = sheet(GAME, "body64_take", frames_over(take, T_PULSE0, T_PEAK + 0.36), (35.5 - TO[0], 61.5 - TO[1]))
    built["body64_blaze"] = sheet(GAME, "body64_blaze", frames_over(blaze, T_CATCH, T_END), (35.5 - BO[0], 61.5 - BO[1]))
    for n in "abc":
        w, h = BURN[n][:2]
        built[f"body64_burn_{n}"] = sheet(GAME, f"body64_burn_{n}", [(burn(n, f), LOOP_MS) for f in range(LOOP_N)], (w / 2.0, h - 3), loop=True)
        fw, fh = flare_size(n)
        built[f"body64_flare_{n}"] = sheet(GAME, f"body64_flare_{n}", [(flare(n, f), 33) for f in range(10)], (fw / 2.0, fh - 3))
    built["body64_lash"] = sheet(GAME, "body64_lash", [(lash(f), 33) for f in range(4)], (LX, LY))
    built["body64_backfire"] = sheet(GAME, "body64_backfire", [(backfire(f), 33) for f in range(18)], (KX, KY))
    p = round(PX, 3)
    layers = [
        {"fx": "body64_plant", "anchor": "hero_ground", "dx": 0, "dy": 0, "t": T_PLANT, "px": p, "z": 34, "shake": 7.0, "shakeT": T_PLANT},
        {"fx": "body64_blaze", "anchor": "hero_ground", "dx": 0, "dy": 0, "t": T_CATCH, "px": p, "behind": "hero", "shake": 10.0, "shakeT": T_PEAK},
        {"fx": "body64_take", "anchor": "hero_ground", "dx": 0, "dy": 0, "t": T_PULSE0, "px": p, "z": 34, "shake": 4.0, "shakeT": T_CATCH},
    ]
    # the lasting tongues, on rig joints (jx / jy: rig px in the joint's own space; the points are art px of the rest pose)
    rig = json.loads((Path(GAME) / "assets/sprites/units/hero_hellfire_samurai/rig/rig.json").read_text())
    piv = {q["name"]: q["pivot"] for q in rig["parts"]}
    ox = rig["ground"][0] / rig["scale"] - 35.5 * G
    # a and b stand on the shoulder plates, drawn over him (small, clear of the face); c rises off his back, drawn behind him
    for name, joint, at, over in (("a", "sode_r", (24.0, 24.5), True), ("b", "sode_l", (48.5, 25.5), True), ("c", "torso", (21.5, 37.0), False)):
        jx, jy = at[0] * G + ox - piv[joint][0], at[1] * G + ox - piv[joint][1]
        layers.append({"fx": f"body64_burn_{name}", "persistent": True, "role": "burn", "joint": joint, "jx": round(jx, 1), "jy": round(jy, 1),
                       "px": p, "flare": f"body64_flare_{name}", "over": over})
    # after the parry's freeze (ClashFx: the blades meet 0.085 s after the parry lands, then 0.08 - 0.13 s of freeze) the lash leaves the blade
    # and flies at his face, the burst goes off when it gets there and stays on him as he is thrown back
    layers.append({"fx": "body64_lash", "persistent": True, "role": "reflect", "from": "blade", "frac": 0.6, "anchor": "enemy_ground", "dx": -50.0,
                   "dy": -225.0, "t": 0.2, "travel": 0.07, "px": p, "z": 35})
    layers.append({"fx": "body64_backfire", "persistent": True, "role": "reflect", "anchor": "enemy_ground", "dx": -50.0, "dy": -225.0, "t": 0.27,
                   "px": p, "z": 35, "follow": True, "shake": 8.0})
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
