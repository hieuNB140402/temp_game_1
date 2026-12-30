"""What an enemy left on the hero takes its share as his turn begins (StageTollHud): Bleed, Daze, Fear. The hero's pixel (1 cell = 4.96 pt), hard edges, flat tones, 30 fps; the pivot is his feet.
  <venv python> -I art_src/rules/debuffs.py assets/sprites/vfx/rules [preview dir]   then   art_src/traps/pack.py assets/sprites/vfx/rules
bleed_wound            three cuts over his chest open again, blood wells out and runs down, at 0.62 s (StageToll.HIT_MS) they burst and it pours, then a small pool dries at his feet.
energy_leak            the energy in his chest gathers, cracks at 0.62 s and flies apart in blue splinters that go out (Daze, with VeyrathRendHud's stars; Fear).
fear_back / fear_front long torn strips of darkness grow out of the floor round him, bend in over him and clench at 0.62 s, then let go and sink back."""
import math
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import binary_erosion

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "traps"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import traps as T  # noqa: E402
from fxkit import Frame, save  # noqa: E402
from tolls import clean, smooth  # noqa: E402

FPS, HIT = 30.0, 0.62
W, H, CX, FY = 96, 92, 48, 84
CHEST = 33.0                                   # cells over his feet
INK, WINE, BLOOD, FRESH, WET = (34, 6, 12), (98, 14, 26), (172, 24, 34), (226, 58, 52), (255, 168, 140)
BLUE = [(12, 18, 66), (30, 58, 168), (70, 138, 246), (158, 214, 255), (244, 252, 255)]
NIGHT = [(9, 8, 14), (24, 20, 36), (52, 44, 74), (112, 98, 146)]
N1, N2 = T.Noise(41), T.Noise(42)


# ---- Bleed
CUTS = [(-7.5, -6.0, 6.5, -1.0), (-8.5, 0.5, 7.5, 5.5), (-6.0, 7.0, 5.0, 11.0)]      # x0, y0, x1, y1 round the chest
RUNS = [(-6, 0, 21, 0.10, 1.0), (-1, 3, 27, 0.0, 1.9), (4, 8, 12, 0.16, 1.0), (6, 3, 19, 0.05, 1.5), (-4, 9, 9, 0.20, 1.0)]     # x, y, how far it runs, when, how thick
rng = np.random.default_rng(7)
DROPS = [(rng.uniform(-1, 1), rng.uniform(-5, 9), a, rng.uniform(34, 74), rng.uniform(1.1, 2.3), rng.uniform(0, .07)) for a in np.linspace(-168, -12, 17) + rng.uniform(-9, 9, 17)]


def cut(f, c, k, wide):
    """An open cut: dark lips, wet red inside, a bright edge under the upper lip."""
    x0, y0, x1, y1 = c; L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L
    dx, dy = f.x - CX - x0, f.y - (FY - CHEST) - y0
    u = (dx * ux + dy * uy) / L; v = -dx * uy + dy * ux + 1.6 * (u - .5) ** 2 * 4 - .8
    on = (u > 0) & (u < k); half = wide * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1))
    f.put(on & (np.abs(v) < half + 1.0), INK); f.put(on & (np.abs(v) < half), BLOOD); f.put(on & (np.abs(v) < half * .55), FRESH)
    if wide > 1.2: f.put(on & (v < -half * .3) & (v > -half * .75) & (u > .2) & (u < .7), WET)


def run(f, x, y, long, w):
    """Blood running down him: a thread with a heavy drop at its end."""
    if long <= 0.5: return
    X, Y = CX + x, FY - CHEST + y; bend = np.round(1.3 * (N1.at(f.y * .11 + x, np.full_like(f.y, x * 1.7)) - .5))
    d = np.abs(f.x - X - bend); on = (f.y > Y) & (f.y < Y + long)
    thin = (f.y - Y) / long < .55                                             # what has run on leaves a dark thin trace
    f.put(on & (d < w / 2 + .1), WINE); f.put(on & (d < w / 2 + .1) & ~thin, BLOOD); f.put(on & (d < .6) & (N2.at(f.x * .3, f.y * .22 + long * .1) > .45), BLOOD)
    f.disc(X + float(bend[min(H - 1, int(Y + long)), 0]), Y + long, w * .6 + .6, WINE); f.disc(X + float(bend[min(H - 1, int(Y + long)), 0]), Y + long, w * .6, FRESH)


def bleed(out):
    fr = []
    for i in range(42):
        t = i / FPS; f = Frame(W, H); go = smooth(1.02, 1.34, t)
        pool = smooth(HIT + .12, HIT + .4, t) * (1 - go)
        if pool > .05:
            q = ((f.x - CX - 1) / (17 * pool)) ** 2 + ((f.y - FY - .5) / (2.7 * pool ** .5)) ** 2 + .35 * (N2.at(f.x * .2, f.y * .5) - .5)
            f.put(q < 1, WINE); f.put(q < .62, BLOOD); f.put((q < .4) & (f.y < FY), FRESH)
        for x, y, far, d, w in RUNS:
            a = 7 * smooth(.2 + d, HIT, t) + far * smooth(HIT + d * .4, HIT + .3 + d, t)
            up = far * go * 1.2; run(f, x, y + up, a - up, w * (1 - .4 * go))
        beat = 1 + .5 * math.exp(-((t - .34) / .05) ** 2)
        wide = (.5 + .8 * smooth(.08, .3, t)) * beat + 1.0 * math.exp(-((t - HIT - .03) / .075) ** 2) - 1.0 * smooth(.85, 1.25, t)
        if t < 1.24:
            for n, c in enumerate(CUTS): cut(f, c, smooth(.0 + n * .05, .16 + n * .05, t), max(.1, wide * .72))
        for n, (x, y, a, v, r, d) in enumerate(DROPS):
            s = t - HIT + .03 - d
            if s < 0 or s > .62: continue
            px = CX + x * 6 + v * math.cos(math.radians(a)) * s; vy = v * math.sin(math.radians(a)); py = FY - CHEST + y + vy * s + 118 * s * s
            if py > FY + 1: continue
            dx, dy = v * math.cos(math.radians(a)), vy + 236 * s; q = math.hypot(dx, dy); l = min(7.0, q * .065)
            f.line(px - dx / q * l, py - dy / q * l, px, py, .8, r * 1.9, WINE); f.disc(px, py, r, BLOOD)
            if r > 1.5: f.disc(px - .4, py - .4, r * .5, FRESH)
        fr.append(f)
    save(out, "bleed_wound", fr, FPS, (CX, FY)); return fr


# ---- the energy that is lost
SHARDS = [(a, rng.uniform(30, 74), rng.uniform(2.6, 7.4), rng.uniform(0, 1)) for a in np.linspace(0, 360, 13, endpoint=False) + rng.uniform(-13, 13, 13)]


def shard(f, x, y, a, l, w, tone):
    c, s = math.cos(a), math.sin(a); u = ((f.x - x) * c + (f.y - y) * s) / l; v = np.abs(-(f.x - x) * s + (f.y - y) * c)
    hw = w * np.clip(1 - np.abs(u), 0, 1) * (1.2 - .5 * u)
    f.put((np.abs(u) < 1.15) & (v < hw + .9), BLUE[0]); f.put(v < hw, BLUE[tone]); f.put((v < hw * .5) & (np.abs(u) < .7), BLUE[min(4, tone + 1)])


def leak(out):
    fr = []; cy = FY - CHEST - 1
    for i in range(36):
        t = i / FPS; f = Frame(W, H); dx, dy = f.x - CX, f.y - cy; r = np.hypot(dx, dy) + 1e-6; a = np.arctan2(dy, dx)
        if t < HIT + .03:                                            # it is drawn together out of him: two arms that wind in, a core that trembles
            k = smooth(.05, .45, t); R = 15 - 6.0 * smooth(.2, HIT, t); jump = (.5 if i % 2 else -.5) * smooth(.4, HIT, t)
            for s in (0, math.pi):
                w = np.mod(a - s + r * .24 - t * 9 + math.pi, 2 * math.pi) - math.pi
                arm = (np.abs(w) * r < 2.7 * k * (1 - r / (R + 3))) & (r < R) & (r > 2)
                f.put(arm, BLUE[1]); f.put(arm & (np.abs(w) * r < 1.4 * k * (1 - r / (R + 3))), BLUE[2])
            c = 4.4 * k; f.disc(CX + jump, cy, c + 1.1, BLUE[0]); f.disc(CX + jump, cy, c, BLUE[2]); f.disc(CX + jump, cy, c * .6, BLUE[3])
            if t > .42:                                              # cracks
                for m, (x1, y1) in enumerate([(4, -5), (-5, -2), (2, 6)]): f.line(CX + jump, cy, CX + x1 * k, cy + y1 * k, 1.4, .8, BLUE[0])
        s = t - HIT
        if -.01 <= s < .09: f.cross(CX, cy, 15 - 90 * abs(s - .03), BLUE[3]); f.cross(CX, cy, 9 - 60 * abs(s - .03), BLUE[4])
        if s >= 0:
            for a0, v, l, z in SHARDS:
                life = .30 + .22 * z; p = s / life
                if p >= 1: continue
                e = 1 - (1 - p) ** 2.4; g = math.radians(a0); x = CX + math.cos(g) * v * .5 * e; y = cy + math.sin(g) * v * .44 * e + 13 * p * p
                shard(f, x, y, g + 1.6 * p * (z - .5), l * (1 - .72 * p), 1.35 * (1 - .6 * p), 3 if p < .3 else 2 if p < .68 else 1)
        fr.append(f)
    save(out, "energy_leak", fr, FPS, (CX, FY)); return fr


# ---- Fear
# where it leaves the floor, how tall, where its tip hangs, where it grips (cells from his middle, over his feet), how thick, when
BACK = [(-25, 66, -9, (-5, 40), 6.0, .02), (24, 72, 10, (6, 45), 6.4, .0), (-13, 78, -1, (-1, 56), 5.4, .07), (13, 60, 14, (9, 30), 4.6, .10)]
FRONT = [(-21, 34, -11, (4, 24), 4.6, .05), (22, 40, 12, (-6, 31), 4.8, .03), (4, 20, 9, (-7, 13), 3.6, .10)]


def strip(f, v, spec, t, k):
    """One strip: thick at the floor, a torn point at its end; it stands up, leans over him, snaps shut on him and is pulled down again."""
    x0, tall, hang, (gx, gy), thick, d = spec
    up = smooth(d, .40 + d * .6, t); shut = smooth(.47, HIT, t) ** 1.6; go = smooth(HIT + .10, HIT + .46, t)
    if up < .03 or go > .98: return v
    sway = 2.6 * math.sin(t * 7 + k * 2.1) * (1 - shut)
    tip = np.array([(hang + sway) * (1 - shut) + gx * shut, tall * up * (1 - shut) + gy * shut + 2.0 * math.sin(t * 60 + k) * shut * (1 - go) * .3])
    out = x0 * (1.25 - .15 * shut); mid = np.array([out, tall * up * .62 * (1 - .25 * shut)])
    for u in np.linspace(0, 1 - go, 64):
        x, y = (1 - u) ** 2 * x0 + 2 * u * (1 - u) * mid[0] + u * u * tip[0], 2 * u * (1 - u) * mid[1] + u * u * tip[1]
        y -= 26 * go * u; w = thick * (1 - u) ** .7 * (1 - .5 * go) + .7
        w *= .78 + .5 * float(N1.at(np.array(u * 7 + k * 3.3), np.array(t * 2.6 + k)))
        r = np.hypot(f.x - CX - x, (f.y - FY + y)); v = np.maximum(v, 1.6 - r / w)
    return v


def dark(f, specs, t, back):
    v = np.zeros_like(f.x)
    for k, sp in enumerate(specs): v = strip(f, v, sp, t, k + (0 if back else 5))
    low = smooth(.0, .2, t) * (1 - smooth(HIT + .2, HIT + .5, t))                       # the floor it comes out of
    if back and low > .05: v = np.maximum(v, 1.55 - ((f.x - CX) / (31 * low)) ** 2 - ((f.y - FY - .5) / (3.2 * low ** .5)) ** 2)
    n = N1.at(f.x * .21, f.y * .13 + t * 4.2) * .6 + N2.at(f.x * .46, f.y * .3 + t * 7) * .4
    on = clean((v > .30 + .62 * n) & (f.y < FY + 4), 5)
    if not on.any(): return
    inn = binary_erosion(on); f.put(on, NIGHT[1]); f.put(inn, NIGHT[0])
    lit = on & ~np.roll(on, 1, 1) if back else on & ~np.roll(on, 1, 0)                  # one cold edge, thin and broken
    f.put(lit & (n > .40), NIGHT[2]); f.put(lit & (n > .54), NIGHT[3])


def fear(out):
    b, fr = [], []
    for i in range(36):
        t = i / FPS; x, y = Frame(W, H), Frame(W, H); dark(x, BACK, t, True); dark(y, FRONT, t, False); b.append(x); fr.append(y)
    save(out, "fear_back", b, FPS, (CX, FY)); save(out, "fear_front", fr, FPS, (CX, FY)); return b, fr


if __name__ == "__main__":
    out = Path(sys.argv[1]); w = bleed(out); e = leak(out); b, f = fear(out)
    if len(sys.argv) > 2:
        from PIL import Image
        prev = Path(sys.argv[2]); prev.mkdir(parents=True, exist_ok=True)
        A = Image.fromarray
        for name, a in (("bleed", [A(x.a) for x in w]), ("leak", [A(x.a) for x in e]), ("fear", [Image.alpha_composite(A(x.a), A(y.a)) for x, y in zip(b, f)])):
            ks = [3, 7, 11, 15, 18, 19, 20, 22, 25, 28, 32, 35]; im = Image.new("RGBA", (W * 6, H * 2), (84, 92, 98, 255))
            for n, k in enumerate(ks): im.alpha_composite(a[k], (n % 6 * W, n // 6 * H))
            im.resize((im.width * 2, im.height * 2), 0).save(prev / (name + ".png"))
