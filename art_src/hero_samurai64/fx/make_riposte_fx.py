"""Nghịch Lân Phản Trảm for the 64 x 64 samurai, in his own pixels (4.96 pt): he springs out of the coiled low guard (fire and stone chips blown back
off his back foot), and the reverse cut rises "/" through the enemy: a white-hot line that runs up from the floor, flares, and opens; fire climbs off
it, sparks are thrown on up the cut, and scales of the enemy's armour peel off against the grain and fly up (the "reverse scale").
FxFlip sheets; prints the data/karma_fx.json layers for vfx_karma_riposte. No rings, halos or domes.

  python -I make_riposte_fx.py <game root> [preview.png]
"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fxkit import PX, RAMP, STEEL, GOLD, canvas, put, rim, sheet

GAME = sys.argv[1]

# ---------------------------------------------------------------- the cut
W, H = 160, 160
CX, CY = 72, 92                 # the middle of the cut (the sheet's pivot)
ANG = math.radians(-64.0)       # "/": from the floor in front of the enemy up past its head
DIR = np.array([math.cos(ANG), math.sin(ANG)])
NOR = np.array([-DIR[1], DIR[0]])   # to the lower right (the side the blade's arc bows to)
HALF = 50.0                     # half length (art px)
BOW = 5.0                       # it bows a little, like the arc of the blade

_R = np.random.default_rng(17)
_FLAME = np.convolve(_R.uniform(0, 1, 240) ** 2, np.ones(3) / 3, "same")


def geo():
    ys, xs = np.mgrid[0:H, 0:W]
    q = np.stack([xs + 0.5 - CX, ys + 0.5 - CY], -1)
    a = q @ DIR
    n = q @ NOR - BOW * (1.0 - np.clip(a / HALF, -1, 1) ** 2)
    return a, n


A_, N_ = geo()


def band(im, a0, a1, half, gap=0.0, shift=0, core=True):
    """The cut from a0 to a1 (art px along it from the middle), `half` thick each side, opened by `gap`."""
    taper = np.minimum(1.0, np.minimum((A_ - a0) / 9.0, (a1 - A_) / 16.0))
    hw = half * taper
    d = np.abs(N_) - gap
    m = (A_ >= a0) & (A_ <= a1) & (d >= 0) & (d <= hw) & (hw > 0.25)
    v = d / np.maximum(0.5, hw)
    c = np.where(v < 0.35, 6, np.where(v < 0.7, 5, np.where(v < 1.0, 4, 3)))
    if not core:
        c = np.minimum(c, 5)
    c = np.clip(c + shift, 1, 6)
    for y, x in zip(*np.nonzero(m)):
        im[y, x] = (*RAMP[int(c[y, x])], 255)


def on_line(a, side=-1.0, off=0.0):
    """A point of the cut at `a`, moved `off` art px to one side (-1 the upper left, +1 the lower right)."""
    n = BOW * (1.0 - (a / HALF) ** 2) + side * off
    return np.array([CX, CY]) + DIR * a + NOR * n


def tongues(im, frame, grow, edge):
    """Fire climbing off the opened cut: tongues rise straight up from its upper edge, wide and white-hot at the root, narrowing to wavering red
    tips that tear off and keep rising."""
    heat = np.zeros((H, W))
    a = -HALF + 9.0
    k = 0
    while a < HALF - 12.0:
        fl = _FLAME[(k * 37 + 31) % 240]
        low = min(1.0, 0.45 + 0.55 * (a + HALF) / HALF)   # short off the low end, in front of his legs
        h0 = (16.0 + 26.0 * fl + 7.0 * (k % 2)) * low * grow * (0.86 + 0.14 * math.sin(frame * 1.7 + k * 2.3))
        w0 = (3.4 + 1.8 * fl) * (0.45 + 0.55 * grow)   # they thin out as they die down
        ph = k * 1.37
        if h0 < 4.0:
            a += 8.5 + 4.0 * _FLAME[(k * 13 + 5) % 240]
            k += 1
            continue
        base = on_line(a, -1.0, edge - 1.0)   # from the outer edge of the upper lip
        bx, by = float(base[0]), float(base[1])
        for s in range(int(h0) + 1):
            u = s / max(1.0, h0)
            sway = 2.0 * u ** 1.4 * math.sin(ph + frame * 1.2 + u * 3.0)
            hw = w0 * (1.0 - u) ** 0.75 * (1.0 + 0.18 * math.sin(frame * 2.3 + s * 0.9 + ph))
            if hw < 0.35:
                continue
            y = int(by - s)
            if not 0 <= y < H:
                continue
            for x in range(max(0, int(bx + sway - hw - 1)), min(W, int(bx + sway + hw + 2))):
                d = abs(x + 0.5 - (bx + sway)) / hw
                if d <= 1.0:
                    heat[y, x] = max(heat[y, x], (1.0 - u) ** 0.8 * (1.0 - 0.55 * d) * (0.7 + 0.3 * grow))
        for j in range(2):   # the tip tears off and rises
            rise = (frame * 2.4 + j * 5.0 + ph * 3.0) % 10.0
            ty = by - h0 - 1.5 - rise
            tx = bx + 2.0 * math.sin(ph + frame * 1.2 + 3.0) + (j - 0.5) * 1.4
            if grow > 0.25 and rise < 8.0 and 0 <= ty < H:
                for dx, dy in ((0, 0), (1, 0), (0, -1)) if j == 0 else ((0, 0),):
                    xx, yy = int(tx + dx), int(ty + dy)
                    if 0 <= xx < W and 0 <= yy < H:
                        heat[yy, xx] = max(heat[yy, xx], 0.22 - 0.015 * rise)
        a += 8.5 + 4.0 * _FLAME[(k * 13 + 5) % 240]
        k += 1
    fire = np.zeros((H, W, 4), np.uint8)
    for y, x in zip(*np.nonzero(heat > 0)):
        v = heat[y, x]
        c = 6 if v > 0.72 else 5 if v > 0.5 else 4 if v > 0.32 else 3 if v > 0.17 else 2
        fire[y, x] = (*RAMP[c], 255)
    rim(fire, RAMP[1])
    sel = (fire[..., 3] > 0) & (im[..., 3] == 0)
    im[sel] = fire[sel]


def sparks(im, frame):
    """Thrown on up the cut (the way the blade went) and off both sides, white-hot streaks along their flight."""
    if frame < 2:
        return
    r = np.random.default_rng(29)
    t = frame - 1
    for i in range(46):
        a0 = float(r.uniform(-HALF * 0.7, HALF * 0.9))
        p0 = on_line(a0)
        up = r.random() < 0.6
        d = DIR * float(r.uniform(0.6, 1.0)) + NOR * float(r.normal(0, 0.45)) if up else (NOR if r.random() < 0.5 else -NOR) + DIR * float(r.normal(0.3, 0.3))
        d = d / np.linalg.norm(d)
        sp = float(r.uniform(5.0, 10.0))
        p = p0 + d * sp * t + np.array([0.0, 0.35 * t * t])
        ln = max(1, int(4 - t * 0.6))
        for kk in range(ln):
            q = p - d * kk
            c = 6 - min(4, kk + t - 1)
            if c >= 2:
                put(im, q[0], q[1], RAMP[c])


# a scale of his armour, point UP (the reverse scale): face on, then turned edge on as it tumbles
SCALE = [[(0, -2), (-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (0, 1), (0, 2)],
         [(0, -2), (0, -1), (0, 0), (0, 1)]]


def scales(im, frame):
    """Nghịch lân: scales of his armour peel off the cut against the grain and fly UP and on, tumbling, then fall away."""
    if frame < 2:
        return
    r = np.random.default_rng(61)
    t = frame - 2 + 0.5
    for i in range(20):
        a0 = float(r.uniform(-HALF * 0.4, HALF * 0.85))
        p0 = on_line(a0, -1.0, 10.0)   # off the upper lip
        vx, vy = float(r.uniform(-1.5, 5.0)), float(r.uniform(-9.5, -5.0))
        x = p0[0] + vx * t
        y = p0[1] + vy * t + 0.75 * t * t
        shape = SCALE[(i + frame) % 2]
        steel = i % 3 == 0
        edge, body, dark = (STEEL[4], STEEL[2], STEEL[1]) if steel else (GOLD[2], RAMP[3], RAMP[1])
        if frame <= 4:   # torn off white-hot
            edge = RAMP[6]
        elif frame >= 7:
            edge, body = (STEEL[3], STEEL[1]) if steel else (RAMP[4], RAMP[2])
        for dx, dy in shape:
            col = edge if dy <= -1 else (dark if dy >= 1 else body)
            put(im, x + dx, y + dy, col)


def embers(im, frame, n):
    r = np.random.default_rng(70 + frame)
    for _ in range(n):
        a = float(r.uniform(-HALF * 0.8, HALF * 0.8))
        p = on_line(a, -1.0, float(4 + (frame - 4) * 3 + r.uniform(0, 14)))
        put(im, p[0] + float(r.normal(0, 1.5)), p[1] - (frame - 4) * 1.5, RAMP[int(r.integers(3, 6))])


def cut(frame):
    im = canvas(W, H)
    if frame == 0:     # the line runs up from the floor with the blade
        band(im, -HALF, HALF * 0.3, 1.6)
    elif frame == 1:   # the whole cut flares white-hot (held through the hit-stop)
        band(im, -HALF - 2, HALF + 2, 6.4); rim(im)
    elif frame == 2:   # still flaring, sparks thrown on up the cut
        band(im, -HALF - 2, HALF + 2, 7.0); rim(im); sparks(im, frame); scales(im, frame)
    else:              # opens, burns, cools
        k = frame - 3
        S2 = 2.0
        gap = S2 * min(2.4, 0.9 + 0.5 * k)
        half = S2 * max(0.7, 2.6 - 0.32 * k)
        band(im, -HALF, HALF, half, gap=gap, shift=-min(4, k), core=k < 2)
        tongues(im, frame, max(0.0, 1.0 - 0.12 * k) if k > 0 else 0.75, gap + half)
        if k < 3:
            rim(im)
        if k < 3:
            sparks(im, frame)
        scales(im, frame)
        if k >= 1:
            embers(im, frame, 10 + 2 * k)
    return im


CUT_MS = (25, 30, 40, 40, 45, 50, 55, 60, 65, 70, 75, 80)

# ---------------------------------------------------------------- the spring: fire and stone chips blown back off his back foot
KW, KH = 64, 34
KX, KY = 44, 30                 # pivot: under his back foot


def load(frame):
    """The spring loads: the stones crack and glow under his back foot while he stays coiled."""
    im = canvas(KW, KH)
    r = np.random.default_rng(3)
    reach = [5, 9, 13][frame]
    for k in range(4):   # jagged cracks along the floor, running back from the foot
        x, y = float(KX + r.uniform(-2, 2)), float(KY + r.integers(0, 2))
        for s in range(reach + int(r.integers(0, 4))):
            x -= 1.0
            y += float(r.choice([-0.5, 0.0, 0.0, 0.5]))
            y = min(KY + 2.0, max(KY - 1.0, y))
            if s % 5 != 4:   # broken, not a solid bar
                put(im, x, y, RAMP[5 if s < 3 and frame == 2 else 4 if s < reach * 0.6 else 3])
    for x in range(KX - 2, KX + 3):   # the stone under the ball of the foot, hot
        put(im, x, KY + 1, RAMP[3 + frame])
    return im


def kick(frame):
    im = canvas(KW, KH)
    g = [1.0, 0.95, 0.8, 0.62, 0.45, 0.3, 0.16][frame]
    heat = np.zeros((KH, KW))
    # backblast tongues: flat flames thrown back along the stones (leaning away from where he went)
    for k, (x0, h0, w0, ph) in enumerate([(KX - 2, 12.0, 3.4, 0.0), (KX - 9, 9.0, 2.8, 1.9), (KX + 3, 7.0, 2.6, 3.3), (KX - 16, 6.0, 2.2, 4.6)]):
        h = h0 * g * (0.9 + 0.1 * math.sin(frame * 2.1 + ph))
        for s in range(int(h) + 1):
            u = s / max(1.0, h)
            lean = -(6.0 + 10.0 * (1.0 - g)) * u ** 1.3 + 1.2 * math.sin(ph + frame * 1.4 + u * 3.0)
            hw = w0 * (1.0 - u) ** 0.7
            if hw < 0.35:
                continue
            y = KY - 1 - s
            cx = x0 + lean
            for x in range(KW):
                d = abs(x + 0.5 - cx) / hw
                if d <= 1.0 and 0 <= y < KH:
                    heat[y, x] = max(heat[y, x], (1.0 - u) ** 0.8 * (1.0 - 0.5 * d) * (0.65 + 0.35 * g))
    for y, x in zip(*np.nonzero(heat > 0)):
        v = heat[y, x]
        c = 6 if v > 0.72 else 5 if v > 0.5 else 4 if v > 0.32 else 3 if v > 0.17 else 2
        put(im, x, y, RAMP[c])
    rim(im, RAMP[1])
    # the push-off: a hot scorch streak on the stones, pointing at the enemy
    ln = int(22 * min(1.0, 0.6 + frame * 0.3)) if frame < 4 else int(22 - 4 * (frame - 3))
    for x in range(KX - 8, KX - 8 + max(0, ln)):
        c = 5 if frame < 2 else 4 if frame < 4 else 3 if frame < 6 else 2
        put(im, x, KY, RAMP[c]); put(im, x, KY + 1, RAMP[max(1, c - 2)])
    # stone chips kicked back
    r = np.random.default_rng(9)
    t = frame + 0.7
    for i in range(12):
        vx, vy = float(r.uniform(-7.0, -2.0)), float(r.uniform(-5.5, -1.5))
        x, y = KX + vx * t, KY - 1 + vy * t + 0.8 * t * t
        if y > KY + 1:
            continue
        col = STEEL[2] if i % 2 else STEEL[1]
        put(im, x, y, col)
        if i % 3 == 0:
            put(im, x + 1, y, STEEL[3])
    return im


KICK_MS = (30, 40, 45, 50, 55, 60, 70)
LOAD_MS = (60, 60, 60)


def main():
    built = {}
    built["riposte64_cut"] = sheet(GAME, "riposte64_cut", [(cut(f), ms) for f, ms in enumerate(CUT_MS)], (CX, CY))
    built["riposte64_kick"] = sheet(GAME, "riposte64_kick", [(load(f), ms) for f, ms in enumerate(LOAD_MS)] + [(kick(f), ms) for f, ms in enumerate(KICK_MS)], (KX, KY))
    layers = [
        {"fx": "riposte64_kick", "anchor": "hero_ground", "dx": -80, "dy": 2, "t": 0.15, "px": round(PX, 3), "z": 33},
        {"fx": "riposte64_cut", "anchor": "enemy_ground", "dx": 75, "dy": -215, "t": 0.415, "px": round(PX, 3), "z": 35},
    ]
    print(json.dumps(layers))
    if len(sys.argv) > 2:
        rows = []
        for fid, big in built.items():
            n = len(json.loads((Path(GAME) / "assets/sprites/vfx/karma" / fid / "sheet.json").read_text())["frames"])
            w, h = big.width // n, big.height
            cols = 6
            grid = Image.new("RGBA", (w * cols, h * ((n + cols - 1) // cols)), (120, 128, 138, 255))
            for i in range(n):
                fr = big.crop((i * w, 0, (i + 1) * w, h))
                grid.alpha_composite(fr, ((i % cols) * w, (i // cols) * h))
            rows.append(grid)
        wmax = max(r.width for r in rows)
        pv = Image.new("RGBA", (wmax, sum(r.height for r in rows) + 10 * len(rows)), (60, 60, 60, 255))
        y = 0
        for r in rows:
            pv.alpha_composite(r, (0, y)); y += r.height + 10
        pv.resize((pv.width * 2, pv.height * 2), Image.NEAREST).save(sys.argv[2])


if __name__ == "__main__":
    main()
