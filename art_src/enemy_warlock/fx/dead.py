"""The fire of the dead, the Lantern Warlock's own stuff since Task 20.182: cold ash-blue flame, torn into rags, and in it the faces and hands of those who follow his lantern.
One cell = one art px (4.96 pt), flat tones. grasp.py, imps.py and gate.py draw with it."""
import math

import numpy as np

import soulfire
from soulfire import FPS, INK, Noise, ease, save  # noqa: F401

SOUL = [(15, 25, 48), (28, 62, 102), (62, 124, 170), (138, 196, 224), (228, 243, 247)]          # one family with the blue of his lantern in the owner's picture, but cold
PALE_D, PALE, PALE_L = (46, 78, 108), (112, 156, 182), (204, 226, 232)
soulfire.FIRE[:] = SOUL                                                       # every script that paints with the shared fire paints with this one
RAG = Noise(77, 40, 40)


class Frame(soulfire.Frame):
    """Knows its number, so that the rags in the fire run on from one frame to the next. rag False: a loop, which must close."""
    count, rag = 0, True

    def __init__(self, w: int, h: int):
        super().__init__(w, h); Frame.count += 1; self.n = Frame.count


def heat(f, h, levels=(0.10, 0.30, 0.52, 0.76, 1.0)) -> None:
    """The shared flame, but eaten into rags: long holes run up through it and its edge is torn."""
    if f.rag: h = np.where(h > 0, h - np.clip(RAG.at(f.x / 3.1, f.y / 8.5 + f.n * 0.15) - 0.52, 0, 1) * 2.4, h)
    for lv, col in zip(levels, SOUL): f.put(h > lv, col)


soulfire.heat = heat

# faces, looking left, starved and screaming, as they come up in the fire: L lit bone, # skin, + in the shade, . hollow. No outline: they are part of the flame
FACES = [
    ("   ##+    ", "  #L##+   ", " #LL##++  ", " #L###++  ", " L..#..#+ ", " #...#..+ ", " +..##..+ ", "  #L##L+  ", "  +#.#L+  ", "   #+##+  ", "  +...#+  ", "  #....+  ", "  #....+  ", "  +....+  ", "   #..#+  ", "   +##+   "),
    ("   #+   ", "  #L#+  ", " #L##+  ", " L.#.#+ ", " #..#.+ ", " +.##.+ ", "  #L#+  ", "  #.L#  ", "  +..+  ", "  #..+  ", "  +..+  ", "   ##+  "),
    ("  #+  ", " #L#+ ", " L#.+ ", " .#.+ ", " #L#+ ", " +.#  ", " #..+ ", " +..+ ", "  #+  "),
]
HANDS = [                                                                     # bony fingers hooked over an edge, the arm going down into the dark
    ("  L  L   ", "  #  # L ", "L # L# # ", "# #+## # ", "##+#+#+# ", " #+#+#+#L", "  ##+###+", "  +###+  ", "   ##+   ", "   +#+   "),
    ("   L L   ", " L # # L ", " # # # # ", " #+#+#+# ", "L ####+# ", " ##+##+  ", "   ##+   ", "   +#+   "),
]


def stamp(f, art, x: float, y: float, lit: float = 1.0, eat: float = 0.0, flip: bool = False, lean: float = 0.0, tall: float = 1.0) -> None:
    """A little picture with its middle at (x, y). lit 0..1 how clear it stands in the fire, eat 0..1 how much the fire has taken, lean: cells its top is blown sideways, tall: stretched."""
    h, w = len(art), len(art[0]); H = int(round(h * tall)); X0, Y0 = int(round(x - w / 2)), int(round(y - H / 2)); hh, ww = f.a.shape[:2]
    tone = {".": (9, 13, 22), "L": SOUL[4] if lit > 0.75 else PALE if lit > 0.4 else PALE_D, "#": SOUL[3] if lit > 0.75 else PALE_D if lit > 0.4 else SOUL[1], "+": SOUL[2] if lit > 0.75 else SOUL[1] if lit > 0.4 else SOUL[0]}
    for j in range(H):
        row = art[min(h - 1, int(j / tall))]; dx = int(round(lean * (0.5 - j / H)))
        for i, c in enumerate(row[::-1] if flip else row):
            X, Y = X0 + i + dx, Y0 + j
            if c == " " or not (0 <= X < ww and 0 <= Y < hh) or (eat > 0 and RAG.g[0][(Y * 3 + j) % 40, (X * 5 + i) % 40] < eat): continue
            f.a[Y, X] = (*tone[c], 255)


def ghost(f, x: float, y: float, ang: float, size: int, k: int, u: float = 0.0, tail: float = 20.0) -> None:
    """One of them flying along ang (degrees, 0 = right, 90 = down): the face in front; hair, shroud and shoulders stream behind him as torn threads. u 0..1: burning away."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); L = tail * (1 - 0.5 * u); w = (4.6, 3.6, 2.4)[size]
    for col, g in ((SOUL[0], 1.5), (SOUL[1], 0.0), (SOUL[2], -1.1)):
        for j in range(7):
            o = (j - 3) / 3.0; far = L * (0.55 + 0.75 * RAG.g[0][j * 5 % 40, (size * 11 + 3) % 40]) * (1 - 0.25 * abs(o)); old = None
            if u > 0.3 and RAG.g[0][j * 7 % 40, 5] < u - 0.15: continue
            for i in range(9):
                q = i / 8; v = o * w * (1 - 0.35 * q) + (0.6 + 2.2 * q) * math.sin(k * 0.38 + j * 1.9 - i * 0.75); P = (x - c * far * q - s * v, y - s * far * q + c * v); z = (3.0 - 0.5 * size) * (1 - q) ** 0.7 + g
                if old and z > 0.35: f.line(*old, *P, z, max(0.4, z - 0.35), col)
                old = P
    stamp(f, FACES[size], x, y, 1.0 if u < 0.35 else 0.6, max(0.0, u - 0.2) * 1.15, flip=c > 0.2, lean=-4 * c)


def wound(f, pts: list, w: float, t: float, seed: int, run: float = 0.05, hold: float = 0.12, shut: float = 0.26) -> None:
    """A claw mark: torn open along pts in `run` s, black inside, its lips dark red, a little of him leaking out of it as cold smoke; then it closes from its first end."""
    if not 0 <= t < run + hold + shut: return
    r = np.random.default_rng(seed); N = 22; P = np.array(pts, float); far = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; far /= far[-1]; b = min(1.0, (t + 0.017) / run); c = max(0.0, (t - run - hold) / shut)
    jag = r.uniform(-1.1, 1.1, N + 1); wid = r.uniform(0.6, 1.25, N + 1); row = []
    for i in range(N + 1):
        u = i / N
        if 0.8 * c <= u <= b: row.append((np.interp(u, far, P[:, 0]) + jag[i], np.interp(u, far, P[:, 1]) + jag[i] * 0.5, w * wid[i] * math.sin(math.pi * min(0.97, u + 0.06) ** 0.8) * (1 - 0.8 * c)))
    for g, col in ((1.6, INK), (0.5, (122, 18, 30)), (-1.4, (58, 10, 20)), (-2.2, INK)):
        for (x0, y0, a), (x1, y1, e) in zip(row, row[1:]):
            if a + g > 0.5 or e + g > 0.5: f.line(x0, y0, x1, y1, max(0.7, a + g), max(0.7, e + g), col)
    for i in (5, 11, 16):
        if i < len(row) and t > 0.04: x, y, _ = row[i]; q = min(1.0, (t - 0.04) / 0.3); f.line(x, y - 1, x + 2.5 * math.sin(i + t * 9), y - 3 - 9 * q, 1.8 * (1 - q) + 0.5, 0.5, SOUL[2] if q < 0.5 else SOUL[1])


def rags(r, n: int, a0: float, a1: float, v0: float, v1: float) -> list:
    return [(r.uniform(a0, a1), r.uniform(v0, v1), r.uniform(0.2, 0.5), r.uniform(2.5, 7.0), i % 4) for i in range(n)]


def blow(f, bits: list, x: float, y: float, t: float, rise: float = 40.0) -> None:
    """Rags of the fire thrown outwards: short torn strokes along their way, that lift and go out."""
    for a, v, life, L, c in bits:
        if not 0 < t < life: continue
        q, e = math.radians(a), 1 - t / life; d = 5 + v * t * (1 - 0.8 * t); X, Y = x + d * math.cos(q), y + d * math.sin(q) - rise * t * t
        f.line(X, Y, X - L * e * math.cos(q), Y - L * e * math.sin(q), 2.4 * e + 0.6, 0.6, SOUL[1]); f.line(X, Y, X - L * 0.6 * e * math.cos(q), Y - L * 0.6 * e * math.sin(q), 1.3 * e + 0.5, 0.5, SOUL[3 if c else 4])
