"""Treasure Hunt's two traps, drawn on the hero's pixel (1 cell = 4.96 pt), hard edges, flat tones.
  <venv python> -I art_src/traps/traps.py assets/sprites/vfx/traps [preview dir]   then   <venv python> -I art_src/traps/pack.py assets/sprites/vfx/traps   (needs numpy and Pillow)
blade_warn / blade_hit: a hanging blade on two chains comes into sight, is drawn up and falls on the hero's ground, bites into the slot, is pulled up again.
fire_warn / fire_back / fire_front: an iron grate slides open, glows; a pillar of fire bursts out behind and before the hero. The last warn frames are the first of the blow."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import Frame, save  # noqa: E402

FPS, WARN = 60.0, 42                       # the cue is 42 frames, stretched to the trap's own lead (TrapFx)
INK, IRON_D, IRON, IRON_L, IRON_H = (12, 11, 16), (34, 33, 42), (58, 57, 70), (92, 92, 110), (142, 146, 166)
ST_D, ST, ST_L, ST_H = (74, 84, 108), (122, 136, 164), (178, 194, 216), (240, 248, 255)
RUST, BLOOD_D, BLOOD = (104, 58, 36), (74, 14, 22), (134, 24, 32)
STONE_D, STONE, STONE_L = (40, 46, 56), (66, 74, 86), (104, 114, 126)
FIRE = [(92, 12, 22), (186, 34, 20), (240, 98, 22), (255, 184, 52), (255, 246, 196)]
W, H, CX, FY = 76, 158, 38, 146           # the frame, its middle, the floor line


def ease(u, p=2.0): return 1 - (1 - max(0.0, min(1.0, u))) ** p


def rect(f, x0, y0, x1, y1, col): f.put((f.x > x0) & (f.x < x1) & (f.y > y0) & (f.y < y1), col)


class Noise:
    def __init__(self, seed, n=32): self.g = np.random.default_rng(seed).uniform(0, 1, (n, n)); self.n = n

    def at(self, x, y):
        out = 0
        for k, w in ((1, 0.6), (2, 0.4)):
            u, v = x * k, y * k; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
            q = lambda jj, ii: self.g[jj % self.n, ii % self.n]
            out = out + w * ((q(j, i) * (1 - a) + q(j, i + 1) * a) * (1 - b) + (q(j + 1, i) * (1 - a) + q(j + 1, i + 1) * a) * b)
        return out


# ---- the blade
def slot(f, k):
    """The gap in the floor the blade falls into, open k (0..1): a stone lip, iron rails, darkness."""
    if k <= 0.02: return
    w = 19 * k
    f.put((np.abs(f.x - CX) < w + 2) & (np.abs(f.y - FY) < 3.0), INK); f.put((np.abs(f.x - CX) < w + 1) & (f.y > FY - 2) & (f.y < FY - 1), IRON_L)
    f.put((np.abs(f.x - CX) < w + 1) & (f.y > FY + 1) & (f.y < FY + 2), IRON)
    for s in (-1, 1): rect(f, CX + s * (w + 1) - 2, FY - 3, CX + s * (w + 1) + 2, FY + 3, INK); rect(f, CX + s * (w + 1) - 1, FY - 2, CX + s * (w + 1) + 1, FY + 1, IRON_L)


def chain(f, x, y1, phase, sway=0.0):
    """Links from the top of the frame down to y1, face on and edge on by turns."""
    y, i = y1, 0
    while y > -8:
        cx = x + round(sway * math.sin((y1 - y) * 0.05 + phase))
        if i % 2: rect(f, cx - 1.0, y - 5, cx + 1.0, y + 1, INK); rect(f, cx - 0.6, y - 4, cx + 0.6, y, IRON_L)
        else:
            rect(f, cx - 2.0, y - 6, cx + 2.0, y + 1, INK); rect(f, cx - 1.0, y - 5, cx + 1.0, y, IRON); rect(f, cx - 1.0, y - 5, cx, y, IRON_H); rect(f, cx - 0.4, y - 4, cx + 1.0, y - 1, INK)
        y -= 5; i += 1


def blade(f, tip, x=0.0, glint=-1.0, bury=False):
    """The falling blade, its lowest point at y = tip: an iron yoke with teeth and rivets, a broad cleaver with a hooked, nicked edge, old blood on it."""
    cx = CX + x; top = tip - 40; u = f.x - cx
    for s in (-11, 11): chain(f, cx + s, top + 1, 1.0 if s > 0 else 0.0)
    # the steel: wide shoulders, waisted sides, a crescent edge whose horns stand out
    v = f.y - top; half = 14.5 - 3.2 * np.sin(np.clip((v - 9) / 20.0, 0, 1) * math.pi) + 2.2 * np.clip((v - 24) / 8.0, 0, 1)
    low = 40 - 8.5 * (np.abs(u) / 16.0) ** 2.0
    nick = (np.abs(u + 6.5) < 1.1) * 2.4 + (np.abs(u - 4.0) < 0.9) * 1.6 + (np.abs(u - 10.0) < 1.1) * 2.0
    low = low - nick; body = (v > 7) & (v < low) & (np.abs(u) < half); out = (v > 7) & (v < low + 1.2) & (np.abs(u) < half + 1.1)
    clip = (f.y < FY + 1) if bury else np.ones_like(body)
    f.put(out & clip, INK); f.put(body & clip, ST); f.put(body & clip & (u > 3 + 0.25 * (v - 20)), ST_D); f.put(body & clip & (u < -half + 3.2), ST_L)
    f.put(body & clip & (v > low - 7.5), ST_L); f.put(body & clip & (v > low - 7.5) & (v < low - 6.4), ST_D); f.put(body & clip & (v > low - 2.6), ST_H)
    stain = ((v > low - 8 - 3 * np.sin(u * 1.3) - 2 * np.sin(u * 0.6 + 1)) & (u > 1) & (u < 12) & (v < low - 2.6)); f.put(body & clip & stain, BLOOD_D); f.put(body & clip & stain & (np.sin(u * 2.1 + v) > 0.55), BLOOD)
    for a, b, c, d in ((-7, 14, -3, 19), (-2, 20, -5, 24)): f.line(cx + a, top + b, cx + c, top + d, 1.0, 1.0, ST_D)           # scratches
    f.disc(cx, top + 15.5, 3.2, INK); f.disc(cx, top + 15.5, 2.0, IRON_D)                                                      # the hole in the steel
    if glint >= 0:
        g = np.abs((u + (v - 24) * 0.55) - (-20 + 42 * glint)); f.put(body & clip & (g < 2.2), ST_H)
    # the yoke
    rect(f, cx - 18, top - 1, cx + 18, top + 11, INK); rect(f, cx - 17, top, cx + 17, top + 10, IRON); rect(f, cx - 17, top, cx + 17, top + 2, IRON_H); rect(f, cx - 17, top + 2, cx + 17, top + 3, IRON_L)
    rect(f, cx - 17, top + 8, cx + 17, top + 10, IRON_D)
    for s in (-1, 1):
        f.put((np.abs(f.y - (top + 5)) < 4.5 - (s * u - 17) * 0.9) & (s * u >= 17) & (s * u < 22), INK); f.put((np.abs(f.y - (top + 5)) < 3.2 - (s * u - 17) * 0.9) & (s * u >= 17) & (s * u < 21), IRON_L)
    for k in (-14, -7, 7, 14): rect(f, cx + k - 1.5, top + 4, cx + k + 1.5, top + 7, INK); rect(f, cx + k - 1, top + 4, cx + k + 0.5, top + 6, IRON_H)
    rect(f, cx - 3.5, top + 2.5, cx + 3.5, top + 9, INK); rect(f, cx - 2.5, top + 3, cx + 2.5, top + 7, IRON_L)               # a little death's head
    for s in (-1, 1): rect(f, cx + s * 1.3 - 0.6, top + 4.4, cx + s * 1.3 + 0.6, top + 6, INK)
    for s in (-1, 0, 1): rect(f, cx + s * 1.6 - 0.5, top + 7, cx + s * 1.6 + 0.5, top + 8.6, IRON_L)
    f.put((np.abs(f.y - top - 9) < 0.6) & (np.sin(f.x * 1.7) > 0.7) & (np.abs(u) < 16), RUST)


HANG = 91.0                                # where the blade hangs, its tip
DEEP = FY + 5.0


def make_blade(out):
    fr = []
    for i in range(WARN + 4):
        f = Frame(W, H); t = i / WARN; slot(f, ease(t / 0.3))
        k = ease(t / 0.3, 3.0); tip = -4 + (HANG + 4) * k
        if 0.26 < t < 0.4: tip += 2.4 * math.sin((t - 0.26) / 0.14 * math.pi)                      # it jerks on the chain
        if t > 0.62: tip -= 7 * ease((t - 0.62) / 0.24)                                              # drawn up
        fall = (t - 0.905) / 0.095
        if fall > 0: tip = (HANG - 7) + (DEEP - HANG + 7) * min(1.0, fall) ** 1.7
        sh = max(0.0, min(1.0, (t - 0.12) / 0.5))                                                    # its shadow gathers on the floor
        if sh > 0: f.put((np.abs(f.x - CX) < 17 * sh) & (f.y > FY + 3) & (f.y < FY + 5) & ((f.x + f.y).astype(int) % 2 == 0), INK)
        if fall > 0:                                                                                  # streaks of the fall
            for s, a in ((-13, 26), (-5, 40), (4, 34), (12, 22)): f.line(CX + s, tip - 44 - a * fall, CX + s, tip - 40, 0.8, 1.6, ST_L)
        blade(f, tip, 0.0 if t > 0.62 or t < 0.3 else round(1.1 * math.sin((t - 0.3) * 22)), (t - 0.36) / 0.2 if 0.36 < t < 0.56 else -1.0, fall > 0)
        fr.append(f)
    save(out, "blade_warn", fr, FPS, (CX, FY))
    r = np.random.default_rng(5); fr = []; n = 46
    chips = [(CX + r.uniform(-14, 14), r.uniform(-62, 62), r.uniform(-150, -60), int(r.integers(1, 3)), r.uniform(0.28, 0.5)) for _ in range(20)]
    sparks = [(CX + r.uniform(-15, 15), r.uniform(-150, 150), r.uniform(-190, -30), r.uniform(0.12, 0.34)) for _ in range(26)]
    for i in range(n):
        f = Frame(W, H); t = i / FPS; shut = ease((t - 0.56) / 0.18, 2.0) if t > 0.56 else 0.0; slot(f, 1 - shut)
        up = 0.0 if t < 0.2 else 155 * ((t - 0.2) / 0.36) ** 2.2
        jit = (1 if i % 4 < 2 else -1) if t < 0.1 else 0
        if i < 6:
            for s, a in ((-13, 46), (-5, 70), (4, 60), (12, 40)): f.line(CX + s, DEEP - 40 - a * (1 - i / 6), CX + s, DEEP - 40, 0.8, 1.6, ST_L if i < 3 else ST)
        if t < 0.57: blade(f, DEEP - up, jit, -1.0, True)
        rect(f, CX - 19, FY + 1, CX + 19, FY + 2, IRON if shut < 0.5 else (0, 0, 0)) if shut < 0.05 else None
        if i < 5:                                                                                     # the bite: a white burst of spikes along the slot
            g = (1.0, 1.25, 1.0, 0.7, 0.35)[i]
            for a, L in ((-172, 26), (-158, 20), (-140, 14), (-118, 10), (-62, 10), (-40, 14), (-22, 20), (-8, 26)):
                q = math.radians(a); s = 12 if math.cos(q) > 0 else -12; f.line(CX + s, FY - 1, CX + s + L * g * math.cos(q), FY - 1 + L * g * math.sin(q), 3.4 * g, 0.7, ST_H if i < 3 else ST_L)
        for x, vx, vy, s, life in chips:
            if t < life and FY - 2 + vy * t + 520 * t * t < FY + 3:
                y = FY - 2 + vy * t + 520 * t * t; px = x + vx * t; rect(f, px - s / 2, y + s / 2 - 0.4, px + s / 2, y + s / 2 + 1, INK); rect(f, px - s / 2, y - s / 2, px + s / 2, y + s / 2, STONE_L if s > 1 else STONE)
        for x, vx, vy, life in sparks:
            if 0 < t < life: a = lambda q: (x + vx * q, FY - 1 + vy * q + 300 * q * q); p, q = a(t), a(max(0, t - 0.02)); f.line(*q, *p, 0.7, 1.3, ST_H if t < life * 0.5 else (255, 196, 92))
        if 1 < i < 24:                                                                               # dust rolls out to both sides, breaking up
            u = i / 24
            for s in (-1, 1):
                for j in range(4):
                    x = CX + s * (15 + (8 + 5 * j) * ease(u)); y = FY - 1 - (2 + j * 1.3) * u * 3; rr = (3.6 - 0.5 * j) * (1 - u) + 0.6; m = (f.x - x) ** 2 + (f.y - y) ** 2 < rr * rr
                    f.put(m & (f.a[..., 3] == 0) & (((f.x * 1.0).astype(int) + f.y.astype(int)) % 2 < (2 if u < 0.45 else 1)), STONE if j % 2 else STONE_L)
        fr.append(f)
    save(out, "blade_hit", fr, FPS, (CX, FY))


# ---- the fire
GW = 21.0                                  # half the grate


def grate(f, k, hot):
    """An iron grate let into the floor, seen from a little above; open k (0..1), the fire under it hot (0..1)."""
    if k <= 0.02: return
    v = (f.y - FY) / 5.0; half = (GW + 2.5 * v) * k; inside = (np.abs(v) < 1) & (np.abs(f.x - CX) < half); rim = (np.abs(v) < 1.35) & (np.abs(f.x - CX) < half + 2)
    f.put(rim, INK); f.put(rim & (np.abs(v) < 1.15) & (np.abs(f.x - CX) < half + 1), IRON_L); f.put(inside, INK)
    lv = hot * 4.2; mid = np.abs(f.x - CX) / (GW + 1)
    for n, col in enumerate(FIRE):
        if lv > n: f.put(inside & (mid < min(1.0, (lv - n) * 0.9)) & (np.abs(v) < 0.95), col)
    bars = inside & (((f.x - CX - 1.5 * v * np.sign(f.x - CX)).astype(int) % 6) == 0) | inside & (np.abs(v - 0.05) < 0.18); f.put(bars, IRON_D if hot < 0.7 else (70, 26, 24))
    for s in (-1, 1): x = CX + s * (GW + 1) * k; rect(f, x - 2, FY - 6, x + 2, FY - 2, INK); rect(f, x - 1, FY - 5, x + 1, FY - 3, IRON_H)


N1, N2, N3 = Noise(3), Noise(9), Noise(21)


def flame(f, t, height, width, lift, seed=0.0, cut=0.0, foot=0.0, x0=0.0):
    """Fire standing on the grate: torn tongues that race upward. height, width in cells; lift: its foot has left the ground this far; cut (0..1) eats holes in it."""
    if height < 2: return
    y = (FY - foot - lift) - f.y; u = y / height; ok = (y > -1) & (u < 1.0)
    wob = 9.0 * (N1.at(np.full_like(f.x, 3.3 + seed), y * 0.045 - t * 7.0) - 0.5) * np.clip(u * 2.2, 0, 1)
    d = np.abs(f.x - CX - x0 - wob * min(1.0, width / 12.0)) / width
    prof = 0.72 + 0.42 * np.sin(np.clip(u, 0, 1) ** 0.7 * math.pi) - 0.25 * u                                          # a tight throat, a belly, a torn head
    n = N2.at(f.x * 0.17 + seed, y * 0.075 - t * 9.0); m = N3.at(f.x * 0.36 + seed * 2, y * 0.13 - t * 14.0)
    h = (prof - d) * 1.5 + (n - 0.5) * 1.15 + (m - 0.5) * 0.55 - np.clip(u - 0.42, 0, 1) ** 1.3 * 2.0 - cut * (0.55 + 1.1 * m)
    if foot < 0: h = h - np.clip(1 - y / 5.0, 0, 1) * 0.7
    if lift > 0: h = h - np.clip(1 - y / 14.0, 0, 1) * 1.1
    for lv, col in zip((0.10, 0.30, 0.54, 0.84, 1.16), FIRE): f.put(ok & (h > lv), col)


def licks(f, t, height, half, seed, foot=0.0, torn=False):
    """A ragged row of small flames along the grate: every column burns to its own height."""
    if height < 2: return
    y = FY - foot - f.y; x = f.x - CX; one = np.ones_like(x); lean = (N1.at(x * 0.09 + seed, y * 0.06 - t * 5.0) - 0.5) * 5.0 * np.clip(y / 12.0, 0, 1)
    a = N2.at((x + lean) * 0.24 + seed, one * (t * 5.5 + seed)); b = N3.at((x + lean) * 0.5 + seed * 3, one * t * 9.0 - y * 0.05)
    top = height * np.clip(1.9 * a - 0.42 + 0.7 * (b - 0.5), 0.12, 1.3) * np.clip(1 - (np.abs(x) / half) ** 4, 0, 1)
    k = y / np.maximum(top, 0.1); ok = (y > (3.2 * (b - 0.62) - 1.0 if torn else -1.5) + 1.5 * np.abs(x) / half) & (top > 1.0)
    for lv, col in zip((1.0, 0.84, 0.64, 0.42, 0.2), FIRE): f.put(ok & (k < lv + 0.12 * (b - 0.5)), col)


def embers(f, t, seed, n, rate, top):
    r = np.random.default_rng(seed)
    for _ in range(n):
        x, sp, ph, wv, born, life = r.uniform(-20, 20), r.uniform(70, 170) * rate, r.uniform(0, 6), r.uniform(1, 4), r.uniform(0, 0.35), r.uniform(0.25, 0.55); a = t - born
        if 0 <= a < life:
            u = a / life; y = FY - 6 - sp * a; px = CX + x + wv * math.sin(ph + a * 9); s = 2 if u < 0.45 else 1
            if y > top: rect(f, math.floor(px), math.floor(y), math.floor(px) + s + 0.1, math.floor(y) + s + 0.1, FIRE[4 if u < 0.25 else 3 if u < 0.5 else 2 if u < 0.8 else 1])


def height_at(t): return 128 * ease(t / 0.075, 2.2) if t < 0.075 else 128 + 6 * math.sin(t * 40)


def make_fire(out):
    fr = []
    for i in range(WARN + 4):
        f = Frame(W, H); t = i / WARN; hot = max(0.0, (t - 0.18) / 0.6); suck = max(0.0, min(1.0, (t - 0.86) / 0.1))
        grate(f, ease(t / 0.24), min(1.0, hot) if suck < 1 else 1.0)
        lick = 24 * max(0.0, (t - 0.28) / 0.58) ** 1.4 * (1 - suck)
        licks(f, i / FPS, lick * 1.1, 19, 5.0); embers(f, t * 0.7, 4, 12, 0.45 + 0.4 * t, 60) if t > 0.3 else None
        if t >= 0.965: flame(f, 0.0, 30, 15, 0)
        fr.append(f)
    save(out, "fire_warn", fr, FPS, (CX, FY))
    n = 50; back, front = [], []
    for i in range(n):
        t = i / FPS; go = max(0.0, (t - 0.34) / 0.42); f = Frame(W, H)
        grate(f, 1 - ease((t - 0.62) / 0.2) if t > 0.62 else 1.0, max(0.0, 1.0 - max(0.0, t - 0.3) * 2.2))
        flame(f, t + 0.1, height_at(t + 0.02), 17.5 * (1.25 if i < 5 else 1.0), 70 * go ** 1.5, 0.0, go * 1.3); embers(f, t, 11, 34, 1.0, 2); back.append(f)
        g = Frame(W, H); lo = 40 * ease((t + 0.02) / 0.06) * (1 - ease(max(0.0, t - 0.2) / 0.3))
        licks(g, t + 0.4, lo * 0.72, 20, 7.0, -3.0)
        front.append(g)
    save(out, "fire_back", back, FPS, (CX, FY)); save(out, "fire_front", front, FPS, (CX, FY))


if __name__ == "__main__":
    o = Path(sys.argv[1]); make_blade(o); make_fire(o)
    if len(sys.argv) > 2:
        import json
        from PIL import Image
        for nme, ks in (("blade_warn", (3, 8, 13, 19, 26, 36, 40, 45)), ("blade_hit", (0, 2, 5, 9, 14, 20, 28, 40)), ("fire_warn", (4, 10, 18, 26, 34, 38, 40, 45)), ("fire_back", (0, 2, 5, 12, 20, 26, 32, 40)), ("fire_front", (0, 2, 5, 9, 14, 18, 22, 26))):
            j = json.loads((o / nme / "sheet.json").read_text())["frames"]; s = Image.open(o / nme / "sheet.png"); im = Image.new("RGBA", (W * 8, H), (86, 98, 108, 255))
            for q, k in enumerate(ks): r = j[k]["frame"]; c = s.crop((r["x"], r["y"], r["x"] + W, r["y"] + H)); im.paste(c, (q * W, 0), c)
            im.resize((W * 8 * 3, H * 3), 0).save(Path(sys.argv[2]) / (nme + ".png"))
