"""Thế Thủ Luyện Ngục for the 64 x 64 samurai, in his own pixels (4.963 pt): the cold Luyện Ngục fire set on the katana, all of it on the blade,
the fingers and the point (nothing round his body or in front of him: the shield layers are the HUD badge's).

  the draw    0.14-0.24  cold sparks spit out of the scabbard mouth as the steel leaves it, a glint runs up the edge
  the wipe    0.33-0.72  two fingers run from the tsuba to the point: the steel lights under them, cold tongues stand up off the lit part (taller
                         towards the point, uneven), a white star rides the fingertips, sparks spray off them and frost embers fall from the steel
  the flick   0.745      the fingers snap off the point: a star on the point, a plume of cold fire streams off it back and up and lets go in rising
                         bits, sparks (camera kick 4)
  the guard   0.905      the point comes round in front of him onto the enemy (the clip, no trail): a clink star on the point, sparks off the steel
  the seal    0.92       a white front runs down the set blade from the tsuba to the point, the fire flaring only where it passes, and goes off
                         there: a star and a glint on past the point (one per shield layer: the second, 1.025, for HP < 60 % or a debuff, is its
                         own sheet guard64_seal2 with "minShield": 2 and its own camera kick 5)
  the sheathe 1.33       frost sparks and a star at the mouth as the blade clicks home
Every frame is drawn from the clip itself (skill_guard, rig/tools/wip/guard.py, sampled at the game's 30 fps), so the fire sits on the steel
wherever the blade is. FxFlip sheets in the hero's frame (pivot = his feet); prints {"layers", "drop", "timing"} for data/karma_fx.json.

  python -I make_guard_fx.py <game root> [preview.png]
"""
import importlib.util, json, math, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fxkit import PX, canvas, put, sheet

GAME = sys.argv[1]
COLD = [(16, 26, 58), (31, 63, 138), (61, 120, 214), (111, 183, 255), (191, 227, 255), (255, 255, 255)]   # RigFx "purgatory", dark -> white
FR = 1.0 / 30.0
LAG = 0.033        # rig time - layer time (measured in the game copy: the layer starts one game frame after the clip)

# timing, seconds from the start of the action (the clip's keys)
T_DRAW0, T_DRAW1 = 0.14, 0.24        # the steel slides out of the mouth
T_WIPE0, T_WIPE1 = 0.33, 0.72        # the fingers on the steel
T_FLICK = 0.745                      # the fingers leave the point
T_SCOOP0, T_SET = 0.80, 0.905        # the point comes round; the guard locks
SEALS = [0.92, 1.025]              # a front runs down the set blade per shield layer (the second only with 2 layers)
SEAL_RUN = 0.08
T_CLICK = 1.33                       # the blade clicks home
T_END = 1.45
WINDUP_MS = 1400                     # the clip is WINDUP_MS + 250 ms long (the action); REST at 1.40; the impact is at WINDUP_MS - 260


# ---------------------------------------------------------------- the clip, sampled like the game plays it
def _rig():
    here = Path(__file__).resolve().parent
    tools = here.parent / "rig" / "tools"
    if not os.environ.get("RIG_EXTRA_CLIPS") and not (tools / "clips" / "guard.py").exists():
        os.environ["RIG_EXTRA_CLIPS"] = str(tools / "wip" / "guard.py")
    argv, sys.argv = sys.argv, ["build_rig64.py", str(here.parent / "source"), "unused", "6"]
    spec = importlib.util.spec_from_file_location("rig64", tools / "build_rig64.py")
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    sys.argv = argv
    b.W0 = b.fk({})
    return b, b.anims()["skill_guard"]["_vals"]


B, VALS = _rig()


def geo(t):
    """The katana and the free hand at time t (art px, the rig's frame: his feet at (35.5, 61.5))."""
    v = B.sample(VALS, max(0.0, t))
    w = B.fk(v, v["_root"][:2])
    ts, tp = B.blade_at(v, 0.0), B.blade_at(v, 1.0)
    d = tp - ts
    ln = float(np.linalg.norm(d))
    u = d / max(1e-6, ln)
    f = B.wpt(w, "forearm_r", B.HAND_R)
    fh = float(np.dot(f - ts, u) / max(1e-6, ln))
    return {"ts": ts, "tp": tp, "u": u, "len": ln, "hand": f, "fh": fh, "at": lambda k: ts + d * k}


_FH = [(t, geo(t)["fh"]) for t in np.arange(T_WIPE0 - 0.04, T_WIPE1 + 0.03, 0.004)]


def lit_time(frac):
    """When the fingers passed `frac` of the blade (the wipe lights the steel under them)."""
    for t, fh in _FH:
        if fh >= frac:
            return t
    return 9.0


# ---------------------------------------------------------------- drawing
X0, Y0, W, H = -22, -24, 150, 90     # the canvas in art px (pivot = his feet)
PIV = (35.5 - X0, 61.5 - Y0)


def cxy(p):
    return p[0] - X0, p[1] - Y0


def heat_to(im, heat, cool=0):
    """Cold fire in five hard bands (white root, ice, sky, blue, navy rim), no gradients."""
    c = np.where(heat > 0.8, 5, np.where(heat > 0.56, 4, np.where(heat > 0.36, 3, np.where(heat > 0.19, 2, 1))))
    c = np.clip(c - cool, 1, 5)
    on = heat > 0.0
    for i in range(1, 6):
        im[on & (c == i)] = (*COLD[i], 255)
    a = on
    ring = ~a & (np.roll(a, 1, 0) | np.roll(a, -1, 0) | np.roll(a, 1, 1) | np.roll(a, -1, 1))
    im[ring & (im[..., 3] == 0)] = (*COLD[0], 255)


def add(heat, x, y, v):
    x, y = int(math.floor(x)), int(math.floor(y))
    if 0 <= x < heat.shape[1] and 0 <= y < heat.shape[0]:
        heat[y, x] = heat[y, x] + v - heat[y, x] * v


def tongue(heat, base, ang, length, w0, t, ph, value=1.0, sway=1.0, bend=0.0):
    """A tongue of cold fire from `base` (canvas px) along `ang` (deg, -90 = up), bending towards up by `bend`: wide at the root, a wavering point."""
    if length < 1.0 or w0 < 0.35:
        return
    a0 = math.radians(ang)
    turn = (math.radians(-90.0) - a0 + math.pi) % (2 * math.pi) - math.pi
    n = max(2, int(length * 2))
    pos = np.array(base, float)
    for i in range(n + 1):
        u = i / n
        a = a0 + turn * bend * u ** 1.2
        d = np.array([math.cos(a), math.sin(a)])
        nr = np.array([-d[1], d[0]])
        sw = sway * u ** 1.4 * math.sin(ph + t * 26.0 + u * 3.4) + 0.4 * sway * u ** 2 * math.sin(ph * 1.7 - t * 37.0 + u * 7.0)
        hw = w0 * (1.0 - u) ** 0.7 * (1.0 + 0.15 * math.sin(t * 47.0 + i * 0.45 + ph))
        c = pos + nr * sw
        if hw >= 0.35:
            for s in np.arange(-hw, hw + 0.01, 0.5):
                p = c + nr * s
                xx, yy = int(p[0]), int(p[1])
                if 0 <= xx < heat.shape[1] and 0 <= yy < heat.shape[0]:
                    heat[yy, xx] = max(heat[yy, xx], value * (1.0 - u) ** 0.9 * (1.0 - 0.55 * abs(s) / hw))
        pos = pos + d * (length / n)


def star(im, p, along, long_r, short_r, core=COLD[5]):
    """A pixel twinkle: a long ray each way along `along` (deg), a short one across, white core; hard pixels, no disc."""
    x0, y0 = cxy(p)
    for ang, r in ((along, long_r), (along + 180, long_r), (along + 90, short_r), (along - 90, short_r)):
        dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for k in range(int(r) + 1):
            q = k / max(1.0, r)
            col = core if q < 0.34 else COLD[4] if q < 0.67 else COLD[3]
            put(im, x0 + dx * k, y0 + dy * k, col)
    for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):   # the short diagonals that make it twinkle
        if long_r >= 4:
            put(im, x0 + dx, y0 + dy, COLD[4])
    put(im, x0, y0, core)


def spark_field(im, births, t, life, speed, spread, base_ang, grav=160.0, seed=0, n_per=1, src=None):
    """Sparks born at the given times from src(tb) (art px), flying out around base_ang (deg) with gravity: 2-3 px streaks along their path,
    white when young, cooling to blue."""
    r = np.random.default_rng(seed)
    for tb in births:
        for _ in range(n_per):
            a = math.radians(base_ang + float(r.uniform(-spread, spread)))
            v = float(r.uniform(*speed))
            lt = life * float(r.uniform(0.6, 1.0))
            age = t - tb
            if age < 0 or age > lt:
                continue
            p0 = src(tb)
            x, y = p0[0] + math.cos(a) * v * age, p0[1] + math.sin(a) * v * age + 0.5 * grav * age * age
            vx, vy = math.cos(a) * v, math.sin(a) * v + grav * age
            nv = max(1e-6, math.hypot(vx, vy))
            q = age / lt
            c = 5 if q < 0.35 else 4 if q < 0.65 else 3
            cx, cy = cxy((x, y))
            for k in range(3 if q < 0.5 else 2):
                put(im, cx - vx / nv * k, cy - vy / nv * k, COLD[max(2, c - k)])


def frost(im, births, t, src, seed, life=(0.5, 0.9), fall=(10.0, 22.0)):
    """Frost embers: single pale pixels that drift down off the cold fire, swaying, and wink out."""
    r = np.random.default_rng(seed)
    for tb in births:
        lt = float(r.uniform(*life))
        vy = float(r.uniform(*fall))
        ph = float(r.uniform(0, 6.28))
        dx0 = float(r.uniform(-1.5, 1.5))
        age = t - tb
        if age < 0 or age > lt:
            continue
        p0 = src(tb, r)
        x = p0[0] + dx0 + 1.6 * math.sin(ph + age * 9.0)
        y = p0[1] + 1.0 + vy * age
        if y > 61.0:
            continue
        q = age / lt
        if q > 0.7 and int((t + ph) * 20) % 2 == 0:
            continue
        cx, cy = cxy((x, y))
        put(im, cx, cy, COLD[4] if q < 0.5 else COLD[3])
        if q < 0.25:
            put(im, cx, cy - 1, COLD[2])


_TH = np.random.default_rng(17).uniform(0.5, 1.0, 64)   # each tongue's share of its height: uneven, so they never stand as a fence


def lit_tongues(heat, g, t, upto, value=1.0, grow=True):
    """Cold tongues standing up off the steel from the tsuba to `upto` (frac): a lit point grows its tongue over 0.12 s; taller towards the point;
    bits tear off the tall ones and rise."""
    L = g["len"]
    k, i = 0.12, 0
    while k <= min(1.0, upto) + 1e-6:
        g0 = min(1.0, max(0.15, (t - lit_time(k)) / 0.12)) if grow else 1.0
        hmax = (3.0 + 12.0 * k ** 1.1) * value * _TH[i % 64]
        ph = k * 17.0 + i
        h = hmax * g0 * (0.8 + 0.2 * math.sin(t * 31.0 + ph))
        p = cxy(g["at"](k))
        tongue(heat, (p[0] + 0.5, p[1]), -90.0, h, 1.2 + 0.7 * k, t, ph, 1.0, 0.6 + 0.09 * h, 0.0)
        if h > 5.0:   # a piece tears off the tip and keeps rising, smaller and cooler
            rise = (t * 40.0 + i * 3.7) % 7.0
            q = rise / 7.0
            tongue(heat, (p[0] + 0.5 + 0.8 * math.sin(ph + t * 20.0), p[1] - h - 1.0 - rise), -90.0, 2.6 * (1.0 - q) + 0.8, 0.9 * (1.0 - 0.5 * q),
                   t, ph + 2.0, 0.7 - 0.35 * q, 0.4, 0.0)
        k += 2.9 / L
        i += 1
    for j in range(1, int(min(1.0, upto) * L) + 1):   # the steel itself, white-hot inside its fire
        p = cxy(g["at"](min(1.0, j / L)))
        add(heat, p[0], p[1], 0.95)


# ---------------------------------------------------------------- the frames
def dots(im, pts, col):
    for q in pts:
        put(im, *cxy(q), col)


def frame(t):
    im = canvas(W, H)
    heat = np.zeros((H, W))
    g = geo(t)
    over = []   # crisp bits drawn on top of the fire: (function, args)

    # the draw: sparks spit out of the scabbard mouth along the draw line, a glint runs up the steel's edge
    mouth = geo(T_DRAW0)["ts"]
    if T_DRAW0 - 0.01 <= t < T_DRAW1 + 0.25:
        over.append((spark_field, (im, list(np.arange(T_DRAW0 + 0.01, T_DRAW1, 0.012)), t, 0.26, (40.0, 100.0), 45.0, -40.0, 140.0, 3, 3, lambda tb: mouth)))
    if T_DRAW0 + 0.02 <= t < T_DRAW1:
        k1 = min(1.0, (t - T_DRAW0) / (T_DRAW1 - T_DRAW0) * 1.3)
        over.append((dots, (im, [g["at"](k1 * j / 8.0) + np.array([0.0, -0.6]) for j in range(6, 9)], COLD[5])))

    # the wipe
    if T_WIPE0 <= t < T_FLICK + 0.04:   # gone as the sword arm drops into the swing (0.77 on)
        fh = min(1.0, max(0.0, g["fh"])) if t < T_FLICK else 1.0
        lit_tongues(heat, g, t, fh + 0.04, 1.0 - 0.6 * max(0.0, t - T_FLICK) / 0.04)
        if t < T_FLICK:
            fp = g["at"](min(1.0, fh))
            over.append((star, (im, fp + np.array([0.0, -0.5]), math.degrees(math.atan2(g["u"][1], g["u"][0])), 4 + (1 if math.sin(t * 60.0) > 0 else 0), 2)))
            ahead = min(1.0, fh + 0.09)
            over.append((dots, (im, [g["at"](fh + (ahead - fh) * j / 3.0) for j in range(4)], COLD[5])))
    if T_WIPE0 <= t < T_FLICK + 0.35:
        over.append((spark_field, (im, list(np.arange(T_WIPE0 + 0.02, T_FLICK, 0.016)), t, 0.26, (35.0, 85.0), 50.0, -125.0, 150.0, 7, 2,
                                   lambda tb: geo(tb)["at"](min(1.0, max(0.0, geo(tb)["fh"]))))))
    if T_WIPE0 + 0.05 <= t < T_END:
        def wsrc(tb, r):
            gg = geo(tb)
            return gg["at"](float(r.uniform(0.15, 1.0)) * min(1.0, max(0.05, gg["fh"])))
        over.append((frost, (im, list(np.arange(T_WIPE0 + 0.05, T_FLICK + 0.05, 0.03)), t, wsrc, 11, (0.35, 0.6))))

    # the flick: a star on the point, a plume of cold fire streams off it back and up and lets go in rising bits, sparks
    tf = t - T_FLICK
    if 0 <= tf < 0.40:
        tip0 = geo(T_FLICK)["tp"]
        if tf < 0.07:   # on the point while it still is where the fire left it (the scoop starts at 0.80)
            r0 = 9.0 * (1.0 - tf / 0.07) + 3.0
            over.append((star, (im, tip0, 200.0, r0, r0 * 0.45)))
        if tf < 0.11:   # the fire streams off the point as he flicks it: a plume back and up from the point, its tongues wavering
            q = tf / 0.11
            for j, (da, ln, w0) in enumerate(((0.0, 17.0, 2.6), (-22.0, 11.0, 1.6), (20.0, 12.0, 1.7), (-8.0, 8.0, 1.4))):
                tongue(heat, cxy(tip0 + np.array([-1.0, 0.0]) * 60.0 * tf), -148.0 + da, ln * (0.75 + 0.6 * math.sin(math.pi * min(1.0, q * 1.4))),
                       w0 * (1.0 - 0.35 * q), t, j * 1.9, 1.0, 1.2, 0.35)
        if 0.07 <= tf < 0.34:   # it lets go: bits of cold fire keep rising and shrink, sparks fly on
            over.append((bits, (im, tip0, tf - 0.07)))
        over.append((spark_field, (im, [T_FLICK + k * 0.008 for k in range(5)], t, 0.24, (50.0, 130.0), 60.0, -140.0, 170.0, 21, 3, lambda tb: tip0)))
        over.append((frost, (im, [T_FLICK + 0.02 + k * 0.025 for k in range(7)], t,
                             lambda tb, r: tip0 + np.array([float(r.uniform(-10, 2)), float(r.uniform(-8, 0))]), 23, (0.25, 0.45), (14.0, 26.0))))
        if tf < 0.06:   # the fingers still burn as they snap off
            over.append((star, (im, g["hand"], 200.0, 3, 1)))

    ts_ = t - T_SET
    if 0 <= ts_ < 0.05:   # the guard locks: a clink star on the point
        over.append((star, (im, g["tp"], 0.0, 8 if ts_ < 0.025 else 5, 3 if ts_ < 0.025 else 2)))
    if 0 <= ts_ < 0.3:
        gs0 = geo(T_SET)
        over.append((spark_field, (im, [T_SET + k * 0.006 for k in range(3)], t, 0.22, (40.0, 100.0), 60.0, -70.0, 170.0, 31, 3,
                                   lambda tb: gs0["at"](0.4 + 0.6 * (round(tb * 1000) % 7) / 7.0))))

    # the hold: frost falling off the set blade
    if T_SET <= t < T_END:
        over.append((frost, (im, list(np.arange(T_SET, T_MOVE, 0.045)), t, lambda tb, r: geo(tb)["at"](float(r.uniform(0.2, 1.0))), 41, (0.3, 0.55))))

    # the first seal (the second is its own sheet, guard64_seal2)
    seal(heat, im, over, t, SEALS[0], 1.0)

    # the sheathe: frost sparks at the mouth as it clicks home
    tc = t - T_CLICK
    if 0 <= tc < 0.2:
        m = geo(T_CLICK)["ts"]
        over.append((spark_field, (im, [T_CLICK + k * 0.006 for k in range(4)], t, 0.2, (25.0, 60.0), 60.0, -90.0, 150.0, 51, 3, lambda tb: m)))
        if tc < 0.034:
            over.append((star, (im, m, -26.0, 5, 2)))

    heat_to(im, heat)
    for fn, args in over:
        fn(*args)
    return im


_BITS = [(float(x), float(y), float(v)) for x, y, v in zip(np.random.default_rng(9).uniform(-20, -3, 9), np.random.default_rng(10).uniform(-17, -4, 9),
                                                             np.random.default_rng(12).uniform(14, 30, 9))]


def bits(im, at, dt):
    """The plume let go: small flames (white root, ice, sky, blue tip) that keep rising off where it was, shrinking and blinking out."""
    for j, (x, y, v) in enumerate(_BITS):
        life = 0.12 + 0.07 * ((j * 7) % 3) / 2.0
        if dt > life:
            continue
        q = dt / life
        px, py = cxy(np.asarray(at, float) + np.array([x + 1.2 * math.sin(dt * 18.0 + j), y - v * dt]))
        hgt = 3 if q < 0.4 else 2 if q < 0.75 else 1
        if q > 0.8 and (j + int(dt * 60)) % 2:
            continue
        cols = [COLD[5], COLD[4], COLD[3]] if q < 0.5 else [COLD[4], COLD[3], COLD[2]]
        for k, c in enumerate(cols[:hgt]):
            put(im, px, py - k, c)
        if q < 0.5:
            put(im, px + 1, py, COLD[3])


T_MOVE = 1.18                        # the guard is held until here (the sheathe starts)


def seal(heat, im, over, t, t0, power):
    """A shield layer set on the guard: a white front runs down the set blade from the tsuba to the point, the fire flaring up only where it
    passes (a running wave, not a wall), and goes off at the point: a star, a long glint streak on past the point, sparks thrown forward and up."""
    dt = t - t0
    if dt < 0 or dt > 0.4:
        return
    g = geo(min(t, T_MOVE))
    L = g["len"]
    run = min(1.0, dt / SEAL_RUN)
    if dt < SEAL_RUN + 0.05 and t < T_MOVE:
        k, i = 0.08, 0
        while k <= run:
            age = (run - k) * SEAL_RUN + max(0.0, dt - SEAL_RUN)
            if age < 0.06:
                h = (4.0 + 7.0 * k) * power * (1.0 - age / 0.06) * _TH[(i + 7) % 64]
                p = cxy(g["at"](k))
                tongue(heat, (p[0] + 0.5, p[1]), -90.0, h, 1.1, t, k * 13.0 + i, 1.0, 0.5 + 0.1 * h, 0.0)
            k += 2.6 / L
            i += 1
        lo = max(0.0, run - 0.35) if dt < SEAL_RUN else run
        for j in range(int(lo * L), int(run * L) + 1):   # the passed steel goes white behind the front for a moment
            p = cxy(g["at"](min(1.0, j / L)))
            add(heat, p[0], p[1], 1.0)
        if dt < SEAL_RUN:
            over.append((star, (im, g["at"](run) + np.array([0.0, -0.5]), 0.0, int(3 * power) + 1, 2)))
    tb = dt - SEAL_RUN
    tip = g["tp"]
    fl = 0.12 if t0 == SEALS[0] else 0.10
    if 0 <= tb < fl:
        q = tb / fl
        r0 = (10.0 * power) * (1.0 - q) + 3
        over.append((star, (im, tip, -10.0, r0, r0 * 0.4)))
        ln = int((14.0 * power) * (1.0 - 0.5 * q))   # the glint runs on past the point along the blade's line
        cols = [COLD[5]] * (ln // 2) + [COLD[4]] * (ln // 3) + [COLD[3]] * (ln - ln // 2 - ln // 3)
        over.append((dots, (im, [tip + g["u"] * (k + 2) for k in range(ln) if q < 0.6 or k > ln * 0.4], COLD[4 if q > 0.5 else 5])))
    births = [t0 + SEAL_RUN + k * 0.007 for k in range(int(3 * power) + 1)]
    over.append((spark_field, (im, births, t, 0.24, (40.0, 110.0 * power), 50.0, -45.0, 150.0, 61 + int(10 * power), 3, lambda x: tip)))


def seal2(t):
    im = canvas(W, H)
    heat = np.zeros((H, W))
    over = []
    seal(heat, im, over, t, SEALS[1], 1.3)
    heat_to(im, heat)
    for fn, args in over:
        fn(*args)
    return im


def frames_over(fn, t0, t1):
    out, t, i = [], t0, 0
    while t < t1 - 1e-6:
        ms = int(round((i + 1) * FR * 1000)) - int(round(i * FR * 1000))   # 33 / 34 / 33: the sheet keeps the game's 30 fps
        out.append((fn(t + LAG), ms))
        i += 1
        t = t0 + i * FR
    return out


def main():
    built = {}
    T0 = T_DRAW0
    built["guard64_blade"] = sheet(GAME, "guard64_blade", frames_over(frame, T0, T_END), PIV)
    built["guard64_seal2"] = sheet(GAME, "guard64_seal2", frames_over(seal2, SEALS[1], SEALS[1] + 0.4), PIV)
    p = round(PX, 3)
    layers = [{"fx": "guard64_blade", "anchor": "hero_ground", "dx": 0, "dy": 0, "t": round(T0, 3), "px": p, "z": 34, "shake": 4.0, "shakeT": T_FLICK},
              {"fx": "guard64_seal2", "anchor": "hero_ground", "dx": 0, "dy": 0, "t": round(SEALS[1], 3), "px": p, "z": 35, "minShield": 2, "shake": 5.0,
               "shakeT": round(SEALS[1] + SEAL_RUN, 3)}]
    timing = {"windupMs": WINDUP_MS, "raise": int(round(T_DRAW0 * 1000)), "stroke": int(round(T_WIPE0 * 1000)), "flick": int(round(T_FLICK * 1000))}
    print(json.dumps({"layers": layers, "drop": ["sparks", "tip"], "timing": timing}))
    if len(sys.argv) > 2:
        im = built["guard64_blade"]
        fw = W
        n = im.width // fw
        cols = 8
        pv = Image.new("RGBA", (fw * cols, H * ((n + cols - 1) // cols)), (88, 94, 106, 255))
        for i in range(n):
            pv.alpha_composite(im.crop((i * fw, 0, (i + 1) * fw, H)), ((i % cols) * fw, (i // cols) * H))
        pv.resize((pv.width * 2, pv.height * 2), Image.NEAREST).save(sys.argv[2])


if __name__ == "__main__":
    main()
