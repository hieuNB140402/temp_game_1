"""Hellfire Mark: a gout of burning ink flicked off the point; it bursts on the enemy's chest, a ring is brushed round it and the character for karma burns through the black.
  python -I mark.py <out root> <karma dir> [preview.png]   mark_ink_fly, mark_ink_sear; the lasting mark goes over <karma dir>/mark64_glyph
The character comes from Noto Serif CJK JP Bold (SIL OFL), cut to pixels here."""
import sys
from pathlib import Path
from PIL import ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sumi import *
DT = 1 / 60
FONT = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

def kanji(shape, c, size, ch="業", font=FONT, thr=110):
    im = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).text((c[0], c[1]), ch, font=ImageFont.truetype(font, size, index=0), fill=255, anchor="mm")
    return np.array(im) > thr

def grow1(m): return m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)

def fly():
    S, C = (44, 110), (84.0, 22.0); out = []; n = noise((44, 400), 5, 3)
    yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5
    for f in range(8):
        im = canvas(S); L = 26 + 5 * min(f, 8)
        x = C[0] + 9 - xx; u = np.clip(x / (L + 9), 0, 1)
        prof = np.where(x < 14, np.sqrt(np.clip(1 - ((x - 9) / 9) ** 2, 0, 1)) * 9 * (x < 9) + 9 * (x >= 9), 9 * (1 - (x - 14) / max(1, L - 5)))
        edge = prof * (0.65 + 0.7 * n[:, (np.arange(S[1]) + f * 11) % 400])
        d = np.abs(yy - C[1] + 2 * np.sin(x / 9 + f)); m = (x > 0) & (d < edge)
        for lim, col in ((1.0, FIRE[2]), (0.82, FIRE[3]), (0.62, FIRE[4])): fill(im, m & (d < edge * lim), col)
        fill(im, (x > 1.5) & (x < L * 0.75) & (d < edge * 0.5 * (1 - x / (L * 0.8))) , INK); fill(im, m & (x < 2.2), FIRE[5])
        r = random.Random(f)
        for _ in range(9):
            px, py = int(C[0] - r.uniform(6, L + 18)), int(C[1] + r.uniform(-11, 11)); im[py, px] = (*r.choice((INK, FIRE[3], FIRE[2])), 255)
        out.append(im)
    return out, C

S, PV = (176, 170), (85.0, 164.0); C = (85.0, 126.0); M = (85.0, 84.0)
def sear():
    yy, xx = np.mgrid[0:S[0], 0:S[1]] + 0.5
    d = np.hypot(xx - C[0], yy - C[1]); a = (np.degrees(np.arctan2(yy - C[1], xx - C[0])) + 220) % 360
    K = kanji(S, (C[0], C[1] - 1), 29); K1 = grow1(K); F1, F2 = noise(S, 8, 3), noise(S, 4, 7); field = F1 * 0.55 + F2 * 0.25 + (yy - C[1] + 30) / 60 * -0.2 + 0.2
    N = noise((S[0] * 4, S[1]), 5, 9); N2 = noise((S[0] * 4, S[1]), 3, 10); g = noise((40, 380), 4, 5); r = random.Random(6)
    dr = [(r.uniform(0, 0.03), C[0], C[1], math.cos(q) * v, math.sin(q) * v - 40, r.choice((1, 2, 2, 3)), r.uniform(0.15, 0.36)) for q, v in ((r.uniform(0, 6.28), r.uniform(100, 280)) for _ in range(24))]
    e = [(r.uniform(0.02, 0.6), C[0] + 23 * math.cos(q), C[1] + 23 * math.sin(q), r.uniform(-16, 16), r.uniform(-95, -30), r.uniform(0.2, 0.5)) for q in (r.uniform(0, 6.28) for _ in range(80))]
    out = []
    for f in range(52):
        t = f * DT; im = canvas(S)
        flare = max(0.0, 1 - abs(t - 0.345) / 0.09); gone = max(0.0, (t - 0.44) / 0.4)
        # the ring's fire stands up, highest as the mark ignites
        off = int(t * 95); n = 0.6 * N[(yy.astype(int) + off) % (S[0] * 4), xx.astype(int)] + 0.4 * N2[(yy.astype(int) + int(t * 130)) % (S[0] * 4), xx.astype(int)]
        swept = min(1.0, max(0, t - 0.03) / 0.15) * 350
        ax = np.abs(xx - C[0]); top = C[1] - np.sqrt(np.clip(23.5 ** 2 - ax ** 2, 0, None)); up = top - yy
        hgt = (9 + 30 * flare) * np.clip((n - 0.2) * 1.8, 0, 1.4) * (1 - ax / 28).clip(0, 1) ** 0.5 * min(1, t / 0.2)
        fl = (ax < 23.5) & (up > -7) & (up < hgt) & (t > 0.14)
        for lo, col in ((-9, FIRE[4]), (0.2, FIRE[3]), (0.45, FIRE[2]), (0.72, FIRE[1])): fill(im, fl & (up >= lo * np.maximum(hgt, 1)), col)
        q = 1 - (1 - min(1, (f + 1) / 5)) ** 2                    # the blot, its thorns drawing back into it
        if f < 22: splash(im, C, 62 * (1 - 0.55 * max(0, (f - 5) / 17)), q, 41, spikes=23)
        for i in range(9):                                       # fire torn off the air around it winds into the ring
            b0 = 0.05 + 0.018 * i; z = (t - b0) / 0.17
            if 0 < z < 1.12:
                for j in range(34):
                    zz = z - j * 0.011
                    if 0 < zz < 1:
                        ra = 24 + 42 * (1 - zz) ** 1.4; an = i * 0.698 + 2.5 * zz ** 1.2; px, py = int(C[0] + ra * math.cos(an)), int(C[1] + ra * math.sin(an))
                        k = max(1, int(round(3.4 * (1 - j / 34) ** 0.7 * min(1, j / 4 + 0.4) * min(1, zz * 3)))); col = FIRE[5 if j < 5 else 4 if j < 12 else 3 if j < 21 else 2]
                        y0, x0 = max(0, py - k // 2), max(0, px - k // 2); im[y0:min(S[0], y0 + k), x0:min(S[1], x0 + k)] = (*col, 255)
        blot = d < (18.5 + 3.0 * (F1 - 0.5) * 2) * q
        fill(im, blot, INK); fill(im, blot & (F2 > 0.68), INK2)
        w = 5.0 * np.clip(a / 40, 0, 1) ** 0.6 * (1 - 0.6 * np.clip((a - 120) / 230, 0, 1)); k = (24.0 - d)
        dry = g[np.clip(k.astype(int) + 4, 0, 39), a.astype(int)] < np.clip((a - 170) / 260, 0, 0.6)
        ring = (a < swept) & (k > 0) & (k < w) & ~dry
        fill(im, ring, FIRE[3]); fill(im, ring & (k < w * 0.4), FIRE[5] if flare > 0.2 or t < 0.2 else FIRE[4]); fill(im, ring & (k > w * 0.75), FIRE[1])
        if 0 < swept < 349: fill(im, ring & (a > swept - 30), FIRE[5])
        lim = C[1] - 18 + max(0, t - 0.08) / 0.17 * 42 + (xx - C[0]) * 0.25     # the character burns through, from its top
        on = K & (yy < lim); fill(im, K1 & (yy < lim) & (d < 21), FIRE[1] if flare < 0.3 else FIRE[3])
        fill(im, on, FIRE[4] if flare < 0.3 and t > 0.12 else FIRE[5]); fill(im, on & (yy > lim - 5), FIRE[5])
        if flare < 0.3: fill(im, on & (F2 < 0.45), FIRE[3])
        if gone > 0: burn_away(im, field, gone * 1.05)
        if 0.30 < t < 0.46:                                       # its fire leaps over his head, where the lasting mark hangs
            z = (t - 0.30) / 0.16; y0, y1 = C[1] - 21 - 18 * z, M[1] + 6 - 16 * min(1, z * 1.6)
            v = (yy - y1) / max(1, y0 - y1); wd = 7.5 * np.sin(np.pi * v.clip(0, 1) ** 0.6) * (0.6 + 0.8 * n) * (1 - 0.5 * z); m = (v > 0) & (v < 1) & (np.abs(xx - M[0] - 2 * np.sin(yy / 6 + t * 40)) < wd)
            dd = np.abs(xx - M[0] - 2 * np.sin(yy / 6 + t * 40)) / np.maximum(wd, 0.1); fill(im, m, FIRE[2]); fill(im, m & (dd < 0.7), FIRE[3]); fill(im, m & (dd < 0.4), FIRE[5])
        if f < 2:
            z = canvas(S); splash(z, C, 50, (0.75, 1.0)[f], 63, spikes=15); m = z[..., 3] > 0; fill(im, m & (d < 34), FIRE[4]); fill(im, m & (d < 24), FIRE[5])
        drops(im, t, dr); sparks(im, t, e); out.append(im)
    return out

def glyph():
    """The mark over his head: the same character in a small ring, its fire a seamless loop of 0.8 s."""
    G, P = (56, 40), (20.0, 32.0); yy, xx = np.mgrid[0:G[0], 0:G[1]] + 0.5; d = np.hypot(xx - P[0], yy - P[1]); a = (np.degrees(np.arctan2(yy - P[1], xx - P[0])) + 220) % 360
    K = kanji(G, (P[0], P[1]), 14, font=SANS, thr=120); n = noise((G[0], G[1]), 4, 2); out = []
    for f in range(24):
        ph = f / 24; im = canvas(G); ax = np.abs(xx - P[0]); up = P[1] - np.sqrt(np.clip(12.5 ** 2 - ax ** 2, 0, None)) - yy
        w = 0.5 + 0.5 * np.sin(2 * np.pi * (ph * 2 + xx / 9.0)) * np.cos(2 * np.pi * (ph - xx / 15.0)); h = (3 + 11 * w * (1 - ax / 14).clip(0, 1)) * (0.7 + 0.3 * np.sin(2 * np.pi * (ph * 3 - up / 11)))
        m = (ax < 12.5) & (up > -5) & (up < h)
        for lo, col in ((-9, FIRE[4]), (0.25, FIRE[3]), (0.6, FIRE[2])): fill(im, m & (up >= lo * h), col)
        fill(im, d < 12.8, INK); ring = (d < 12.8) & (d > 11.0) & (a < 335); fill(im, ring, FIRE[3]); fill(im, ring & (((a / 360 - ph) % 1) < 0.22), FIRE[5])
        b = math.sin(2 * math.pi * ph); fill(im, K, FIRE[4]); fill(im, K & (n > 0.45 - 0.25 * b), FIRE[5]); out.append(im)
    return out, P

if __name__ == "__main__":
    (A, pa), B, (G, pg) = fly(), sear(), glyph()
    write(sys.argv[1], "mark_ink_fly", A, pa); write(sys.argv[1], "mark_ink_sear", B, PV)
    write(sys.argv[2], "mark64_glyph", G, pg, 1000 / 30); p = Path(sys.argv[2]) / "mark64_glyph/sheet.json"; p.write_text(p.read_text().replace('"loop": false', '"loop": true'))
    if len(sys.argv) > 3: preview(sys.argv[3], [A[0:7:2] + G[0:24:5], [B[i] for i in (0, 2, 5, 9, 14, 18)], [B[i] for i in (21, 24, 27, 31, 38, 44)]], 2)
