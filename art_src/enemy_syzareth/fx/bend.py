"""Syzareth's third look (2026-12-27, "ánh sáng bị bẻ cong và nuốt"): where he strikes there is nothing at all, flat black, and the arena's own picture is dragged towards it: it bends,
is drawn out into threads and runs in. Hardly any colour of his own: one thin line of light on the edge that faces the light.
  Pull      a frame that says for every cell where its light comes from (dx, dy in cells) and how much of it (gain); the game's fx_bend.gdshader draws the arena through it
  night()   the black itself, with its line      save_pull()   writes such a sheet, its 256 colours chosen from the ways that occur
Everything takes a field s: how deep inside a shape a cell lies (cells, over 0 = in), as umbra.py and figure.field()."""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.cluster.vq import kmeans2

import kit
from kit import FPS, Frame
from umbra import noise, west

kit.THIN = True
BLACK = (0, 0, 0)
# the line, from dying to white: the black form, and the sun's and the moon's side of the twin
COAL = ((70, 22, 12), (168, 62, 22), (255, 176, 88), (255, 244, 220))
GOLD = ((84, 50, 14), (196, 128, 36), (255, 214, 116), (255, 250, 228))
SILVER = ((52, 54, 92), (128, 138, 190), (214, 224, 250), (252, 253, 255))


def thin(m):
    """One cell wide: the outermost cells of a mask."""
    p = np.pad(m, 1); return m & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])


def night(f: Frame, s, tones=COAL, heat=0.6, light=(-0.6, -0.8), wrap=0.15, right=None, cx=0.0, t=0.0, seed=0.0) -> None:
    """Flat black; the edge that looks towards the light carries one unbroken line. heat 0..1: how bright; wrap: how far round the shape it runs (-1 all round, 1 nowhere)."""
    m = s > 0
    if not m.any(): return
    f.put(m, BLACK)
    if heat <= 0.02: return
    g = nd.gaussian_filter(np.clip(s, -4, 8), 1.6); gy, gx = np.gradient(g); n = np.hypot(gx, gy) + 1e-6; look = -(gx * light[0] + gy * light[1]) / n * -1
    look = look + 0.16 * (noise(f.x * 0.10 + seed, f.y * 0.10 + t) - 0.5); e = thin(m) & (look > wrap); v = heat * np.clip((look - wrap) / max(0.05, 0.75 - wrap), 0, 1) ** 0.6
    sides = ((tones, west(f, cx, t)), (right, ~west(f, cx, t))) if right else ((tones, np.ones_like(m)),)
    for tn, half in sides:
        for c, l in zip(tn, (0.06, 0.24, 0.48, 0.80)): f.put(e & half & (v > l), c)


class Pull:
    def __init__(self, w, h):
        self.dx, self.dy, self.gain = np.zeros((h, w)), np.zeros((h, w)), np.ones((h, w)); yy, xx = np.mgrid[0:h, 0:w]; self.x, self.y = xx + 0.5, yy + 0.5

    def into(self, s, reach, pull, t=0.0, seed=0.0, thread=0.6, glow=1.0, sink=0.0, fine=7.0, line=None, soft=5.0):
        """The picture runs into the shape s from as far as `reach`. pull: how far in it is drawn at the edge (cells). thread 0..1: how much it is torn into threads, which carry the light
        (glow) while the gaps between them go dark (sink). It flows inward with t. fine: how many threads stand round it; line (x0, y0, x1, y1): a long shape, they stand along it."""
        out = s <= 0
        if not (~out).any() or pull <= 0: return
        d = nd.distance_transform_edt(out); u = np.clip(1 - d / reach, 0, 1); k = (d > 0) & (u > 0); g = nd.gaussian_filter(d, soft); gy, gx = np.gradient(g); n = np.hypot(gx, gy) + 1e-6; nx, ny = gx / n, gy / n
        if line: x0, y0, x1, y1 = line; L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; q = (self.x - x0) * ux + (self.y - y0) * uy; a = noise(q * 0.42 + seed * 7, np.sign(-(self.x - x0) * uy + (self.y - y0) * ux) * 9 + seed + t * 0.8)
        else: iy, ix = np.nonzero(~out); cx, cy = ix.mean(), iy.mean(); r = np.hypot(self.x - cx, self.y - cy) + 1e-6; a = noise((self.x - cx) / r * fine + seed * 7.1 + 30, (self.y - cy) / r * fine + seed * 3.3 + 30 + t * 0.8)
        flow = noise(a * 60 + seed, d * 0.07 + t * 8.0 + seed)
        amt = pull * u ** 1.5 * (1 - thread * 0.5 + thread * a); self.dx[k] += (nx * amt)[k]; self.dy[k] += (ny * amt)[k]
        beam = np.clip((a - 0.66) * 7, 0, 1) * np.clip((flow - 0.30) * 2.4, 0, 1) * np.clip(u * 2.2, 0, 1); dark = 1 - sink * u ** 1.2 * (1 - beam); self.gain[k] = (self.gain * dark * (1 + glow * thread * 3.0 * beam))[k]

    def well(self, cx, cy, r, reach, pull, swirl=0.0, **k):
        """A round one, with a turn to it."""
        self.into(r - np.hypot(self.x - cx, self.y - cy), reach, pull, **k)
        if swirl:
            ax, ay = self.x - cx, self.y - cy; d = np.hypot(ax, ay); u = np.clip(1 - (d - r) / reach, 0, 1) * (d > r); an = swirl * u ** 2; self.dx += ax * np.cos(an) - ay * np.sin(an) - ax; self.dy += ax * np.sin(an) + ay * np.cos(an) - ay

    def wave(self, cx, cy, r, wide, amp, sy=1.0, gain=0.0):
        """A ring that runs out through the picture and shoves it aside (amp > 0 outward)."""
        ax, ay = self.x - cx, (self.y - cy) / sy; d = np.hypot(ax, ay) + 1e-6; q = (d - r) / wide; w = np.where(np.abs(q) < 1, np.cos(q * math.pi / 2) ** 2, 0); self.dx -= ax / d * w * amp; self.dy -= ay / d * w * amp * sy; self.gain *= 1 + gain * w

    def split(self, x0, y0, x1, y1, open_, slip=0.0, fall=26.0):
        """The picture is cut from (x0, y0) to (x1, y1): its two sides stand apart by open_ and have slipped along each other."""
        L = max(1e-6, math.hypot(x1 - x0, y1 - y0)); ux, uy = (x1 - x0) / L, (y1 - y0) / L; a = (self.x - x0) * ux + (self.y - y0) * uy; b = -(self.x - x0) * uy + (self.y - y0) * ux
        w = np.clip(np.minimum(a, L - a) / (L * 0.28), 0, 1) ** 0.7 * np.clip(1 - np.abs(b) / fall, 0, 1); sg = np.sign(b); self.dx += (uy * sg * open_ * w) - ux * slip * sg * w; self.dy += (-ux * sg * open_ * w) - uy * slip * sg * w

    def drag(self, m, dx, dy): self.dx += m * dx; self.dy += m * dy

    def out(self):
        """(h, w, 4): r, g the way, b the gain, half alpha; clear where nothing happens."""
        a = np.zeros((*self.dx.shape, 4), np.uint8); on = (np.hypot(self.dx, self.dy) >= 0.5) | (np.abs(self.gain - 1) > 0.10)
        a[..., 0] = np.clip(np.round(self.dx) + 128, 0, 255); a[..., 1] = np.clip(np.round(self.dy) + 128, 0, 255); a[..., 2] = np.clip(np.round(self.gain * 32), 0, 255); a[..., 3] = 128; a[~on] = 0; return a


def world_cut(out: Path, name: str, cuts: list, open_: float = 15.0, slip: float = 8.0, hold: float = 0.10, blind: float = 0.034, size: tuple = (404, 310), at: tuple = (128.0, 224.0), tones=COAL, right=None, wave: float = 22.0, well: float = 0.0) -> None:
    """The blow that goes through the place itself, under the fighters: for two pictures there is no light at all but the lines of the cut; then the arena hangs in pieces, its sides
    slipped along each other over a gap of nothing, and slams shut; a ring runs out. cuts: (x0, y0, x1, y1, share) from the pivot, in cells. Wide enough for a fold and a tablet."""
    w, h = size; px, py = at; fr = []; N = int((blind + hold + 0.46) * 60); ease = lambda u: min(1, max(0, u))
    for k in range(N):
        t = (k + 1) / 60; f, p = Frame(w, h), Pull(w, h); o = ease(t / 0.03) * (1 - ease((t - blind - hold) / 0.10) ** 2.2); s = np.full_like(f.x, -40.0); jag = 2.2 * (noise(f.x * 0.16, f.y * 0.16) - 0.5) + 3.4 * (noise(np.floor(f.x / 7) * 1.3, np.floor(f.y / 7) * 1.3) - 0.5)
        for x0, y0, x1, y1, z in cuts:
            L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; a = ((f.x - px - x0) * ux + (f.y - py - y0) * uy) / L; b = -(f.x - px - x0) * uy + (f.y - py - y0) * ux + jag * min(1, o * 1.5)
            g = np.clip(np.minimum(a / 0.35, (1 - a) / 0.25), 0, 1) ** 0.7 * o * open_ * z; sg = np.sign(b); far = np.clip(1.25 - np.abs(b) / 170, 0, 1); p.dx += uy * sg * g * far - ux * slip * z * sg * o * far * (g > 0.2); p.dy += -ux * sg * g * far - uy * slip * z * sg * o * far * (g > 0.2)
            s = np.maximum(s, np.where(g > 0.4, g - np.abs(b), -40))
            if t < blind + 0.001: f.put((g > 0.3) & (np.abs(b) < 1.4 + 1.6 * z), tones[3])
        if t < blind + 0.001: p.dx[:] = 0; p.dy[:] = 0; p.gain[:] = 0
        else:
            night(f, s, tones, heat=1.0 - 0.4 * ease((t - 0.1) / 0.2), light=(-0.5, -0.8), wrap=-0.35, right=right, cx=px, t=t); p.gain *= 0.25 + 0.75 * ease((t - blind) / 0.12); v = t - blind - hold - 0.08
            if o > 0.05 and (s > 0).any(): p.into(s, 40, 13 * o, t, 4.0, thread=0.6, glow=1.3, sink=0.25, fine=11)
            if v > 0: c = np.mean([((a[0] + a[2]) / 2, (a[1] + a[3]) / 2) for a in cuts], 0); q = max(0, 1 - v / 0.34); p.wave(px + c[0], py + c[1], 10 + v * 520, 30, wave * q, gain=0.9 * q)
        fr.append((p, f))
    save_pull(out, name, fr, (px, py))


def blind(out: Path, name: str, lines: list, frames: int = 2, size: tuple = (404, 310), at: tuple = (128.0, 224.0), tone=COAL[3]) -> None:
    """For two pictures there is no light in the place at all, but the lines of the blow."""
    fr = []
    for k in range(frames):
        f = Frame(*size); f.a[:] = (*BLACK, 255)
        for x0, y0, x1, y1, z in lines: f.line(at[0] + x0, at[1] + y0, at[0] + x1, at[1] + y1, 0.8, 3.4 * z, tone)
        fr.append(f)
    from kit import save
    save(out, name, fr, at)


def press(out: Path, name: str, sx: float, sy: float, mid: float = 0.0, shear: float = 0.0) -> None:
    """Over the fighters: the hero is crushed to sx, sy of himself towards the height `mid` over his feet, or dragged out by `shear` cells; two beats; then he springs back."""
    fr = []; w, h, cx, cy = 230, 170, 115.0, 146.0; sm = lambda u: u * u * (3 - 2 * u) if 0 < u < 1 else float(u >= 1)
    for k in range(26):
        t = (k + 1) / 60; q = min(1, t / 0.03) * (1 - sm((t - 0.10) / 0.09)) - 0.30 * math.exp(-max(0, t - 0.17) * 11) * math.sin(max(0, t - 0.17) * 34); p = Pull(w, h); X, Y = p.x - cx, p.y - (cy - mid); up = cy + 1 - p.y
        near = np.clip(2.2 - np.hypot(X / (30 + abs(shear) * 0.7), (p.y - cy + 26) / 40) * 1.55, 0, 1); near = near * near * (3 - 2 * near); kx, ky = 1 + (sx - 1) * q, 1 + (sy - 1) * q; p.dx = X * (1 / max(0.3, kx) - 1) * near; p.dy = Y * (1 / max(0.3, ky) - 1) * near
        if shear: lane = 0.45 + 0.55 * np.clip(np.sin(p.y * 0.42) * 1.6, -1, 1); p.dx -= shear * q * near * lane * np.clip(up / 16, 0, 1)      # the fingers' lanes go further than what is between them
        p.gain = 1 + 0.25 * max(0, q) * near * (t < 0.05); fr.append(p)
    save_pull(out, name, fr, (cx, cy))


def hold(fr: list, a: int, b: int, n: int = 2) -> list:
    """Where little moves, a picture stands for n: equal ones are stored once."""
    for k in range(a, min(b, len(fr))): fr[k] = fr[a + (k - a) // n * n]
    return fr


def save_pull(out: Path, name: str, frames: list, pivot: tuple, fps: float = FPS, ground: float = 9.0) -> None:
    """frames: Pull, or (Pull, Frame) with the paint that lies over it. One set of 250 ways for the sheet; pack.py lays it out afterwards."""
    from kit import save
    raw = [f if isinstance(f, tuple) else (f, None) for f in frames]; low = pivot[1] + ground      # the stage ends `ground` cells under the pivot (the chest: 55): nothing is fetched from below it
    for q, _ in raw: y = q.y + q.dy; q.dy = np.where((y > low) & (q.y < low), np.maximum(2 * low - y, 0) - q.y, np.where(q.y >= low, np.minimum(q.dy, 0), q.dy))
    A = [p.out() for p, _ in raw]; pts = np.concatenate([a[a[..., 3] > 0][:, :3] for a in A]); P, back, n = np.unique(pts, axis=0, return_inverse=True, return_counts=True); back = back.ravel()
    paint = {tuple(c) for _, f in raw if f is not None for c in np.unique(f.a[f.a[..., 3] > 0], axis=0)}; room = 254 - len(paint)
    if len(P) > room:      # small ways matter most (a step there is seen), so they are measured on a scale that is finer near nothing
        q = P.astype(float) - (128, 128, 32); m = np.hypot(q[:, 0], q[:, 1]) + 1e-6; z = np.stack([q[:, 0] / m * np.sqrt(m) * 4, q[:, 1] / m * np.sqrt(m) * 4, np.sign(q[:, 2]) * np.sqrt(np.abs(q[:, 2]))], 1)
        r = np.random.default_rng(5); pick = r.choice(len(P), min(len(P), 6000), replace=False, p=np.sqrt(n) / np.sqrt(n).sum()); c, _ = kmeans2(z[pick], room, 14, minit="++", seed=5)
        from scipy.spatial import cKDTree
        lab = cKDTree(c).query(z)[1]; rep = np.zeros((room, 3)); w = np.bincount(lab, n, room); 
        for i in range(3): rep[:, i] = np.bincount(lab, n * P[:, i], room) / np.maximum(1, w)
        P = np.round(rep).astype(np.uint8)[lab]
    pts = P[back]; i = 0; res = []
    for a, (_, f) in zip(A, raw):
        k = a[..., 3] > 0; z = int(k.sum()); a[k, :3] = pts[i:i + z]; i += z
        if f is not None: g = f.a[..., 3] > 0; a[g] = f.a[g]
        res.append(a)
    save(out, name, res[::2] if 40000 <= res[0].shape[0] * res[0].shape[1] < 100000 and fps > 45 else res, pivot, fps=fps / 2 if 40000 <= res[0].shape[0] * res[0].shape[1] < 100000 and fps > 45 else fps)
    for q in (name, name + "_wide"):
        p = Path(out) / q / "sheet.json"
        if p.exists(): j = json.loads(p.read_text()); j["meta"]["bend"] = True; p.write_text(json.dumps(j))
