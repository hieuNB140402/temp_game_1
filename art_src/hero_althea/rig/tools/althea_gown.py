"""Althea in the owner's gown (his picture of 2026-12-26, on the kit's own 80 x 80 grid: source/gown/althea_gown_80x80.png, the paper taken off).
Above the waist it is the kit's drawing cell for cell; new are the hair's long locks, the sparks round the orb, the gown and the crossed legs. cut() takes those out of the picture
and draws what another part hides, so that nothing opens when they move:
  leg_back_*   the leg she stands on (hip on screen left, its toe on the floor); leg_front_*  the one crossed over it, its boot drawn up behind
  skirt_front  the short skirt with the slit, over the thighs; gown  the long cloth behind the legs, one sheet; hair_back  the kit's hair with the new locks"""
import numpy as np
from PIL import Image

HIP = {"front": (43, 44), "back": (36.5, 46)}
KNEE = {"front": (40, 53.5), "back": (37.5, 54)}
SOLE = {"front": (48.5, 65), "back": (46.5, 75)}
# row: (first, last) cell of each leg in the picture
FRONT = {42: (41, 43), 43: (40, 44), 44: (40, 45), 45: (39, 46), 46: (39, 46), 47: (38, 46), 48: (38, 45), 49: (38, 44), 50: (38, 43), 51: (37, 43), 52: (37, 42), 53: (37, 43), 54: (37, 44),
         55: (39, 45), 56: (40, 45), 57: (40, 46), 58: (42, 46), 59: (42, 48), 60: (42, 48), 61: (43, 48), 62: (44, 49), 63: (44, 50), 64: (46, 50), 65: (47, 50), 66: (47, 50), 67: (48, 49)}
BACK = {45: (36, 38), 46: (35, 38), 47: (35, 37), 48: (34, 37), 49: (34, 37), 50: (34, 37), 51: (34, 36), 52: (34, 36), 53: (35, 36), 54: (35, 36), 55: (36, 38), 56: (37, 39), 57: (37, 39),
        58: (38, 41), 59: (38, 41), 60: (38, 41), 61: (39, 42), 62: (39, 43), 63: (39, 43), 64: (40, 43), 65: (40, 44), 66: (41, 44), 67: (42, 45)}
STOCK, DARK, INK = (0x48, 0x28, 0x39, 255), (0x24, 0x16, 0x34, 255), (0x1A, 0x11, 0x27, 255)
HANG = {"gown": dict(top=7, rows=22, sway=1.3, lift=0.9, speed=2.1, phase=0.0, side=0, half_w=24),
        "hair_back": dict(top=8, rows=34, sway=0.7, lift=0.35, speed=1.8, phase=1.7, side=-1, still=1)}
FLOOR = 4.0


def blank(): return np.zeros((80, 80, 4), np.uint8)


def cut(src, kit, kit_hair, kit_staff):
    """src, kit: 80 x 80 x 4; kit_hair, kit_staff: the kit's parts laid on the same canvas."""
    a = src.copy(); on = a[..., 3] > 0; kon = kit[..., 3] > 0; out = {}
    fr, ba = np.zeros((80, 80), bool), np.zeros((80, 80), bool)
    for m, spans in ((fr, FRONT), (ba, BACK)):
        for y, (p, q) in spans.items(): m[y, p:q + 1] = True
    ba[68:, 41:50] = True
    fr &= on; ba &= on & ~fr
    def leg(m, lo, hi):
        im = blank(); k = m.copy(); k[:lo] = False; k[hi + 1:] = False; im[k] = a[k]; return im
    out["leg_front_upper"], out["leg_front_lower"] = leg(fr, 0, 56), leg(fr, 52, 79)
    up, lw = leg(ba, 0, 57), leg(ba, 52, 79)
    for im, lo, hi in ((up, 45, 57), (lw, 52, 61)):                 # the leg behind, whole where the other crosses it
        for y in range(lo, hi + 1):
            p, q = BACK[y]; far = max(q, int(round(np.interp(y, [45, 50, 54, 58, 61], [41, 40, 40.4, 42, 43]))))
            for x in range(p, far + 1):
                if not im[y, x, 3]: im[y, x] = INK if x == far else STOCK
    out["leg_back_upper"], out["leg_back_lower"] = up, lw
    # hair
    hair = kit_hair.copy(); yy, xx = np.mgrid[:80, :80]; new = on & ~kon
    lock = new & (((xx < 25) & (yy > 23) & (yy < 43)) | ((xx > 45) & (yy > 21) & (yy < 42)) | ((xx >= 55) & (yy > 28) & (yy < 46)) | ((xx >= 57) & (yy > 28) & (yy < 49)))
    hair[lock] = a[lock]
    for y in range(33, 42):                                          # behind the sleeve, so the lock hangs from her head and not from the air
        for x in range(46, 60):
            if not hair[y, x, 3] and (kon[y, x] or on[y, x]): hair[y, x] = (0x33, 0x1F, 0x3B, 255) if (x + y // 3) % 5 else (0x27, 0x18, 0x31, 255)
    out["hair_back"] = hair
    # sparks round the orb
    sp = blank(); m = new & (xx < 25) & (yy < 24); m &= a[..., 2].astype(int) > a[..., 1].astype(int) + 60; sp[m] = a[m]; out["sparks"] = sp
    # the short skirt
    f = blank(); m = on & (yy >= 38) & (yy <= 47) & ~fr & ~ba
    edge = {38: (36, 46), 39: (35, 46), 40: (34, 47), 41: (33, 48), 42: (32, 49), 43: (31, 49), 44: (30, 50), 45: (30, 50), 46: (30, 49), 47: (31, 34)}
    for y in range(38, 48): p, q = edge[y]; m[y, :p] = False; m[y, q + 1:] = False
    f[m] = a[m]; f[44:47, 47:50] = np.where(a[44:47, 47:50, 3:] > 0, a[44:47, 47:50], 0); out["skirt_front"] = f
    # the long cloth: everything else below the waist, whole behind legs, staff and short skirt
    g = blank(); region = on & (yy >= 44) & ~lock & ~((xx < 27) & (yy < 48)) & ~((yy >= 67) & (xx >= 41) & (xx < 50)) & ~((xx >= 55) & (yy < 46)) & ~((xx >= 57) & (yy < 49))
    hide = fr | ba | (kit_staff[..., 3] > 0) | (m & (yy < 48)); keep = region & ~hide; g[keep] = a[keep]
    for y in range(42, 68):
        xs = np.nonzero(region[y])[0]
        if not len(xs): xs = np.array([33, 48])
        for x in range(xs.min(), xs.max() + 1):
            if g[y, x, 3] or not (hide[y, x] or (y < 48 and 31 <= x <= 49)): continue
            c = None
            for d in range(1, 14):                                   # the nearest violet of the same row
                for s in ((-d, d) if (y // 4) % 2 else (d, -d)):
                    if 0 <= x + s < 80 and keep[y, x + s] and c is None:
                        q = a[y, x + s]
                        if q[2] > q[0] + 8 and 45 < int(q[2]) < 150: c = q
            g[y, x] = c if c is not None and not (fr | ba)[y, x] else DARK
    out["gown"] = g
    return out
