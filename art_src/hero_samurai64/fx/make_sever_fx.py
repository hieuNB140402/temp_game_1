"""Đoạn Hồn Trảm for the 64 x 64 samurai, in his own pixels (4.96 pt), all cold white-blue (apart from his red fire skills):
a glint on the steel as it leaves the scabbard mouth; the pass, one straight streak too fast to see him in; a hairline on the enemy while
nothing happens, a glint running down it; then, as the tsuba clicks home, the cut opens "\": two white lips part over a black seam, shards
of it are thrown off both sides, and a soul-flame is torn up out of the seam and rises off him. The _big sheets (an enemy that has lost half
its HP, or the Hỏa Ngục bonus) are longer, thicker, with more shards and a bigger soul. FxFlip sheets; prints the data/karma_fx.json layers
for vfx_karma_sever. No rings, halos or domes.

  python -I make_sever_fx.py <game root> [preview.png]
"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fxkit import PX, canvas, put, rim, sheet

GAME = sys.argv[1]
# night-black -> indigo -> blue -> sky -> pale cyan -> ice -> white
COLD = [(6, 8, 24), (18, 28, 74), (36, 72, 150), (78, 146, 220), (148, 208, 248), (214, 240, 255), (255, 255, 255)]

# ---------------------------------------------------------------- the cut "\" through the enemy (shared by the hairline, the cut and the soul)
W, H = 184, 215
CX, CY = 104, 140               # the middle of the cut on the enemy's chest (the sheets' pivot; room above for the soul)
FLOOR = CY + 33                 # the stones under the enemy (art px)
ANG = math.radians(50.0)        # falling to the right, the way he went: from the shoulder down through the body (kesa)
DIR = np.array([math.cos(ANG), math.sin(ANG)])
NOR = np.array([math.sin(ANG), -math.cos(ANG)])   # to the upper right (the upper lip's side)
SIZE = {False: {"l1": 62.0, "l2": 27.0, "half": 6.0, "shards": 18, "soul": 1.0},
        True: {"l1": 86.0, "l2": 33.0, "half": 8.8, "shards": 34, "soul": 1.4}}

ys_, xs_ = np.mgrid[0:H, 0:W]
_Q = np.stack([xs_ + 0.5 - CX, ys_ + 0.5 - CY], -1)
A_ = _Q @ DIR                   # along the cut (- up-left, + down-right)
N_ = _Q @ NOR                   # across it (+ upper lip, - lower lip)
_R = np.random.default_rng(23)
_TEETH = np.convolve(_R.uniform(0, 1, 400), np.ones(2) / 2, "same")   # the torn edges of the lips


def teeth(a, seed):
    i = ((a + 200.0) * 0.9 + seed * 37).astype(int) % 400
    return _TEETH[i]


def at(a, n=0.0):
    return np.array([CX, CY]) + DIR * a + NOR * n


def lips(im, a0, a1, half, gap, slide=0.0, shift=0, torn=1.0, peak=-8.0):
    """The cut from a0 to a1: two lips up to `half` thick (needle points at both ends, fullest at `peak` over his chest), each side of a black
    seam `gap` wide; white at the seam, cooling outwards; the upper lip slides `slide` up the cut and the lower one down it (he is cut in two);
    their outer edges are torn; shift cools the colours."""
    for side in (1.0, -1.0):
        a = A_ + side * slide
        u = np.where(a < peak, (peak - a) / max(1.0, peak - a0), (a - peak) / max(1.0, a1 - peak))
        hw = half * np.clip(1.0 - np.abs(u) ** 1.5, 0.0, 1.0)
        d = side * N_ - gap
        jag = torn * (teeth(a, 3 if side > 0 else 7) - 0.5) * 2.4 * np.clip(hw / 2.0, 0.0, 1.0)
        m = (u <= 1.0) & (d >= 0) & (d <= hw + jag) & (hw > 0.3)
        v = d / np.maximum(0.6, hw)
        c = np.where(v < 0.34, 6, np.where(v < 0.64, 5, np.where(v < 0.9, 4, 3)))
        c = np.clip(c - shift, 2, 6)
        im[m] = np.concatenate([np.array(COLD, np.uint8)[c[m]], np.full((int(m.sum()), 1), 255, np.uint8)], 1)
        if gap > 0.2:
            sm = (u <= 0.82) & (side * N_ >= 0) & (side * N_ < gap)
            im[sm] = (*COLD[0], 255)


def cracks(im, frame, big, grow):
    """Cracks thrown off the lips: short straight lines splitting away square to the cut, as if the air itself were cut."""
    sz = SIZE[big]
    r = np.random.default_rng(77 if big else 66)
    a = -sz["l1"] * 0.8
    while a < sz["l2"] * 0.8:
        side = 1.0 if r.random() < 0.55 else -1.0
        ln = float(r.uniform(3.0, 7.0)) * grow * (1.2 if big else 1.0)
        tilt = float(r.normal(0.0, 0.35))
        d = NOR * side + DIR * tilt
        d = d / np.linalg.norm(d)
        p0 = at(a, side * (sz["half"] * 0.8 + 1.0))
        for k in range(int(ln)):
            q = p0 + d * k
            put(im, q[0], q[1], COLD[6] if k < ln * 0.4 else COLD[4] if k < ln * 0.75 else COLD[3])
        a += float(r.uniform(8.0, 15.0))


def line(im, a0, a1, col, width=0.55):
    m = (A_ >= a0) & (A_ <= a1) & (np.abs(N_) <= width)
    im[m] = (*col, 255)


# a shard of the cut: face on (a sliver of glass), then edge on as it turns
SHARD = [[(0, -1), (-1, 0), (0, 0), (1, 0), (2, 0), (0, 1)], [(0, 0), (1, 0), (-1, 1), (0, 1)], [(0, -1), (0, 0), (1, 0), (0, 1), (1, 1), (0, 2)]]


def shards(im, frame, big, t0=2):
    """Pale shards thrown off both lips, square to the cut, a few along it; they slow, the low ones drop to the stones; each goes out at once."""
    if frame < t0:
        return
    sz = SIZE[big]
    r = np.random.default_rng(41 if big else 31)
    t = frame - t0 + 0.6
    for i in range(sz["shards"]):
        a0 = float(r.uniform(-sz["l1"] * 0.85, sz["l2"] * 0.8))
        side = 1.0 if r.random() < 0.58 else -1.0
        d = NOR * side + DIR * float(r.normal(0.15, 0.35))
        d = d / np.linalg.norm(d)
        sp = float(r.uniform(4.0, 9.0)) * (1.25 if big else 1.0)
        life = float(r.uniform(4.0, 8.5))
        if t > life:
            continue
        travel = sp * (1.0 - math.exp(-t / 2.2)) * 2.2   # thrown hard, slowing
        p = at(a0, side * 3.0) + d * travel + np.array([0.0, 0.18 * t * t])
        if p[1] > FLOOR - 1:
            p[1] = FLOOR - 1
        shape = SHARD[(i + frame) % 3]
        hot = frame - t0 < 2
        for k, (dx, dy) in enumerate(shape):
            col = COLD[6] if (hot or k == 0) else COLD[5] if dy <= 0 else COLD[3]
            if t > life * 0.7:
                col = COLD[4] if dy <= 0 else COLD[2]
            put(im, p[0] + dx, p[1] + dy, col)


def spits(im, frame, big):
    """The lips spit short white streaks square to the cut as it opens."""
    sz = SIZE[big]
    r = np.random.default_rng(57 + frame)
    for _ in range(int(8 * sz["soul"])):
        a = float(r.uniform(-sz["l1"] * 0.9, sz["l2"] * 0.9))
        side = 1.0 if r.random() < 0.6 else -1.0
        off = sz["half"] + float(r.uniform(1.0, 6.0)) + 2.0 * frame
        p = at(a, side * off)
        for k in range(int(r.integers(2, 5))):
            q = p + NOR * side * k
            put(im, q[0], q[1], COLD[6 - min(3, k + max(0, frame - 2))])


def cut(frame, big):
    im = canvas(W, H)
    sz = SIZE[big]
    l1, l2, hm = sz["l1"], sz["l2"], sz["half"]
    if frame == 0:     # the click: the line goes taut, white, past both ends
        lips(im, -l1 * 1.12, l2 * 1.1, 1.3, 0.0, torn=0.0); rim(im, COLD[1])
    elif frame == 1:   # the lips flare
        lips(im, -l1 * 1.06, l2 * 1.05, hm * 0.7, 0.0, torn=0.5); rim(im, COLD[0]); spits(im, 0, big)
    elif frame == 2:   # full and white (held by the hit-stop), the air cracks off it
        lips(im, -l1, l2, hm * 1.1, 0.5, torn=1.0); rim(im, COLD[0]); cracks(im, frame, big, 1.0); spits(im, 1, big); shards(im, frame, big)
    else:              # the seam opens and the halves slide apart, the lips cool and thin, they wear away from the ends; the seam closes last
        k = frame - 3
        gap = [0.9, 1.3, 1.6, 1.6, 1.4, 1.1, 0.7, 0.3, 0.0, 0.0][k] * (1.35 if big else 1.0)
        slide = min(4.5, 1.0 + 0.7 * k) * (1.3 if big else 1.0)
        half = hm * max(0.22, 1.0 - 0.14 * k)
        a0 = -l1 + (l1 * 0.12) * max(0, k - 3)
        a1 = l2 - (l2 * 0.14) * max(0, k - 3)
        lips(im, a0, a1, half, gap, slide=slide, shift=min(3, k // 3), torn=1.0 + 0.15 * k)
        if k >= 5:   # it breaks up into lengths, then goes out
            r = np.random.default_rng(90 + k)
            for c0 in r.uniform(a0, a1, 3 + 2 * (k - 5)):
                im[(np.abs(A_ - c0) < 1.0 + 0.7 * (k - 5)) & (np.abs(N_) < gap + half + 4)] = 0
        if k < 4:
            rim(im, COLD[0] if k < 2 else COLD[1])
        if k < 1:
            cracks(im, frame, big, 0.6)
            spits(im, frame - 1, big)
        shards(im, frame, big)
    return im


CUT_MS = (30, 35, 45, 40, 40, 40, 45, 45, 45, 50, 50, 50, 55)


def hair(frame):
    """While nothing happens: a hairline on him where the blade went, a glint running down it to the low end, brightening; the last frame
    ends as the cut opens."""
    im = canvas(W, H)
    l1, l2 = 36.0, 15.0   # only across his body, where the blade went
    run = [0.35, 1.0][frame] if frame < 2 else 1.0
    a1 = -l1 + (l1 + l2) * run
    line(im, -l1 + 2, a1 - 1, COLD[3] if frame < 6 else COLD[4], 0.5)
    if frame >= 2:
        u = min(1.0, (frame - 2) / 7.0)
        g = -l1 + 4 + (l1 + l2 - 8) * u   # the glint
        line(im, g - 2, g + 2, COLD[6], 0.6)
        p = at(g)
        for dx, dy in ((0, -1), (0, 1), (0, -2), (0, 2)) if frame % 2 == 0 else ((0, -1), (0, 1)):
            put(im, p[0] + dx, p[1] + dy, COLD[5])
    else:
        p = at(a1 - 1)
        put(im, p[0], p[1], COLD[6]); put(im, p[0] + 1, p[1], COLD[6])
    return im


HAIR_MS = (45, 45, 55, 55, 55, 55, 55, 55, 60, 70)   # 0.49 -> 1.04 s


# ---------------------------------------------------------------- the soul-flame torn up out of the seam
_F = np.convolve(np.random.default_rng(5).uniform(0, 1, 240) ** 2, np.ones(3) / 3, "same")


def cold_fire(heat):
    out = np.zeros((H, W, 4), np.uint8)
    for y, x in zip(*np.nonzero(heat > 0)):
        v = heat[y, x]
        c = 6 if v > 0.88 else 5 if v > 0.7 else 4 if v > 0.5 else 3 if v > 0.32 else 2 if v > 0.15 else 1
        out[y, x] = (*COLD[c], 255)
    rim(out, COLD[1])
    return out


def tongue(heat, bx, by, h0, w0, ph, frame, lean=0.0):
    for s in range(int(h0) + 1):
        u = s / max(1.0, h0)
        sway = 2.4 * u ** 1.4 * math.sin(ph + frame * 1.25 + u * 3.1) + lean * u * u
        hw = w0 * (1.0 - u) ** 1.0 * (1.0 + 0.2 * math.sin(frame * 2.3 + s * 0.9 + ph))
        if hw < 0.35:
            continue
        y = int(by - s)
        if not 0 <= y < H:
            continue
        for x in range(max(0, int(bx + sway - hw - 1)), min(W, int(bx + sway + hw + 2))):
            d = abs(x + 0.5 - (bx + sway)) / hw
            if d <= 1.0:
                heat[y, x] = max(heat[y, x], (1.0 - u) ** 1.25 * (1.0 - 0.5 * d))


def body(heat, cx, bottom, h, w, frame, lean=0.0):
    """A flame body: round and widest low, narrowing up into three wavering tips (the middle one tallest); hottest low inside."""
    for s_ in range(int(h) + 1):
        u = s_ / max(1.0, h)                 # 0 at the bottom, 1 at the top
        low = math.sqrt(min(1.0, (s_ + 1.0) / max(1.0, 0.28 * h)))
        hw = w * low * (1.0 - u) ** 0.55 * (1.0 + 0.1 * math.sin(frame * 2.2 + s_ * 0.8))
        sway = 1.4 * u ** 1.3 * math.sin(frame * 1.4 + u * 3.6) + lean * u * u
        y = int(bottom - s_)
        if not 0 <= y < H or hw < 0.35:
            continue
        for x in range(max(0, int(cx + sway - hw - 1)), min(W, int(cx + sway + hw + 2))):
            d = abs(x + 0.5 - (cx + sway)) / hw
            if d <= 1.0:
                heat[y, x] = max(heat[y, x], (1.0 - 0.7 * u) * (1.0 - 0.55 * d))
    for side in (-1.0, 1.0):                 # the side tips, from its shoulders
        tongue(heat, cx + side * w * 0.55 + lean * 0.3, bottom - h * 0.42, h * 0.5, w * 0.36, frame + side * 2.0, frame, lean + side * 1.2)


def hitodama(heat, hx, hy, r, frame, tail, sway=1.0, cut_tail=0.0):
    """The soul torn out of him: a hitodama, a head of cold fire (round low, its flames licking up) trailing a long wavering tail down to
    where it came from; `cut_tail` leaves the end of the tail behind (it has come free)."""
    body(heat, hx, hy + r * 0.9, 2.4 * r, r, frame, -1.0)
    n = int(tail)
    for t_ in range(n):
        if t_ < cut_tail * n * 0.0 or t_ > n - cut_tail:
            continue
        u = t_ / max(1.0, tail)
        x = hx + sway * (1.0 + 4.0 * u) * math.sin(frame * 1.5 + t_ * 0.32) * u
        y = hy + r * 0.8 + t_
        hw = max(0.5, r * 0.6 * (1.0 - u) ** 0.8)
        if not 0 <= int(y) < H:
            continue
        for xx in range(int(x - hw), int(x + hw) + 1):
            if 0 <= xx < W:
                d = abs(xx + 0.5 - x) / max(0.6, hw)
                heat[int(y), xx] = max(heat[int(y), xx], (0.66 - 0.36 * u) * (1.0 - 0.4 * d))


def soul(frame, big):
    sz = SIZE[big]
    k = sz["soul"]
    im = canvas(W, H)
    heat = np.zeros((H, W))
    grow = [0.4, 0.75, 1.0, 1.0, 0.96, 0.9, 0.8, 0.68, 0.55, 0.42, 0.3, 0.18, 0.08, 0.0][frame]
    root = at(-22.0 * (1.0 + 0.2 * (k - 1.0)), sz["half"] * 0.5)   # where the soul comes out, high on his chest (left of the damage number)
    rx, ry = float(root[0]), float(root[1])
    # cold fire licking out of the wound: a few clumps of tall tongues off the upper lip, the biggest where the soul comes out
    for c, (a, hh, n) in enumerate(((-22.0, 1.0, 3), (-4.0, 0.7, 2), (-44.0, 0.55, 2))[:3 if big else 2]):
        for j in range(n):
            fl = _F[(c * 41 + j * 17 + 7) % 240]
            h0 = (20.0 + 26.0 * fl + 10.0 * (j == 1)) * hh * k * grow * (0.85 + 0.15 * math.sin(frame * 1.7 + j * 2.3 + c))
            if h0 < 3.0:
                continue
            p = at(a * (1.0 + 0.25 * (k - 1.0)) + (j - (n - 1) / 2.0) * 3.2 * k, sz["half"] * 0.5)
            tongue(heat, float(p[0]), float(p[1]), h0, (3.2 + 1.4 * fl) * (0.6 + 0.4 * grow) * min(1.3, k), c * 1.9 + j * 1.37, frame)
            rise = (frame * 2.8 + j * 4.0 + c * 3.1) % 11.0   # a torn-off tip rising
            tx, ty = float(p[0]) + 2.0 * math.sin(j + frame + c), float(p[1]) - h0 - 1.5 - rise
            if grow > 0.3 and rise < 9.0 and 1 <= int(ty) < H and 0 <= int(tx) < W - 1:
                for dx, dy in ((0, 0), (1, 0), (0, -1)):
                    heat[int(ty) + dy, int(tx) + dx] = max(heat[int(ty) + dy, int(tx) + dx], 0.34 - 0.02 * rise)
    # the hitodama: dragged up out of the seam, its tail still in it (0-4); the tail comes free (5) and it rises off him, up and away,
    # shrinking, and comes apart (6-13)
    r = 7.0 * k
    rise = [4, 10, 17, 24, 30, 36, 42, 48, 53, 58, 62, 66, 69, 72][frame] * (1.0 + 0.2 * (k - 1.0))
    hx = rx - 0.22 * rise
    hy = ry - 6.0 - rise
    shrink = 1.0 if frame <= 8 else max(0.35, 1.0 - 0.13 * (frame - 8))
    if frame <= 4:
        tail = ry - (hy + r * 0.8)
        hitodama(heat, hx, hy, r * min(1.0, 0.55 + 0.15 * frame), frame, tail, sway=0.6 + 0.2 * frame)
    else:
        tail = (30.0 - 2.5 * (frame - 5)) * k * shrink
        hitodama(heat, hx, hy, r * shrink, frame, max(3.0, tail), sway=1.6)
        if frame <= 6:   # what is left of its root sinks back into the seam
            tongue(heat, rx, ry, (12 - 5 * (frame - 5)) * k, 2.6 * k, 1.1, frame)
    out = cold_fire(heat)
    if frame >= 9:   # it comes apart: holes eaten through it
        rr = np.random.default_rng(300 + frame)
        top = min(H, max(0, int(hy + 2 * r)))
        holes = rr.random((H, W)) < 0.22 * (frame - 8)
        holes[top:, :] |= rr.random((H - top, W)) < 0.1 * (frame - 8)
        out[holes & (out[..., 3] > 0)] = 0
    if frame >= 4:   # motes shed along the way it went
        rr = np.random.default_rng(200 + frame)
        for _ in range(int((5 + 2 * (frame - 4)) * k)):
            f = float(rr.uniform(0.15, 1.0))
            p = root + np.array([-0.22 * rise * f + float(rr.normal(0, 3.0 * k)), -(6.0 + rise) * f])
            put(out, p[0], p[1], COLD[int(rr.integers(3, 6))])
    sel = out[..., 3] > 0
    im[sel] = out[sel]
    return im


SOUL_MS = (35, 40, 45, 45, 50, 50, 50, 55, 55, 55, 60, 60, 60, 60)


# ---------------------------------------------------------------- the pass: one straight streak where he went, too fast to see him in
PW, PH = 110, 13          # from in front of him at home to the enemy's back, where he stops (it ends before his body)
PY = 6


def streak(frame):
    im = canvas(PW, PH)
    x0 = [0, 15, 40, 67, 88][frame]   # it goes out from where he left, after him
    for x in range(x0, PW):
        u = (x - x0) / max(1, PW - x0)
        tip = min(1.0, (PW - x) / 10.0)    # the head is a point
        if frame == 0:
            core, edge = (6, 5) if tip > 0.3 else (5, 4)
            put(im, x, PY, COLD[core])
            if tip > 0.5:
                put(im, x, PY - 1, COLD[edge]); put(im, x, PY + 1, COLD[4])
        elif frame == 1:
            put(im, x, PY, COLD[6 if tip > 0.3 else 5])
            if tip > 0.5 and x % 9 != 4:
                put(im, x, PY - 1, COLD[4])
        else:
            if (x // 6) % 3 != 2 and u > 0.08:
                put(im, x, PY, COLD[5 - frame] if frame < 4 else COLD[2])
    r = np.random.default_rng(12)
    for i in range(10):   # the air it tore: short dashes above and below, left behind
        y = PY + int(r.choice([-5, -4, -3, 3, 4, 5]))
        xs = float(r.uniform(10, PW - 20)) + frame * 5.0
        ln = int(r.integers(5, 12)) - 2 * frame
        if xs < x0 or ln < 2:
            continue
        for x in range(int(xs), min(PW, int(xs) + ln)):
            put(im, x, y, COLD[4 if frame < 2 else 3 if frame < 4 else 2])
    return im


PASS_MS = (35, 35, 40, 45, 50)


# ---------------------------------------------------------------- a glint on the steel (the draw leaving the mouth; the click home)
GW, GH = 17, 11


def glint(frame):
    im = canvas(GW, GH)
    cx, cy = GW // 2, GH // 2
    arms = [(1, 1), (6, 3), (8, 5), (5, 2), (2, 1)][frame]
    hot = [6, 6, 6, 5, 4][frame]
    for s in range(-arms[0], arms[0] + 1):
        d = abs(s) / max(1, arms[0])
        put(im, cx + s, cy, COLD[max(2, hot - (0 if d < 0.3 else 1 if d < 0.6 else 2 if d < 0.9 else 3))])
    for s in range(-arms[1], arms[1] + 1):
        d = abs(s) / max(1, arms[1])
        put(im, cx, cy + s, COLD[max(2, hot - (0 if d < 0.4 else 2))])
    return im


GLINT_MS = (30, 40, 50, 50, 45)


def main():
    built = {}
    for big in (False, True):
        tag = "_big" if big else ""
        built["sever64_cut" + tag] = sheet(GAME, "sever64_cut" + tag, [(cut(f, big), ms) for f, ms in enumerate(CUT_MS)], (CX, CY))
        built["sever64_soul" + tag] = sheet(GAME, "sever64_soul" + tag, [(soul(f, big), ms) for f, ms in enumerate(SOUL_MS)], (CX, CY))
    built["sever64_hair"] = sheet(GAME, "sever64_hair", [(hair(f), ms) for f, ms in enumerate(HAIR_MS)], (CX, CY))
    built["sever64_pass"] = sheet(GAME, "sever64_pass", [(streak(f), ms) for f, ms in enumerate(PASS_MS)], (0, PY))
    built["sever64_glint"] = sheet(GAME, "sever64_glint", [(glint(f), ms) for f, ms in enumerate(GLINT_MS)], (GW // 2, GH // 2))
    px = round(PX, 3)
    chest = {"anchor": "enemy_chest", "dx": -1, "dy": -26, "px": px}
    behind = {"behind": "hero", "behindZ": 1}   # on the enemy, under him (he stands in front of it with his back to it)
    layers = [
        {"fx": "sever64_glint", "anchor": "hero_ground", "dx": -18, "dy": -80, "t": 0.26, "px": px, "z": 36},
        {"fx": "sever64_pass", "anchor": "hero_ground", "dx": 34, "dy": -100, "t": 0.44, "px": px, "z": 35},
        dict(fx="sever64_hair", t=0.49, **chest, **behind),
        {"fx": "sever64_glint", "anchor": "enemy_ground", "dx": 95, "dy": -112, "t": 1.02, "px": px, "z": 36},
        dict(fx="sever64_cut", t=1.04, big=False, **chest, **behind),
        dict(fx="sever64_cut_big", t=1.04, big=True, **chest, **behind),
        dict(fx="sever64_soul", t=1.07, big=False, z=35, **chest),
        dict(fx="sever64_soul_big", t=1.07, big=True, z=35, **chest),
        {"fx": "res://assets/sprites/vfx/hero_samurai/blink_cold_out", "anchor": "enemy_ground", "dx": 100, "dy": 0, "t": 1.43, "px": px, "z": 36},   # fx/smooth.py; 0.15 s later than the skill's own times: the hard stop at the cut holds him
        {"fx": "res://assets/sprites/vfx/hero_samurai/blink_cold_in", "anchor": "hero_ground", "dx": 0, "dy": 0, "t": 1.48, "px": px, "z": 36},
    ]
    print(json.dumps(layers))
    if len(sys.argv) > 2:
        rows = []
        for fid, big in built.items():
            n = len(json.loads((Path(GAME) / "assets/sprites/vfx/karma" / fid / "sheet.json").read_text())["frames"])
            w, h = big.width // n, big.height
            cols = 7
            grid = Image.new("RGBA", (w * cols, h * ((n + cols - 1) // cols)), (92, 84, 80, 255))
            for i in range(n):
                fr = big.crop((i * w, 0, (i + 1) * w, h))
                grid.alpha_composite(fr, ((i % cols) * w, (i // cols) * h))
            rows.append(grid)
        wmax = max(r.width for r in rows)
        pv = Image.new("RGBA", (wmax, sum(r.height for r in rows) + 10 * len(rows)), (40, 40, 40, 255))
        y = 0
        for r in rows:
            pv.alpha_composite(r, (0, y)); y += r.height + 10
        pv.save(sys.argv[2])


if __name__ == "__main__":
    main()
