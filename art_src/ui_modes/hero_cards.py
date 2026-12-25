"""The four standing pictures behind the cards of the list of heroes (HeroPicker), painted from the heroes' own pictures (poster_kit.py).
<venv python> -I art_src/ui_modes/hero_cards.py <project> <out png>
One row of 100 x 200 cells in the order of HeroCard.ORDER. One art pixel is 5 px on screen, as large as the hero's own. The name and the buttons
stand on the dark foot; a lower card shows fewer rows of the top."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["POSTER_N"] = "200"
from poster_kit import *
from scipy import ndimage

OUT = sys.argv[2]
W, H, CX, FLOOR = 100, 200, 50, 133
FOOT = (130, 146)


def scene(field, colours): return ramp(foot(field, *FOOT), colours)


def ring(cx, cy, r, w=1.6): return np.exp(-np.abs(np.hypot(X - cx, Y - cy) - r) / w)


def around(x, y, r, sx=1.0, sy=1.0): return np.exp(-np.hypot((X - x) * sx, (Y - y) * sy) / r)


def stones(k=0.05): return -k * (((Y % 13) < 1) | (((X + (Y // 13 % 2) * 12) % 25) < 1))


def ground(f): return np.where(Y > FLOOR - 7, f * 0.72 + 0.05 * (((Y - FLOOR + 7) % 5) < 1), f)


def stand(a, light_from, tone, lift=1.12):
    """The hero on the floor, lit along both edges, over his own shadow."""
    figs = empty()
    b = a[..., 3] > 0
    xs = np.where(b[-6:].any(axis=0))[0]
    x0, y0 = CX - a.shape[1] // 2, FLOOR - a.shape[0]
    cx, half = x0 + (xs[0] + xs[-1]) / 2, (xs[-1] - xs[0]) / 2 + 7
    figs[((X - cx) / half) ** 2 + ((Y - FLOOR + 1) / 3.6) ** 2 < 1] = np.append(hexes(tone)[0], 255)
    put(figs, rim(rim(shade(a, lift), light_from, 1, -1, .5), light_from, -1, -1, .5), x0, y0)
    return figs


def aldric():   # the wall he is: a stone arch with the last sun behind it
    f = 0.60 * around(CX, 82, 40, .9, .8) + 0.10 + stones(.07) + 0.07 * (noise(11, 9) - .5)
    gate = (np.abs(X - CX) < 35) & (Y > 90) | (np.hypot(X - CX, Y - 90) < 35)
    edge = gate & ~((np.abs(X - CX) < 31) & (Y > 90) | (np.hypot(X - CX, Y - 90) < 31))
    f = np.where(gate, 0.20 + 0.62 * around(CX, 78, 38) + 0.12 * rays(CX, 78, 14, 5, 90), f * .62)
    f = np.where(edge, .42 + .2 * around(CX, 80, 40), f)
    return scene(ground(f), "0c0906 1b130b 33230f 543a16 7d5820 a67c31 cda653 ecd08a"), stand(pic("art_src/hero_aldric/source/original_64x64.png"), "ffdf95", "0c0906")


def samurai():   # a torii in the fire
    h = 96 + 30 * np.abs(X - CX) / CX * -1 - 34 * noise(71, 13)[0][None, :] - 12 * noise(72, 5)[3][None, :]
    f = np.clip((Y - h) / 78, 0, 1) ** .9 * (.62 + .45 * noise(73, 9, 2.4)) + .07 + .34 * around(CX, 78, 30)
    beam = (np.abs(Y - 59 + 4 * (np.abs(X - CX) / 50) ** 2) < 4) | (np.abs(Y - 70) < 2) & (np.abs(X - CX) < 44)
    post = (np.abs(np.abs(X - CX) - 35 - (Y - 58) * .03) < 3.6) & (Y > 57) & (Y < FLOOR - 4)
    f = np.where(beam | post, .05 + .09 * (noise(5, 6) > .6), f)
    return scene(ground(f), "0c0505 1d0907 390f0a 5e180d 8a2a11 b5481a dc7a2e f6b55e"), stand(pic("art_src/hero_samurai64/source/source/samurai_original.png"), "ff9a4a", "0c0505", 1.2)


def althea():   # the pale moon through the smoke
    r = np.hypot(X - CX, Y - 88)
    f = .10 + .42 * np.exp(-np.maximum(r - 34, 0) / 20) + .10 * (noise(31, 12, .4) - .5)
    f = np.where(r < 34, .64 + .12 * (noise(32, 7) - .5) - .16 * (np.hypot(X - CX - 9, Y - 100) < 6) - .12 * (np.hypot(X - CX + 14, Y - 74) < 5), f)
    f = np.where((noise(33, 16, .2) > .66) & (Y > 84), f * .62, f)
    return scene(ground(f), "09070f 140f20 231937 382854 543f76 775f98 a08aba cfc0dc"), stand(pic("art_src/hero_althea/source/reconstructed/althea_clean_80x80.png"), "d8b4ff", "09070f", 1.2)


def valeria():   # a broken church window over a red sky
    f = .13 + stones(.05) + .06 * (noise(41, 9) - .5) + .16 * around(CX, 80, 36)
    for cx, w, top in [(CX, 24, 53), (12, 9, 70), (88, 9, 70)]:
        arch = (np.abs(X - cx) < w) & (Y > top + w) & (Y < 120) | (np.hypot(X - cx, Y - top - w) < w) & (Y <= top + w)
        lead = (np.abs(X - cx) < 1) | ((Y - top) % 17 < 1) | (np.hypot(X - cx, Y - top - w) > w - 1.6) & (Y <= top + w)
        lead &= noise(43, 9) < .66
        f = np.where(arch, np.where(lead, .12, .34 + .34 * around(CX, 70, 46) + .16 * (noise(42, 10, .5) - .5)), f)
    v = Image.open(f"{PROJECT}/art_src/hero_valeria/source/mortal.png").convert("RGBA").resize((80, 80), Image.BOX)
    v = np.array(v).astype(float); v[..., 3] = np.where(v[..., 3] > 110, 255, 0)
    parts, many = ndimage.label(v[..., 3] > 0, np.ones((3, 3)))   # a loose dot beside her foot stays out
    v[parts != 1 + np.argmax(ndimage.sum(v[..., 3] > 0, parts, range(1, many + 1))), 3] = 0
    ys, xs = np.where(v[..., 3] > 0); v = v[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return scene(ground(f), "0c0608 1c0b10 34101a 551826 7c2534 a63f48 cf7467 efb79a"), stand(v, "ffa08c", "0c0608", 1.2)


sheet = Image.new("RGBA", (W * 4, H))
for i, paint in enumerate((aldric, samurai, althea, valeria)):
    cell = Image.new("RGBA", (N, N))
    for layer in paint(): cell.alpha_composite(Image.fromarray(np.clip(layer, 0, 255).astype(np.uint8), "RGBA"))
    sheet.paste(cell.crop((0, 0, W, H)), (i * W, 0))
sheet.convert("RGB").quantize(256, dither=Image.Dither.NONE).convert("RGB").save(OUT, optimize=True)
