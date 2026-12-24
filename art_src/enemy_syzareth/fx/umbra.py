"""The look of Syzareth's second version: night that swallows light. A shape is a scalar field (over 0 = inside); torn() paints it flat and dark in the state's own colour, with a
rim that burns thinly and only in places. TOTAL is red coals; the twin form is amber on the sun's side and indigo on the moon's.
noise() is value noise on the cells, so an edge frays and flows when it is moved through it."""
import numpy as np

from kit import Frame

# deep, body, vein, rim (dim), rim (bright), white heat
TOTAL = ((20, 6, 8), (44, 10, 12), (92, 20, 16), (150, 44, 18), (248, 116, 28), (255, 214, 140))
SUN = ((38, 18, 6), (74, 36, 8), (138, 74, 18), (184, 110, 30), (255, 196, 84), (255, 244, 208))
MOON = ((16, 13, 36), (30, 26, 68), (58, 54, 120), (110, 116, 178), (198, 210, 244), (250, 252, 255))
_R = np.random.default_rng(77).random((256, 256))


def noise(x, y) -> np.ndarray:
    x, y = np.asarray(x, float), np.asarray(y, float); xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy); g = lambda a, b: _R[b & 255, a & 255]
    return (g(xi, yi) * (1 - fx) + g(xi + 1, yi) * fx) * (1 - fy) + (g(xi, yi + 1) * (1 - fx) + g(xi + 1, yi + 1) * fx) * fy


def west(f: Frame, cx: float, t: float = 0.0) -> np.ndarray:
    """The cells on the sun's side: the two colours meet along a torn, wandering line, never a straight cut."""
    return f.x + 26 * (noise(f.y * 0.055 + 3, np.full_like(f.x, t * 0.8 + 5)) - 0.5) + 15 * (noise(f.y * 0.33 + 60, f.x * 0.05 + t) - 0.5) < cx


def torn(f: Frame, s: np.ndarray, tones: tuple, t: float = 0.0, lit: float = 0.5, heat: float = 0.0, seed: float = 0.0, right: tuple = None, cx: float = 0.0) -> None:
    """s > 0 painted: body with darker depths and a few veins; its edge burns where the slow noise is over 1 - lit. heat 0..1 whitens the rim. right: the tones past cx."""
    m = s > 0
    if not m.any(): return
    p = np.pad(m, 1); edge = m & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    v = noise(f.x * 0.11 + seed, f.y * 0.16 - t * 2.0 + seed); b = noise(f.x * 0.13 - t * 3.0 + 40 + seed, f.y * 0.13 + 9 + seed)
    for tn, half in ((tones, west(f, cx, t)), (right, ~west(f, cx, t))) if right else ((tones, np.ones_like(m)),):
        g, e = m & half, edge & half
        f.put(g, tn[1]); f.put(g & (v < 0.5), tn[0]); f.put(g & (np.abs(v - 0.5) < 0.03), tn[2])
        f.put(e & (b > 1 - lit - 0.12), tn[3]); f.put(e & (b > 1 - lit), tn[4])
        if heat > 0: f.put(e & (b > 1.05 - lit * heat), tn[5])


def capsule(f: Frame, x0, y0, x1, y1, w0, w1) -> np.ndarray:
    """How deep inside a tapering stroke (over 0 = in)."""
    dx, dy = x1 - x0, y1 - y0; L = max(1e-6, dx * dx + dy * dy); u = np.clip(((f.x - x0) * dx + (f.y - y0) * dy) / L, 0, 1)
    return w0 + (w1 - w0) * u - np.hypot(f.x - x0 - u * dx, f.y - y0 - u * dy)


def coarse(frames: list, k: int = 2) -> list:
    """Frames drawn on a coarser cell, blown up k times (his own pixel is half of the arena's)."""
    out = []
    for f in frames:
        g = Frame(f.a.shape[1] * k, f.a.shape[0] * k); g.a = np.repeat(np.repeat(f.a, k, 0), k, 1); out.append(g)
    return out


VOID = (5, 3, 9)


def _blur(s: np.ndarray) -> np.ndarray:
    p = np.pad(np.clip(s, -3, 6), 1, mode="edge"); return (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 2 * p[1:-1, 1:-1]) / 6


def smoke(f: Frame, s: np.ndarray, t: float, tall: float = 12.0, lean: float = 0.25, seed: float = 0.0) -> np.ndarray:
    """The field with tongues of dark burning off its upper edges."""
    out = s.copy(); h, w = s.shape
    for k in range(1, int(tall) + 1):
        dx = int(round(lean * k + 1.6 * np.sin(k * 0.5 - t * 9))); q = np.full_like(s, -9.0); a, b = max(0, dx), min(w, w + dx); q[:h - k, a:b] = s[k:, a - dx:b - dx]
        lick = noise(f.x * 0.24 + seed + k * 0.03, (f.y + 0) * 0.09 + t * 3.4 + seed); out = np.maximum(out, np.where(q > 0.4, (lick - 0.42) * tall * 1.9 - k, -9) * 0.4)
    return out


def abyss(f: Frame, s: np.ndarray, tones: tuple, t: float, heat: float = 0.0, seed: float = 0.0, right: tuple = None, cx: float = 0.0, light: tuple = (-0.75, -0.66), stars: float = 0.010, flow: tuple = (0.0, -6.0), glow: float = 1.0) -> None:
    """A place where the world is gone: black, with slow clouds of ember dust and stars drifting in it. Its edge is lit from one side only: white and gold where it faces the light, a dull
    coal where it does not, and a second, broken line of embers runs just inside it."""
    m = s > 0
    if not m.any(): return
    side = west(f, cx, t) if right else np.ones_like(m)
    g = _blur(_blur(s)); gy, gx = np.gradient(g); n = np.hypot(gx, gy) + 1e-6; lit = -(gx * light[0] + gy * light[1]) / n * -1      # over 0: the edge that looks towards the light
    lit = -lit
    x, y = f.x + flow[0] * t, f.y - flow[1] * t; wx = 7 * noise(x * 0.05 + seed, y * 0.05); c = 0.62 * noise((x + wx) * 0.075 + seed, (y - wx) * 0.105 + t * 0.6) + 0.38 * noise(x * 0.21 + 9, y * 0.27 + seed)
    st = (np.sin(np.floor(x * 0.999) * 12.9898 + np.floor(y * 0.999 + seed) * 78.233) * 43758.5453) % 1; p = np.pad(m, 1); edge = m & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]); br = noise(f.x * 0.19 - t * 5 + seed, f.y * 0.19 + t * 2)
    inner = m & ~edge; p = np.pad(inner, 1); in2 = inner & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    for tn, half in ((tones, side), (right, ~side)) if right else ((tones, side),):
        q = m & half; f.put(q, VOID); f.put(q & (c > 0.50), tn[0]); f.put(q & (c > 0.585), tn[1]); f.put(q & (c > 0.67), tn[2]); f.put(q & (c > 0.75), tn[3])
        f.put(q & (s > 2) & (st > 1 - stars), tn[4]); f.put(q & (s > 2) & (st > 1 - stars * 0.4), tn[5])
        e = in2 & half; f.put(e & (br + 0.35 * lit * glow > 0.56), tn[2]); f.put(e & (br + 0.45 * lit * glow > 0.80), tn[3])
        e = edge & half; f.put(e, tn[1]); f.put(e & (lit + 0.7 * (br - 0.5) > -0.25), tn[3]); f.put(e & (lit + 0.7 * (br - 0.5) > 0.30), tn[4]); f.put(e & (lit + 0.7 * (br - 0.5) > 0.86 - 1.2 * heat), tn[5])


def thread(f: Frame, pts: list, w0: float, w1: float, cols: tuple) -> None:
    """A line of light through points, white in the middle."""
    n = max(1, len(pts) - 1); s = np.full_like(f.x, -9.0)
    for i in range(n): s = np.maximum(s, capsule(f, *pts[i], *pts[i + 1], w0 + (w1 - w0) * i / n, w0 + (w1 - w0) * (i + 1) / n))
    for lim, c in zip((0.0, 0.45, 0.95), cols): f.put(s > lim, c)
