"""The eight posters behind the tiles of the ARCHIVE, painted from the game's own pictures like those of the MODES (posters.py, poster_kit.py).
<venv python> -I art_src/ui_modes/archive_posters.py <project> <out png>
One sheet of 160 x 120 cells, four in a row, in the order of data/archive.json: monsters, heroes, chronicle, relics; feats, practice, lexicon, records."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from poster_kit import *

OUT = sys.argv[2]
H = 120
FOOT = (62, 86)   # the name stands on the dark foot


def scene(field, colours): return ramp(foot(field, *FOOT), colours)


def dark(figs, tone): return fade_figures(figs, 64, 84, tone)


def glow(x, y, r, colour, k=0.6): return light(k * np.exp(-np.hypot(X - x, Y - y) / r) * (Y < 76), colour)


def middle(a, x): return x - a.shape[1] // 2


def torch(figs, x, y):
    for dy, half, c in [(0, 1, "3a2a20"), (1, 1, "3a2a20"), (2, 0, "2a1e18"), (3, 0, "2a1e18"), (4, 0, "2a1e18"), (-1, 2, "e8641c"), (-2, 2, "f9922c"), (-3, 1, "ffc04a"), (-4, 1, "f9922c"), (-5, 0, "ffd067"), (-6, 0, "e8641c")]:
        figs[y + dy, x - half:x + half + 1] = np.append(hexes(c)[0], 255)


def monsters():
    f = 0.10 + 0.62 * np.exp(-np.hypot((X - 80) * .8, (Y - 34) * 1.1) / 38) + 0.22 * (noise(101, 20, .35) - .4)
    for x, w, seed in [(8, 5, 1), (33, 3, 2), (128, 4, 3), (151, 6, 4)]:   # dead trees
        f = np.where(np.abs(X - x - 5 * (noise(110 + seed, 14) - .5) * 2) < w * (0.5 + Y / 90), 0.05, f)
    s = scene(f, "060a08 0b1510 14241a 203a28 33573a 537d4e 86a968 c3d793")
    figs = empty()
    put(figs, rim(rim(shade(figure("skullbeak"), 1.3), "a9cf86", 1, -1, .75), "a9cf86", -1, -1, .55), 30, -6)
    put(figs, rim(shade(figure("kobold_mage"), 1.1), "a9cf86", -1, -1, .6), 105, 12)
    put(figs, rim(shade(figure("spearman", True), 1.0), "a9cf86", 1, -1, .6), -20, 18)
    return s, glow(80, 34, 30, "8fd06a", .4), dark(figs, "060a08")


def heroes():
    r = np.hypot(X - 80, (Y - 66) * 1.15)
    f = 0.92 * np.exp(-r / 52) + 0.08 + 0.10 * (noise(121, 16, .4) - .5) + 0.22 * rays(80, 66, 18, 9, 130)
    s = scene(f, "0f0a08 24140c 442410 6e3c14 9c5c1a c98529 ecb54a ffe08c")
    figs = empty()
    v = Image.open(f"{PROJECT}/art_src/hero_valeria/source/mortal.png").convert("RGBA").resize((80, 80), Image.BOX)
    v = np.array(v.crop((0, 0, 72, 80)).crop(v.crop((0, 0, 72, 80)).getbbox())).astype(float); v[..., 3] = np.where(v[..., 3] > 110, 255, 0)
    team = [(v, 32, 4), (pic("art_src/hero_althea/source/reconstructed/althea_clean_80x80.png"), 118, 4),
            (pic("art_src/hero_samurai64/source/source/samurai_original.png"), 92, 14), (pic("art_src/hero_aldric/source/original_64x64.png"), 62, 16)]
    for a, x, y in team: put(figs, rim(rim(shade(a, 1.15), "ffe08c", 1, -1, .55), "ffe08c", -1, -1, .55), middle(a, x), y)
    return s, glow(80, 50, 34, "ffb84a", .35), dark(figs, "0f0a08")


def chronicle():
    f = 0.13 + 0.05 * noise(131, 6) - 0.05 * (((Y % 9) < 1) | (((X + (Y // 9 % 2) * 8) % 17) < 1))
    for cx, w, top in [(80, 24, 2), (26, 13, 12), (134, 13, 12)]:   # church windows under the moon
        arch = (np.abs(X - cx) < w) & (Y > top + w) & (Y < 70) | (np.hypot(X - cx, Y - top - w) < w) & (Y <= top + w)
        lead = (np.abs(X - cx) < 1) | ((Y - top) % 13 < 1) | (np.abs(np.abs(X - cx) - w * .55) < .8)
        f = np.where(arch, np.where(lead, 0.22, 0.52 + 0.34 * np.exp(-np.hypot(X - 80, Y - 18) / 40)), f)
    f += 0.18 * np.exp(-np.hypot(X - 80, Y - 40) / 36)
    s = scene(f, "080a12 10162a 1b2747 2b4070 4664a0 7093c8 a6c4e6 dcecf8")
    figs = empty()
    b = pic("assets/sprites/ui/big/story.png", tall=66); put(figs, rim(shade(b, 1.12), "ffd98a", 0, -1, .5), middle(b, 80), 8)
    l = glow(80, 34, 28, "ffb45a", .5)
    for x, h in [(14, 14), (24, 8), (136, 9), (146, 15)]:   # candles
        for y in range(66 - h, 70): figs[y, x - 2:x + 3] = np.append(hexes("d9c9a4" if y > 67 - h else "f3e8c8")[0] * (1 - .35 * (y - 66 + h) / h), 255)
        figs[63 - h:66 - h, x] = np.append(hexes("ffd067")[0], 255); figs[62 - h, x] = np.append(hexes("f9922c")[0], 255)
        g = glow(x, 62 - h, 9, "ff9d3a", .7); l[..., :3] = np.where(g[..., 3:] > l[..., 3:], g[..., :3], l[..., :3]); l[..., 3] = np.maximum(l[..., 3], g[..., 3])
    return s, l, dark(figs, "080a12")


def relics():
    f = 0.08 + 0.06 * noise(141, 8)
    for cx, w in [(28, 15), (80, 22), (132, 15)]:   # a shaft of light on each altar
        f += np.clip(1 - np.abs(X - cx) / (w * (0.62 + Y / 130)), 0, 1) ** .6 * (0.52 - 0.12 * noise(142, 5, 3))
    s = scene(f, "0a0710 160e24 28183f 412663 63398f 8f5cbd c08fe2 eccfff")
    figs = empty()
    for cx, top, w in [(28, 56, 17), (80, 60, 23), (132, 56, 17)]:
        for y in range(top, 86):
            half = w if y < top + 4 else w - 4
            for x in range(cx - half, cx + half + 1): figs[y, x] = np.append(hexes("8f86a0" if y == top else "5a5168" if y < top + 4 else "3a3346")[0] * (1.15 - .5 * abs(x - cx + 3) / half), 255)
    for n, cx, t, y in [("soul_mirror", 28, 50, 6), ("infernal_mask", 80, 58, 3), ("crimson_chalice", 132, 46, 10)]:
        a = pic(f"assets/sprites/ui/relics/rl_{n}.png", tall=t); put(figs, rim(shade(a, 1.15), "eccfff", 0, -1, .55), middle(a, cx), y)
    return s, glow(80, 34, 30, "b15cff", .4), dark(figs, "0a0710")


def feats():
    f = 0.10 + 0.55 * np.exp(-np.hypot(X - 80, Y - 34) / 34) + 0.3 * rays(80, 34, 16, 12, 100)
    f = np.where((X % 40 > 36), f * .45, f)
    s = scene(f, "0f0608 240c10 451218 6f1a20 9c2b28 c8523a ec9058 ffd39a")
    figs = empty()
    for cx in (22, 138):   # war banners with a crown
        for y in range(0, 72):
            half = 15 if y < 60 else 15 - 0; notch = max(0, (y - 58)) if y >= 58 else -1
            for x in range(cx - half, cx + half + 1):
                if notch >= 0 and abs(x - cx) < notch: continue
                k = 0.72 + .28 * np.sin((x - cx) * .55 + y * .05); gold = abs(abs(x - cx) - half) < 2 or y < 3
                figs[y, x] = np.append(hexes("d9a13a" if gold else "a31f26")[0] * k, 255)
        for x, y in [(-8, 24), (0, 20), (8, 24)]: figs[y:y + 4, cx + x - 1:cx + x + 2] = np.append(hexes("ffdc72")[0], 255)
        for y in range(28, 38): figs[y, cx - 8 + (y > 34):cx + 9 - (y > 34)] = np.append(hexes("f0b93a" if y % 5 else "a86a18")[0], 255)
        for x in (-4, 4): figs[25:28, cx + x - 1:cx + x + 2] = np.append(hexes("f0b93a")[0], 255)
        for x in (-8, 0, 8): figs[24:28, cx + x - 1:cx + x + 2] = np.append(hexes("f0b93a")[0], 255)
    a = pic("assets/sprites/ui/archive/card_feats.png", tall=74); put(figs, rim(shade(a, 1.05), "fff0c0", 0, -1, .5), middle(a, 80), -1)
    return s, glow(80, 34, 30, "ffae5a", .4), dark(figs, "0f0608")


def practice():
    f = 0.14 + 0.05 * noise(151, 4) + 0.5 * np.exp(-np.hypot(X - 12, Y - 26) / 24) + 0.5 * np.exp(-np.hypot(X - 148, Y - 26) / 24) + .22 * np.exp(-np.hypot(X - 80, Y - 40) / 40)
    f = np.where((Y < 50) & (((X + 3) % 15) < 2), f * .5, f)   # the palisade, its pointed stakes
    f = np.where(Y < 4 + np.abs((X + 3) % 15 - 8) * .9, .05, f)
    f = np.where(Y > 50, 0.30 + 0.25 * np.exp(-np.hypot((X - 80) * .6, (Y - 62) * 1.4) / 30) + .16 * (noise(152, 5, .3) - .5), f)
    s = scene(f, "0c0a08 1c150f 33251a 523a25 7a5733 a67c48 d2a866 f4d69c")
    figs = empty(); torch(figs, 12, 24); torch(figs, 148, 24)
    d = pic("assets/sprites/ui/archive/card_practice.png", tall=70); put(figs, rim(shade(d, 1.0), "ffe0a0", 0, -1, .5), middle(d, 108), 3)
    a = pic("art_src/hero_aldric/source/original_64x64.png"); put(figs, rim(rim(shade(a, 1.2), "ffd98a", -1, -1, .7), "ffd98a", 1, -1, .4), 30, 16)
    l = np.maximum(glow(12, 18, 14, "ff9d3a", .7), glow(148, 18, 14, "ff9d3a", .7))
    return s, l, dark(figs, "0c0a08")


def lexicon():
    r = np.hypot(X - 80, (Y - 38) * 1.2)
    f = 0.09 + 0.62 * np.exp(-r / 34) + 0.10 * (noise(161, 12) - .5)
    for q in (44, 62): f = np.where(np.abs(r - q) < .9, f + .20, f)   # the circle the signs stand on
    s = scene(f, "050c0e 0a191d 10303a 1a4c58 2b7078 4a9c9a 86ccba d2f4dc")
    figs = empty()
    b = pic("assets/sprites/ui/archive/card_lexicon.png", tall=54); put(figs, rim(shade(b, 1.08), "d2f4dc", 0, -1, .5), middle(b, 80), 13)
    for n, x, y in [("bleed", 26, 8), ("shield", 12, 36), ("karma_fire", 30, 60), ("moonmark", 134, 8), ("atk_up", 148, 36), ("fear", 130, 60)]:
        a = pic(f"assets/sprites/ui/status/{n}.png", tall=23); put(figs, rim(shade(a, 1.15), "d2f4dc", 0, -1, .35), middle(a, x), y - 6 + 3)
    return s, glow(80, 38, 30, "5ce0c8", .4), dark(figs, "050c0e")


def records():
    f = 0.12 + 0.30 * np.exp(-np.hypot(X - 80, Y - 26) / 46) + 0.16 * (noise(171, 20, .4) - .4)
    s = scene(f, "0a0b0f 14171e 232832 383f4c 565f6e 7f8998 b0b9c4 e4e9ee")
    figs = empty()
    for cx, w, top, seed in [(26, 23, 16, 3), (134, 23, 16, 5)]:   # slabs scored with the count of the dead
        for y in range(top, 90):
            half = w - max(0, 6 - (y - top))
            for x in range(cx - half, cx + half + 1): figs[y, x] = np.append(hexes("4a5160")[0] * (1.2 - .5 * abs(x - cx + 5) / w) * (0.86 + .28 * NOISE[y, x]), 255)
            figs[y, cx - half] = np.append(hexes("8e97a6")[0], 255)
        figs[top, cx - w + 6:cx + w - 5] = np.append(hexes("aab3c0")[0], 255)
        for row in range(4):
            for g in range(3):
                x0, y0 = cx - 17 + g * 12, top + 8 + row * 11
                for t in range(4): figs[y0:y0 + 7, x0 + t * 2] = np.append(hexes("14171e")[0], 255)
                for t in range(9): figs[y0 + 6 - int(t * .7), x0 - 1 + t] = np.append(hexes("8e1118" if (g + row) % 3 == 0 else "14171e")[0], 255)
    a = pic("assets/sprites/ui/archive/card_records.png", tall=74); put(figs, rim(shade(a, 1.1), "ffe9b0", 0, -1, .4), middle(a, 80), 0)
    return s, glow(80, 36, 28, "ffd08a", .35), dark(figs, "0a0b0f")


NOISE = noise(172, 5)
sheet = Image.new("RGBA", (N * 4, H * 2))
for i, paint in enumerate((monsters, heroes, chronicle, relics, feats, practice, lexicon, records)):
    cell = Image.new("RGBA", (N, N))
    for layer in paint(): cell.alpha_composite(Image.fromarray(np.clip(layer, 0, 255).astype(np.uint8), "RGBA"))
    sheet.paste(cell.crop((0, 0, N, H)), (i % 4 * N, i // 4 * H))
sheet.convert("RGB").quantize(256, dither=Image.Dither.NONE).convert("RGB").save(OUT, optimize=True)
