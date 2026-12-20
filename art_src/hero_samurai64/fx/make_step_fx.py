"""U Minh Bộ for the 64 x 64 samurai, in his own pixels (4.96 pt): the netherworld shadow he sinks into and climbs out of, the thrust that
shoots on out of the enemy's chest as one long strike (half the screen), and the Nghiệp Hỏa he sets off, one eruption per stack (a karma flame lights for each stack, then each tears
open a crack in the armour and fire bursts out of it; from 6 stacks the last one blows the biggest). FxFlip sheets; no rings, halos or domes.

  python -I make_step_fx.py <game root> [preview.png]

Prints the data/karma_fx.json layers for vfx_karma_step (the thrust); the shadow is played by SkillMotion (data/skills.json "shadowStep") and
the eruptions by StepFx.blast at the impact (data/skills.json "stepBlast"), because both depend on the fight (where he is, how many stacks).
"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fxkit import PX, RAMP, canvas, put, rim, sheet

GAME = sys.argv[1]
SHADE = [(8, 4, 10), (22, 8, 20), (40, 13, 34), (64, 20, 50)]   # the netherworld's smoke: black-violet -> plum
EMBER = RAMP[2]                                                 # its rim: the red of the fire under it


def heat_to(img, heat, cuts=(0.72, 0.5, 0.32, 0.17), shift=0, lo=1):
    """Quantises a heat map onto the fire ramp (white-hot over 0.72 ... deep red), `shift` steps cooler."""
    for y, x in zip(*np.nonzero(heat > 0.0)):
        v = heat[y, x]
        c = 6 if v > cuts[0] else 5 if v > cuts[1] else 4 if v > cuts[2] else 3 if v > cuts[3] else 2
        put(img, x, y, RAMP[max(lo, c + shift)])


def tongue(heat, base, ang, length, w0, frame, ph, bend=0.0, value=1.0, sway=2.0):
    """A tongue of fire (or smoke) from `base` along `ang` (deg, -90 = up) that bends towards up by `bend` along its length: wide at the root,
    narrowing to a wavering tip. Returns the tip."""
    H, W = heat.shape
    a0 = math.radians(ang)
    turn = (math.radians(-90.0) - a0 + math.pi) % (2 * math.pi) - math.pi
    n = max(2, int(length * 2))
    pos = np.array(base, float)
    tip = pos.copy()
    for i in range(n + 1):
        u = i / n
        a = a0 + turn * bend * u ** 1.2
        d = np.array([math.cos(a), math.sin(a)])
        nr = np.array([-d[1], d[0]])
        sw = sway * u ** 1.4 * math.sin(ph + frame * 1.15 + u * 3.2) * max(0.5, length / 22.0)
        hw = w0 * (1.0 - u) ** 0.75 * (1.0 + 0.18 * math.sin(frame * 2.3 + i * 0.45 + ph))
        c = pos + nr * sw
        tip = c
        if hw >= 0.35:
            for s in np.arange(-hw, hw + 0.01, 0.5):
                p = c + nr * s
                x, y = int(p[0]), int(p[1])
                if 0 <= x < W and 0 <= y < H:
                    heat[y, x] = max(heat[y, x], value * (1.0 - u) ** 0.8 * (1.0 - 0.55 * abs(s) / hw))
        pos = pos + d * (length / n)
    return tip


def blobs(heat, tip, frame, ph, rise_from=0, n=2, value=0.3):
    """Bits of a tongue's tip that tear off and keep rising."""
    H, W = heat.shape
    for j in range(n):
        r = (max(0, frame - rise_from) * 2.6 + j * 4.5 + ph * 2.0) % 10.0
        bx = tip[0] + (j - 0.5) * 1.4 + 1.2 * math.sin(ph + frame)
        by = tip[1] - 1.5 - r
        if r < 8.5:
            for dx, dy in ((0, 0), (1, 0), (0, -1)) if j == 0 else ((0, 0),):
                xx, yy = int(bx + dx), int(by + dy)
                if 0 <= xx < W and 0 <= yy < H:
                    heat[yy, xx] = max(heat[yy, xx], value - 0.015 * r)


# ---------------------------------------------------------------- the shadow (he sinks into it at home, climbs out of it behind the enemy)

SW, SH = 52, 72
SBASE = SH - 4
# the wisps: x, root width, height, sway phase, the frame it starts rising from the pool
WISPS = [(25.0, 3.4, 44.0, 0.0, 0), (17.0, 2.6, 34.0, 1.7, 0), (33.5, 2.8, 38.0, 3.1, 1), (11.0, 2.0, 22.0, 4.4, 1), (40.0, 2.2, 26.0, 5.6, 0),
         (21.0, 2.0, 28.0, 2.4, 2), (29.5, 2.2, 30.0, 0.9, 2)]
POOL = [8, 14, 18, 19, 19, 18, 15, 11, 7, 3]   # half-width of the pool on the stones, per frame


def shadow(frame):
    """A pool of shadow spreads on the stones; thin wisps of black-violet smoke curl up out of it, rimmed with the red of the fire under it,
    with the dark flakes of his body; the wisps let go of the pool and rise as it shrinks back (10 frames). Thin: he stays seen in it."""
    im = canvas(SW, SH)
    heat = np.zeros((SH, SW))
    for cx, w0, h0, ph, start in WISPS:
        k = frame - start
        if k < 0:
            continue
        grow = min(1.0, 0.35 + 0.3 * k)
        lift = max(0.0, k - 3) * 4.5                      # from its 4th frame the wisp leaves the pool and rises, thinning fast
        thin = max(0.0, 1.0 - 0.24 * max(0, k - 3))
        h = h0 * grow * (0.9 + 0.1 * math.sin(frame * 1.7 + ph))
        if thin <= 0.15 or h < 3:
            continue
        tip = tongue(heat, (cx + 0.5, SBASE - lift), -90.0, h, w0 * thin, frame, ph, sway=3.6, value=0.9)
        if k >= 2:
            blobs(heat, tip, frame, ph, rise_from=start + 2, value=0.3)
    for y, x in zip(*np.nonzero(heat > 0.0)):
        v = heat[y, x]
        put(im, x, y, SHADE[2] if v > 0.55 else SHADE[1] if v > 0.3 else SHADE[0])
    rim(im, EMBER)
    r = np.random.default_rng(80 + frame)
    if 1 <= frame <= 7:   # the flakes of his body, carried up
        for i in range(14):
            x = 10 + (i * 37 % 32) + 2.0 * math.sin(frame + i)
            y = SBASE - 6 - (i * 13 % 40) - frame * 3.0 * (0.6 + (i % 3) * 0.3)
            if 0 <= y < SH:
                put(im, x, y, SHADE[0] if i % 3 else EMBER)
                if i % 4 == 0:
                    put(im, x + 1, y, SHADE[1])
    for _ in range(3 + frame):   # embers
        put(im, r.uniform(8, SW - 8), SBASE - r.uniform(6, 50), RAMP[int(r.integers(3, 6))])
    half = POOL[frame]
    for x in range(SW):   # the pool, its edge lit red where it eats the stones
        d = abs(x + 0.5 - SW / 2) / max(1.0, half)
        if d <= 1.0:
            put(im, x, SBASE + 1, SHADE[1] if d < 0.85 else EMBER)
            if d < 0.8:
                put(im, x, SBASE + 2, SHADE[0])
            if d < 0.45:
                put(im, x, SBASE + 3, SHADE[0])
    return im


# ---------------------------------------------------------------- the thrust: one long strike out of the blade, through the enemy and on

TW, TH = 132, 62
TP = (124, 44)                      # the tsuba (his hand) in the frame: the strike goes left and a little up from it (he faces left there)
TANG = 180.0 + 10.0                 # screen angle of the thrust (deg): left, 10 deg up, as the blade
TD = np.array([math.cos(math.radians(TANG)), math.sin(math.radians(TANG))])
TN = np.array([-TD[1], TD[0]])
BLADE = 21.7                        # the blade's length (art px)
STRIKE = 110.0                      # the strike's reach from the hand (art px): 546 pt, half the screen, five blades from the guard
SMS = (20, 30, 40, 50, 50, 45, 45, 50, 55, 60)   # out in one frame: the hit stop at the impact holds it at full reach


def spear(heat, s0, s1, hw, value=1.0, tipl=22.0, keep=None, lift=0.0, teeth=0.0, ph=0.0):
    """The strike: a band along the thrust from s0 to s1 (art px from the hand): blade-thin along the blade, full width hw past its tip, then a
    long point (tipl). teeth: flame swept back along both edges (that high, art px); keep(s) -> 0..1 cuts it into pointed slivers (the break-up);
    lift raises the pieces (they rise as they burn out)."""
    for y in range(TH):
        for x in range(TW):
            q = np.array([x + 0.5 - TP[0], y + 0.5 - TP[1] + lift])
            s, n = float(q @ TD), float(q @ TN)
            if not (s0 <= s <= s1):
                continue
            kf = 1.0 if keep is None else keep(s)
            if kf <= 0.0:
                continue
            w = hw * kf * min(0.3 + 0.7 * min(1.0, max(0.0, s - BLADE + 4.0) / 22.0), (s1 - s) / tipl)
            if abs(n) <= w:
                heat[y, x] = max(heat[y, x], value * (1.0 - 0.62 * abs(n) / max(0.5, w)))
            elif teeth > 0.0 and s > BLADE and s1 - s > 6.0:   # each tooth rises along the thrust and drops sharp: blown back by its speed
                f = ((s + ph + (3.0 if n > 0 else 0.0)) % 7.0) / 7.0
                if abs(n) - w <= teeth * f * min(1.0, (s - BLADE) / 12.0):
                    heat[y, x] = max(heat[y, x], 0.42 * value)


def stab(frame):
    """One long piercing strike: it shoots out of the blade along the thrust (2 frames), holds its full reach, white-hot down the middle,
    its edges torn back like flame (3 frames), then is withdrawn along its own line into the blade, thinning (5 frames). Only the stab:
    no sparks, slivers or embers."""
    im = canvas(TW, TH)
    heat = np.zeros((TH, TW))
    k = frame
    if k <= 2:   # out of the blade: 70 -> the full reach at once
        s1, hw = [(70.0, 2.0), (STRIKE, 3.4), (STRIKE, 3.5)][k]
        spear(heat, 6.0, s1, hw, tipl=16.0 + 5.0 * k, teeth=(0.8, 1.8, 2.2)[k], ph=4.0 * k)
    elif k <= 4:   # held at full reach, the core flickering
        spear(heat, 5.0 + k, STRIKE - (k - 3) * 1.5, 3.4 - 0.3 * (k - 3), value=1.0 - 0.04 * (k - 3), tipl=26.0, teeth=2.2, ph=4.0 * k)
    else:   # withdrawn along its own line, the point drawn back towards the blade as it thins: a clean end, nothing thrown off
        g = k - 5
        spear(heat, 6.0, [90.0, 70.0, 52.0, 38.0, 28.0][g], [3.0, 2.7, 2.4, 2.0, 1.7][g], value=0.96 - 0.04 * g,
              tipl=[24.0, 21.0, 17.0, 13.0, 10.0][g], teeth=[1.8, 1.4, 1.0, 0.0, 0.0][g], ph=4.0 * k)
    heat_to(im, heat, shift=-max(0, frame - 7), lo=1)
    if k in (1, 2):   # the point: thin white spikes along and across where it flies out ahead
        c = np.array(TP) + TD * (STRIKE - 1.0)
        k = 3 - k   # the flare is biggest as it arrives
        for t in range(-(5 + 3 * k), 6 + 3 * k):
            put(im, *(c + TN * t * 0.9), RAMP[6] if abs(t) < 3 + 2 * k else RAMP[5])
        for t in range(-4, 7 + 5 * k):
            put(im, *(c + TD * t), RAMP[6])
    k = frame
    if k <= 1:   # two speed lines beside it as it shoots out
        for off, a0, a1 in ((-5.0, 14, 46), (5.5, 22, 52)):
            for t in range(a0 + 20 * k, a1 + 40 * k):
                put(im, *(np.array(TP) + TD * t + TN * off), RAMP[6] if t % 6 else RAMP[5])
    rim(im, RAMP[1])
    return im


# ---------------------------------------------------------------- the stacks: a karma flame for each, then an eruption out of a crack

BRW, BRH = 13, 18


def brand(frame):
    """One Nghiệp Hỏa stack burning on the enemy: a small white-hot flame over a glowing nick in the armour (4 frames, looping)."""
    im = canvas(BRW, BRH)
    heat = np.zeros((BRH, BRW))
    tongue(heat, (6.5, BRH - 3.5), -90.0, 11.0 + 2.0 * math.sin(frame * 1.6), 2.6, frame * 2, 0.7, sway=1.4)
    tongue(heat, (4.5, BRH - 3.0), -100.0, 5.0 + frame % 2, 1.4, frame * 2, 2.1, sway=0.8)
    tongue(heat, (8.5, BRH - 3.0), -80.0, 6.0 - frame % 2, 1.4, frame * 2, 3.3, sway=0.8)
    heat_to(im, heat, cuts=(0.6, 0.42, 0.28, 0.15))
    for x in range(3, BRW - 3):
        put(im, x, BRH - 2, RAMP[5] if 5 <= x <= 7 else RAMP[3])
    rim(im, RAMP[0])
    return im


EW, EH = 64, 76
EP = (32, 48)          # the crack's middle in the frame (more room above: the fire goes up)
# per variant: the crack (points, art px from the middle) and the tongues (angle, length, root width, phase)
VAR = {   # tongues near upright (fire rises), uneven, wide at the root so the roots fuse white-hot over the crack; two short jets thrown sideways
    "a": ([(-8, 3), (-4, -1), (0, 2), (4, -2), (8, 1)],
          [(-92, 30, 4.4, 0.0), (-72, 20, 3.6, 1.2), (-112, 23, 3.6, 2.5), (-80, 13, 2.8, 3.6), (-104, 15, 2.8, 4.4), (-165, 10, 2.0, 5.1), (-15, 9, 1.8, 0.7)]),
    "b": ([(-7, -3), (-3, 1), (1, -2), (5, 2), (8, -1)],
          [(-86, 27, 4.2, 0.8), (-108, 24, 3.6, 1.9), (-66, 18, 3.2, 2.9), (-98, 12, 2.8, 3.4), (-76, 14, 2.6, 4.9), (-12, 10, 1.8, 5.8), (-170, 8, 1.8, 0.3)]),
    "c": ([(-8, 0), (-5, -3), (-1, 1), (2, -1), (5, 3), (8, 1)],
          [(-96, 32, 4.6, 0.3), (-70, 22, 3.6, 1.6), (-120, 20, 3.4, 2.2), (-84, 15, 2.8, 3.1), (-108, 12, 2.6, 4.0), (-160, 11, 2.0, 6.0), (-22, 10, 2.0, 5.3)]),
}
ECURVE = [0.0, 0.4, 0.82, 1.0, 0.96, 0.82, 0.62, 0.42, 0.22, 0.0]
EMS = (30, 30, 35, 35, 40, 40, 45, 50, 55, 60)


def eruption(frame, var, K=1.0, W=EW, H=EH, P=EP):
    """One stack going off: the flare as it pops (frames 0 - 1), a crack torn open in the armour, fire bursting out of it (tall tongues,
    white-hot at the root, curling up), sparks; then it cools, the tips tear off and rise, and the crack smoulders (10 frames)."""
    im = canvas(W, H)
    pts, tongues = VAR[var]
    cp = [np.array(P, float) + np.array(p, float) * K for p in pts]
    g = ECURVE[frame]
    heat = np.zeros((H, W))
    for i, (ang, ln, w0, ph) in enumerate(tongues):   # out of the crack, each tongue from its own point along it
        if g <= 0.0:
            break
        base = cp[[2, 1, 3, 0, 4, 0, -1][i] % len(cp)] + np.array([0.0, -0.5])   # each tongue out of its own point of the crack
        side = abs(ang + 90) > 60
        tip = tongue(heat, base, ang, ln * (K ** 0.6 if side else K) * g * (0.92 + 0.08 * math.sin(frame * 1.9 + ph)), w0 * K ** (0.45 if side else 0.7) * (0.7 + 0.3 * g), frame, ph,
                     bend=0.75 if side else 0.25, sway=2.2 * K ** 0.5)   # the side jets curl up as flames do
        if frame >= 3:
            blobs(heat, tip, frame, ph, rise_from=3, value=0.3)
    heat_to(im, heat, cuts=(0.74, 0.52, 0.34, 0.18), shift=-max(0, frame - 5), lo=1)
    # the crack: white-hot and opening, then red, then a dark smouldering line
    cc = RAMP[6] if frame < 4 else RAMP[5] if frame < 6 else RAMP[3] if frame < 8 else RAMP[2]
    wide = 1 if frame == 0 else 2 if frame < 7 else 1
    for a, b in zip(cp[:-1], cp[1:]):
        for t in np.linspace(0, 1, 12):
            p = a + (b - a) * t
            for w in range(wide):
                put(im, p[0], p[1] + w - (wide - 1) * 0.5, cc)
    if frame <= 1:   # the pop: long thin spikes, along and across (a flare, no ring)
        L = (11 if frame == 0 else 17) * K
        for t in range(-int(L), int(L) + 1):
            put(im, P[0] + t, P[1], RAMP[6] if abs(t) < L * 0.6 else RAMP[5])
            put(im, P[0], P[1] + t * 1.15, RAMP[6] if abs(t) < L * 0.6 else RAMP[5])
        for t in range(-int(L * 0.35), int(L * 0.35) + 1):
            put(im, P[0] + t, P[1] + t, RAMP[5]); put(im, P[0] + t, P[1] - t, RAMP[5])
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                put(im, P[0] + dx, P[1] + dy, RAMP[6])
    if frame < 8:
        rim(im, RAMP[0] if frame < 6 else RAMP[1])
    if 1 <= frame <= 5:   # sparks thrown out and up
        r = np.random.default_rng(200 + frame + 31 * ord(var))
        for _ in range(int(14 * K)):
            a = math.radians(float(r.uniform(-175, -5)) if r.random() < 0.8 else float(r.uniform(5, 175)))
            dist = (6 + frame * 4.5 + float(r.random()) * 6) * K
            p = np.array(P, float) + np.array([math.cos(a), math.sin(a)]) * dist
            d = np.array([math.cos(a), math.sin(a)])
            for j in range(int(r.integers(1, 3))):
                put(im, *(p + d * j), RAMP[max(3, 6 - max(0, frame - 2) - j)])
    if frame >= 5:   # embers rising off it
        r = np.random.default_rng(500 + frame + 7 * ord(var))
        for _ in range(int(6 * K)):
            put(im, P[0] + float(r.normal(0, 6 * K)), P[1] - float(r.uniform(4, 10 + (frame - 4) * 4)) * K, RAMP[int(r.integers(3, 6))])
    return im


def main():
    built = {}
    built["step64_shadow"] = sheet(GAME, "step64_shadow", [(shadow(f), ms) for f, ms in enumerate((30, 30, 30, 30, 35, 35, 35, 40, 40, 40))], (SW // 2, SBASE))
    built["step64_stab"] = sheet(GAME, "step64_stab", [(stab(f), ms) for f, ms in enumerate(SMS)], TP)
    built["step64_brand"] = sheet(GAME, "step64_brand", [(brand(f), 60) for f in range(4)], (BRW // 2, BRH - 2), loop=True)
    for v in "abc":   # one per stack, a little smaller than his first draft so the enemy still shows between them
        built["step64_burst_" + v] = sheet(GAME, "step64_burst_" + v, [(eruption(f, v, 0.88), ms) for f, ms in enumerate(EMS)], EP)
    BW, BH, BP = 108, 120, (54, 78)   # the last stack blows the biggest
    built["step64_burst_big"] = sheet(GAME, "step64_burst_big", [(eruption(f, "c", 1.75, BW, BH, BP), ms + 8) for f, ms in enumerate(EMS)], BP)
    # the thrust is a data layer: he stands behindPx behind the enemy facing it, the hand 40.2 art px in front of his feet and 29.6 up at 0.44 s;
    # it starts a frame early (0.425) so it is at full reach when the impact (0.45) holds the screen
    layers = [{"fx": "step64_stab", "anchor": "enemy_ground", "dx": round(150 - 40.2 * PX, 1), "dy": round(-29.6 * PX, 1), "t": 0.425, "px": round(PX, 3), "z": 35}]
    print(json.dumps(layers))
    if len(sys.argv) > 2:
        rows = list(built.values())
        wmax = max(r.width for r in rows)
        pv = Image.new("RGBA", (wmax, sum(r.height for r in rows) + 8 * len(rows)), (150, 160, 170, 255))
        y = 0
        for r in rows:
            pv.alpha_composite(r, (0, y)); y += r.height + 8
        pv.resize((pv.width * 2, pv.height * 2), Image.NEAREST).save(sys.argv[2])


if __name__ == "__main__":
    main()
