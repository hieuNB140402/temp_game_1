"""The Lantern Warlock's way in, 60 fps, one cell = one art px: python -I procession.py <full.png> <_enter.json of the rig build> <out dir>   (then pack.py)
  enter_mist  the mist he walks out of, in front of him: torn banks lit blue round the flame, blown open as he comes (0.85 s)
  enter_dead  the line of the dead behind him: hooded and bare-headed, bowed, following the light; when it leaps up they stand lit for a breath and go out into the mist (1.3 s)
The dead are his own cut parts and the Black Tide Caller's robe dyed in mist: no figure is drawn anew. Pivot of both: his place on the ground."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent / "rig" / "tools"))
import cut_parts  # noqa: E402
from PIL import Image  # noqa: E402
from soulfire import FPS, Frame, Noise, save  # noqa: E402

W, H, PX, PY = 150, 92, 62.0, 80.0
MIST = [(17, 20, 32), (29, 35, 52), (46, 56, 78), (74, 90, 116)]
GHOST = [(33, 40, 50), (42, 50, 61), (50, 60, 73), (59, 70, 85)]      # hardly more than the dark air behind them, until the light leaps up
FAINT = (40, 66, 92)
LIT = [(16, 44, 84), (22, 84, 142), (52, 146, 204), (150, 222, 246)]
LAMP = []
FLARE = 0.86


def lamp(t: float) -> tuple:
    x, y = LAMP[min(len(LAMP) - 1, int(t * 60))]
    return PX + x, PY + y


def mist() -> None:
    n = Noise(3, 12, 14); m = Noise(8, 30, 30); fr = []
    for k in range(int(0.85 * FPS)):
        f, t = Frame(W, H), k / FPS; lx, ly = lamp(t); u = t / 0.85; q = k // 2 / 30.0
        X = f.x + 34 * q; Y = f.y + 1.6 * np.sin(f.x / 9 + 3 * q)                                  # long torn banks, the wind takes them to the right
        d = 0.58 * n.at(X / 21, Y / 5.5 + 0.5 * q) + 0.42 * m.at(X / 8, Y / 2.6)
        side = np.clip((f.x - (PX - 4 + 58 * max(0.0, u - 0.05) ** 1.1)) / 24, -0.6, 1)              # it opens from the left as he comes
        top = np.clip((f.y - (PY - 66 + 6 * np.sin(f.x / 11))) / 16, -1, 1); low = np.clip((f.y - (PY - 16)) / 14, 0, 1) * 0.30
        hole = np.hypot(f.x - lx, (f.y - ly) * 0.9)
        h = 0.42 * side + 0.22 * np.minimum(0, top) * 2.4 + low + d * 1.15 - 0.62 - 0.95 * max(0.0, u - 0.25) ** 1.2 - 0.75 * np.clip(1 - hole / 10, 0, 1)
        if t < 0.07: h = h - 0.3 * (1 - t / 0.07)
        glow = np.clip(1 - (hole + 9 * (m.at(X / 5, Y / 2.6) - 0.5)) / 25, 0, 1)
        for i, lv in enumerate((0.0, 0.11, 0.24, 0.40)):
            g = h > lv; f.put(g, MIST[i]); f.put(g & (glow > 0.10), LIT[max(0, i - 1)]); f.put(g & (glow > 0.45), LIT[min(2, i)])
        f.put(f.y > PY - 1 + 7 * m.at(X / 9, 0 * Y + 0.3), (0, 0, 0), 0)                         # its foot is torn too
        if t < 0.05: f.cross(lx, ly, 3.4, LIT[2]); f.cross(lx, ly, 1.8, (240, 254, 255))            # the flame alone, before there is a man
        fr.append(f)
    save(OUT, "enter_mist", fr, FPS, (PX, PY))


def folk() -> list:
    """The pictures they are made of: (height map 0..1 of light, solid) facing left."""
    _, _, p = cut_parts.cut(SRC)
    def flat(names, shift=None):
        a = np.zeros((64, 64, 4), np.uint8)
        for n in names:
            q = np.roll(p[n], (shift or {}).get(n, (0, 0)), (0, 1)); g = q[..., 3] > 0; a[g] = q[g]
        return a
    body = ("leg_back", "leg_front", "skirt_back", "skirt_mid", "skirt_front", "torso")
    robe = np.asarray(Image.open(CANTOR).convert("RGBA")); z = robe.shape[0] // 64; robe = robe[z // 2::z, z // 2::z].copy(); robe[:, :20] = 0; robe[:, 52:] = 0; robe[:9] = 0; robe[24:35, 49:] = 0; robe[24:33, :24] = 0   # no staff, no horns, no hands
    out = [flat(body + ("arm_free_upper", "arm_free_lower", "head"), {"head": (3, -2)}), flat(body + ("head",), {"head": (5, -4), "torso": (1, -1)}), robe]
    yy, xx = np.mgrid[0:64, 0:64]
    for a, (cx, cy) in zip(out, ((33.0, 20.5), (31.0, 22.5), (33.5, 13.5))):                    # an empty hood: a hollow, narrow towards the chin
        a[(np.abs(xx - cx) / np.maximum(1.0, 3.6 - 0.22 * (yy - cy)) + np.abs(yy - cy) / 5.6 < 1) & (a[..., 3] > 0)] = (1, 1, 1, 255)
    return out


def dead() -> None:
    pics = folk(); n = Noise(5, 20, 20); r = np.random.default_rng(12); fr = []
    # picture, x of the feet from his place, depth, how tall (rows left out below the hood), the step's beat, comes at
    line = [(1, -13, -13, 3, 0.6, 0.30), (0, 5, -15, 0, 0.0, 0.22), (2, 19, -11, 9, 0.5, 0.12), (0, 32, -14, 5, 0.3, 0.16), (1, 45, -10, 12, 0.8, 0.10)]
    order = sorted(range(len(line)), key=lambda i: line[i][2])
    for k in range(int(1.3 * FPS)):
        f, t = Frame(W, H), k / FPS; lx, ly = lamp(t); flare = max(0.0, 1 - abs(t - FLARE - 0.05) / 0.11)
        for i in order:
            pic, dx, dy, cut, beat, born = line[i]; a = pics[pic]; s = t * 2.6 + beat
            x0 = PX + dx + 13 * max(0.0, 1 - t / 0.82) - 37; y0 = PY + dy - 61 + round(0.6 * math.sin(2 * math.pi * s)); sway = round(1.0 * math.sin(math.pi * s))
            ys = np.arange(64); src = np.where(ys < 26 + cut, ys - cut, ys)                       # the shorter ones lose rows between hood and hem
            b = np.where((src >= 0)[:, None, None], a[np.clip(src, 0, 63)], 0).astype(np.uint8); b[:26 + cut] = np.roll(b[:26 + cut], sway, 1)
            solid = b[..., 3] > 0; solid = solid | (np.roll(solid, 1, 1) & np.roll(solid, -1, 1)) | (np.roll(solid, 2, 1) & np.roll(solid, -2, 1)); hollow = (b[..., :3] == 1).all(2) & (b[..., 3] > 0); lum = np.where(b[..., 3] > 0, b[..., :3].astype(int).sum(2), 60)
            lum = sum(np.roll(lum, q, 0) for q in (-3, -2, -1, 0, 1, 2, 3)) // 7                      # long folds, no specks
            gx, gy = np.meshgrid(np.arange(64), np.arange(64)); X, Y = (gx + x0).astype(int), (gy + y0).astype(int)
            go = np.clip((t - FLARE - 0.05 - 0.028 * i) / 0.24, 0, 1); come = np.clip((t - born) / 0.22, 0, 1)
            q = n.at((gx + i * 9) / 5.5, (gy - 14 * t * go * 4) / 5.5)
            keep = solid & (q > go * 1.05 - 0.05 * (go == 0)) & (q < come * 1.05 + 0.02) & (q + (60 - gy) / (11 if flare > 0.4 else 34) > (0.35 if flare > 0.4 else 0.62))   # the hem is mist already
            edge = solid & ~(np.roll(solid, 1, 1) | np.roll(solid, 2, 1) | np.roll(solid, 4, 1) | np.roll(solid, 7, 1))                                                                          # the side towards the light
            tone = np.where(lum > 135, 2, np.where(lum > 78, 1, 0)); ok = keep & (X >= 0) & (X < W) & (Y >= 0) & (Y < H)
            col = np.array(GHOST)[np.where(gy < 26, tone + 1, tone)]; rim = edge | (np.roll(edge, 1, 1) & (flare > 0.35))
            col = np.where(rim[..., None], np.array(LIT)[3] if flare > 0.4 else np.array(FAINT), col)
            if flare > 0.4: col = np.where((~rim & (tone > 0))[..., None], np.array(LIT)[1 if dx > 25 else 2], col)
            col = np.where(hollow[..., None], np.array(LIT[0] if flare > 0.4 else (24, 29, 38)), col); back = solid & ~np.roll(solid, -1, 1)
            col = np.where((back & ~rim)[..., None], np.array(MIST[0] if flare > 0.4 else (27, 33, 43)), col)                            # a dark back parts one from the next
            f.a[Y[ok], X[ok]] = np.concatenate([col[ok], np.full((int(ok.sum()), 1), 255)], 1).astype(np.uint8)
            if 0 < go < 1:                                                                                                  # what leaves them drifts off as threads
                for j in range(7):
                    q0 = r.uniform(0, 1) * 0 + (j * 0.37 + i * 0.21) % 1; yy = y0 + 14 + 44 * q0 - 9 * go; xx = x0 + 34 + 12 * ((j * 0.61) % 1) + 22 * go; L = 7 * (1 - go) + 1
                    f.line(xx, yy, xx + L, yy - 1.2, 1.7 * (1 - go) + 0.5, 0.5, LIT[1] if j % 3 else LIT[2])
        g = Noise(2, 18, 3).at((f.x + 22 * t) / 9, f.y / 4.5); lo = np.clip(1 - np.abs(f.y - PY + 5) / 6.5, 0, 1)                # the mist they stand in
        fade = min(1.0, t / 0.12) * (1 - np.clip((t - 0.9) / 0.4, 0, 1)); hh = lo * 0.7 + g * 0.6 - 0.62 - 0.6 * (1 - fade) - np.clip((PX + 6 - f.x) / 26, 0, 1)
        for i, lv in enumerate((0.0, 0.12, 0.26)): f.put(hh > lv, MIST[i + 1])
        fr.append(f)
    save(OUT, "enter_dead", fr, FPS, (PX, PY))


SRC, OUT = Path(sys.argv[1]), Path(sys.argv[3]); LAMP.extend(json.loads(Path(sys.argv[2]).read_text()))
CANTOR = Path(__file__).parent.parent.parent / "enemy_cantor" / "source" / "robe.png"
mist(); dead()
