"""twin.py <source dir>: syzareth_124.png -> total.png (the same pixels on the 128 canvas) and twin.png, the same figure with the sun's half of gold and the moon's half of silver.
Only colours change, never a pixel's place, so one cut serves both forms."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

GOLD = [(34, 14, 10), (74, 34, 16), (124, 62, 22), (178, 98, 32), (226, 146, 50), (252, 198, 96)]            # skin, dark to lit
SILVER = [(18, 17, 30), (40, 40, 62), (70, 73, 102), (108, 114, 146), (158, 167, 198), (212, 221, 244)]
SUN = [(120, 42, 14), (186, 80, 18), (238, 132, 30), (255, 180, 58), (255, 220, 124), (255, 246, 206)]       # what burns
MOON = [(44, 34, 84), (74, 64, 138), (114, 114, 192), (160, 172, 232), (208, 220, 252), (250, 252, 255)]
STEPS = np.array([26, 33, 46, 68, 104])      # how bright a dark pixel of the body must be for each next tone
HOT = np.array([48, 78, 112, 150, 200])


def seam(y: np.ndarray) -> np.ndarray:
    """Where the halves meet, by height: the middle of the corona, of the skull, of the ring in the chest, of the hips."""
    return np.interp(y, [0, 24, 34, 44, 48, 58, 70, 90, 128], [61, 60, 56, 56, 56, 56, 57, 58, 58])


def main() -> None:
    d = Path(sys.argv[1]); a = np.zeros((128, 128, 4), np.uint8)
    a[3:127, 2:126] = np.asarray(Image.open(d / "redraw_2026_12_25/syzareth_124.png").convert("RGBA")); Image.fromarray(a).save(d / "total.png")
    on = a[..., 3] > 0; c = a[..., :3].astype(int); lum = (c * [30, 59, 11]).sum(-1) // 100
    raw = (np.asarray(Image.open(d / "redraw_2026_12_25/owner_128.png").convert("RGB")).astype(int) * [30, 59, 11]).sum(-1) // 100      # the finer shades before the palette
    fine = np.where(raw < 120, raw, lum); warm = c[..., 0] - c[..., 2]
    yy, xx = np.mgrid[0:128, 0:128]; left = xx + 0.5 < seam(yy + 0.5)
    left[62:72, 82:92] = False
    o = a.copy(); lit = np.zeros((128, 128), int)
    p = np.pad(on, 1); edge = on & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    fire = on & (warm > 48) & (c[..., 0] > 70)
    bone = np.zeros_like(on); bone[28:45, 51:62] = (~fire & (lum > 34))[28:45, 51:62]; bone[24:28, 54:58] = (~fire & (lum > 60))[24:28, 54:58]; bone[40:45, 59:62] = False
    void = np.hypot(xx + .5 - 61, yy + .5 - 24) < 11; void &= on & ~fire & (lum < 48) & (yy < 36)                       # the disc stays black
    void |= on & (np.hypot(xx + .5 - 56, yy + .5 - 53) < 3.6) & (lum < 48)
    for m, skin, burn in ((left, GOLD, SUN), (~left, SILVER, MOON)):
        k = np.searchsorted(STEPS, fine); k = np.where(edge, np.maximum(0, k - 1), np.maximum(1, k))                       # his skin takes light, its outline stays dark
        q = m & on & ~fire & ~bone & ~void; o[q, :3] = np.array(skin)[k[q]]
        q = m & fire; o[q, :3] = np.array(burn)[np.searchsorted(HOT, lum[q])]
    face = np.zeros_like(on); face[29:44, 51:61] = on[29:44, 51:61]; face |= bone; o[face] = a[face]                       # his skull is bone in both forms, its eyes burn
    for m, t in ((left, (12, 8, 8)), (~left, (10, 9, 18))): o[void & m, :3] = t
    Image.fromarray(o).save(d / "twin.png"); print("twin colours", len(np.unique(o[on][:, :3], axis=0)))


if __name__ == "__main__":
    main()
