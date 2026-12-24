"""The kit's own sword, drawn afresh for every angle it can have on the screen (the owner keeps its look; turning the one picture made saw teeth of its staircase).
model() reads the leaning picture into the sword's own axes: along it (u, art px from the hand) and across it (v): the lit edge, the bright flat, the dark
groove, the lower steel, each with its colours from guard to point, and the hilt. draw(deg) lays that on the pixel grid at an angle, inked round as the kit
inks it. At the kit's own angle the kit's picture itself is used."""
import math

import numpy as np

REST = 25.92
INK, INK2 = (24, 17, 27), (18, 14, 19)
HILT = {"grip": ((0x54, 0x3b, 0x39), (0x5e, 0x3b, 0x35), (0x38, 0x23, 0x23)), "pommel": ((0xe2, 0xa5, 0x7f), (0x88, 0x56, 0x46), (0x5e, 0x3b, 0x35)),
        "guard": ((0xe2, 0xac, 0x89), (0xba, 0x88, 0x67), (0x96, 0x65, 0x4f), (0x67, 0x44, 0x3c))}
GUARD, TIP = 5.2, 39.6


def axes(deg):
    q = math.radians(deg); return math.cos(q), math.sin(q)


def model(kit, pivot):
    """Colours of the four bands of the blade along u, from the kit's picture (h, w, 4), smoothed over their neighbours."""
    c, s = axes(REST); ys, xs = np.nonzero(kit[..., 3] > 128); rgb = kit[ys, xs, :3].astype(float)
    dx, dy = xs + 0.5 - pivot[0], ys + 0.5 - pivot[1]; u, v = dx * c + dy * s, -dx * s + dy * c; lum = rgb.mean(1); warm = rgb[:, 0] - rgb[:, 2]
    on = (u > GUARD + 2.5) & (lum > 62) & (warm < 25); mid = float(np.median(v[on])); bands = np.clip(np.floor(v - mid + 2), 0, 3).astype(int); out = []
    for b in range(4):
        row = []
        for k in range(44):
            m = on & (bands == b) & (np.abs(u - k - 0.5) < 2.0)
            row.append(np.median(rgb[m], 0) if m.any() else (row[-1] if row else np.array([120, 126, 136.0])))
        out.append(row)
    return {"mid": mid, "bands": out}


def draw(m, deg, size=101, cut=None, zoom=1):
    """(picture size x size, the hand's place in it). zoom: that many pixels to an art pixel (the giant of Bastion Verdict)."""
    p = size / 2.0; c, s = axes(deg); yy, xx = np.mgrid[0:size, 0:size]; dx, dy = (xx + 0.5 - p) / zoom, (yy + 0.5 - p) / zoom
    u, v = dx * c + dy * s, -dx * s + dy * c - m["mid"]; a = np.zeros((size, size, 4), np.uint8); body = np.zeros((size, size), bool)
    def put(mask, col): a[mask] = (*[int(round(q)) for q in col], 255); body[mask] = True
    # the blade: four bands, the point drawn in from the lit side's back
    half = np.where(u > TIP - 7, np.clip((TIP - u) / 7 * 2.0 + 0.25, 0, 2), 2.0)
    blade = (u > GUARD) & (u < TIP) & (np.abs(v) < half); band = np.clip(np.floor(v / np.maximum(half, 0.5) * 2 + 2), 0, 3).astype(int); k = np.clip(u.astype(int), 0, 43)
    for b in range(4):
        for i in np.unique(k[blade & (band == b)]): put(blade & (band == b) & (k == i), m["bands"][b][i])
    put(blade & (u < GUARD + 4.5) & (np.abs(v - 0.2) < 0.75), HILT["guard"][2])
    # the hilt
    g = (u > -7.5) & (u < GUARD) & (np.abs(v + 0.1) < 0.8); put(g, HILT["grip"][0]); put(g & (v > 0.1), HILT["grip"][2]); put(g & (np.floor(u / 1.6) % 2 == 0) & (v <= 0.1), HILT["grip"][1])
    r = np.hypot(u + 7.6, v); put(r < 1.55, HILT["pommel"][1]); put((r < 1.55) & (dy + dx * 0.4 < (-7.6 * s + -7.6 * c * 0.4)), HILT["pommel"][0])
    w = np.abs(u - GUARD - 0.1) < 0.75; bar = w & (np.abs(v) < 5.6); put(bar, HILT["guard"][2]); put(bar & (np.abs(v) > 3.2), HILT["guard"][1]); put(bar & (v < -4.0), HILT["guard"][0]); put(bar & (np.abs(v) < 1.2), HILT["guard"][1])
    if cut is not None: gone = u > cut; body &= ~gone; a[gone] = 0                                  # the point is in the stones
    for _ in range(zoom - 1): g = np.pad(body, 1); grow = g[:-2, 1:-1] | g[2:, 1:-1] | g[1:-1, :-2] | g[1:-1, 2:]; a[grow & ~body] = (*INK, 255); body = body | grow
    n = np.zeros_like(body); n[1:] |= body[:-1]; n[:-1] |= body[1:]; n[:, 1:] |= body[:, :-1]; n[:, :-1] |= body[:, 1:]
    ink = n & ~body
    if cut is not None: ink &= ~(u > cut)
    a[ink] = (*INK, 255)
    return a, (p, p)


def crop(a, pv):
    ys, xs = np.nonzero(a[..., 3]); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return a[y0:y1, x0:x1], (pv[0] - x0, pv[1] - y0)


if __name__ == "__main__":
    import sys
    from PIL import Image
    kit = np.asarray(Image.open(sys.argv[1]).convert("RGBA")); m = model(kit, (8.5, 5.0)); S = Image.new("RGB", (4 * 400, 3 * 400), (82, 100, 104)); K = Image.fromarray(kit).resize((45 * 7, 23 * 7), 0); S.paste(K, (30, 120), K)
    for i, d in enumerate((25.92, 0, 12, 45, 70, 90, 135, 180, 215, 270, 320)):
        a, pv = crop(*draw(m, d)); im = Image.fromarray(a); im = im.resize((im.width * 7, im.height * 7), 0); i += 1; S.paste(im, (i % 4 * 400 + 30, i // 4 * 400 + 30), im)
    S.save(sys.argv[2])
