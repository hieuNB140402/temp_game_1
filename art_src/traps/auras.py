"""The auras of a Survival enemy's affixes (AffixFx), on the hero's pixel (1 cell = 4.96 pt), hard edges, flat tones. The pivot is his feet; hex_crown and hex_hit: their middle.
  <venv python> -I art_src/traps/auras.py assets/sprites/vfx/auras [preview dir]   then   pack.py
Loops (48 frames, 30 fps), a _back sheet behind him and a _front one before him: fury, guard, swift, regen, regen_spent; hex_crown over his head (a demon face, blood, energy running out, circling: what the hex does; 160 frames, 20 fps).
Once each: guard_soak, guard_break, regen_mend, hex_hit (on the hero)."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import traps as T  # noqa: E402
from fxkit import Frame, save  # noqa: E402

W, H, CX, FY, N, LOOP = 100, 122, 50, 110, 48, 30.0
INK, rect, ease, FIRE = T.INK, T.rect, T.ease, T.FIRE
ICE = [(24, 38, 92), (46, 84, 176), (98, 156, 240), (176, 218, 255), (244, 252, 255)]
SAP = [(16, 44, 34), (24, 92, 58), (56, 164, 88), (142, 232, 128), (232, 255, 196)]
BARK_D, BARK, BARK_L = (22, 26, 24), (44, 56, 44), (84, 104, 70)
DEAD_D, DEAD, DEAD_L = (26, 24, 24), (56, 48, 42), (96, 84, 68)
VIO = [(38, 14, 62), (92, 32, 140), (158, 72, 224), (214, 150, 255), (250, 236, 255)]
BOLT = [(104, 78, 28), (212, 172, 60), (250, 232, 144), (255, 255, 238)]
tau = 2 * math.pi


class Loop:
    """Noise that comes back to itself after one loop: scrolls a whole number of cells."""
    def __init__(self, seed): self.n = T.Noise(seed, 8)

    def at(self, x, y, ph, turns): return self.n.at(x, y - 8.0 * turns * ph)


L1, L2, L3 = Loop(3), Loop(9), Loop(21)


def flame(f, ph, x0, y0, h, w, seed, pal=FIRE, lean=0.0, levels=(0.10, 0.30, 0.54, 0.84, 1.16)):
    y = y0 - f.y; u = y / h; ok = (y > -2) & (u < 1.0)
    wob = 7.0 * (L1.at(np.full_like(f.x, 3.3 + seed), y * 0.05, ph, 1) - 0.5) * np.clip(u * 2, 0, 1) + lean * np.clip(u, 0, 1) ** 1.3 * h
    d = np.abs(f.x - x0 - wob) / w; prof = 0.85 + 0.35 * np.sin(np.clip(u, 0, 1) ** 0.7 * math.pi) - 0.3 * u
    n = L2.at(f.x * 0.2 + seed, y * 0.09, ph, 1); m = L3.at(f.x * 0.4 + seed * 2, y * 0.16, ph, 2)
    q = (prof - d) * 1.4 + (n - 0.5) * 1.1 + (m - 0.5) * 0.6 - np.clip(u - 0.35, 0, 1) ** 1.2 * 2.0 - np.clip(-y, 0, 2) * 0.5
    for lv, col in zip(levels, pal): f.put(ok & (q > lv), col)


def motes(f, ph, seed, n, x, y0, rise, pal, size=2):
    r = np.random.default_rng(seed)
    for k in range(n):
        a, p, w, v = r.uniform(-x, x), r.uniform(0, 1), r.uniform(0, tau), r.uniform(0.7, 1.2); u = (ph + p) % 1.0
        px, py = math.floor(CX + a + 2.5 * math.sin(w + u * tau)), math.floor(y0 - rise * v * u); s = size if u < 0.6 else 1
        if u < 0.92: rect(f, px, py, px + s + 0.1, py + s + 0.1, pal[4 if u < 0.2 else 3 if u < 0.55 else 2 if u < 0.8 else 1])


# ---- Furious: a mane of fire off his back and shoulders
def mane(f, ph):
    """One sheet of fire: it stands on the line of his back and shoulders and tears only at its tips."""
    x = f.x - CX - 2; one = np.ones_like(x); y = FY - f.y; q = np.clip(np.abs(x) / 25.0, 0, 1); base = 30 + 26 * np.sqrt(1 - q ** 2); up = y - base
    sway = (L1.at(one * 2.7, y * 0.05, ph, 1) - 0.5) * 9.0 * np.clip(up / 26.0, 0, 1) + 0.16 * np.sign(x) * np.clip(up, 0, 60) * q; c = x - sway
    a = L2.at(c * 0.15 + 5, y * 0.018, ph, 1); b = L3.at(c * 0.33 + 9, y * 0.075, ph, 2)
    top = (41 * (1 - 0.62 * np.clip(np.abs(c) / 25.0, 0, 1) ** 1.6)) * np.clip(0.42 + 1.25 * (a - 0.2) + 0.55 * (b - 0.5), 0.2, 1.25)
    k = up / top; heat = 1 - k + 0.42 * (b - 0.5); foot = np.clip((-up - 7 - 12 * a) / 7.0, 0, 9)                       # below the line it thins out behind his body
    heat = np.where(up < 0, 0.95 + 0.5 * (b - 0.5), heat) - foot; ok = (np.abs(c) < 25.5)
    for lv, col in zip((0.06, 0.2, 0.4, 0.62, 0.86), FIRE): f.put(ok & (heat > lv + 0.12 * q), col)
    motes(f, ph, 23, 7, 16, FY - 74, 40, FIRE, 2)


def fury(out):
    b, g = [], []
    for i in range(N):
        ph = i / N; f = Frame(W, H); mane(f, ph); b.append(f); g_ = Frame(W, H); motes(g_, ph, 5, 13, 22, FY - 34, 62, FIRE); g.append(g_)
    save(out, "fury_back", b, LOOP, (CX, FY), True); save(out, "fury_front", g, LOOP, (CX, FY), True)


# ---- Guarded: crystal plates that circle him
def crystal(f, x, y, h, w, turn, flash=0.0, seed=0):
    """A cut crystal: a table in the middle, bevels to its left and right, crown and foot facets, white ridges, a fissure inside, a sheen. turn (-1..1) shows more of one side."""
    if h < 2 or w < 0.6: return
    dx, dy = f.x - x, f.y - y; v = dy / (h / 2); up, dn = -0.52 - 0.06 * (seed % 2), 0.42 + 0.08 * (seed % 3)
    half = w * np.where(v < up, (1 + v) / (1 + up), np.where(v > dn, (1 - v) / (1 - dn) * 0.9, 1 - 0.1 * (v - up) / (dn - up))); out = (np.abs(dx) < half + 1.0) & (np.abs(v) < 1 + 2.4 / h); f.put(out, INK)
    m = (np.abs(dx) < half) & (np.abs(v) < 1); u = dx / np.maximum(half, 0.01); lft, rgt = -0.42 + 0.38 * turn, 0.42 + 0.38 * turn; L = 1 if flash > 0.5 else 0; at = lambda n: ICE[min(4, n + L)]
    crown, foot = v < up, v > dn; mid = ~crown & ~foot
    f.put(m & mid, at(2)); f.put(m & mid & (u < lft), at(3)); f.put(m & mid & (u > rgt), at(1)); f.put(m & crown, at(2)); f.put(m & crown & (u < turn * 0.4), at(3)); f.put(m & crown & (u > 0.5 + 0.3 * turn), at(1))
    f.put(m & foot, at(1)); f.put(m & foot & (u < turn * 0.4 - 0.1), at(2)); f.put(m & foot & (u > 0.35 + 0.3 * turn), at(0))
    table = m & mid & (u >= lft) & (u <= rgt); s = v * 0.9 + u * 0.55
    f.put(table & (s > 0.28), at(1)); f.put(table & (np.abs(s + 0.34) < 0.13), at(3)); f.put(table & (np.abs(s + 0.08) < 0.045), at(3))                    # deep below, two bands of sheen above
    if w > 3.4: f.put(table & (np.abs(u - 0.1 * np.sin(v * 9 + seed) - 0.12) < 0.75 / w) & (v > -0.2) & (v < 0.3), ICE[0])                                   # the fissure
    px = 0.62 / w
    f.put(m & mid & (np.abs(u - lft) < px), ICE[4]); f.put(m & mid & (np.abs(u - rgt) < px * 0.9), at(3)); f.put(m & (np.abs(v - up) < 1.2 / h) & (u < rgt), ICE[4]); f.put(m & (np.abs(v - dn) < 1.1 / h) & (u > lft), at(0))
    f.put(m & (dx < -half + 1.0) & (v < 0.2), ICE[4]); f.put(m & crown & (np.abs(u - turn * 0.4) < px * 1.2), ICE[4])
    if w > 3.4: gx, gy = x + (lft - 0.05) * w * 0.9, y + up * h / 2; f.cross(gx, gy, 1.9, ICE[4])


def chips(f, x, y, h, ph, k, front):
    """Two splinters hang over and under each plate, turning with it."""
    for s, d in ((-1, 0.0), (1, 0.5)):
        q = (ph + d + k * 0.25) * tau; crystal(f, x + 1.6 * math.cos(q), y + s * (h / 2 + 4.0 + 0.8 * math.sin(q)), 6.0 if front else 5.0, 1.7, math.cos(q) * 0.6)


def plates(ph): return [((ph + k) / 4 * tau) for k in range(4)]


def guard(out):
    b, g = [], []
    for i in range(N):
        ph = i / N; s = (Frame(W, H), Frame(W, H))
        for k, a in enumerate(plates(ph)):
            z = math.sin(a); x = CX + 28 * math.cos(a); y = FY - 37 + 7 * z + 1.2 * math.sin(ph * tau + k * 0)
            big, wide = 29 + 3 * z, 4.6 + 1.8 * abs(z); g_ = s[1 if z > 0 else 0]; crystal(g_, x, y, big, wide, -math.cos(a) * 0.8, 1.0 if (ph + 0.13) % 1 < 0.06 and k == 0 else 0.0, 1); chips(g_, x, y, big, ph, 0, z > 0)
        b.append(s[0]); g.append(s[1])
    save(out, "guard_back", b, LOOP, (CX, FY), True); save(out, "guard_front", g, LOOP, (CX, FY), True)
    fr = []                                                                       # a blow soaked: a wall of crystal stands before him for a moment
    cells = [(-23, -56, 24, 5.6), (-31, -36, 33, 7.4), (-24, -15, 25, 5.8), (-13, -68, 16, 4.0), (-13, -4, 16, 4.0)]
    for i in range(26):
        f = Frame(W, H); t = i / 60.0
        for k, (x, y, h, w) in enumerate(cells):
            q = i - (0, 0, 0, 1, 1)[k]
            if q < 0: continue
            s = (0.5, 1.15, 1.05)[q] if q < 3 else 1.0; go = max(0.0, (t - 0.2 - 0.02 * k) / 0.16)
            if go < 1: crystal(f, CX + x + (2 if i in (2, 3) else 0), FY + y, h * s * (1 - 0.8 * go), w * s * (1 - go), -0.35, 1.0 if i < 6 else 0.0, k)
        if 0 < i < 8:
            for a, L in ((180, 20), (150, 14), (210, 14), (120, 9), (240, 9)): q = math.radians(a); g0 = 1 - i / 9; f.line(CX - 36, FY - 36, CX - 36 + L * g0 * math.cos(q), FY - 36 + L * g0 * math.sin(q), 2.6 * g0, 0.7, ICE[4])
        fr.append(f)
    save(out, "guard_soak", fr, 60.0, (CX, FY))
    r = np.random.default_rng(8); fr = []; bits = []                               # the guard broken: every plate bursts into splinters
    for a in plates(0.3):
        x, y = 27 * math.cos(a), -36 + 7 * math.sin(a)
        for _ in range(14): bits.append((x + r.uniform(-3, 3), y + r.uniform(-10, 10), x * r.uniform(1.0, 3.4) + r.uniform(-30, 30), r.uniform(-150, 10), r.uniform(3, 9), r.uniform(0, tau), r.uniform(-12, 12), r.uniform(0.3, 0.68)))
    for i in range(44):
        f = Frame(W, H); t = i / 60.0
        if i < 4:
            for a in plates(0.3): crystal(f, CX + 27 * math.cos(a), FY - 36 + 7 * math.sin(a), 31 + i, 6.0 + i * 0.6, 0.0, 1.0)
        if i < 9:
            for k in range(10): q = k / 10 * tau + 0.2; g0 = 1 - i / 9; R = 12 + 30 * ease(i / 9); f.line(CX + R * math.cos(q), FY - 36 + R * math.sin(q), CX + (R + 13 * g0) * math.cos(q), FY - 36 + (R + 13 * g0) * math.sin(q), 2.4 * g0, 0.7, ICE[4 if i < 5 else 3])
        for x, y, vx, vy, s, a, w, life in bits:
            if i >= 3 and t < life:
                q = t - 0.05; px, py = CX + x + vx * q, FY + y + vy * q + 330 * q * q; s2 = s * (1 - 0.5 * t / life); an = a + w * q; dx, dy = math.cos(an) * s2 / 2, math.sin(an) * s2 / 2
                f.line(px - dx, py - dy, px + dx, py + dy, 3.4, 1.8, INK); f.line(px - dx, py - dy, px + dx, py + dy, 2.0, 0.8, ICE[2 if t > life * 0.6 else 3]); f.line(px - dx, py - dy, px, py, 0.9, 0.7, ICE[4])
        fr.append(f)
    save(out, "guard_break", fr, 60.0, (CX, FY))


# ---- Regenerating: a thorned briar that grows round his legs, sap running up it
def briar(f, pts, grown, ph, w0, dead=False, glow=0.0, seed=0):
    D, M, Lt = (DEAD_D, DEAD, DEAD_L) if dead else (BARK_D, BARK, BARK_L); n = len(pts) - 1; top = n * grown; seg = []
    for i in range(n):
        if i >= top: break
        k = min(1.0, top - i); (x0, y0), (x1, y1) = pts[i], pts[i + 1]; seg.append((x0, y0, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, w0 * (1 - 0.72 * i / n), i))
    for a in seg: f.line(*a[:4], a[4] + 2, a[4] + 1.8, INK); f.disc(a[2], a[3], a[4] / 2 + 0.9, INK)
    for x0, y0, x1, y1, w, i in seg:                                              # thorns, on both sides by turns
        if i % 2: continue
        dx, dy = x1 - x0, y1 - y0; L = max(0.1, math.hypot(dx, dy)); s = 1 if (i // 2 + seed) % 2 else -1; mx, my = (x0 + x1) / 2, (y0 + y1) / 2; tx, ty = mx - s * dy / L * (w / 2 + 3.8) + dx / L * 1.5, my + s * dx / L * (w / 2 + 3.8) + dy / L * 1.5
        f.line(mx, my, tx, ty, 3.6, 1.8, INK); f.line(mx, my, tx, ty, 2.0, 0.8, Lt)
    for x0, y0, x1, y1, w, i in seg: f.line(x0, y0, x1, y1, w, w * 0.92, M); f.disc(x1, y1, w / 2, M); f.line(x0 + w * 0.22, y0, x1 + w * 0.22, y1, w * 0.4, w * 0.4, D)
    if dead: return
    for x0, y0, x1, y1, w, i in seg:                                              # the sap: a light that climbs, twice a loop
        q = ((i / n) - 2 * ph + seed * 0.21) % 1.0; lv = 4 if q > 0.9 else 3 if q > 0.78 else 2 if q > 0.6 else 1
        lv = min(4, lv + (1 if glow > 0 else 0)); f.line(x0 - w * 0.12, y0, x1 - w * 0.12, y1, max(0.9, w * 0.42), max(0.9, w * 0.36), SAP[lv])
    if grown > 0.9:                                                               # a bud at the tip
        x, y = pts[-1]; s = 1 + 0.25 * math.sin((ph + seed * 0.3) * tau); f.disc(x, y, 2.6 * s + 1, INK); f.disc(x, y, 2.4 * s, SAP[2]); f.disc(x - 0.5, y - 0.6, 1.3 * s, SAP[4])


def vine(seed, x, y, height, curl, n=13):
    r = np.random.default_rng(seed); p = [(x, y)]
    for i in range(n): u = (i + 1) / n; p.append((x + curl * math.sin(u * 2.7) * 9 + r.uniform(-0.8, 0.8), y - height * u ** 0.9))
    for k in range(4): a = math.radians(-90 + (40 + 55 * k) * (1 if curl < 0 else -1) * -1); q = p[-1]; p.append((q[0] + 2.4 * math.cos(a), q[1] + 2.4 * math.sin(a)))
    return p


B_V = [(1, -20, -3, 34, -0.9), (2, 15, -3, 42, 1.0), (3, 24, -1, 24, 0.8)]
F_V = [(4, -14, 3, 22, 0.9), (5, 4, 4, 17, -1.0), (6, 20, 3, 27, -0.9)]


def regen(out):
    for name, dead in (("regen", False), ("regen_spent", True)):
        for side, vs in (("back", B_V), ("front", F_V)):
            fr = []
            for i in range(1 if dead else N):
                ph = i / N; f = Frame(W, H)
                for s, x, y, h, c in vs: briar(f, [(px + (0 if dead else 0.9 * math.sin(ph * tau + s + q * 0.3) * q / 13), py) for q, (px, py) in enumerate(vine(s, CX + x, FY + y, h * (0.62 if dead else 1), c))], 1.0, ph, 3.6, dead, 0, s)
                if side == "front" and not dead: motes(f, ph, 7, 9, 24, FY - 6, 70, SAP)
                fr.append(f)
            save(out, "%s_%s" % (name, side), fr, LOOP, (CX, FY), True)
    fr = []; r = np.random.default_rng(2); leaves = [(r.uniform(-24, 24), r.uniform(-60, -6), r.uniform(-26, 26), r.uniform(50, 130), r.uniform(0, tau), r.uniform(0.35, 0.75)) for _ in range(26)]
    big = [(11, -24, 2, 62, 1.1), (12, 25, 2, 70, -1.1), (13, -6, 4, 40, -1.2), (14, 12, 4, 48, 1.1)]
    for i in range(50):                                                           # it mends: the briar shoots up round him, its light runs over, leaves fly
        f = Frame(W, H); t = i / 60.0; up = ease(t / 0.16) if t < 0.45 else max(0.0, 1 - ((t - 0.45) / 0.3) ** 1.5)
        for s, x, y, h, c in big:
            if up > 0.02: briar(f, vine(s, CX + x, FY + y, h, c, 16), up, t * 1.7, 4.4, False, 1.0, s)
        for x, y, vx, vy, a, life in leaves:
            q = t - 0.08
            if 0 < q < life: px, py = CX + x + vx * q + 3 * math.sin(a + q * 9), FY + y - vy * q; an = a + 5 * q; lx, ly = 2.2 * math.cos(an), 2.2 * math.sin(an); f.line(px - lx, py - ly, px + lx, py + ly, 2.4, 0.8, SAP[4 if q < 0.12 else 3 if q < life * 0.6 else 2])
        fr.append(f)
    save(out, "regen_mend", fr, 60.0, (CX, FY))


# ---- Hexing: a broken crown of runes over his head
# What the hex does is what the signs show: a skull (the curse), blood (Bleed), a blue energy flame split in two (1 AP lost). A letter is a colour, SKULL is its left half.
TONE = {"k": INK, "w": VIO[4], "l": VIO[3], "m": VIO[2], "d": VIO[1], "h": (62, 22, 96), "e": (255, 74, 70), "E": (255, 214, 160), "D": (112, 10, 28), "r": (196, 26, 44), "R": (244, 84, 90), "P": (255, 200, 190),
        "n": (22, 58, 158), "b": (44, 120, 236), "B": (104, 194, 255), "W": (238, 252, 255)}
SKULL = "..m........|.mh........|.lm........|mlh........|mwm........|mwlh...dddd|hlwlm.dmlll|.hmwlmmllww|..hmlmlwwwl|...hdmlwwlw|....mlwwwlw|....mlwwlml|....lmddlwm|....lkkkddl|....lkeEkkm|....mkkeekd|....dmkkkkl|...dlwmmmlk|...dmlwlmkk|....dmllwkd|.....dmlwlm|.....kwkwkw|.....kwkkkk|.....dkkkkk|.....dmkwkw|......dmllm|.......dmml"
AP = "......nn...|......nn...|.bb..bBn...|....bWn..b.|...nBWbn...|.nnbWBWbn.B|bWnBBWBWn..|.BBWWWWBn..|..bBWWBbb..|..nbBbBB...|..bnnn.....|...bb......"   # the game's own energy swirl (assets/sprites/ui/energy), brought down to 11 cells
FACE = ".m......|mh......|ml......|mwh..ddd|hmlmdlll|.hmlmwww|..dmlwwl|...lwwlw|...lddwl|...lkkdd|...mkEek|...dmkkl|..dlwmlk|...dmlmk|....kwkw|....kkkk|....dwkw|.....dml"   # the same demon, small
BEAD = "..r..|..R..|.rRr.|.PRr.|rPRrr|rRrrD|.rrD."

def picture(f, art, x, y, k=1, half=False, flip=False, eaten=0.0, full=1.0, far=0.0):
    """A small picture k cells a dot, with a dark rim. half: mirrored about its last column; eaten: it falls apart. full: how much of it is still lit, from the bottom. far: darker, for what is behind."""
    rows = art.split("|"); rows = [r + r[-2::-1] for r in rows] if half else [r[::-1] for r in rows] if flip else rows
    w, h = len(rows[0]), len(rows); x0, y0 = math.floor(x - w * k / 2 + 0.5), math.floor(y - h * k / 2 + 0.5); dots = []
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == "." or (c * 7 + r * 13) % 10 < eaten * 11: continue
            dots.append((x0 + c * k, y0 + r * k, TONE[ch] if (h - r) <= h * full + 0.5 else (20, 26, 56) if ch in 'nb' else (44, 56, 98)))
    for a, b, _ in dots: rect(f, a - 1, b - 1, a + k + 1, b + k + 1, INK)
    for a, b, col in dots: rect(f, a, b, a + k, b + k, tuple(int(q * (1 - 0.5 * far)) for q in col))


def hexing(out):
    w, h, n, turns = 76, 66, 160, 5; cx, cy = w / 2, 36; fr = []; r = np.random.default_rng(4)      # one slow round in 8 seconds (20 fps)
    for i in range(n):
        ph = i / n; f = Frame(w, h); put = []
        for k in range(3): a = (k / 3 + ph + 0.25) * tau; z = math.sin(a); put.append((z, k, cx + 23 * math.cos(a), cy + 8 * z))
        for z, k, x, y in sorted(put, key=lambda q: q[0]):
            far = round(max(0.0, -z) * 3) / 3; p = (ph * turns + 0.37 * k) % 1.0; bob = 0.8 * math.sin((ph * turns + k / 3) * tau); pal = VIO if far < 0.35 else [VIO[0], VIO[0], VIO[1], VIO[1], VIO[2]]
            if k == 0: flame(f, p, x, y + 5, 29, 9.0, 1.0, pal, 0.0, (0.2, 0.5, 0.95, 9, 9)); picture(f, FACE, x, y - 1 + bob, 1, True, far=far)
            elif k == 1:
                flame(f, p, x, y + 3, 15, 3.8, 5.0, pal, 0.0, (0.25, 0.6, 9, 9, 9)); u = (ph * turns + 0.3) % 1.0
                if u < 0.6: q = u / 0.6; b = y + 4 + 14 * q * q; rect(f, x - 1.5, b - 1.5, x + 1.5, b + 2.5, INK); rect(f, x - 0.6, b - 1, x + 1.1, b + 1.6, TONE["R" if q < 0.4 else "r"])
                picture(f, BEAD, x, y + bob, far=far)
            else:
                flame(f, p, x, y + 3, 15, 4.6, 3.0, pal, 0.0, (0.25, 0.6, 9, 9, 9)); v = (ph * turns) % 1.0; picture(f, AP, x, y + bob, full=1 - v if v < 0.8 else 0.2 + 4 * (v - 0.8), far=far)
                q = v; a2 = (2 / 3 + ph + 0.25 + q * 0.26) * tau; sx, sy = cx + 23 * math.cos(a2), cy + 8 * math.sin(a2) - 7 * math.sin(q * math.pi) - 2; c = 2 if q < 0.6 else 1     # a spark runs on to the face
                if q < 0.92: rect(f, math.floor(sx) - 1, math.floor(sy) - 1, math.floor(sx) + c + 1, math.floor(sy) + c + 1, INK); rect(f, math.floor(sx), math.floor(sy), math.floor(sx) + c, math.floor(sy) + c, TONE["B"])
        fr.append(f)
    save(out, "hex_crown", fr, 20.0, (cx, cy), True)
    fr = []; w = h = 104; c = 52; barbs = [(k / 10 * tau + tau / 4, (22, 12, 17, 12, 17)[k % 5]) for k in range(10)]
    blood = [(r.uniform(-1, 1), r.uniform(-1, 0.6), r.uniform(20, 75), r.uniform(0.25, 0.5)) for _ in range(16)]; soul = [(r.uniform(-9, 9), r.uniform(-12, 12), r.uniform(0.04, 0.2), r.uniform(-14, 6)) for _ in range(14)]
    for i in range(44):                                                           # the skull bites him: blood out of the bite, the energy torn out of him towards the enemy (right)
        f = Frame(w, h); t = i / 60.0; go = max(0.0, (t - 0.42) / 0.28); s = (2.0, 1.5, 1.1)[i] if i < 3 else 1.0
        for a0, L in barbs:
            a = a0 + 1.5 * t                                                      # the barbs turn round it
            g = ease(i / 5) * max(0.0, 1 - max(0.0, t - 0.16) / 0.26); R = 17 * s
            if g > 0.05: x0, y0 = c + R * math.cos(a), c + R * math.sin(a); x1, y1 = c + (R + L * g) * math.cos(a), c + (R + L * g) * math.sin(a); f.line(x0, y0, x1, y1, 5.0 * g + 1, 1.6, INK); f.line(x0, y0, x1, y1, 3.4 * g, 0.7, VIO[2]); f.line(x0, y0, (x0 + x1) / 2, (y0 + y1) / 2, 1.6 * g, 0.7, VIO[4])
        if go < 0.9: picture(f, SKULL, c, c - 2 + (0 if i > 3 else (-5, -1, 1, 0)[i]) - 5 * go, 2 if i < 3 else 1, True, eaten=go); f.cross(c - 5, c + 0.5, 2.4 if 4 < i < 14 else 0, TONE['E']); f.cross(c + 5, c + 0.5, 2.4 if 4 < i < 14 else 0, TONE['E'])
        for dx, dy, v, life in blood:
            q = t - 0.05
            if 0 < q < life: x, y = c + dx * (10 + v * q), c + 6 + dy * v * q + 210 * q * q; z = 3 if q < life * 0.5 else 2; rect(f, x - 1, y - 1, x + z + 1, y + z + 1, INK); rect(f, x, y, x + z, y + z, TONE["r"]); rect(f, x, y, x + 1, y + 1, TONE["R"])
        for x, y, born, bow in soul:
            q = (t - 0.1 - born) / 0.36
            if 0 < q < 1:
                at = lambda u: (c + x + 46 * u * u, c + y * (1 - u) + bow * math.sin(u * math.pi) - 14 * u); (a, b), (d, e) = at(q), at(max(0.0, q - 0.16)); f.line(d, e, a, b, 1.6, 4.2, INK); f.line(d, e, a, b, 0.7, 2.6, TONE["b"]); f.line((a + d) / 2, (b + e) / 2, a, b, 0.7, 1.5, TONE["W"])
        fr.append(f)
    save(out, "hex_hit", fr, 60.0, (52, 52))


# ---- Swift: lightning that leaps off his back, the wind cut open behind him
def bolt(f, seed, x0, y0, ang, length, lv, w=1.6):
    r = np.random.default_rng(seed); p = [(x0, y0)]; n = max(3, round(length / 5.5)); z = r.choice((-1, 1))
    for k in range(n): a = math.radians(ang + z * (1 if k % 2 else -1) * r.uniform(30, 52)); L = r.uniform(4.5, 8.0); p.append((p[-1][0] + L * math.cos(a), p[-1][1] + L * math.sin(a)))
    side = [p[n // 2]]
    for k in (1, -1): a = math.radians(ang + z * 60 + k * 34); side.append((side[-1][0] + 4.5 * math.cos(a), side[-1][1] + 4.5 * math.sin(a)))
    for q, ww in ((p, w), (side, w * 0.6)):
        for col, g in ((BOLT[0], 1.5), (BOLT[1 if lv > 2 else 0], 0.7), (BOLT[lv], 0.0)):
            for i, (s, e) in enumerate(zip(q, q[1:])): k = 1 - 0.75 * i / len(q); f.line(*s, *e, max(0.8, ww * k) + g * k, max(0.8, ww * k * 0.8) + g * k, col)


def swift(out):
    r = np.random.default_rng(17); b, g = [], []
    back = [(k * 3 % N + k % 2, r.uniform(8, 20), -r.uniform(8, 64), r.uniform(-50, 10), r.uniform(26, 44), 100 + k) for k in range(16)]
    front = [(k * 8 % N + 2, r.uniform(-16, 10), -r.uniform(6, 56), r.uniform(0, 360), r.uniform(9, 13), 200 + k) for k in range(6)]
    wind = [(r.uniform(0, 1), -r.uniform(2, 60), r.uniform(24, 40), r.uniform(-2.5, 2.5)) for _ in range(15)]
    for i in range(N):
        ph = i / N; f = Frame(W, H)
        for p, y, L, bow in wind:                                                 # thin crescents of cut air racing off to the right
            u = (2 * ph + p) % 1.0; x = CX + 14 + 40 * u; q = np.clip((f.x - x) / L + 1, 0, 1); wd = 3.6 * np.sin(q * math.pi) * (1 - u); c = FY + y + bow * (1 - (2 * q - 1) ** 2); m = (f.x > x - L) & (f.x < x) & (f.x > CX - 4)
            f.put(m & (np.abs(f.y - c) < wd / 2 + 0.3), BOLT[1]); f.put(m & (np.abs(f.y - c) < wd / 2 - 0.3), BOLT[2])
        for at, x, y, a, L, sd in back:
            q = (i - at) % N
            if q < 6: bolt(f, sd * 10 + q // 2, CX + x, FY + y, a, L * (1 if q < 3 else 0.7), 3 if q < 3 else 2, 2.2 if q < 3 else 1.3)
        b.append(f); g_ = Frame(W, H)
        for at, x, y, a, L, sd in front:
            q = (i - at) % N
            if q < 4: bolt(g_, sd * 10 + q // 2, CX + x, FY + y, a, L, 3 if q < 2 else 2, 1.2)
        g.append(g_)
    save(out, "swift_back", b, LOOP, (CX, FY), True); save(out, "swift_front", g, LOOP, (CX, FY), True)


if __name__ == "__main__":
    o = Path(sys.argv[1]); fury(o); guard(o); regen(o); hexing(o); swift(o)
    if len(sys.argv) > 2:
        import json
        from PIL import Image
        rows = (("fury", 0), ("guard", 0), ("regen", 0), ("swift", 0)); im = Image.new("RGB", (W * 3 * 6, H * 3 * 4), (74, 84, 94))
        def cell(n, k):
            j = json.loads((o / n / "sheet.json").read_text())["frames"]; r_ = j[k % len(j)]["frame"]; c = Image.open(o / n / "sheet.png").crop((r_["x"], r_["y"], r_["x"] + r_["w"], r_["y"] + r_["h"])); return c.resize((c.width * 3, c.height * 3), 0)
        for r_, (n, _) in enumerate(rows):
            for q, k in enumerate((0, 12, 30)):
                for z in ("_back", "_front"): c = cell(n + z, k); im.paste(c, (q * W * 3, r_ * H * 3), c)
        for r_, (n, ks) in enumerate((("guard_soak", (1, 5, 14)), ("guard_break", (2, 9, 22)), ("regen_mend", (4, 14, 34)), ("hex_crown", (0, 14, 30)))):
            for q, k in enumerate(ks): c = cell(n, k); im.paste(c, ((3 + q) * W * 3, r_ * H * 3), c)
        for q, k in enumerate((1, 8, 24)): c = cell("hex_hit", k); c = c.crop((0, 0, 312, 312)); im.paste(c, ((3 + q) * W * 3, 3 * H * 3 + 190), c)
        im.save(Path(sys.argv[2]) / "auras.png")
