"""His left arm when it leaves his side, to the measures of the picture: the hand open or shut is as long and as wide as the one he hangs at his thigh or shorter (12 px from the wrist, fingers together: the owner found 15 with spread fingers too large), the thumb is on
the upper side when he reaches out; limb() lays the armour of the picture's arm along a straight bone, evenly tapered (the picture's own pieces are cut for a hanging, bent arm: stretched out, the elbow bulged)."""
import math

import numpy as np

KEY = {"I": (10, 8, 11), "D": (30, 25, 29), "M": (55, 46, 50), "L": (92, 78, 74), "T": (128, 92, 58)}
TOP = 65      # the heel of the hand goes on up under the cuff, so a bent wrist never opens
WRIST = ["....IDDDDI...", "....IDMMDI...", "....IDMMDI...", "....IDMDDI...", "....IDMMDI..."]
OPEN = WRIST + ["....IDMMDI...", "...IDMMMDI...", "...IDMDDMDI..", "..IMDMMDMDI..", ".IMDIMLMLMI..", ".IMIIMIMIMDI.", "..I.IMIMIMIDI", "....IMIMIMIDI", "...ILILILI.I.", "...IMIDIMI...", "....II.IDI...", "........I...."]
SHUT = WRIST + ["....IDMMDI...", "...IDMMMDI...", "..IIMDDMDI...", ".IMIDLMLMDI..", ".IMDDMDMDDI..", "..ILLIDIDI...", "...IIIIIII..."]
REST = WRIST + ["....IDMMDI...", "...IDMMMDI...", "...IDMDMMDI..", "..IIMMDMMDI..", "..IMDMLMLDI..", "..IMIIMIMDI..", "...I.IMIMDI..", "....IMIMIDI..", "....IMIMIMI..", "....ILILII...", ".....IIII...."]      # hanging: the fingers together, a little bent


def _draw(shape: tuple, rows: list) -> np.ndarray:
    a = np.zeros(shape, np.uint8)
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != ".": a[TOP + j, 32 + i] = (*KEY[c], 255)
    return a


def opened(hand: np.ndarray) -> np.ndarray: return _draw(hand.shape, OPEN)


def shut(hand: np.ndarray) -> np.ndarray: return _draw(hand.shape, SHUT)


def loose(hand: np.ndarray) -> np.ndarray: return _draw(hand.shape, REST)


def limb(src: np.ndarray, a: tuple, b: tuple, half: list, over: float = 2.0) -> np.ndarray:
    """The pixels of src laid along the bone a -> b, as wide as half [(share of the bone, half width)] says, an ink line down both sides; over = how far it runs past each joint."""
    H, W = src.shape[:2]; yy, xx = np.mgrid[0:H, 0:W] + 0.5; L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); s = src[..., 3] > 0
    u, v = (xx - a[0]) * d[0] + (yy - a[1]) * d[1], (yy - a[1]) * d[0] - (xx - a[0]) * d[1]; out = np.zeros_like(src); h = np.interp(u / L, [k[0] for k in half], [k[1] for k in half]); on = (u > -over) & (u < L + over) & (np.abs(v) <= h)
    pts = np.argwhere(s); pu, pv = u[s], v[s]; lum = src[s][:, :3].astype(int).sum(1); body = lum > 60
    for y, x in np.argwhere(on):
        if h[y, x] - abs(v[y, x]) < 0.9: out[y, x] = (*KEY["I"], 255); continue
        near = np.abs(pu - np.clip(u[y, x], pu.min() + 1, pu.max() - 1)) < 0.8; lo, hi = pv[near].min() + 1, pv[near].max() - 1; w = lo + (hi - lo) * (v[y, x] / h[y, x] + 1) / 2
        k = np.where(near & body, np.abs(pv - w), 99.0).argmin(); out[y, x] = src[pts[k][0], pts[k][1]]
    return out


def cuff(arm: np.ndarray, b: tuple, d: tuple) -> np.ndarray:
    """The gauntlet's cuff at the end of the forearm: it flares over the wrist, a worn gold edge, a lit ridge."""
    H, W = arm.shape[:2]; yy, xx = np.mgrid[0:H, 0:W] + 0.5; u, v = (xx - b[0]) * d[0] + (yy - b[1]) * d[1], (yy - b[1]) * d[0] - (xx - b[0]) * d[1]; out = arm.copy(); wide = np.interp(u, [-6, 1.2], [3.8, 4.5])
    for y, x in np.argwhere((u > -6) & (u < 1.6) & (np.abs(v) <= wide)):
        k, e = u[y, x], wide[y, x] - abs(v[y, x]); out[y, x] = (*KEY["I" if e < 0.9 or k > 0.8 else "T" if k > -0.3 else "I" if k > -1.2 else "L" if -3.4 < k < -2.3 and v[y, x] < 0 else "M" if v[y, x] < 0.8 else "D"], 255)
    out[(u >= 1.6)] = 0; return out
