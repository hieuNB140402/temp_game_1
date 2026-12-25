"""The black tide's standing sheets, 60 fps, one cell = one art px: python -I tide.py <source dir> <out dir>
  staff_moon   the owner's dead moon (disc and white rim kept cell by cell) with black water turning round it in five curved tongues, moonlit on their backs (2.4 s loop)
  moon_flare   the same with the water flung wide (0.8 s loop)
  tide_pool    the pool he hangs over: it laps, carries slow streaks of light, and rings open where the drop falls (2.4 s loop; pivot = his feet)
  tide_drop    one drop off the moon, down into the pool (same loop)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent / "rig" / "tools"))
import cut_parts  # noqa: E402
import fxkit as fk  # noqa: E402

INK, ABYSS, TIDE, SURGE, MOON, FOAM = (9, 10, 20), (21, 23, 50), (41, 43, 90), (82, 78, 148), (154, 160, 214), (230, 236, 252)
CX, CY = 10.0, 14.5
TAU = 2 * math.pi


def moon(name: str, N: int, W: int, reach: float, turns: int, STEP: int = 4) -> None:
    _, _, parts, _ = cut_parts.cut(Path(sys.argv[1])); P = 16; orb = np.pad(parts["orb"], ((P, P), (P, P), (0, 0))); ox, oy = int(CX) - W // 2 + P, int(CY) - W // 2 + P; frames = []
    lum = orb[..., :3].astype(int).sum(2); on = orb[..., 3] > 0; yy, xx = np.mgrid[-P:64 + P, -P:64 + P]; r0 = np.hypot(xx + 0.5 - CX, yy + 0.5 - CY); keep = ((on & (r0 <= 4.6)) | (on & (lum > 560)))[oy:oy + W, ox:ox + W]; art = orb[oy:oy + W, ox:ox + W]
    A = 5
    for i in range(N):
        u = (i // STEP) * STEP / N; f = fk.Frame(W, W); dx, dy = f.x - (CX + P - ox), f.y - (CY + P - oy); rad = np.hypot(dx, dy); ang = np.arctan2(dy, dx); spin = u * TAU * turns / A
        f.put(rad <= 6.6 + 0.4 * np.sin(ang * 3 + u * TAU), INK); f.put(rad <= 5.7, ABYSS)
        for lay, (grow, col) in enumerate(((0.75, INK), (0.0, ABYSS), (-0.75, TIDE))):
            for k in range(A):
                L = reach * (1.0 + 0.24 * math.sin(u * TAU * 2 + k * 2.4)) ; s = np.clip((rad - 4.8) / L, 0, 1.3); c = spin + k * TAU / A + 1.5 * s                  # each tongue leans further round the further out it is
                off = (ang - c + math.pi) % TAU - math.pi; w = 2.5 * np.clip(1 - s, 0, None) ** 0.75 + grow; f.put((rad > 4.4) & (s < 1.0 + 0.06 * (lay == 0)) & (np.abs(off) * rad <= w), col)
                if lay == 2: f.put((rad > 5.4) & (s < 0.72) & (off * rad > -w - 0.9) & (off * rad <= -w + 0.35), SURGE); f.put((rad > 5.4) & (s < 0.3) & (off * rad > -w - 0.5) & (off * rad <= -w + 0.3), MOON)
        f.a[keep] = art[keep]; near = np.abs((ang - (-math.pi / 2 + u * TAU) + math.pi) % TAU - math.pi); f.put((rad > 3.9) & (rad <= 5.2) & (near < 0.22), MOON); frames.append(f)
    fk.save(Path(sys.argv[2]), name, frames, 60, (CX + P - ox, CY + P - oy), True)


DROP, LAND = 0.10, 0.42           # of the loop: it leaves the moon, it meets the water
TIP = -19.0                       # the pool under the staff head, from his feet


def pool() -> None:
    N, W, H = 144, 80, 16; frames = []; cx, cy = 44.0, 7.0
    for i in range(N):
        u = (i // 5) * 5 / N; T = u * TAU; f = fk.Frame(W, H); dx, dy = f.x - cx, (f.y - cy) * 5.2; ang = np.arctan2(dy, dx); rad = np.hypot(dx, dy); edge = 29.5 + 1.5 * np.sin(ang * 2 + T) + 1.3 * np.sin(ang * 5 - 2 * T) + 1.4 * np.sin(ang * 9 + T) + 1.0 * np.sin(f.x * 0.9 + 2 * T)
        f.put(rad <= edge, INK); f.put((rad <= edge - 3.4), ABYSS); f.put(rad <= edge * 0.62 + 2 * np.sin(ang * 4 - T), INK)
        flow = np.sin(f.x * 0.21 + np.floor(f.y) * 2.3 - T) + np.sin(f.x * 0.11 - np.floor(f.y) * 1.1 + T); f.put((rad <= edge - 3) & (flow > 1.25), TIDE); f.put((rad <= edge - 4) & (flow > 1.72), SURGE)
        front = (rad <= edge) & (rad > edge - 5.0) & (dy > 7); f.put(front, TIDE); f.put(front & (np.sin(f.x * 0.33 - T) > 0.35), SURGE); f.put(front & (np.sin(f.x * 0.33 - T) > 0.93), MOON)
        for d0, c in ((0.0, MOON), (0.10, SURGE)):                                # rings from the drop
            a = (u - LAND - d0) % 1.0
            if a < 0.42: q = a / 0.42; R = 1.5 + 12 * q ** 0.7; rr = np.hypot(f.x - cx - TIP, (f.y - cy + 0.5) * 4.0); f.put((np.abs(rr - R) < 0.9 + 0.5 * (1 - q)) & (rad <= edge - 1) & (np.sin(np.arctan2((f.y - cy + 1), f.x - cx - TIP) * 5 + d0 * 20) > -0.9 + 1.7 * q), c if q < 0.45 else TIDE)
        frames.append(f)
    fk.save(Path(sys.argv[2]), "tide_pool", frames, 60, (cx, cy), True)


def drop() -> None:
    N, W, H = 144, 9, 58; frames = []
    for i in range(N):
        u = i / N; f = fk.Frame(W, H); y0 = 6.0
        if u < DROP: L = 3.5 * (u / DROP); f.put((np.abs(f.x - 4.5) < 1) & (f.y > y0) & (f.y < y0 + L), TIDE); f.put((np.abs(f.x - 4.5) < 0.6) & (np.abs(f.y - y0 - L) < 0.6), MOON)
        elif u < LAND:
            q = (u - DROP) / (LAND - DROP); y = y0 + 3.5 + (H - 14.5) * q * q; f.put((np.abs(f.x - 4.5) < 1) & (f.y > y - 2.5 - 3 * q) & (f.y <= y), TIDE); f.put((np.abs(f.x - 4.5) < 1.1) & (np.abs(f.y - y) < 1), SURGE); f.put((np.abs(f.x - 4.5) < 0.6) & (np.abs(f.y - y) < 0.6), FOAM)
        elif u < LAND + 0.09:                                                       # its crown
            q = (u - LAND) / 0.09
            for s in (-1, 1): x, y = 4.5 + s * (0.8 + 2.6 * q), H - 7.5 - 9 * q * (1 - q) * 1.6; f.put((np.abs(f.x - x) < 0.6) & (np.abs(f.y - y) < 0.6), MOON)
            f.put((np.abs(f.x - 4.5) < 0.6) & (f.y > H - 8 - 4 * (1 - q)) & (f.y < H - 6), SURGE)
        frames.append(f)
    fk.save(Path(sys.argv[2]), "tide_drop", frames, 60, (4.5, 0.0), True)


moon("staff_moon", 144, 34, 6.2, 1); moon("moon_flare", 48, 52, 12.5, 1, 3); pool(); drop()
