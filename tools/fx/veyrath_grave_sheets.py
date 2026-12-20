#!/usr/bin/env python3
"""Pixel sheets for Veyrath's Mưa Khí Mộ Địa (skill 6) that the kit does not have, in FxFlip's format (sheet.png + sheet.json):

  grave_phantom   the phantom of his own scythe (the rig's scythe part, recoloured to the kit's violet ramp, the blade laid level with
                  its tip forward) at the head of a flat crescent sweep that trails behind it; 7 frames: it flickers in, burns, frays.
  grave_phantom_ghost  the same, darker and half dithered: the afterimages that follow it along its path.
  grave_shard     the phantom breaking on a parry: violet blade shards flung apart (6 frames).

Usage: python3 tools/fx/veyrath_grave_sheets.py <rig dir with scythe.png> <out root (assets/sprites/vfx/enemy_veyrath)>
Art px = one sheet pixel (FxFlip draws it at "px" screen pixels). Deterministic.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

RAMP = [(42, 16, 56), (90, 31, 110), (148, 80, 216), (200, 75, 255), (244, 214, 255)]   # 2a1038 5a1f6e 9450d8 c84bff f4d6ff
PINK = (255, 77, 155)   # ff4d9b, the sweep's outer edge
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def ghost(scythe: np.ndarray, dark: bool) -> np.ndarray:
    """The scythe recoloured by brightness onto the violet ramp (hard alpha); its outline pixels the darkest step."""
    a = scythe[..., 3] > 128
    lum = scythe[..., :3].astype(float) @ np.array([0.3, 0.55, 0.15])
    out = np.zeros(scythe.shape, np.uint8)
    lo, hi = np.percentile(lum[a], 10), np.percentile(lum[a], 95)
    k = np.clip((lum - lo) / max(1.0, hi - lo), 0, 1)
    idx = np.clip((2 + k * 2.99).astype(int), 2, 4)   # a bright ghost: violet to pale lilac
    if dark:
        idx = np.clip(idx - 1, 1, 3)
    edge = a & ~(np.pad(a, 1)[2:, 1:-1] & np.pad(a, 1)[:-2, 1:-1] & np.pad(a, 1)[1:-1, 2:] & np.pad(a, 1)[1:-1, :-2])
    idx[edge] = 0
    for i, c in enumerate(RAMP):
        m = a & (idx == i)
        out[m, :3] = c
    out[a, 3] = 255
    return out


def rotate(img: np.ndarray, deg: float) -> np.ndarray:
    im = Image.fromarray(img, "RGBA").rotate(-deg, resample=Image.NEAREST, expand=True)
    return np.asarray(im).copy()


def paste(dst: np.ndarray, src: np.ndarray, x: int, y: int) -> None:
    h, w = src.shape[:2]
    m = src[..., 3] > 0
    sub = dst[y:y + h, x:x + w]
    sub[m[:sub.shape[0], :sub.shape[1]]] = src[:sub.shape[0], :sub.shape[1]][m[:sub.shape[0], :sub.shape[1]]]


def trail(w: int, h: int, mask: np.ndarray, ox: int, oy: int, length: int, fade: float, dark: bool) -> np.ndarray:
    """Speed streaks behind the phantom (to the right): every row of the ghost's blade drags a dithered streak whose length follows
    the blade's thickness there, bright near the blade, violet, then gone."""
    out = np.zeros((h, w, 4), np.uint8)
    rows = np.nonzero(mask.any(axis=1))[0]
    for r in rows:
        if r % 2 and not dark:
            continue   # streaks on every other row: speed lines, not a slab
        xs = np.nonzero(mask[r])[0]
        right = ox + int(xs.max())
        y = oy + int(r)
        if not 0 <= y < h:
            continue
        ln = int(length * (0.55 + 0.45 * math.sin(r * 1.7) ** 2))
        for k in range(ln):
            x = right + 1 + k
            if x >= w:
                break
            u = k / max(1, ln)
            if BAYER[y % 4, x % 4] > (1.0 - u) * 1.3 - fade:
                continue
            c = RAMP[4] if u < 0.12 and not dark else (PINK if u < 0.3 and not dark else (RAMP[3] if u < 0.6 else RAMP[2]))
            out[y, x, :3] = c
            out[y, x, 3] = 255
    return out


def dither(img: np.ndarray, keep: float, phase: int = 0) -> np.ndarray:
    out = img.copy()
    hh, ww = out.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww]
    drop = BAYER[(yy + phase) % 4, (xx + phase) % 4] >= keep
    out[drop, 3] = 0
    return out


def write(out_dir: Path, frames: list, ms: list, pivot: tuple) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    h, w = frames[0].shape[:2]
    sheet = np.zeros((h, w * len(frames), 4), np.uint8)
    for i, f in enumerate(frames):
        sheet[:, i * w:(i + 1) * w] = f
    Image.fromarray(sheet, "RGBA").save(out_dir / "sheet.png")
    meta = {"frames": [{"filename": "%s %d" % (out_dir.name, i), "frame": {"x": i * w, "y": 0, "w": w, "h": h}, "duration": d}
                       for i, d in enumerate(ms)],
            "meta": {"image": "sheet.png", "size": {"w": w * len(frames), "h": h}, "loop": False, "pivot": list(pivot), "additive": False}}
    (out_dir / "sheet.json").write_text(json.dumps(meta, indent=1))


def main() -> None:
    rig, root = Path(sys.argv[1]), Path(sys.argv[2])
    big = np.asarray(Image.open(rig / "scythe.png").convert("RGBA"))
    art = np.asarray(Image.fromarray(big, "RGBA").resize((big.shape[1] // 4, big.shape[0] // 4), Image.NEAREST)).copy()
    W, H = 120, 66
    for name, dark in (("grave_phantom", False), ("grave_phantom_ghost", True)):
        g = rotate(ghost(art, dark), 75.0)            # a reaper's scythe: the haft hangs down, the blade lies level, its tip forward (left)
        ys, xs = np.nonzero(g[..., 3])
        g = g[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        gh, gw = g.shape[:2]
        gx, gy = 1, (H - gh) // 2
        blade = g[..., 3] > 0
        blade[int(gh * 0.45):] = False                # only the blade's rows drag streaks (not the haft)
        frames = []
        for i, (ln, fade, keep) in enumerate([(18, 0.3, 0.5), (34, 0.1, 1.0), (50, 0.0, 1.0), (62, 0.05, 1.0), (70, 0.2, 1.0),
                                              (70, 0.45, 0.5), (70, 0.7, 0.25)]):
            f = np.zeros((H, W, 4), np.uint8)
            if not dark:   # the afterimages are the scythe alone
                paste(f, trail(W, H, blade, gx, gy, ln, fade, dark), 0, 0)
            body = g if i % 2 == 0 or dark else np.where(g[..., 3:] > 0, np.concatenate([np.clip(g[..., :3].astype(int) + 24, 0, 255).astype(np.uint8), g[..., 3:]], -1), g)
            paste(f, body, gx, gy)
            if keep < 1.0 or dark:
                f = dither(f, keep * (0.5 if dark else 1.0), i)
            frames.append(f)
        # the pivot: the blade's middle (FxFlip puts it on the point it is played at)
        by = gy + int(np.nonzero(blade.any(axis=1))[0].mean())
        write(root / name, frames, [40, 40, 40, 45, 50, 60, 70], (gx + gw * 0.4, by))
    # the shards of a parried phantom
    rng = np.random.default_rng(6)
    W2, H2 = 64, 64
    shards = [(rng.uniform(0, 2 * math.pi), rng.uniform(0.6, 1.0), int(rng.integers(2, 5)), int(rng.integers(1, 3))) for _ in range(16)]
    frames = []
    for i in range(6):
        f = np.zeros((H2, W2, 4), np.uint8)
        r = 4 + i * 5.0
        for ang, sp, ln, th in shards:
            cx, cy = W2 / 2 + math.cos(ang) * r * sp, H2 / 2 + math.sin(ang) * r * sp * 0.8 + i * i * 0.4
            for k in range(ln):
                for j in range(th):
                    x, y = int(cx + math.cos(ang) * k), int(cy + math.sin(ang) * k + j)
                    if 0 <= x < W2 and 0 <= y < H2:
                        f[y, x, :3] = RAMP[4] if k == 0 else (RAMP[3] if i < 3 else RAMP[2])
                        f[y, x, 3] = 255
        if i >= 4:
            f = dither(f, 0.5 if i == 4 else 0.25, i)
        frames.append(f)
    write(root / "grave_shard", frames, [40, 50, 60, 70, 80, 90], (W2 / 2, H2 / 2))
    print("sheets written to", root)


if __name__ == "__main__":
    main()
