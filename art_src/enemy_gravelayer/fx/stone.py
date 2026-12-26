"""Stone, dust and light for the Gravelayer, in flat tones on the hero's pixel (4.96 pt): chips that tumble and hop, torn dust, the names cut into him.
Sheet: a film of frames; save() writes an FxFlip sheet (<out>/<name>/sheet.png + sheet.json)."""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

LINE, DARK, MID, LIGHT, PALE = (24, 23, 20), (58, 53, 45), (104, 94, 80), (150, 137, 119), (188, 174, 154)
MOSS, LEAF = (54, 66, 22), (96, 108, 36)
D1, D2, D3 = (62, 58, 54), (98, 91, 82), (142, 133, 120)
DEEP, NAME, GLOW, WHITE = (24, 92, 116), (56, 194, 230), (140, 236, 252), (236, 254, 255)
RUNES = [["0110", "1001", "0101", "0010", "0100"], ["0100", "1110", "1010", "0011", "0110"], ["01110", "10001", "10101", "10011", "01000"], ["0010", "0111", "1010", "0110", "0100"], ["0110", "1000", "1110", "0010", "0010", "0100"], ["00100", "01010", "10100", "01001", "00110"]]


class Sheet:
    def __init__(self, w: int, h: int, n: int, fps: float):
        self.f = np.zeros((n, h, w, 4), np.uint8); self.w, self.h, self.n, self.fps = w, h, n, fps; yy, xx = np.mgrid[0:h, 0:w]; self.x, self.y = xx + 0.5, yy + 0.5

    def put(self, k: int, m: np.ndarray, c: tuple) -> None: self.f[k][m] = (*c, 255)

    def dot(self, k: int, x: float, y: float, c: tuple, w: int = 1, h: int = 1) -> None:
        x, y = int(math.floor(x)), int(math.floor(y)); self.f[k][max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = (*c, 255)


def rock(s: Sheet, k: int, x: float, y: float, r: float, a: float, sides: list, moss: bool = False) -> None:
    """A broken piece: flat facets, light from the upper left, a dark line round it. sides: the radius (0..1) at each corner."""
    n = len(sides); p = [(x + r * q * math.cos(a + i * 6.2832 / n), y + r * q * math.sin(a + i * 6.2832 / n)) for i, q in enumerate(sides)]; ins = np.zeros((s.h, s.w), bool); tone = np.zeros((s.h, s.w), np.int8)
    for i in range(n):
        (x1, y1), (x2, y2) = p[i], p[(i + 1) % n]; e0 = (x2 - x1) * (s.y - y1) - (y2 - y1) * (s.x - x1) >= 0; e1 = (x - x2) * (s.y - y2) - (y - y2) * (s.x - x2) >= 0; e2 = (x1 - x) * (s.y - y) - (y1 - y) * (s.x - x) >= 0
        m = e0 & e1 & e2; ins |= m; g = math.cos(a + (i + 0.5) * 6.2832 / n + 2.2); tone[m] = 3 if g > 0.45 else 2 if g > -0.35 else 1
    if not ins.any(): s.dot(k, x, y, MID); return
    if r > 1.9:
        o = np.zeros_like(ins); o[1:] |= ins[:-1]; o[:-1] |= ins[1:]; o[:, 1:] |= ins[:, :-1]; o[:, :-1] |= ins[:, 1:]; s.put(k, o & ~ins, LINE)
    for t, c in ((1, DARK), (2, MID), (3, LEAF if moss else LIGHT)): s.put(k, ins & (tone == t), c)


def chips(s: Sheet, bits: list, floor: float, G: float = 420.0, fade: float = 0.25) -> None:
    """bits: (born, x, y, angle deg, speed px/s, radius, seed). They tumble, hop once or twice off the floor, and are gone small by small."""
    for b, x0, y0, an, v, r, sd in bits:
        q = np.random.default_rng(sd); sides = list(q.uniform(0.62, 1.0, 5)); spin = q.uniform(-14, 14); x, y = x0, y0; vx, vy = v * math.cos(math.radians(an)), v * math.sin(math.radians(an)); a = q.uniform(0, 6); life = q.uniform(0.7, 1.0) * s.n / s.fps; dt = 1 / 120; t = b; moss = q.random() < 0.22; hops = 0
        for k in range(s.n):
            while t < k / s.fps:
                vy += G * dt; x += vx * dt; y += vy * dt; a += spin * dt; t += dt
                if y > floor - r * 0.6 and vy > 0: y = floor - r * 0.6; vy *= -0.34 if hops < 2 else 0; vx *= 0.55; spin *= 0.4; hops += 1
            left = life - k / s.fps
            if k / s.fps >= b and left > 0: rock(s, k, x, y, r * min(1.0, 0.35 + left / fade), a, sides, moss)


def noise(s: Sheet, t: float, seed: float = 0.0) -> np.ndarray:
    X, Y = np.floor(s.x / 2), np.floor(s.y / 1.5); return np.abs(np.sin(X * 12.9898 + Y * 78.233 + seed) * 43758.5453) % 1


def dust(s: Sheet, puffs: list, thin: float = 0.55, floor: float = 1e9) -> None:
    """puffs: (born, x, y, vx, rise, radius, life). One low torn cloud in three greys: the puffs are only its body, slow folds pull it out of round, and it comes apart from its edges."""
    N = noise(s, 0)
    for k in range(s.n):
        t = k / s.fps; H = np.zeros((s.h, s.w)); X = np.floor(s.x / 2) * 2; wx = X + 2.6 * np.sin(s.y * 0.55 + X * 0.21 - t * 5) + 1.8 * np.sin(X * 0.47 + t * 3); wy = s.y + 1.9 * np.sin(X * 0.39 - t * 6) + 1.3 * np.sin(X * 0.83 + s.y * 0.4)
        for b, x, y, vx, up, r, life in puffs:
            a = t - b
            if not 0 <= a < life: continue
            e = 1 - math.exp(-5 * a); q = a / life; cx, cy, R = x + vx * e, y - up * e, r * (0.55 + 0.8 * e) * (1 - q ** 3) ** 0.5; d = np.hypot((wx - cx) / 1.5, wy - cy) / max(R, 0.1); H += np.clip(1 - d, 0, 1) * (1 - q * 0.75)
        H = H - N * (0.10 + 0.34 * min(1.0, t * 1.6)); H[s.y > floor] = 0
        fold = np.sin(wx * 0.34 + wy * 0.5 + t * 4) * 0.5 + np.sin(wx * 0.17 - wy * 0.42 - t * 3) * 0.5; up_ = np.zeros_like(H); up_[2:] = H[:-2]; T = np.minimum(H, 0.8) * 0.55 + fold * 0.22 + np.clip(H - up_, -0.3, 0.5) * 0.7      # lit on the upper edge of each fold
        on = H > 0.10; s.put(k, on, D1); s.put(k, on & (T > 0.24), D2); s.put(k, on & (T > 0.50), D3)


def glyph(s: Sheet, k: int, g: list, x: float, y: float, c: tuple, show: float = 1.0) -> None:
    for j, row in enumerate(g):
        for i, b in enumerate(row):
            if b == "1" and ((i * 7 + j * 11) % 13) / 13 < show: s.dot(k, x + i, y + j, c)


def save(out: Path, name: str, s: Sheet, pivot: tuple, loop: bool = False) -> None:
    d = Path(out) / name; d.mkdir(parents=True, exist_ok=True); cols = max(1, min(s.n, 4096 // s.w)); rows = -(-s.n // cols); A = np.zeros((rows * s.h, cols * s.w, 4), np.uint8); fr = []
    for k in range(s.n): x, y = k % cols * s.w, k // cols * s.h; A[y:y + s.h, x:x + s.w] = s.f[k]; fr.append({"filename": "%s %d" % (name, k), "frame": {"x": x, "y": y, "w": s.w, "h": s.h}, "duration": int(round(1000 / s.fps))})
    Image.fromarray(A).save(d / "sheet.png"); (d / "sheet.json").write_text(json.dumps({"frames": fr, "meta": {"image": "sheet.png", "size": {"w": A.shape[1], "h": A.shape[0]}, "loop": loop, "pivot": list(pivot)}}))
    edge = s.f[..., 3].max(0); print(name, s.n, "frames", (s.w, s.h), "%.2f s" % (s.n / s.fps), "CUT AT THE EDGE" if edge[0].any() or edge[:, 0].any() or edge[:, -1].any() else "")


def sweep(s: Sheet, path, t0: float, t1: float, width: float, back: float = 0.10, fade: float = 0.16, start: float = 0.0) -> None:
    """The air a heavy thing tears open: a wedge behind it, broad at the stone and gone at its tail, in dust with one bright edge on the outer side. path(t) -> (x, y) on the sheet; the sheet begins at t0."""
    N = noise(s, 0, 3.0)
    for k in range(s.n):
        t = t0 + k / s.fps; head = min(t, t1); late = max(0.0, t - t1) / fade
        if late >= 1: continue
        P = [path(head - back * (1 - i / 22)) for i in range(23) if head - back * (1 - i / 22) >= t0 - 1e-6]
        if len(P) < 3: continue
        D = np.full((s.h, s.w), 9.0); S = np.zeros((s.h, s.w)); U = np.zeros((s.h, s.w)); m = len(P) - 1
        for i in range(m):
            (x1, y1), (x2, y2) = P[i], P[i + 1]; dx, dy = x2 - x1, y2 - y1; L = max(1e-6, dx * dx + dy * dy); u = np.clip(((s.x - x1) * dx + (s.y - y1) * dy) / L, 0, 1); q = (i + u) / m; ox, oy = s.x - x1 - u * dx, s.y - y1 - u * dy
            w = width * (0.12 + 0.88 * q ** 0.8); d = np.hypot(ox, oy) / w; n = d < D; D[n] = d[n]; S[n] = ((ox * dy - oy * dx) / math.sqrt(L) / w)[n]; U[n] = q[n]
        live = (D < 1) & (U > late * 1.1 + N * 0.35 * (0.3 + late)); rag = noise(s, 0, 9.0)
        for at, w_, u0, c in ((-0.78, 0.10, 0.45, D1), (-0.45, 0.13, 0.25, D1), (-0.12, 0.16, 0.12, D2)): s.put(k, live & (np.abs(S - at) < w_) & (U > u0) & (np.floor(U * 9 + at * 5) % 4 > 0) & (rag < 0.86), c)      # loose threads of dust on the inner side, nothing between them
        s.put(k, live & (S > 0.12 + (1 - U) * 0.25), D2); s.put(k, live & (S > 0.42) & (U > 0.25) & (rag < 0.9), D3); s.put(k, live & (S > 0.7) & (U > 0.35), NAME); s.put(k, live & (S > 0.86) & (U > 0.55), GLOW)


def crack(s: Sheet, k: int, pts: list, u: float, light: float) -> None:
    """A crack in the floor grown to share u; light 0..1: how much of the name still burns in it."""
    n = len(pts) - 1; e = u * n
    for i in range(n):
        if i >= e: break
        q = min(1.0, e - i); (x1, y1), (x2, y2) = pts[i], pts[i + 1]; L = int(max(abs(x2 - x1), abs(y2 - y1)) * 1.5) + 1
        for j in range(int(L * q) + 1):
            v = j / L; x, y = x1 + (x2 - x1) * v, y1 + (y2 - y1) * v; far = (i + v) / n; s.dot(k, x, y - 1, LINE); s.dot(k, x, y, GLOW if light > 0.75 + far * 0.2 else NAME if light > 0.35 + far * 0.4 else DEEP if light > far * 0.3 + 0.02 else LINE)


def slab(s: Sheet, k: int, x: float, y: float, w: float, h: float, lean: float, moss: bool = False) -> None:
    """A piece of paving stood on its end: a lit top edge, a shaded side."""
    c, q = math.cos(math.radians(lean)), math.sin(math.radians(lean)); u = (s.x - x) * c + (s.y - y) * q; v = (s.x - x) * q - (s.y - y) * c; top = h + u * (0.45 if int(abs(x)) % 2 else -0.4) - np.maximum(0, np.abs(u) - w * 0.32) * 0.9; b = (np.abs(u) < w / 2) & (v > 0) & (v < top)
    s.put(k, (np.abs(u) < w / 2 + 1) & (v > -0.5) & (v < top + 1.3), LINE); s.put(k, b, MID); s.put(k, b & (u > w * 0.12), DARK); s.put(k, b & (v > top - 1.7), LEAF if moss else LIGHT); s.put(k, b & (u < -w / 2 + 1.1), LIGHT)
