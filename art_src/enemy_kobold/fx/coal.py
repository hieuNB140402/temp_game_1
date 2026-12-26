"""The Kobold Mage's attacks out of the furnace he kept (2026-12-27): python -I coal.py <out dir> [names]    then pack.py. 60 fps, 1 px = 4.96 pt. Coal is black: only its cracks, its broken faces and a few licks burn.
  coal_spit     the staff throws: sparks and a gulp of soot, to the left. Pivot = the staff's head.
  coal_lump     the coal on its way (one turn = 20 frames, flies to the left, soot behind it), coal_bit the smaller one of the volley
  coal_break    it breaks on him: pieces, licks of fire, soot; they drop to the floor, 38 px under the pivot, and go dark
  coal_heap     the sun of coal breaks: a black wave of coals that buries his feet, glows, and falls to ash
  sun_gather, sun_coal, sun_worn, sun_split, sun_drop   Fire Volley, the black sun of coal over him: wound together (40 frames, its last runs into the loop's first), burning (24, a loop), the same with two plates thrown,
                breaking apart (it falls at frame 9), and on its way down (18, a loop). Pivot = its middle.
Dust, noise and sparks come from ../../enemy_gargoyle/fx/gritkit.py."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[2] / "enemy_gargoyle" / "fx"))
import gritkit as gk  # noqa: E402
from gritkit import Frame, dust, lattice, save, spark  # noqa: E402

OUT, ONLY = Path(sys.argv[1]), set(sys.argv[2:])
INK, BLACK, GREY, EDGE = (14, 11, 14), (38, 32, 35), (66, 57, 57), (104, 92, 88)
EMBER = ((112, 24, 14), (204, 64, 20), (250, 142, 44), (255, 222, 132))
SOOT = ((22, 19, 23), (40, 35, 39), (62, 55, 57)); ASH = ((58, 52, 52), (96, 88, 84), (138, 128, 120))
gk.DUST = SOOT
VEIN = [lattice(np.random.default_rng(s), 48, 48, 4.4) for s in (3, 8, 21, 34)]                      # the cracks run where this noise crosses its middle


def lump(f: Frame, x: float, y: float, R: float, a: float, heat: float, seed: int) -> None:
    """A broken coal: five to seven flat faces, lit from above left, cracks that glow by `heat` 0..1."""
    r = np.random.default_rng(seed); n = 5 + seed % 3; if_small = R < 1.7
    if if_small: q = np.abs(f.x - x) + np.abs(f.y - y); f.put((q < R + 1.3) & (R > 1.0), INK); f.put(q < max(0.8, R + 0.2), EMBER[2] if heat > 0.7 else EMBER[1] if heat > 0.4 else EMBER[0] if heat > 0.2 else BLACK); return
    c, s = math.cos(a), math.sin(a); u, v = (f.x - x) * c + (f.y - y) * s, -(f.x - x) * s + (f.y - y) * c; d = np.full(u.shape, -9.0); face = np.zeros(u.shape, int); lay = []
    for i in range(n):
        g = 2 * math.pi * i / n + r.uniform(-0.25, 0.25); w = R * r.uniform(0.78, 1.0); q = u * math.cos(g) + v * math.sin(g) - w; face = np.where(q > d, i, face); d = np.maximum(d, q); lay.append(math.cos(g + a + 2.2))
    f.put(d < 0.95, INK); m = d < 0; tone = np.array(lay)[face]; f.put(m, BLACK); f.put(m & (tone > 0.1), GREY); f.put(m & (tone > 0.72) & (d > -0.45 * R), EDGE)
    V = VEIN[seed % 4]; z = max(1.0, 5.6 / R); k = V[(np.clip(v * z + 24, 0, 47)).astype(int), (np.clip(u * z + 24, 0, 47)).astype(int)]; k = np.abs(k - 0.5); hot = 0.05 + 0.1 * heat
    if heat > 0.08: f.put(m & (k < hot), EMBER[0] if heat < 0.35 else EMBER[1]); f.put(m & (k < hot * 0.62) & (heat > 0.35), EMBER[2]); f.put(m & (k < hot * 0.3) & (heat > 0.75), EMBER[3])


def lick(f: Frame, x: float, y: float, a: float, L: float, w: float, t: float, ph: float, top: int = 4) -> None:
    """One tongue of fire: it leans and flickers, torn at its end; flat tones, the light close to its root."""
    if L < 2: return
    c, s = math.cos(a), -math.sin(a); u, v = ((f.x - x) * c + (f.y - y) * s) / L, -(f.x - x) * s + (f.y - y) * c; v = v + w * 0.9 * np.sin(4.2 * u - 19 * t + ph) * np.clip(u, 0, 1)
    h = w * np.clip(u + 0.12, 0, 0.3) / 0.3 * np.clip(1 - u, 0, 1) ** 0.75 * (1 + 0.3 * np.sin(15 * u - 31 * t + 2 * ph)); m = (u > -0.12) & (u < 1)
    for i, z in enumerate((1.0, 0.72, 0.45, 0.2)[:top]): f.put(m & (np.abs(v) < h * z) & (u < 1.02 - 0.2 * i), EMBER[i])


class Coals:
    """Pieces that fly, fall, bounce once and lie, their light going out; at the end they fall to ash."""
    def __init__(self, r, n, at, spread, ang, v, size, g, ground, life, t0=0.0, cool=0.5):
        self.g, self.gy, self.cool = g, ground, cool; self.p = []
        for i in range(n): a, s = math.radians(r.uniform(*ang)), r.uniform(*v); self.p.append((at[0] + r.uniform(-1, 1) * spread[0], at[1] + r.uniform(-1, 1) * spread[1], s * math.cos(a), -s * math.sin(a), r.uniform(*size), r.uniform(-11, 11), t0 + r.uniform(0, 0.03), r.uniform(*life), int(r.integers(1, 99)), r.uniform(-1, 2.5)))

    def draw(self, f: Frame, t: float, lay=None) -> None:
        for x0, y0, vx, vy, z, w, t0, life, seed, deep in self.p:
            u = t - t0; gy = self.gy + deep - z * 0.7
            if u < 0 or u > life or (lay is not None and (deep > 0.7) != lay): continue
            x, y, a = x0 + vx * u, y0 + vy * u + self.g * u * u / 2, w * u
            if y > gy and vy * vy + 2 * self.g * (gy - y0) >= 0:
                h = (-vy + math.sqrt(vy * vy + 2 * self.g * (gy - y0))) / self.g; k = u - h; up = 0.26 * (vy + self.g * h); b = min(k, 2 * up / self.g); y = gy - max(0.0, up * k - self.g * k * k / 2); x = x0 + vx * h + vx * 0.35 * b; a = w * h + w * 0.35 * b
            end = max(0.0, (u - life + 0.14) / 0.14)
            if end > 0:                                                                                        # ash: it flattens and is blown thin
                f.put((np.abs(f.x - x) < z * (1 + 0.5 * end)) & (np.abs(f.y - gy - z * 0.5) < z * 0.5 * (1 - end) + 0.5) & (GR[: f.x.shape[0], : f.x.shape[1]] > 0.2 + 0.75 * end), ASH[1]); continue
            lump(f, x, y, z, a, max(0.0, 1 - u / self.cool), seed)


GR = 0.55 * lattice(np.random.default_rng(5), 160, 200, 2.6) + 0.45 * lattice(np.random.default_rng(6), 160, 200, 1.1)


def puff(r, n, at, sx, sy, vx, vy, R, t0, life): return [(at[0] + r.uniform(*sx), at[1] + r.uniform(*sy), r.uniform(*vx), r.uniform(*vy), r.uniform(*R), r.uniform(*t0), r.uniform(*life)) for _ in range(n)]


def flying(name: str, W: int, H: int, cx: float, bits: list, L: float, w: float, frames: int, seed: int) -> None:
    """bits: (dx, dy, radius, turns, seed)."""
    r = np.random.default_rng(seed); cy = H / 2; T = frames / 60; back = [(r.uniform(0, 1), r.uniform(-1, 1), r.uniform(0.5, 1.0)) for _ in range(int(9 + w * 2.4))]; em = [(r.uniform(0, 1), r.uniform(-1.2, 1.2), int(r.integers(1, 4))) for _ in range(int(6 + 2 * w))]; fr = []
    for k in range(frames):
        f, t = Frame(W, H), k / 60
        for p, q, z in back:                                                                                   # soot that is left behind and thins (it comes round with the loop)
            u = (p + k / frames) % 1; R = w * z * (0.55 + 0.5 * u) * (1 - 0.55 * u); x, y = cx + L * (0.35 + 1.0 * u), cy + q * w * (0.5 + 0.6 * u); d = (f.x - x) ** 2 + ((f.y - y) / 0.8) ** 2; m = (d < R * R) & (GR[:H, :W] > 0.12 + 0.8 * u); f.put(m, SOOT[1] if u < 0.5 else SOOT[2]); f.put(m & (d < R * R * 0.3), SOOT[0])
        for i, (dy, LL, ww) in enumerate(((-0.42, 0.72, 0.5), (0.45, 0.6, 0.46), (0.0, 1.0, 0.72))): lick(f, cx + w * 0.2, cy + dy * w, 0.0, L * LL * (1 + 0.12 * math.sin(2 * math.pi * k / frames * 2 + i)), w * ww, 2 * math.pi * round(19 * T / (2 * math.pi)) / 19 * k / frames, 2.1 * i, 3)
        for p, q, c in em: u = (p + 2 * k / frames) % 1; f.put((np.abs(f.x - cx - L * 1.35 * u) < 0.6) & (np.abs(f.y - cy - q * w * (0.5 + u)) < 0.6), EMBER[c] if u < 0.6 else EMBER[0])
        for dx, dy, R, turns, sd in bits: lump(f, cx + dx, cy + dy, R, 2 * math.pi * turns * k / frames, 1.0, sd)
        fr.append(f)
    save(OUT, name, fr, 60.0, (cx, cy))


def coal_lump() -> None: flying("coal_lump", 66, 34, 14.0, [(0, 0, 5.6, 1, 12)], 24, 6.0, 20, 1)
def coal_bit() -> None: flying("coal_bit", 52, 26, 10.0, [(0, 0, 3.9, -1, 7)], 18, 4.2, 18, 2)


def coal_spit() -> None:
    r = np.random.default_rng(11); W, H, cx, cy = 62, 44, 44.0, 22.0; so = puff(r, 13, (cx, cy), (-3, 2), (-3, 3), (-30, 4), (-13, 5), (2.4, 5.2), (0, 0.05), (0.24, 0.42)); sp = [(r.uniform(140, 220), r.uniform(70, 190), r.uniform(3, 7), r.uniform(0.08, 0.2)) for _ in range(12)]; fr = []
    for k in range(27):
        f, t = Frame(W, H), k / 60; dust(f, so, t, GR[:H, :W])
        if t < 0.1:
            for i, a in enumerate((168, 184, 200)): lick(f, cx, cy, math.radians(a), (17, 24, 14)[i] * math.sin(math.pi * min(1, (t + 0.03) / 0.13)), (2.4, 3.6, 2.2)[i], t, i, 4)
        for a, v, L, life in sp:
            if t < life: q = 1 - t / life; d = 3 + v * t; x, y = cx + d * math.cos(math.radians(a)), cy - d * math.sin(math.radians(a)) + 150 * t * t; f.line(x, y, x - L * q * math.cos(math.radians(a)), y + L * q * math.sin(math.radians(a)), 1.0, 0.6, EMBER[2] if q > 0.5 else EMBER[1])
        fr.append(f)
    save(OUT, "coal_spit", fr, 60.0, (cx, cy))


def coal_break() -> None:
    r = np.random.default_rng(19); W, H, cx, cy = 96, 84, 44.0, 40.0; gy = cy + 38; so = puff(r, 20, (cx, cy), (-5, 5), (-5, 5), (-20, 26), (-24, 8), (3.5, 7.5), (0.01, 0.08), (0.34, 0.62))
    co = Coals(r, 9, (cx, cy), (4, 4), (-20, 200), (45, 135), (1.9, 3.4), 520, gy, (0.6, 0.85), cool=0.6); sm = Coals(r, 24, (cx, cy), (4, 4), (-60, 240), (50, 190), (0.5, 1.4), 520, gy, (0.3, 0.7), cool=0.45); li = [(r.uniform(0, 2 * math.pi), r.uniform(9, 19), r.uniform(1.8, 3.4), r.uniform(0, 0.03), r.uniform(0.11, 0.2)) for _ in range(11)]; fr = []
    for k in range(52):
        f, t = Frame(W, H), k / 60; dust(f, so, t, GR[:H, :W], 0.04)
        for i, (a, L, w, t0, life) in enumerate(li):
            u = (t - t0 + 0.02) / life
            if 0 < u < 1: d = 2 + 13 * u; lick(f, cx + d * math.cos(a), cy - d * math.sin(a), a + 0.5 * math.sin(a * 3) + 0.35 * u, L * math.sin(math.pi * u ** 0.6), w * (1 - 0.6 * u), t, i, 4 if u < 0.35 else 3 if u < 0.6 else 2)
        if t < 0.1:                                                                                            # the coal itself flies into halves, its red inside showing
            for sg, sd in ((1, 12), (-1, 13)): lump(f, cx + sg * (2 + 60 * t), cy - sg * 30 * t, 4.6 - 14 * t, sg * 8 * t, 1.0, sd)
        sm.draw(f, t); co.draw(f, t); fr.append(f)
    save(OUT, "coal_break", fr, 60.0, (cx, cy))


def coal_heap() -> None:
    r = np.random.default_rng(29); W, H, cx, cy = 150, 112, 72.0, 62.0; gy = cy + 38; so = puff(r, 34, (cx, cy), (-8, 8), (-10, 8), (-42, 44), (-40, 14), (4.5, 10.5), (0.01, 0.1), (0.42, 0.85)); low = puff(r, 18, (cx, gy - 1), (-26, 26), (-1, 1), (-34, 34), (-12, -2), (3.5, 7), (0.06, 0.16), (0.4, 0.75))
    co = Coals(r, 26, (cx, cy), (9, 9), (-30, 210), (40, 165), (2.2, 4.6), 560, gy, (0.85, 1.12), cool=0.85); sm = Coals(r, 46, (cx, cy), (9, 9), (-70, 250), (60, 240), (0.5, 1.6), 560, gy, (0.35, 0.95), cool=0.6); li = [(r.uniform(0, 2 * math.pi), r.uniform(15, 32), r.uniform(2.8, 5.0), r.uniform(0, 0.05), r.uniform(0.14, 0.27)) for _ in range(17)]; foot = [(cx + x, r.uniform(7, 15), r.uniform(1.8, 3.2), r.uniform(0.2, 0.3), r.uniform(0.3, 0.55)) for x in np.linspace(-30, 30, 11)]; fr = []
    for k in range(70):
        f, t = Frame(W, H), k / 60; dust(f, so, t, GR[:H, :W], 0.03); co.draw(f, t, False)
        for i, (x, L, w, t0, life) in enumerate(foot):
            u = (t - t0) / life
            if 0 < u < 1: lick(f, x, gy - 1, math.pi / 2 + 0.2 * math.sin(i), L * math.sin(math.pi * u) ** 0.7, w * (1 - 0.4 * u), t, i, 4 if u < 0.4 else 3 if u < 0.7 else 2)
        for i, (a, L, w, t0, life) in enumerate(li):
            u = (t - t0 + 0.02) / life
            if 0 < u < 1: d = 3 + 22 * u; lick(f, cx + d * math.cos(a), cy - d * math.sin(a) * 0.85, a + 0.5 * math.sin(a * 3) + 0.35 * u, L * math.sin(math.pi * u ** 0.6), w * (1 - 0.6 * u), t, i, 4 if u < 0.35 else 3 if u < 0.6 else 2)
        if t < 0.12:
            for i, (dx, dy, R) in enumerate(((0, 0, 7), (-9, -4, 5), (8, 6, 5), (6, -9, 4.4), (-7, 8, 4.4))): lump(f, cx + dx * (1 + 9 * t), cy + dy * (1 + 9 * t), R * (1 - 3 * t), 5 * t * (1 if i % 2 else -1), 1.0, 5 + i)
        sm.draw(f, t); co.draw(f, t, True); dust(f, low, t, GR[:H, :W], 0.06); fr.append(f)
    save(OUT, "coal_heap", fr, 60.0, (cx, cy))


CELLS = np.array([(-.62, -.52), (-.05, -.74), (.52, -.60), (.86, -.12), (.40, -.10), (-.18, -.20), (-.86, .02), (-.44, .30), (.12, .36), (.62, .42), (.22, .86), (-.40, .80), (-.80, .52), (.02, -.02)])      # the plates, uneven on purpose: never a net
WARP = [lattice(np.random.default_rng(q), 96, 96, 11.0) - 0.5 for q in (61, 67)]; LUMPY = np.random.default_rng(71).uniform(-1, 1, 5)


def sun(f: Frame, cx: float, cy: float, R: float, k: float, heat: float, lost: tuple = (), fire: float = 1.0, turn: float = 0.0, apart: float = 0.0, lean: float = 0.0) -> None:
    """The sun of coal: one black mass of plates, fire in the seams between them, a thin torn rim of flame. `k` 0..1 is the loop, `lost` the plates that have been thrown, `apart` drives the rest from one another, `lean` blows the rim to the right."""
    if fire > 0:
        for i in range(19):                                                                                    # the rim: uneven tongues, long ones few
            a = 2 * math.pi * i / 19 + 0.5 * math.sin(i * 2.4); L = R * (0.24 + 0.42 * abs(math.sin(i * 1.7)) ** 2 + 0.16 * math.sin(2 * math.pi * (k + i * 0.37)) + 0.1 * math.sin(4 * math.pi * k + i)) * fire
            c, s = math.cos(a), math.sin(a); L *= 1 + 1.6 * lean * max(0.0, c); q = a * (1 - 0.6 * lean) if c > 0 else a; lick(f, cx + 0.8 * R * c, cy - 0.8 * R * s, q + 0.3 * math.sin(i), L + 3.5, R * 0.17 + 0.8, 2 * math.pi * k / 19, i * 1.3, 3)
    c, s = math.cos(turn), math.sin(turn); U, V = ((f.x - cx) * c + (f.y - cy) * s) / R, (-(f.x - cx) * s + (f.y - cy) * c) / R; iu, iv = np.clip(U * 28 + 48, 0, 95).astype(int), np.clip(V * 28 + 48, 0, 95).astype(int); WU, WV = U + 0.62 * WARP[0][iv, iu], V + 0.62 * WARP[1][iv, iu]
    P = CELLS * (1 + apart); D = np.hypot(WU[..., None] - P[:, 0], WV[..., None] - P[:, 1]); o = np.argsort(D, -1); n0, n1 = o[..., 0], o[..., 1]; d0, d1 = np.take_along_axis(D, o[..., :1], -1)[..., 0], np.take_along_axis(D, o[..., 1:2], -1)[..., 0]; gap = (d1 - d0) * R
    th = np.arctan2(V, U); edge = np.hypot(U, V) / (1 + 0.075 * sum(LUMPY[q] * np.cos((q + 2) * th + 1.7 * q) for q in range(5))); body = edge < 1.0 + apart; on = body & ~np.isin(n0, lost); on &= ~((apart > 0) & (gap < 11 * apart))
    halo = np.zeros_like(on)
    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)): halo |= np.roll(on, (dy, dx), (0, 1))
    raw = body & ~on & (edge < 0.86); G = GR[: U.shape[0], : U.shape[1]]; f.put(raw, EMBER[0]); f.put(raw & (G > 0.42), EMBER[1]); f.put(raw & (G > 0.6) & (heat > 0.5), EMBER[2])      # where a plate is gone it burns inside
    f.put(halo & ~on & ~raw, INK); f.put(on, BLACK); tone = -((P[n0, 0] * c - P[n0, 1] * s) * 0.6 + (P[n0, 0] * s + P[n0, 1] * c) * 0.8) + 0.3 * np.sin(n0 * 5.0) - 0.35 * (edge ** 3)
    f.put(on & (tone > 0.28) & (G > 0.3), GREY); f.put(on & (tone > 0.28) & (gap > 1.0) & (gap < 2.2) & (G > 0.5), EDGE); f.put(on & (gap < 0.9), INK)
    lit = (((n0 * n1 * 7 + n0 + n1) % 10) < (5 if heat < 0.7 else 7 if heat < 1.0 else 10)) & (heat > 0.12); w = (0.55 + 0.75 * heat) * (1.15 + 0.5 * np.sin(6 * U + 2 * math.pi * k) + 0.35 * np.sin(9 * V)); f.put(on & lit & (gap < w * 1.35), EMBER[0]); f.put(on & lit & (gap < w * 0.85), EMBER[1]); f.put(on & lit & (gap < w * 0.42) & (heat > 0.5), EMBER[2]); f.put(on & lit & (gap < w * 0.2) & (heat > 1.0), EMBER[3])
    if fire > 0.4: f.put(on & (edge > 0.95) & (np.sin(5 * th + 2 * math.pi * k) + np.sin(3 * th + 1) > -0.3), EMBER[1]); f.put(on & (edge > 0.975) & (np.sin(4 * th - 2 * math.pi * k) + np.sin(3 * th + 1) > 0.5), EMBER[2])      # the rim of an eclipse


SW, SH, SX, SY, SR = 92, 88, 46.0, 46.0, 17.0
FIRST, SECOND = (6, 12), (6, 12, 1, 9)                                                                    # the plates it has thrown after the first and the second blow


def smooth(x: float) -> float: x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def motes(f: Frame, r_: list, k: float, R: float, amt: float = 1.0) -> None:
    for a, d, z, n, p in r_:
        q = a + 2 * math.pi * n * k; R1 = R * d + 1.5 * math.sin(2 * math.pi * (k + p)); z1 = z * smooth(amt * 1.6 - 0.6 * p)
        if z1 > 0.3: lump(f, SX + R1 * math.cos(q), SY + 0.62 * R1 * math.sin(q), z1, q, 0.8, 3 + int(p * 40))


def orbit(seed): r = np.random.default_rng(seed); return [(r.uniform(0, 2 * math.pi), r.uniform(1.6, 2.3), r.uniform(0.6, 1.9), 1, r.uniform(0, 1)) for _ in range(9)]


def burn(f: Frame, q: float, R: float, lost: tuple, heat: float, seed: int, amt: float = 1.0) -> None:
    """The sun as it hangs, at the point q of its loop; `amt` 0..1 lets the fire, the soot and the crumbs round it grow in."""
    o = orbit(seed); r = np.random.default_rng(seed + 1)
    for _ in range(8):
        x, p, z = r.uniform(-12, 12), r.uniform(0, 1), r.uniform(2.5, 4.5); u = (p + q) % 1; Q = z * (0.6 + u) * (1 - 0.4 * u) * amt
        if Q > 0.5: f.put(((f.x - SX - x - 3 * u) ** 2 + (f.y - SY + R + 18 * u) ** 2 < Q * Q) & (GR[:SH, :SW] > 0.1 + 0.85 * u), SOOT[1])
    motes(f, o[:5], q, R, amt); sun(f, SX, SY, R + 0.35 * math.sin(2 * math.pi * q), q, heat + 0.1 * math.sin(2 * math.pi * q), lost, fire=amt); motes(f, o[5:], q, R, amt)


def sun_gather() -> None:
    """40 frames. Crumbs and soot come out of the air far off, small, and are wound in, slowly, then faster, one after another; the mass grows by what reaches it; the fire comes up in its seams, then round
    it. The last frame runs into the first of sun_coal."""
    r = np.random.default_rng(37); N = 46; fr = []
    co = [(r.uniform(0, 2 * math.pi), r.uniform(27, 43), r.uniform(1.1, 4.2) * (1 - 0.35 * i / N), 0.30 * i / N, r.uniform(0.27, 0.33), int(r.integers(1, 90)), r.uniform(1.9, 2.7)) for i in range(N)]; so = [(r.uniform(0, 2 * math.pi), r.uniform(28, 44), r.uniform(3, 6), 0.28 * i / 34, r.uniform(0.28, 0.36), r.uniform(1.6, 2.4)) for i in range(34)]
    def way(a, d, u, w): R = d * (1 - u ** 2.1); q = a + w * u ** 1.5; return SX + R * math.cos(q), SY + 0.86 * R * math.sin(q)
    for k in range(40):
        f, t = Frame(SW, SH), k / 60; g = smooth((t - 0.13) / 0.46); q = ((k - 40) / 24) % 1.0; amt = smooth((t - 0.44) / 0.23); heat = 0.62 * smooth((t - 0.3) / 0.32)
        for a, d, z, t0, L, w in so:
            u = (t - t0) / L
            if 0 < u < 1: x, y = way(a, d, u, w); Q = z * smooth(u / 0.3) * (1 - 0.45 * u); f.put(((f.x - x) ** 2 + (f.y - y) ** 2 < Q * Q) & (GR[:SH, :SW] > 0.22 + 0.25 * (1 - u)), SOOT[1] if u > 0.35 else SOOT[2])
        near = [c for c in co if 0 < (t - c[3]) / c[4] < 1]
        def coalbits(front):
            for i, (a, d, z, t0, L, sd, w) in enumerate(near):
                if (i % 2 == 0) == front: u = (t - t0) / L; x, y = way(a, d, u, w); z1 = z * smooth(u / 0.35); lump(f, x, y, z1, a + 5 * u, 0.25 + 0.6 * u, sd) if z1 > 0.4 else None
        coalbits(False)
        if g > 0.02: burn(f, q, SR * (0.16 + 0.84 * g), (), heat, 41, amt)
        coalbits(True); fr.append(f)
    save(OUT, "sun_gather", fr, 60.0, (SX, SY))


def burning(name: str, R: float, lost: tuple, heat: float, seed: int) -> None:
    fr = []
    for k in range(24): f = Frame(SW, SH); burn(f, k / 24, R, lost, heat, seed); fr.append(f)
    save(OUT, name, fr, 60.0, (SX, SY))


def sun_coal() -> None: burning("sun_coal", SR, (), 0.62, 41)
def sun_worn() -> None: burning("sun_worn", SR * 0.96, FIRST, 0.74, 41)


def sun_split() -> None:
    """The last of it: the seams run white, the plates are driven apart; at frame 9 it falls (sun_drop takes over), only soot stays."""
    r = np.random.default_rng(47); so = puff(r, 26, (SX, SY), (-13, 13), (-13, 13), (-12, 26), (-20, 6), (3.5, 7.5), (0.12, 0.18), (0.26, 0.5)); cr = Coals(r, 14, (SX, SY), (11, 11), (0, 360), (30, 90), (0.8, 2.2), 380, SY + 200, (0.3, 0.5), t0=0.08, cool=0.7); fr = []
    for k in range(40):
        f, t = Frame(SW, SH), k / 60; u = min(1.0, t / 0.15)
        if k < 9: sun(f, SX + (1.3 if k % 2 else -1.3) * u, SY - 2.5 * u, SR * 0.9, k / 24, 0.8 + 0.7 * u, SECOND, 1 + 0.5 * u, apart=0.10 * u ** 1.5)
        dust(f, so, t, GR[:SH, :SW], 0.05); cr.draw(f, t); fr.append(f)
    save(OUT, "sun_split", fr, 60.0, (SX, SY))


def sun_drop() -> None:
    """The mass on its way down, to the left; its fire is torn back."""
    W, H, cx, cy = 116, 66, 28.0, 33.0; r = np.random.default_rng(53); back = [(r.uniform(0, 1), r.uniform(-1, 1), r.uniform(0.5, 1.0)) for _ in range(34)]; bit = [(r.uniform(0, 1), r.uniform(-1.1, 1.1), r.uniform(0.8, 2.6), int(r.integers(1, 90))) for _ in range(13)]; fr = []
    for k in range(18):
        f, q = Frame(W, H), k / 18
        for p, v, z in back: u = (p + q) % 1; R = 9 * z * (0.6 + 0.5 * u) * (1 - 0.6 * u); f.put(((f.x - cx - 18 - 58 * u) ** 2 + ((f.y - cy - v * 13 * (0.6 + 0.4 * u)) / 0.8) ** 2 < R * R) & (GR[:H, :W] > 0.12 + 0.8 * u), SOOT[1] if u < 0.5 else SOOT[2])
        for i, (dy, L, w) in enumerate(((-9, 44, 5.0), (9, 40, 5.0), (0, 60, 8.0))): lick(f, cx + 6, cy + dy, 0.0, L * (1 + 0.1 * math.sin(4 * math.pi * q + i)), w, 2 * math.pi * q / 19, 2.1 * i, 4)
        sun(f, cx, cy, SR * 0.92, q, 1.35, SECOND, 0.75, turn=2 * math.pi * q, apart=0.07, lean=1.0)
        for p, v, z, sd in bit: u = (p + q) % 1; lump(f, cx + 10 + 56 * u, cy + v * 15 * (0.7 + 0.3 * u), z, 12 * q, 1 - 0.6 * u, sd)
        fr.append(f)
    save(OUT, "sun_drop", fr, 60.0, (cx, cy))


for fn in (coal_spit, coal_lump, coal_bit, coal_break, coal_heap, sun_gather, sun_coal, sun_worn, sun_split, sun_drop):
    if not ONLY or fn.__name__ in ONLY: fn()
