"""The black moon on the Eclipse Cantor's staff, 60 fps, one cell = one art px: python -I moon.py <source dir> <out dir>
  staff_moon  the owner's drawing (disc and white rim kept cell by cell); its violet rays breathe: each grows and sinks on its own beat, a cinder comes off a tip now and
              then, and the pale spot walks round the rim (2.4 s loop, 12 pictures a second; pivot = the rig point "moon")
  moon_flare  the same with its rays leaping out (0.8 s loop): he draws on it"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent / "rig" / "tools"))
import cut_parts  # noqa: E402
import fxkit as fk  # noqa: E402

DEEP, VIOLET, BRIGHT, PINK = (30, 15, 52), (56, 27, 88), (104, 60, 148), (176, 98, 164)
CX, CY, W = 10.0, 14.5, 26


def moon(name: str, N: int, W: int, more: float) -> None:
    """The living staff head: rays `more` px longer than drawn."""
    _, _, parts, _ = cut_parts.cut(Path(sys.argv[1])); P = 16; orb = np.pad(parts["orb"], ((P, P), (P, P), (0, 0))); STEP = 5; frames = []; ox, oy = int(CX) - W // 2 + P, int(CY) - W // 2 + P
    lum = orb[..., :3].astype(int).sum(2); on = orb[..., 3] > 0; yy, xx = np.mgrid[-P:64 + P, -P:64 + P]; dx, dy = xx + 0.5 - CX, yy + 0.5 - CY; rad = np.hypot(dx, dy); ang = np.arctan2(dy, dx)
    core = on & (rad <= 4.6); rim = on & (lum > 560)
    tips = [(math.atan2(y + 0.5 - CY, x + 0.5 - CX), math.hypot(x + 0.5 - CX, y + 0.5 - CY)) for x, y in ((8, 5), (14, 8), (17, 13), (15, 19), (5, 20), (1, 15), (4, 9), (13, 18))]
    class F: pass
    for i in range(N):
        T = (i // STEP) * STEP / N * 2 * math.pi; a = np.zeros((W, W, 4), np.uint8)
        def put(m, col): q = m[oy:oy + W, ox:ox + W]; a[q] = (*col, 255)
        body = 5.5 + more * 0.3 + 0.55 * np.sin(ang * 5 + T) + 0.4 * np.sin(ang * 3 - 2 * T); put(rad <= body, DEEP); put((rad <= body - 0.9), VIOLET)
        for k, (t, R) in enumerate(tips):
            L = R + 0.2 + more + (1.5 + more * 0.35) * math.sin(T * (1 + k % 2) + k * 2.1); d = (ang - t + math.pi) % (2 * math.pi) - math.pi; across = np.abs(rad * np.sin(d)); along = rad * np.cos(d); w = np.clip((2.1 + more * 0.15) * (1 - along / L), 0, None)
            put((along > 3) & (along <= L) & (across <= w + 0.42) & (np.abs(d) < 1.2), DEEP); put((along > 3) & (along <= L - 2.2) & (across <= w * 0.62), VIOLET)
            u = (i / N * 2 + k * 0.37) % 2                                     # a cinder off the tip
            if u < 0.5: r2 = L + 1 + u * 7; x, y = int(CX + r2 * math.cos(t)), int(CY + r2 * math.sin(t) - u * 3); put((xx == x) & (yy == y), BRIGHT if u < 0.2 else VIOLET)
        glow = (rad <= 5.4 + 0.3 * math.sin(T)) & (np.sin(ang * 2 - T) > 0.35); put(glow, BRIGHT)
        spot = -math.pi / 2 + T; near = np.abs((ang - spot + math.pi) % (2 * math.pi) - math.pi); put((rad > 3.9) & (rad <= 5.2) & (near < 0.24), PINK)
        c = core | rim; sub = c[oy:oy + W, ox:ox + W]; a[sub] = orb[oy:oy + W, ox:ox + W][sub]
        f = F(); f.a = a; frames.append(f)
    fk.save(Path(sys.argv[2]), name, frames, 60, (CX + P - ox, CY + P - oy), True)


moon("staff_moon", 144, 26, 0.0); moon("moon_flare", 48, 44, 5.0)


def palm() -> None:
    """palm_moon: the small dead moon he holds in his hand (0.6 s loop)."""
    fr = []; W = 24
    for k in range(36):
        f = fk.Frame(W, W); T = k // 3 * 3 / 36 * 2 * math.pi; dx, dy = f.x - 12, f.y - 12; rad = np.hypot(dx, dy); ang = np.arctan2(dy, dx)
        for i in range(6): a = i * math.pi / 3 + 0.3 * math.sin(T); L = 6.2 + 1.8 * math.sin(T * (1 + i % 2) + i * 2.2); d = (ang - a + math.pi) % (2 * math.pi) - math.pi; al = rad * np.cos(d); f.put((al > 0) & (al < L) & (np.abs(rad * np.sin(d)) < 1.7 * (1 - al / L) + 0.5), VIOLET)
        f.put(rad <= 4.0, BRIGHT); f.put(rad <= 3.2, (246, 238, 255)); f.put(rad <= 2.3, (10, 8, 16)); fr.append(f)
    fk.save(Path(sys.argv[2]), "palm_moon", fr, 60, (12, 12), True)


palm()
