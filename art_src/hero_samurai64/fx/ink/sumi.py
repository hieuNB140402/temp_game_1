"""Ink and hellfire: the brush kit of the Samurai's effects (the owner's style of 2026-12-24, "Japanese hellfire"). A cut is one stroke of a wet brush: black ink,
dry bristles towards its end, a white-hot leading edge, tongues of fire off its back; it dies the way burning paper does. Flat tones, one art pixel = the Samurai's (4.96 pt).

  Stroke(shape, p0, p1, p2, width, seed)   a stroke along a bent line; paint() draws it
  splash, drops, sparks, burn_away         ink thrown out, flying drops, embers, the ember-edged holes that eat a picture
  write(root, name, frames, pivot, ms)     the FxFlip sheet (trimmed frames in rows)
"""
import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image

INK, INK2 = (13, 9, 14), (38, 22, 30)
FIRE = [(66, 8, 18), (134, 16, 22), (208, 44, 26), (246, 110, 38), (255, 186, 78), (255, 244, 208)]      # dying red -> white-hot
SOUL = [(10, 20, 58), (20, 48, 118), (38, 96, 190), (84, 164, 238), (166, 220, 255), (242, 252, 255)]   # the cold blue one (Purgatory Guard, Soulsever)


def canvas(shape):
    return np.zeros((*shape, 4), np.uint8)


def fill(img, mask, col):
    img[mask] = (*col, 255)


def noise(shape, cell, seed):
    """Smooth value noise 0..1."""
    r = np.random.default_rng(seed)
    h, w = shape
    g = r.random((h // cell + 3, w // cell + 3))
    y, x = np.mgrid[0:h, 0:w] / cell
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = y - yi, x - xi
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    return (g[yi, xi] * (1 - fx) + g[yi, xi + 1] * fx) * (1 - fy) + (g[yi + 1, xi] * (1 - fx) + g[yi + 1, xi + 1] * fx) * fy


class Stroke:
    def __init__(self, shape, p0, p1, p2, width, seed=1, lead=1, split=0.3):
        """p0 -> p2 bent by p1, the brush's way. lead: the side (+1 / -1) of the white-hot edge. split: how much of the end breaks into bristles."""
        self.shape, self.w, self.seed, self.split = shape, width, seed, split
        s = np.linspace(0, 1, 260)[:, None]
        p0, p1, p2 = (np.array(p, float) for p in (p0, p1, p2))
        pts = (1 - s) ** 2 * p0 + 2 * (1 - s) * s * p1 + s ** 2 * p2
        tan = np.gradient(pts, axis=0)
        self.len = float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum())
        tan /= np.linalg.norm(tan, axis=1, keepdims=True)
        nor = np.stack([-tan[:, 1], tan[:, 0]], 1) * lead
        h, w = shape
        yy, xx = np.mgrid[0:h, 0:w] + 0.5
        q = np.stack([xx, yy], -1).reshape(-1, 2)
        k = np.concatenate([((c[:, None, :] - pts[None]) ** 2).sum(-1).argmin(1) for c in np.array_split(q, max(1, len(q) // 4000))])
        v = q - pts[k]
        self.s = s[k, 0].reshape(shape)
        self.side = (v * nor[k]).sum(1).reshape(shape)
        self.over = np.abs((v * tan[k]).sum(1)).reshape(shape)      # how far past an end
        self.pts, self.tan, self.nor = pts, tan, nor
        r = np.random.default_rng(seed)
        n = 96
        self.end = 1.0 - split * r.random(n) ** 0.8                  # where each bristle leaves the ground
        self.gap = r.random((n, 40))                                 # and where it skips
        self.tongues = [(r.random(), r.uniform(3.2, 7.5), r.uniform(0.45, 1.0), r.uniform(0, 6.28), r.uniform(9, 17)) for _ in range(int(self.len / 4.2))]

    def width(self):
        s = self.s
        return self.w * np.clip(s / 0.4, 0, 1) ** 0.85 * (1.0 - 0.72 * np.clip((s - 0.42) / 0.58, 0, 1) ** 1.4)

    def paint(self, img, t, upto=1.0, frm=0.0, heat=1.0, thin=1.0, lick=1.0, lean=0.8, ramp=FIRE):
        """t: seconds (moves the fire). upto / frm: the part drawn so far / already gone. heat 1 = white edge .. 0 = ink with a dull red one."""
        s, side = self.s, self.side
        w = self.width() * thin
        lead, tail = 0.45 * w, 0.55 * w
        on = (s <= upto) & (s >= frm) & (self.over < 1.0) & (w > 0.6)
        j = np.clip((side + 48).astype(int), 0, 95)
        dry = np.clip((s - (1.0 - self.split * 2.2)) / (self.split * 2.2), 0, 1)
        skip = (self.gap[j, np.clip((s * 39).astype(int), 0, 39)] < dry * 0.75) | (s > self.end[j])
        cool = int(round((1 - heat) * 3))
        # the fire on its back, first: tongues bent back along the stroke
        depth = -side - tail * 0.8
        if lick > 0:
            along = s * self.len
            for c0, wd, amp, ph, sp in self.tongues:
                a = amp * (0.6 + 0.4 * math.sin(t * sp + ph)) * self.w * 1.35 * lick * thin
                c = c0 * self.len
                x = np.abs(along - c + depth * lean * (0.8 + 0.3 * math.sin(t * sp * 0.7 + ph)))
                top = a * np.clip(1 - x / wd, 0, 1) ** 0.8 * np.clip(w / (self.w * 0.5), 0, 1)
                m = on & (depth > -1.5) & (depth < top) & (top > 0.8) & (c0 <= upto) & (c0 >= frm)
                u = np.clip(depth / np.maximum(top, 1e-3), 0, 1)
                for lo, tone in ((0.0, 4), (0.2, 3), (0.48, 2), (0.76, 1)):
                    mm = m & (u >= lo)
                    if lo == 0.0 or True:
                        col = ramp[max(0, tone - cool)]
                        # hotter tones win where tongues overlap
                        cur = img[..., 3] == 0
                        fill(img, mm & (cur | (lum(img) < sum(col))), col) if lo == 0.0 else fill(img, mm & (u >= lo) & ((lum(img) == 0) | self._own(img, ramp, tone - cool + 1)), col)
        body = on & (side <= lead) & (side >= -tail)
        fill(img, body & ~skip, INK)
        sheen = body & ~skip & (np.abs(side - lead * 0.1) < 0.5 + 0.03 * w) & (self.gap[j, np.clip((s * 39).astype(int), 0, 39)] > 0.45)
        fill(img, sheen, INK2)
        hot = body & skip & (s < self.end[j] + 0.12)
        fill(img, hot, ramp[max(0, 2 - cool)])
        e = lead - side
        for lim, tone in ((4.2, 1), (3.1, 2), (2.2, 3), (1.4, 4), (0.8 + 0.6 * heat, 5)):
            fill(img, body & (e < lim * min(1.0, 0.45 + self.w / 16)) & ~(skip & (s > 0.9)), ramp[max(0, tone - cool)])
        if upto < 1.0:
            fill(img, body & (s > upto - 4.0 / self.len), ramp[5])

    @staticmethod
    def _own(img, ramp, tone):
        c = ramp[max(0, min(5, tone))]
        return (img[..., 0] == c[0]) & (img[..., 1] == c[1]) & (img[..., 2] == c[2])

    def at(self, q):
        i = int(np.clip(q, 0, 1) * 259)
        return self.pts[i], self.tan[i], self.nor[i]


def lum(img):
    return img[..., 0].astype(int) + img[..., 1] + img[..., 2]


def splash(img, c, r, q, seed, spikes=17, ramp=FIRE, squash=1.0, hollow=0.0):
    """Ink thrown out from c: a black jagged star, its rim on fire. r: art px of the longest spike, q 0..1: how far it has burst; hollow 0..1 empties the middle."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    dx, dy = xx - c[0], (yy - c[1]) / squash
    d, a = np.hypot(dx, dy), np.arctan2(dy, dx)
    rnd = random.Random(seed)
    edge = np.full(d.shape, 0.26 * r * q)
    for i in range(spikes):
        ang = (i + rnd.uniform(-0.35, 0.35)) * 2 * math.pi / spikes
        ln, wd = r * q * rnd.uniform(0.45, 1.0) ** 1.2, rnd.uniform(0.06, 0.14)
        da = np.abs((a - ang + math.pi) % (2 * math.pi) - math.pi)
        edge = np.maximum(edge, ln * np.clip(1 - da / wd, 0, 1) ** 0.55 * (da < wd))
    m = (d < edge) & (d > hollow * r * q * 0.8)
    for lim, col in ((99, INK), (3.4, ramp[1]), (2.4, ramp[2]), (1.5, ramp[3])):
        fill(img, m & (edge - d < lim) & (d > 0.18 * r * q), col) if lim != 99 else fill(img, m, col)


def drops(img, t, seeds, ramp=FIRE):
    """Ink drops: (birth, x, y, vx, vy, size, life); each a black blob with a hot pixel on its front."""
    h, w = img.shape[:2]
    for b, x, y, vx, vy, n, life in seeds:
        s = t - b
        if 0 <= s < life:
            px, py = int(x + vx * s), int(y + vy * s + 210 * s * s)
            k = max(1, int(round(n * (1 - 0.6 * s / life))))
            if 2 < px < w - 6 and 2 < py < h - 6:
                img[py:py + k, px:px + k] = (*INK, 255)
                img[py, px + (k if vx > 0 else -1)] = (*ramp[3 if s < life * 0.5 else 1], 255)


def sparks(img, t, seeds, ramp=FIRE):
    """Embers: (birth, x, y, vx, vy, life)."""
    h, w = img.shape[:2]
    for b, x, y, vx, vy, life in seeds:
        s = t - b
        if 0 <= s < life:
            q = s / life
            px, py = int(x + vx * s + 1.6 * math.sin(s * 31 + x)), int(y + vy * s)
            if 1 < px < w - 3 and 1 < py < h - 3:
                img[py, px] = (*ramp[5 if q < 0.2 else 4 if q < 0.4 else 3 if q < 0.65 else 2 if q < 0.85 else 1], 255)
                if q < 0.3: img[py, px + 1] = (*ramp[4], 255)


def burn_away(img, field, q, ramp=FIRE):
    """Eats the picture where field < q, the edge of every hole glowing."""
    a = img[..., 3] > 0
    img[a & (field < q)] = 0
    for w, tone in ((0.10, 1), (0.065, 2), (0.03, 3)):
        fill(img, a & (field >= q) & (field < q + w) & (q > 0), ramp[tone])


def write(root, name, frames, pivot, ms=1000 / 60):
    h, w = frames[0].shape[:2]
    fr, cells, x, y, row = [], [], 0, 0, 0
    for im in frames:
        ys, xs = np.nonzero(im[..., 3])
        b = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1) if len(xs) else (0, 0, 1, 1)
        cw, ch = int(b[2] - b[0]), int(b[3] - b[1])
        if len(xs) and (b[0] == 0 or b[1] == 0 or b[2] == w or b[3] == h): print("  note:", name, "touches the frame's edge", b)
        if x + cw > 1024: x, y, row = 0, y + row + 1, 0
        cells.append((x, y, im[b[1]:b[3], b[0]:b[2]]))
        fr.append({"frame": {"x": x, "y": y, "w": cw, "h": ch}, "spriteSourceSize": {"x": int(b[0]), "y": int(b[1]), "w": cw, "h": ch}, "sourceSize": {"w": w, "h": h}, "duration": round(ms, 3)})
        x, row = x + cw + 1, max(row, ch)
    sheet = np.zeros((y + row, max(c[0] + c[2].shape[1] for c in cells), 4), np.uint8)
    for cx, cy, c in cells: sheet[cy:cy + c.shape[0], cx:cx + c.shape[1]] = c
    d = Path(root) / name
    d.mkdir(parents=True, exist_ok=True)
    Image.fromarray(sheet, "RGBA").save(d / "sheet.png")
    (d / "sheet.json").write_text(json.dumps({"frames": fr, "meta": {"image": "sheet.png", "size": {"w": sheet.shape[1], "h": sheet.shape[0]}, "loop": False, "pivot": list(pivot)}}))
    print(name, len(frames), sheet.shape[1], "x", sheet.shape[0])


def preview(path, rows, scale=3, bg=(112, 126, 132)):
    """rows: lists of frames, one row each."""
    H = [r[0].shape[0] for r in rows]
    W = max(sum(f.shape[1] for f in r) for r in rows)
    im = Image.new("RGBA", (W, sum(H)), (*bg, 255))
    y = 0
    for r, h in zip(rows, H):
        x = 0
        for f in r: im.alpha_composite(Image.fromarray(f, "RGBA"), (x, y)); x += f.shape[1]
        y += h
    im.resize((im.width * scale, im.height * scale), Image.NEAREST).convert("RGB").save(path)
