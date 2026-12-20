"""Khai Mở: A Tu La Giới for the 64 x 64 samurai, in his own pixels (4.963 pt): his ultimate opens the Asura realm over the battlefield.

  the gather  0.03-0.66  under his crouch the floor cracks open a little, dark red light in the cracks, stones lift off the floor and hang round him,
                         embers rise; when he springs (0.38) the stones are flung away, a flat flash and chips at his feet
  the rise    0.43-0.62  the draw comes round under him and rises straight up as he climbs: a pixel slash of dark red fire
  (nothing opens in the air while he leaps, hangs and dives)
  the chop    0.93-1.16  the falling two-handed cut from behind his head to the floor: one big crescent of dark red fire
  the impact  1.04       a flat white-hot flash along the floor, light spitting up from the point, the stones blown up, sparks (hit-stop, shake)
  the cleft   1.07-1.62  right after the cut, space tears open along the blade's own path (the chop's crescent, from behind his head down to
                         the point): a white-hot hairline through the hit-stop, then its lips part, white-hot cooling to crimson, the realm
                         violet-black inside, dark tongues and shards; widest up in the open air, a slit past the enemy's head; it closes
                         from the far end of the cut down into the floor and spurts into the floor split at the point (1.50). Split in
                         depth: realm64_cleft behind both fighters, realm64_cleft_low (below 42 px up) over the enemy's body, under him
  the split   1.04-2.24  from the point the floor splits across the whole arena, left past his home and right past the enemy: jagged cracks race
                         out with white-hot fronts and cool to crimson, dark red light streaks up out of them, low dark tongues lick along them,
                         floor slabs heave up and settle; it all sinks to the realm's floor
  the realm   (3 turns)  realm64_floor: the same cracks glowing dim crimson, a slow pulse running out along them, a few embers rising (behind
                         the fighters, under the HUD); realm64_close: when it ends the cracks flare once and seal from their ends inward
Every slash is drawn from the clip itself (skill_realm, rig/tools/wip/realm.py, sampled at the game's 30 fps) carried along SkillMotion.leap_at
(data/skills.json "leapArc"), so the fire sits on the blade wherever he is. No rings, domes, halos or soft glow: cracks, streaks, tongues, shards.
FxFlip sheets; prints {"layers", "drop"} for data/karma_fx.json (vfx_karma_realm).

  python -I make_realm_fx.py <game root> [preview.png]
"""
import importlib.util, json, math, os, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fxkit import PX, canvas, put

GAME = sys.argv[1] if len(sys.argv) > 1 else ""
FR = 1.0 / 30.0
LAG = 0.033        # rig time - layer time: a layer starts one game frame after the clip
# the realm's light: violet-black (the realm behind the cleft, the katana's realm look) -> plum -> wine -> crimson -> hot red -> white-hot
HELL = [(14, 4, 22), (40, 8, 44), (80, 12, 50), (134, 16, 46), (194, 26, 44), (240, 66, 54), (255, 150, 112), (255, 238, 228)]
GLINT = [(74, 26, 120), (138, 47, 184), (217, 123, 255)]     # RigFx "realm": the violet in the dark of the cleft
STONE = [(30, 28, 34), (58, 56, 64), (96, 94, 102), (140, 138, 146)]


# ---------------------------------------------------------------- the clip and the leap, sampled like the game plays them
def _rig():
    here = Path(__file__).resolve().parent
    tools = here.parent / "rig" / "tools"
    if not os.environ.get("RIG_EXTRA_CLIPS") and not (tools / "clips" / "realm.py").exists():
        os.environ["RIG_EXTRA_CLIPS"] = str(tools / "wip" / "realm.py")
    argv, sys.argv = sys.argv, ["build_rig64.py", str(here.parent / "source"), "unused", "6"]
    spec = importlib.util.spec_from_file_location("rig64", tools / "build_rig64.py")
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    sys.argv = argv
    b.W0 = b.fk({})
    a = b.anims()["skill_realm"]
    return b, a["_vals"], a.get("z")


B, VALS, ZO = _rig()


def _skill():
    p = Path(GAME) / "data/skills.json" if GAME else None
    if p and p.exists():
        for s in json.loads(p.read_text(encoding="utf-8"))["skills"]:
            if s["id"] == "sk_karma_realm":
                return s
    return {"impactMs": 1040, "leapArc": {}}


SKILL = _skill()
ARC = SKILL.get("leapArc", {})
ENEMY_DX = 561.6 / PX            # the enemy's feet from his (art px)
T_IMP = SKILL.get("impactMs", 1040) / 1000.0


def leap_at(t):
    """SkillMotion.leap_at in art px from his home feet (y down)."""
    a = lambda k, d: float(ARC.get(k, d))
    t0, t1, t2, t3, t4, t5 = a("lift", 0.38), a("apex", 0.64), a("hang", 0.9), a("land", 1.04), a("leave", 1.42), a("home", 1.6)
    land = np.array([ENEMY_DX - a("stopPx", 170) / PX, 0.0])
    top = np.array([land[0] - a("apexPx", 80) / PX, -a("height", 190) / PX])
    hung = top + np.array([a("drift", 16) / PX, -a("float", 12) / PX])
    if t < t0 or t >= t5:
        return np.zeros(2)
    if t < t1:
        u = (t - t0) / (t1 - t0)
        return np.array([top[0] * (1 - (1 - u) ** 1.6), top[1] * (1 - (1 - u) ** 2)])
    if t < t2:
        u = (t - t1) / (t2 - t1)
        return top + (hung - top) * (u * u * (3 - 2 * u))
    if t < t3:
        u = (t - t2) / (t3 - t2)
        return hung + (land - hung) * u * u
    if t < t4:
        return land
    u = (t - t4) / (t5 - t4)
    return np.array([land[0] * (1 - u * u * (3 - 2 * u)), 0.0])


GROUND = np.array([35.5, 61.5])   # his feet in the rig's art frame


def blade(t, f=1.0):
    """A point of the blade (0 tsuba .. 1 tip) in the world at time t (art px from his home feet)."""
    v = B.sample(VALS, t)
    return leap_at(t) + B.blade_at(v, f) - GROUND


X_IMP = float(blade(T_IMP)[0])     # where the point strikes the floor


# ---------------------------------------------------------------- drawing helpers
def bands(heat, im, cuts=(0.86, 0.66, 0.47, 0.30, 0.17), lo=2):
    """Hard bands of HELL from a heat field: 7 6 5 4 3, then `lo`; nothing where heat <= 0."""
    c = np.full(heat.shape, lo)
    for i, k in enumerate(cuts):
        c = np.where((heat > k) & (c == lo), 7 - i, c)
    on = heat > 0.0
    for i in range(len(HELL)):
        im[on & (c == i)] = (*HELL[i], 255)


def rim(im, col=HELL[1]):
    a = im[..., 3] > 0
    ring = ~a & (np.roll(a, 1, 0) | np.roll(a, -1, 0) | np.roll(a, 1, 1) | np.roll(a, -1, 1))
    im[ring] = (*col, 255)


def tongue(heat, cx, base, w0, h, ph, t, level=1.0, amp=None, lean=0.0):
    """A tongue of fire: wide at the root, a wavering tip that sways more near the top (as make_pyre_fx.tongue)."""
    H, W = heat.shape
    if h < 1.0 or w0 < 0.4:
        return
    amp = 0.085 * h if amp is None else amp
    for k in range(int(h) + 1):
        u = k / max(1.0, h)
        sway = amp * u ** 1.4 * math.sin(ph + t * 9.0 + u * 3.4) + 0.4 * amp * u ** 2 * math.sin(ph * 1.7 - t * 13.0 + u * 7.0) + lean * u ** 1.3
        hw = w0 * (1.0 - u) ** 0.7 * (1.0 + 0.14 * math.sin(t * 17.0 + k * 0.42 + ph))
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


def line(im, a, b, col, only_empty=False):
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for k in range(n + 1):
        p = a + (b - a) * (k / max(1, n))
        x, y = int(math.floor(p[0])), int(math.floor(p[1]))
        if 0 <= x < im.shape[1] and 0 <= y < im.shape[0] and (not only_empty or im[y, x, 3] == 0):
            im[y, x] = (*col, 255)


def sparks(im, x0, y0, t, n, seed, spread=70.0, speed=(60.0, 160.0), life=0.3, up=-90.0, grav=120.0):
    """Short hot streaks along their flight, cooling as they slow (make_pyre_fx.sparks in the realm's colours)."""
    r = np.random.default_rng(seed)
    for i in range(n):
        a = math.radians(up + float(r.uniform(-spread, spread)))
        v = float(r.uniform(*speed))
        lt = life * float(r.uniform(0.6, 1.0))
        if t > lt or t < 0:
            continue
        x, y = x0 + math.cos(a) * v * t, y0 + math.sin(a) * v * t + grav * t * t
        dx, dy = math.cos(a), math.sin(a) + 2 * grav * t / v
        nrm = math.hypot(dx, dy)
        c = 7 if t < 0.35 * lt else 6 if t < 0.65 * lt else 5
        for k in range(3 if t < 0.5 * lt else 2):
            xx, yy = int(round(x - dx / nrm * k)), int(round(y - dy / nrm * k))
            if 0 <= xx < im.shape[1] and 0 <= yy < im.shape[0] and im[yy, xx, 3] == 0:
                im[yy, xx] = (*HELL[max(4, c - k)], 255)


def stone(im, x, y, w, h, lit=True):
    """A broken piece of the floor: grey with a light top edge, dark under; `lit` = the realm's light catches its underside."""
    x, y = int(round(x)), int(round(y))
    for dy in range(h):
        for dx in range(w):
            c = STONE[3] if dy == 0 and dx < w - 1 else STONE[2] if dy == 0 else STONE[1] if dy < h - 1 else STONE[0]
            put(im, x + dx, y + dy, c)
    if lit:
        for dx in range(1, w):
            put(im, x + dx, y + h, HELL[4] if dx % 2 else HELL[3])


def chips(im, x0, y0, t, n, seed, spread=50.0, up=110.0, side=0.0, big=0):
    """Stones blown up out of the floor and falling back (gone once they land); side > 0 throws them to the right, < 0 to the left."""
    r = np.random.default_rng(seed)
    for i in range(n):
        vx = float(r.uniform(-spread, spread)) + side
        vy = -float(r.uniform(0.4, 1.0) * up)
        x, y = x0 + float(r.uniform(-3, 3)) + vx * t, y0 + vy * t + 520.0 * t * t
        if y > y0 + 1 or t < 0 or t > 0.9:
            continue
        w, h = (4, 3) if i < big else ((3, 2) if i % 3 == 0 else (2, 2))
        if i < big and int(t * 20 + i) % 2:   # the big ones tumble
            w, h = h, w
        stone(im, x - w / 2, y - h, w, h, lit=i % 2 == 0)


class Canvas:
    """A sheet's canvas in world art px (from his home feet): x0 .. x0 + w, y0 .. y0 + h."""

    def __init__(self, x0, y0, w, h):
        self.x0, self.y0, self.w, self.h = int(x0), int(y0), int(w), int(h)

    def new(self):
        return canvas(self.w, self.h)

    def heat(self):
        return np.zeros((self.h, self.w))

    def at(self, p):
        return np.array([p[0] - self.x0, p[1] - self.y0], float)

    def pivot(self, anchor):
        """the sheet pivot for an anchor ("hero": his home feet, "enemy": the enemy's feet)."""
        ax = 0.0 if anchor == "hero" else ENEMY_DX
        return (int(round(ax - self.x0)), int(round(-self.y0)))


# ---------------------------------------------------------------- the gather (his home, behind him)
T_SPRING = float(ARC.get("lift", 0.38))
GC = Canvas(-50, -50, 108, 66)
_GR = np.random.default_rng(7)
G_CRACKS = []       # cracks under his crouch: (start, direction, length, seed)
for sx, ang, ln in ((-2, 186, 24), (3, -6, 26), (-6, 160, 15), (6, 22, 18), (1, 96, 9), (-9, 200, 10)):
    G_CRACKS.append((np.array([sx, 2.0]), math.radians(ang), ln, int(_GR.integers(1000))))
G_STONES = [(float(_GR.uniform(-24, 28)), float(_GR.uniform(0.12, 0.26)), float(_GR.uniform(7, 22)), int(_GR.integers(0, 3)), float(_GR.uniform(0, 6.3)))
            for _ in range(10)]


def jag_path(p0, ang, ln, seed, step=2.0, wobble=0.55, flat=0.45):
    """A jagged crack on the floor from p0 heading ang (the y of the floor squashed by `flat`, it is seen from the side)."""
    r = np.random.default_rng(seed)
    pts, p, a = [np.array(p0, float)], np.array(p0, float), ang
    for _ in range(int(ln / step)):
        a += float(r.normal(0, wobble))
        a = ang + max(-0.9, min(0.9, a - ang))
        p = p + step * np.array([math.cos(a), math.sin(a) * flat])
        pts.append(p.copy())
    return pts


def gather(t):
    im = GC.new()
    grow = min(1.0, max(0.0, (t - 0.05) / 0.31)) ** 0.8
    beat = max(0.0, 1.0 - min(abs(t - b) for b in (0.17, 0.27, 0.35)) / 0.03)   # the realm's pulse under him
    fade = 0 if t < 0.44 else 1 if t < 0.52 else 2 if t < 0.6 else 3
    if fade < 3:
        for p0, ang, ln, seed in G_CRACKS:
            pts = jag_path(p0, ang, ln * grow, seed)
            for k in range(len(pts) - 1):
                a, b = GC.at(pts[k]), GC.at(pts[k + 1])
                hot = 5 if (k >= len(pts) - 3 and grow < 1) or beat > 0.5 else 4
                line(im, a, b, HELL[max(2, hot - fade)])
                line(im, a + (0, 1), b + (0, 1), HELL[1], only_empty=True)
    # stones lifting off the floor and hanging round him, flung away when he springs
    for i, (sx, ts, hh, kind, ph) in enumerate(G_STONES):
        if t < ts:
            continue
        w, h = ((3, 2), (2, 2), (4, 3))[kind]
        if t < T_SPRING + 0.01:
            u = min(1.0, (t - ts) / (T_SPRING - ts))
            y = 1.0 - (hh * (1 - (1 - u) ** 2.2)) + 0.7 * math.sin(t * 19 + ph)
            x = sx + 0.5 * math.sin(t * 11 + ph)
        else:
            tf = t - T_SPRING - 0.01
            y0 = 1.0 - hh
            out = 1.0 if sx > 2 else -1.0
            x = sx + out * (60 + 9 * i) * tf
            y = y0 - (30 + 4 * i) * tf + 300 * tf * tf
            if y > 2:
                continue
        p = GC.at((x, y))
        stone(im, p[0], p[1] - h, w, h, lit=True)
    # embers off the cracks
    r = np.random.default_rng(21)
    for i in range(14):
        t0 = float(r.uniform(0.08, 0.5))
        age = t - t0
        if not 0 <= age < 0.3 or t > 0.6:
            continue
        x = float(r.uniform(-22, 24)) + 1.2 * math.sin(age * 20 + i)
        y = 1.0 - age * float(r.uniform(40, 80))
        put(im, *GC.at((x, y)), HELL[6 if age < 0.1 else 5 if age < 0.2 else 4])
    # he springs: a flat flash under his feet, chips kicked back off the floor, sparks
    ts = t - T_SPRING
    if 0 <= ts < 0.07:
        hw = 15 if ts < 0.034 else 20
        for k in range(-hw, hw + 1):
            p = GC.at((2 + k, 0))
            put(im, p[0], p[1], HELL[7] if (abs(k) < 9 and ts < 0.034) else HELL[6] if abs(k) < 12 else HELL[5])
            if abs(k) < 6 and ts < 0.034:
                put(im, p[0], p[1] - 1, HELL[7]); put(im, p[0], p[1] + 1, HELL[6])
    if 0 <= ts < 0.3:
        c = GC.at((0, 0))
        chips(im, c[0], c[1], ts, 12, 31, 40.0, 90.0, side=-30.0)
        sparks(im, c[0], c[1] - 1, ts, 14, 32, 70.0, (60.0, 150.0), 0.24, up=-110.0)
    return im


# ---------------------------------------------------------------- the slashes (world, drawn from the blade's path)
def smear(cv, t, ta, tb, window, fade_frames=4, inner=0.42):
    """A slash of dark red fire behind the blade: the tip's path and a line part-way down the blade over the last `window` s (from ta, up to
    tb), banded by age (newest white-hot); after tb it shrinks towards the newest edge and cools."""
    im = cv.new()
    if t < ta:
        return im
    k = max(0.0, (t - tb) / FR)
    if k > fade_frames:
        return im
    te = min(t, tb)
    ts = max(ta, te - window * (1.0 - 0.18 * k))
    if te - ts < 1e-3:
        return im
    n = 16
    taus = [ts + (te - ts) * i / (n - 1) for i in range(n)]
    tip = [cv.at(blade(x, 1.0)) for x in taus]
    inn = [cv.at(blade(x, 0.95 - (0.95 - inner) * (i / (n - 1)))) for i, x in enumerate(taus)]   # a thin tail, wide at the blade
    mask = Image.new("L", (cv.w, cv.h), 0)
    ImageDraw.Draw(mask).polygon([tuple(p) for p in tip + inn[::-1]], fill=255)
    m = np.asarray(mask) > 0
    ys, xs = np.nonzero(m)
    if len(xs) == 0:
        return im
    q = np.stack([xs + 0.5, ys + 0.5], 1)
    best_d, best_u, best_r = np.full(len(q), 1e9), np.zeros(len(q)), np.zeros(len(q))
    for i in range(n):
        a, b = inn[i], tip[i]
        ab = b - a
        r = np.clip(((q - a) @ ab) / max(1e-6, ab @ ab), 0, 1)
        d = np.linalg.norm(a + r[:, None] * ab - q, axis=1)
        sel = d < best_d
        best_d[sel], best_u[sel], best_r[sel] = d[sel], i / (n - 1), r[sel]
    score = 0.78 * best_u + 0.34 * best_r - 0.04 - 0.1 * k
    ci = np.where(score > 0.8, 7, np.where(score > 0.64, 6, np.where(score > 0.48, 5, np.where(score > 0.33, 4, np.where(score > 0.2, 3, 2)))))
    for c in range(2, 8):
        sel = ci == c
        im[ys[sel], xs[sel]] = (*HELL[c], 255)
    rim(im, HELL[1])
    return im


def bbox(fn_pts, times, pad=6):
    xs, ys = [], []
    for t in times:
        for f in (0.3, 1.0):
            p = blade(t, f)
            xs.append(p[0]); ys.append(p[1])
    return Canvas(math.floor(min(xs)) - pad, math.floor(min(ys)) - pad, math.ceil(max(xs) - min(xs)) + 2 * pad + 2, math.ceil(max(ys) - min(ys)) + 2 * pad + 2)


T_RISE0, T_RISE1 = 0.44, 0.52
RC = bbox(None, np.linspace(T_RISE0 - 0.03, T_RISE1, 30))
T_CHOP0, T_CHOP1 = 0.935, T_IMP
CC = bbox(None, np.linspace(T_CHOP0 - 0.02, T_CHOP1, 30))


def rise(t):
    return smear(RC, t, T_RISE0, T_RISE1, 0.11, fade_frames=1, inner=0.5)


def chop(t):
    im = smear(CC, t, T_CHOP0, T_CHOP1, 0.07 if t < T_CHOP1 - 1e-6 else 0.055, fade_frames=2, inner=0.3)   # it gives way to the cleft
    return im


# ---------------------------------------------------------------- the cleft: the cut itself tears space open along the blade's path (behind the fighters)
T_PART, T_FULL = T_IMP + FR, T_IMP + 0.16            # its lips part right after the cut, wide open by here
T_DRAIN0, T_DRAIN1 = T_IMP + 0.28, T_IMP + 0.46      # it closes from the far end of the cut down into the floor, at the point
F_CL = 0.88                                          # its centre line: this far along the blade (the chop's crescent lies inside the tip)


def _cleft_path():
    pts = np.array([blade(x, F_CL) for x in np.linspace(T_CHOP0, T_IMP, 90)])
    pts[-1] = (X_IMP, -0.5)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    return pts, cum / cum[-1], float(cum[-1])


KP, KS, KLEN = _cleft_path()
KC = Canvas(int(KP[:, 0].min()) - 16, int(KP[:, 1].min()) - 12, int(KP[:, 0].max() - KP[:, 0].min()) + 32, int(-KP[:, 1].min()) + 18)
# how wide it opens along the cut (s 0 behind his head .. 1 the point on the floor): widest up in the open air above both heads, a narrow slit
# past the enemy's head, a little wider again down its front, pinched shut at the floor
_WS = [0.0, 0.05, 0.16, 0.25, 0.33, 0.41, 0.5, 0.57, 0.66, 0.78, 0.9, 0.97, 1.0]
_WW = [0.0, 1.2, 3.5, 6.5, 9.0, 8.5, 5.0, 3.0, 3.5, 4.0, 2.5, 1.2, 0.8]
# up in the air it opens mostly towards him (the inner side, under the banner's edge it stays narrow), lower down evenly
_FIN = ([0.0, 0.5, 0.62, 1.0], [1.45, 1.45, 1.0, 1.0])
_KR = np.random.default_rng(17)


def _runs(n, vals, lo=2, hi=6):
    out, v = [], 0
    while len(out) < n:
        v = int(_KR.choice(vals))
        out += [v] * int(_KR.integers(lo, hi))
    return np.array(out[:n], float)


K_EDGE = np.stack([_runs(400, [0, 0, 1, 2]), _runs(400, [0, 0, 1, 2])])   # ragged lips (outer, inner) in runs, per step along the cut
K_JAG = np.cumsum(_runs(400, [-1, 0, 0, 1], 3, 8) * 0.35)                 # its centre line zigzags a little
K_JAG = np.clip(K_JAG - np.convolve(K_JAG, np.ones(41) / 41, "same"), -2.0, 2.0)
K_FORK = [(float(_KR.uniform(0.1, 0.45)), int(_KR.choice([-1, -1, 1])), int(_KR.integers(4, 10))) for _ in range(8)]


def _cleft_geom():
    """For every canvas pixel near the cut: s along it, and the signed distance from its centre line (< 0 the outer side, away from him)."""
    ys, xs = np.mgrid[0:KC.h, 0:KC.w]
    q = np.stack([xs.ravel() + KC.x0 + 0.5, ys.ravel() + KC.y0 + 0.5], 1)
    best_d, best_s, best_n = np.full(len(q), 1e9), np.zeros(len(q)), np.zeros(len(q))
    for i in range(len(KP) - 1):
        a, b = KP[i], KP[i + 1]
        ab = b - a
        r = np.clip(((q - a) @ ab) / max(1e-6, ab @ ab), 0, 1)
        c = a + r[:, None] * ab
        d = np.linalg.norm(q - c, axis=1)
        sel = d < best_d
        cross = ab[0] * (q[:, 1] - c[:, 1]) - ab[1] * (q[:, 0] - c[:, 0])
        best_d[sel], best_s[sel] = d[sel], (KS[i] + (KS[i + 1] - KS[i]) * r)[sel]
        best_n[sel] = np.where(cross < 0, -d, d)[sel]
    return best_s.reshape(KC.h, KC.w), best_n.reshape(KC.h, KC.w)


K_S, K_N = _cleft_geom()


def k_at(s, n=0.0):
    """the world point at s along the centre line, n px out along its normal (n < 0 the outer side)"""
    i = int(min(len(KP) - 2, np.searchsorted(KS, s, side="right") - 1))
    u = (s - KS[i]) / max(1e-6, KS[i + 1] - KS[i])
    p = KP[i] + (KP[i + 1] - KP[i]) * u
    d = KP[i + 1] - KP[i]
    d = d / max(1e-6, float(np.linalg.norm(d)))
    nrm = np.array([d[1], -d[0]])            # the outer side (the cross product < 0)
    return p - nrm * n


def k_width(t):
    """the half-width of the open cleft per pixel (from s), at time t"""
    o = 0.0 if t < T_PART else 1.0 - (1.0 - min(1.0, (t - T_PART) / (T_FULL - T_PART))) ** 2
    w = np.interp(K_S, _WS, _WW) * o * (1.0 + 0.06 * math.sin(t * 31.0))
    if t > T_DRAIN0:   # closing from the far end of the cut down into the floor
        sc = min(1.05, ((t - T_DRAIN0) / (T_DRAIN1 - T_DRAIN0)) ** 1.25 * 1.05)
        w = w * np.clip((K_S - sc) / 0.14, 0.0, 1.0)
    return w


Y_FRONT = -42.0                       # below this the cut runs down the enemy's front: that part is drawn over the enemy (under him), the rest behind
S_FRONT = float(KS[int(np.argmax((KP[:, 1] > Y_FRONT) & (KS > 0.5)))])
_KCACHE = {}


def cleft_part(t, low):
    """the cleft split in depth: low = the part down the enemy's front (over the enemy's body), else the rest (behind both fighters, so it
    never hides a head or his face)"""
    key = round(t, 4)
    if key not in _KCACHE:
        _KCACHE.clear()
        _KCACHE[key] = cleft(t)
    im = _KCACHE[key].copy()
    m = K_S >= S_FRONT
    im[~m if low else m] = 0
    return im


def cleft(t):
    im = KC.new()
    if t < T_IMP or t >= T_DRAIN1 + 4 * FR:
        return im
    heat = KC.heat()
    idx = np.clip((K_S * 399).astype(int), 0, 399)
    kn = K_N - K_JAG[idx]
    fin = np.interp(K_S, *_FIN)
    hw = k_width(t) * np.where(kn < 0, 2.0 - fin, fin)
    rag = np.where(kn < 0, K_EDGE[0][idx], K_EDGE[1][idx]) * np.clip(hw / 2.0, 0.0, 1.0)
    edge = np.abs(kn) - (hw + rag)
    cool = 1.0 - 0.3 * min(1.0, max(0.0, (t - T_FULL) / 0.25))      # the lips cool from white-hot towards crimson
    reach = np.ones_like(K_S, bool)
    if t > T_DRAIN0:   # behind the closing front only a cooling hairline is left, then nothing
        sc = min(1.05, ((t - T_DRAIN0) / (T_DRAIN1 - T_DRAIN0)) ** 1.25 * 1.05)
        reach = K_S > sc - 0.1
    open_ = (hw >= 1.0) & (edge <= -1.0) & reach
    heat[open_] = -1.0
    lip = reach & ~open_ & (edge < 3.2) & (hw >= 1.0)
    heat[lip] = np.maximum(heat[lip], (0.98 - 0.22 * np.maximum(0.0, edge[lip] + 1.0)) * cool)
    hair = reach & (hw < 1.0) & (np.abs(kn) < 1.0)                   # the hairline: the cut's line before it opens, and where it has closed
    if t < T_PART + FR or t > T_DRAIN0:
        heat[hair] = np.maximum(heat[hair], 0.99 if t < T_PART + FR else 0.5 * cool)
    if t >= T_DRAIN1:   # it is gone into the floor: a last spurt of light at the point
        heat[:] = 0.0
        k = int(round((t - T_DRAIN1) / FR))
        c = KC.at((X_IMP, 0))
        for y in range(int(12 - 3 * k)):
            if k == 0 or (y + k) % 3:
                put(im, c[0], c[1] - 1 - y - 2 * k, HELL[7 - min(3, k)])
                if y < 6 - 2 * k:
                    put(im, c[0] + 1, c[1] - 1 - y - 2 * k, HELL[6])
        for d in range(-int(14 - 4 * k), int(14 - 4 * k) + 1):   # the light runs off into the floor crevasse
            if (d + k) % (2 + k) == 0 or k == 0:
                put(im, c[0] + d, c[1] + (1 if abs(d) > 6 else 0), HELL[7 - min(2, k) if abs(d) < 8 else 5])
        sparks(im, c[0], c[1] - 1, (t - T_DRAIN1) + 0.02, 10, 77, 50.0, (60.0, 150.0), 0.2)
        return im
    # dark tongues licking off both lips down the enemy's side of the cut, leaning out
    if t >= T_PART + FR:
        for i, s0 in enumerate(np.arange(0.4, 0.93, 0.045)):
            w0 = float(np.interp(s0, _WS, _WW)) * min(1.0, (t - T_PART) / (T_FULL - T_PART))
            if t > T_DRAIN0:
                sc = min(1.05, ((t - T_DRAIN0) / (T_DRAIN1 - T_DRAIN0)) ** 1.25 * 1.05)
                w0 *= max(0.0, min(1.0, (s0 - sc) / 0.14))
            if w0 < 1.5:
                continue
            for side in (-1, 1):
                p = KC.at(k_at(s0, side * (w0 + 1.5)))
                lean = 1.4 if p[0] > KC.at(k_at(s0))[0] else -1.4
                tongue(heat, p[0], p[1], 1.3 + 0.12 * w0, (2.5 + 0.8 * w0) * (0.8 + 0.3 * math.sin(t * 13 + i * 2.1 + side)), i * 1.7 + side, t, 0.72,
                       amp=0.8, lean=lean)
    # forks of the crack running out into the air off its lips, up where it is wide
    if T_PART <= t < T_DRAIN0 + 0.06:
        for s0, side, ln in K_FORK:
            w0 = float(np.interp(s0, _WS, _WW))
            grow = min(1.0, (t - T_PART) / 0.08)
            base = k_at(s0, side * (w0 + 1.0))
            out = k_at(s0, side * (w0 + 12.0)) - base
            out = out / max(1e-6, float(np.linalg.norm(out)))
            for j in range(int(ln * grow)):
                p = KC.at(base + out * j + np.array([0.6 * ((j * 5) % 3 - 1), 0.0]))
                if 0 <= int(p[0]) < KC.w and 0 <= int(p[1]) < KC.h:
                    heat[int(p[1]), int(p[0])] = max(heat[int(p[1]), int(p[0])], (0.72 - 0.05 * j) * cool)
    void = heat < 0
    heat[void] = 0
    bands(heat, im)
    im[void] = (*HELL[0], 255)
    r = np.random.default_rng(int(t * 300))
    ys, xs = np.nonzero(void)
    for i in range(min(len(xs), 4 + int(len(xs) / 40))):   # glints of violet in the dark of the realm behind it
        j = int(r.integers(len(xs)))
        im[ys[j], xs[j]] = (*GLINT[int(r.integers(0, 3))], 255)
    rim(im, HELL[1])
    # shards of space breaking off the lips and falling
    if t >= T_PART + FR:
        r2 = np.random.default_rng(41)
        for i in range(18):
            t0 = T_PART + float(r2.uniform(0.0, 0.3))
            s0 = float(r2.uniform(0.08, 0.7))
            side = -1 if i % 2 else 1
            age = t - t0
            if not 0 <= age < 0.32:
                continue
            w0 = float(np.interp(s0, _WS, _WW))
            q = k_at(s0, side * (w0 + 2.0)) + np.array([8.0 * age * (1 if side < 0 else -1), -8 * age + 150 * age * age])
            p = KC.at(q)
            put(im, p[0], p[1], HELL[1]); put(im, p[0] + 1, p[1], HELL[1]); put(im, p[0], p[1] - 1, HELL[6 if age < 0.12 else 4])
    return im


# ---------------------------------------------------------------- the impact (in front of the enemy, over the fighters)
IC = Canvas(X_IMP - 64, -76, 128, 92)


def impact(t):
    im = IC.new()
    ta = t - T_IMP
    c = IC.at((X_IMP, 0))
    if ta < 0:
        return im
    k = int(round(ta / FR))
    if k <= 2:   # a flat white-hot flash along the floor, a wedge thick at the point and thin at its ends (a streak, not a ring)
        hw = (46, 40, 30)[k]
        for r in range(-4, 3):
            w = hw * (1.0 - abs(r + 0.5) / (4.5 if r < 0 else 3.0)) * (1.0 if k == 0 else 0.8)
            for d in range(-int(w), int(w) + 1):
                jag = (d * 7 + r * 3) % 5 == 0 and abs(d) > w * 0.6
                if jag:
                    continue
                f = abs(d) / max(1.0, w)
                col = HELL[7] if f < 0.55 - 0.15 * k else HELL[6] if f < 0.85 else HELL[5]
                put(im, c[0] + d, c[1] + r, col)
    if k <= 5:   # light spitting up out of the point: a few thin streaks, broken as they cool
        for i, (dx, lean, h0) in enumerate(((-2, -0.32, 30), (1, 0.06, 52), (3, 0.36, 26), (-5, -0.7, 16))):
            h = h0 * (1.0 + 0.3 * k)
            lo = h * (0.0 if k < 2 else 0.2 * (k - 1))
            col = HELL[7] if k == 0 else HELL[6] if k < 3 else HELL[5] if k < 5 else HELL[4]
            for y in range(int(lo), int(h)):
                if k >= 2 and (y + i * 3) % (7 - k) == 0:
                    continue
                x = c[0] + dx + y * lean
                put(im, x, c[1] - 1 - y, col if y < h - 4 else HELL[4])
                if y < h * 0.5 and k < 3:
                    put(im, x + (1 if lean >= 0 else -1), c[1] - 1 - y, HELL[6] if k == 0 else HELL[5])
    chips(im, c[0], c[1], ta, 30, 61, 70.0, 200.0, big=8)
    sparks(im, c[0], c[1] - 1, ta, 40, 62, 75.0, (90.0, 230.0), 0.36)
    return im


# ---------------------------------------------------------------- the split floor (behind the fighters) and the realm it leaves
SC = Canvas(-60, -34, 232, 56)
SPEED = 520.0                          # px / s the split races out along the floor
_SR = np.random.default_rng(101)


def _network():
    """The split: a crevasse from the point to both edges of the arena (MAIN: x -> (centre y, distance from the point along it, depth)), and
    cracks (BR: pixel -> distance): a star of short ones round the point (lines, not a ring) and branches off the crevasse, mostly towards us."""
    main, br = {}, {}
    pts_all = []
    for side, end in ((-1, SC.x0 + 1), (1, SC.x0 + SC.w - 2)):
        x, y, d = int(round(X_IMP)), 3.0, 0.0
        pts = [(x, y)]
        run = 0
        while (x - end) * side < 0:
            run -= 1
            if run <= 0:
                y = max(2.0, min(7.0, y + float(_SR.choice([-1, 1, 1, -1, 0]))))
                run = int(_SR.integers(2, 6))
            x += side
            d += 1.0 + (0.4 if run == int(run) and run % 4 == 0 else 0.0)
            far = abs(x - X_IMP)
            depth = 5.0 if far < 12 else 4.0 if far < 22 else 3.0 if far < 40 else 2.0 if far < 85 else 1.0
            if _SR.uniform() < 0.12:
                depth = max(1.0, depth - 1.0)
            main[x] = (y, d, depth)
            pts.append((x, y))
        pts_all.append(pts)

    def add(pts, d0):
        d = d0
        for p0, p1 in zip(pts[:-1], pts[1:]):
            n = int(max(abs(p1[0] - p0[0]), abs(p1[1] - p0[1]))) + 1
            for k in range(n):
                q = p0 + (p1 - p0) * (k / n)
                key = (int(math.floor(q[0])), int(math.floor(q[1])))
                d += float(np.linalg.norm(p1 - p0)) / n
                if key[0] in main and abs(key[1] - main[key[0]][0]) <= 1:
                    continue
                if key not in br or br[key] > d:
                    br[key] = d
    for ang, ln in ((115, 13), (70, 11), (30, 15), (150, 14), (-25, 8), (-155, 7), (96, 16)):
        add(jag_path(np.array([X_IMP, 4.0]), math.radians(ang), ln, int(_SR.integers(1000)), step=2.0, wobble=0.35, flat=0.75), 0.0)
    for pts in pts_all:
        for j in range(6, len(pts) - 3, 4):
            if _SR.uniform() < 0.5:
                continue
            x, y = pts[j]
            toward = _SR.uniform() < 0.78
            ang = math.radians(float(_SR.uniform(55, 125)) if toward else float(_SR.uniform(-150, -30)))
            ln = float(_SR.uniform(5, 14)) if toward else float(_SR.uniform(3, 6))
            q = jag_path(np.array([x, y + (1.5 if toward else -1.0)]), ang, ln, int(_SR.integers(1000)), step=2.0, wobble=0.4, flat=0.8)
            add([np.array([a[0], max(-8.0, min(18.0, a[1]))]) for a in q], main[x][1])
    return main, br


MAIN, BR = _network()
MAIN_X = sorted(MAIN)
BR_KEYS = sorted(BR)
DMAX = max(max(v[1] for v in MAIN.values()), max(BR.values()))
LIGHT = [x for x in MAIN_X if _SR.uniform() < (0.1 if abs(x - X_IMP) < 40 else 0.03)]      # where the realm's light streaks up out of the crevasse
SLABS = [(int(X_IMP) + dx, w, lift, tilt) for dx, w, lift, tilt in ((-17, 13, 8.0, -1), (11, 11, 7.0, 1), (-36, 9, 5.0, 1), (27, 8, 4.5, -1))]
SLABS += [(x, int(_SR.integers(5, 9)), float(_SR.uniform(2.0, 4.0)), int(_SR.choice([-1, 1]))) for x in MAIN_X if (x * 7) % 29 == 4 and abs(x - X_IMP) > 45]
KICKS = [x for x in MAIN_X if (x - int(X_IMP)) % 13 == 6]


def opened(d, t):
    return t - (T_IMP + d / SPEED)


def lip_col(a):
    """the colour of a fresh edge of the split, a s after it opened"""
    return 7 if a < FR else 6 if a < 0.09 else 5 if a < 0.22 else 4


def crevasse(im, t, dim=None):
    """The crevasse along the floor (the realm violet-black inside it, the lips lit) and the cracks off it. dim(d) -> lip colour (the realm's
    steady floor), or None to draw the opening at time t."""
    r = np.random.default_rng(3)
    for x in MAIN_X:
        y, d, depth = MAIN[x]
        if dim is None:
            a = opened(d, t)
            if a < 0:
                continue
            g = depth * min(1.0, a / 0.1) * (1.0 if a < 0.6 else max(0.6, 1.0 - (a - 0.6) / 1.0))
            c = lip_col(a) if a < 0.6 else (4 if a < 0.85 else 3) + (1 if (x + int(t * 10)) % 11 == 0 else 0)   # cooling to the floor's look
        else:
            c = dim(d)
            if c is None:
                continue
            g = 0.6 * depth
        gap = int(round(g))
        p = SC.at((x, y))
        put(im, p[0], p[1] - 1, HELL[c])                       # the far lip
        for k in range(gap):
            put(im, p[0], p[1] + k, HELL[0] if (x + k * 5 + int(r.integers(9))) % 13 else GLINT[0])
        put(im, p[0], p[1] + gap, HELL[max(2, c - 1)])         # the near lip, a step darker (it faces us)
        if dim is None and c >= 6:
            put(im, p[0], p[1] - 2, HELL[5])
    for (x, y) in BR_KEYS:
        d = BR[(x, y)]
        if dim is None:
            a = opened(d, t)
            if a < 0:
                continue
            c = lip_col(a) if a < 0.4 else 3 if a < 0.8 else 2
        else:
            c = dim(d)
            if c is None:
                continue
            c = max(2, c - 1)
        p = SC.at((x, y))
        if im[int(p[1]), int(p[0]), 3] == 0:
            put(im, p[0], p[1], HELL[c])


T_SETTLE = 2.04                        # from here the split is the realm's floor (floor(0)): the loop takes over from it without a step


def split(t):
    if t >= T_SETTLE:
        return floor(0)
    im = SC.new()
    heat = SC.heat()
    # the realm's light rising out of the crevasse as the front passes: tongues that flare white-hot, then darken to the realm's red-black (a
    # black-violet body, a crimson edge) and sink back in; tallest round the point, a low ripple out at the ends
    hot, dark = SC.heat(), SC.heat()
    for i, x in enumerate(MAIN_X):
        if x % 4 or (x * 11) % 9 == 0:
            continue
        y, d, depth = MAIN[x]
        a = opened(d, t)
        if not 0 <= a < 0.62:
            continue
        dx = x - X_IMP
        env = min(1.0, a / 0.07) * (1.0 if a < 0.2 else max(0.0, 1.0 - (a - 0.2) / 0.42) ** 1.3)
        h = (4.0 + 28.0 * math.exp(-abs(dx) / 40.0)) * (0.45 + ((x * 37) % 11) / 18.0) * env
        p = SC.at((x + 0.5, y - 0.5))
        tongue(hot if a < 0.12 else dark, p[0], p[1], 1.5 + 0.3 * depth, h, i * 1.3, t, 1.0, amp=0.05 * h + 0.3,
               lean=math.copysign(0.22 * h, dx) if abs(dx) > 3 else 0.0)   # leaning out from the point
    bands(hot, im, cuts=(0.62, 0.42, 0.26, 0.14, 0.06), lo=4)
    dk = SC.new()
    lv = np.where(dark > 0.42, 0, np.where(dark > 0.24, 1, np.where(dark > 0.1, 2, 4)))
    on = dark > 0.0
    for c in (0, 1, 2, 4):
        dk[on & (lv == c)] = (*HELL[c], 255)
    rim(dk, HELL[5])
    m = (dk[..., 3] > 0) & (im[..., 3] == 0)
    im[m] = dk[m]
    rim(im, HELL[1])
    crevasse(im, t)
    # the realm's light streaking up out of the crevasse as it opens: one thin line each, broken as it cools
    for i, x in enumerate(LIGHT):
        y, d, depth = MAIN[x]
        a = opened(d, t)
        if not 0 <= a < 0.36:
            continue
        hmax = (6 + 30 * math.exp(-abs(x - X_IMP) / 45.0)) * (0.5 + ((i * 37) % 10) / 10.0)
        top = hmax * min(1.0, a / 0.05) + 50 * max(0.0, a - 0.1)
        bot = 120 * max(0.0, a - 0.08)
        col = 7 if a < 0.05 else 6 if a < 0.12 else 5 if a < 0.22 else 4
        for k in range(int(bot), int(top)):
            if col <= 5 and (k + i) % 5 == 0:
                continue
            p = SC.at((x, y - 2 - k))
            if 0 <= int(p[1]) < SC.h:
                put(im, p[0], p[1], HELL[col] if k < top - 2 else HELL[max(3, col - 2)])
    # a wave of short light streaks racing out with the front (only where it has just opened), sparks off the front
    for x in MAIN_X:
        if x % 4 != 1:
            continue
        y, d, depth = MAIN[x]
        a = opened(d, t)
        if not 0 <= a < 0.16 or (x * 13) % 10 < 4:
            continue
        h = (3.0 + 11.0 * math.exp(-abs(x - X_IMP) / 60.0)) * (0.5 + ((x * 29) % 9) / 10.0) * (1.0 - a / 0.16)
        col = 7 if a < 0.04 else 6 if a < 0.09 else 5
        for k in range(int(h)):
            p = SC.at((x, y - 2 - k))
            put(im, p[0], p[1], HELL[col] if k < h - 2 else HELL[4])
    for side in (-1, 1):
        f = (t - T_IMP) * SPEED
        cand = [x for x in MAIN_X if (x - X_IMP) * side >= 0 and abs(MAIN[x][1] - f) < 1.5]
        if cand and t - T_IMP < 0.5:
            x = cand[0]
            p = SC.at((x, MAIN[x][0]))
            sparks(im, p[0], p[1] - 1, 0.03, 5, int(t * 300) + side, 50.0, (60.0, 140.0), 0.12, up=-90.0 - 30.0 * side)
    # floor slabs heaved up off the lips as it passes, tilted, settling back
    for (x, w, lift, tilt) in SLABS:
        y, d, depth = MAIN[x]
        a = opened(d, t)
        if not 0 <= a < 0.55:
            continue
        up = lift * (min(1.0, a / 0.05) if a < 0.08 else max(0.0, 1.0 - (a - 0.08) / 0.45) ** 1.5)
        thick = 3 if w >= 10 else 2
        for k in range(w):
            yy = y - up - (tilt * (k - w / 2) * up / (1.6 * w))
            p = SC.at((x - w / 2 + k, yy))
            put(im, p[0], p[1] - thick, STONE[3] if k < w - 1 else STONE[2])
            for j in range(1, thick):
                put(im, p[0], p[1] - thick + j, STONE[2] if j < thick - 1 else STONE[1])
            if up > 1.2:
                put(im, p[0], p[1], HELL[5] if (k % 3 == 0 and a < 0.2) else HELL[4] if k % 2 else HELL[3])
    # chips kicked up where the front passes
    for j, x in enumerate(KICKS):
        y, d, depth = MAIN[x]
        a = opened(d, t)
        if 0 <= a < 0.5:
            p = SC.at((x, y))
            chips(im, p[0], p[1], a, 3, 900 + j, 20.0, 70.0 + 40.0 * math.exp(-abs(x - X_IMP) / 50.0))
    # embers at the end, as it sinks to the realm's floor
    if t > 1.5:
        r = np.random.default_rng(int(t * 30) + 5)
        for _ in range(4):
            x = MAIN_X[int(r.integers(len(MAIN_X)))]
            p = SC.at((x, MAIN[x][0] - float(r.uniform(2, 14))))
            put(im, p[0], p[1], HELL[int(r.integers(4, 7))])
    return im


LOOP_N, LOOP_MS = 24, 67              # the realm's floor: a 1.6 s loop
EMB = [(float(np.random.default_rng(300 + i).uniform(0, 1)), MAIN_X[int(np.random.default_rng(400 + i).integers(len(MAIN_X)))],
        float(np.random.default_rng(500 + i).uniform(10, 24))) for i in range(9)]


def floor(i):
    """The realm's floor while it lasts (a loop): the crevasse narrowed to a dark line between dim crimson lips, a brighter pulse running out along
    it from the point, embers rising off it."""
    im = SC.new()
    ph = i / LOOP_N

    def dim(d):
        w = (ph * (DMAX + 40) - d) % (DMAX + 40)
        return 5 if w < 4 else 4 if w < 14 else 3
    crevasse(im, 0.0, dim)
    for k, (p0, x, h) in enumerate(EMB):
        u = (ph + p0) % 1.0
        if u > 0.7:
            continue
        a = u / 0.7
        p = SC.at((x + round(math.sin(a * 6 + k)), MAIN[x][0] - 2 - h * a))
        put(im, p[0], p[1], HELL[6 if a < 0.3 else 5 if a < 0.65 else 4])
    return im


def close(i):
    """The realm ends: the crevasse flares once, then seals from its far ends in to the point, an ember off it as it goes."""
    im = SC.new()
    t = i * FR
    front = DMAX * (1.0 - max(0.0, (t - 0.1) / 0.42))

    def dim(d):
        if t < 0.1:
            return 5 if i % 2 == 0 else 6
        if d > front:
            return None
        return 2 if d > front - 4 else 3 if d > front - 12 else 4
    crevasse(im, 0.0, dim)
    r = np.random.default_rng(700 + i)
    if 0.1 < t < 0.55:
        cand = [x for x in MAIN_X if front - 3 < MAIN[x][1] < front + 3]
        for _ in range(min(6, len(cand))):
            x = cand[int(r.integers(len(cand)))]
            p = SC.at((x, MAIN[x][0] - float(r.uniform(1, 8))))
            put(im, p[0], p[1], HELL[int(r.integers(4, 7))])
    return im


# ---------------------------------------------------------------- sheets and layers
MAX_W = 4096                           # the floor sheets are wide: wrap them in rows so no texture is wider than this (older phone GPUs)


def sheet(game, fid, frames, pivot, loop=False):
    """fxkit.sheet laid out in rows of at most MAX_W px (FxFlip reads each frame's x, y from sheet.json)."""
    d = Path(game) / "assets/sprites/vfx/karma" / fid
    d.mkdir(parents=True, exist_ok=True)
    h, w = frames[0][0].shape[:2]
    cols = max(1, min(len(frames), MAX_W // w))
    rows = (len(frames) + cols - 1) // cols
    big = Image.new("RGBA", (w * cols, h * rows), (0, 0, 0, 0))
    meta = []
    for i, (im, ms) in enumerate(frames):
        x, y = (i % cols) * w, (i // cols) * h
        big.paste(Image.fromarray(im), (x, y))
        meta.append({"filename": f"{fid} {i}", "frame": {"x": x, "y": y, "w": w, "h": h}, "duration": ms})
    big.save(d / "sheet.png")
    (d / "sheet.json").write_text(json.dumps({"frames": meta, "meta": {"app": "art_src/hero_samurai64/fx", "image": "sheet.png",
                                                                       "size": {"w": big.width, "h": big.height}, "pivot": list(pivot), "loop": loop}}, indent=1))
    return big


def over(fn, t0, t1):
    """Frames of fn(t) from t0 to t1 at the game's 30 fps."""
    out, t = [], t0
    while t < t1 - 1e-6:
        out.append((fn(t), int(round(FR * 1000))))
        t += FR
    return out


SHEETS = {   # id: (canvas, anchor, first frame time, last, fn, z, depth: True behind the fighters, "between" over the enemy and under him, False over both)
    "realm64_gather": (GC, "hero", 0.033, 0.66, gather, 0, True),
    "realm64_rise": (RC, "hero", T_RISE0, T_RISE1 + 2 * FR, rise, 35, False),
    "realm64_chop": (CC, "enemy", T_CHOP0, T_CHOP1 + 3 * FR, chop, 36, False),
    "realm64_impact": (IC, "enemy", T_IMP, T_IMP + 0.7, impact, 35, False),
    "realm64_split": (SC, "enemy", T_IMP, 2.24, split, 0, True),
    "realm64_cleft": (KC, "enemy", T_IMP + FR, T_DRAIN1 + 4 * FR, lambda t: cleft_part(t, False), 0, True),   # after the split: drawn over it
    "realm64_cleft_low": (KC, "enemy", T_IMP + FR, T_DRAIN1 + 4 * FR, lambda t: cleft_part(t, True), 0, "between"),
}
HIT_STOP = (0.1, 0.04)                 # at the impact
HS_DRIFT = HIT_STOP[0] * (1.0 - HIT_STOP[1])   # the camera beats run on real time: after the hit-stop the sheets are this much behind it
SHAKES = {"realm64_gather": [(T_SPRING, 5.0, 0.12)], "realm64_impact": [(T_IMP, 20.0, 0.32)],
          "realm64_cleft": [(T_FULL + HS_DRIFT, 7.0, 0.14)],                 # the cleft wide open
          "realm64_split": [(T_DRAIN1 + HS_DRIFT, 8.0, 0.16)]}               # the cleft gone down into the floor
AFTER = 1.12                           # s after the realm opens (the impact) until the floor loop takes over (over the split's last frames, which are floor(0))


def layers():
    p = round(PX, 3)
    out = []
    for fid, (cv, anchor, t0, _t1, _fn, z, behind) in SHEETS.items():
        d = {"fx": fid, "anchor": "hero_ground" if anchor == "hero" else "enemy_ground", "dx": 0, "dy": 0, "t": round(max(0.0, t0 - LAG), 3), "px": p, "z": z}
        if behind == "between":
            d["between"] = True
        elif behind:
            d["behind"] = "hero"
        for k, (st, amt, secs) in enumerate(SHAKES.get(fid, [])):
            d.update({"shake": amt, "shakeT": round(st, 3), "shakeSecs": secs})
        if fid == "realm64_impact":
            d.update({"hitStop": list(HIT_STOP), "hitStopT": round(T_IMP + 0.01, 3)})
        out.append(d)
    out.append({"fx": "realm64_floor", "anchor": "enemy_ground", "dx": 0, "dy": 0, "px": p, "persistent": True, "role": "floor", "after": AFTER})
    out.append({"fx": "realm64_close", "anchor": "enemy_ground", "dx": 0, "dy": 0, "px": p, "persistent": True, "role": "close"})
    return out


def main():
    built = {}
    for fid, (cv, anchor, t0, t1, fn, _z, _b) in SHEETS.items():
        built[fid] = sheet(GAME, fid, over(fn, t0, t1), cv.pivot(anchor))
    built["realm64_floor"] = sheet(GAME, "realm64_floor", [(floor(i), LOOP_MS) for i in range(LOOP_N)], SC.pivot("enemy"), loop=True)
    built["realm64_close"] = sheet(GAME, "realm64_close", [(close(i), int(round(FR * 1000))) for i in range(18)], SC.pivot("enemy"))
    print(json.dumps({"layers": layers(), "drop": ["rift", "flash"], "x_impact": round(X_IMP, 2)}))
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
