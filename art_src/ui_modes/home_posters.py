"""The four wide posters behind the tiles of Home (HERO, MODES, SHOP, ARCHIVE), painted from the game's own pictures like those of the MODES (posters.py, poster_kit.py).
<venv python> -I art_src/ui_modes/home_posters.py <project> <out png>
One sheet of 172 x 76 cells, two in a row. One art pixel is 3 px on screen. The name stands on the dark foot."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["POSTER_N"] = "176"
from poster_kit import *

OUT = sys.argv[2]
W, H, CX = 172, 76, 86
FOOT = (46, 66)


def scene(field, colours): return ramp(foot(field, *FOOT), colours)


def dark(figs, tone): return fade_figures(figs, 50, 66, tone)


def glow(x, y, r, colour, k=0.5): return light(k * np.exp(-np.hypot(X - x, Y - y) / r) * (Y < 58), colour)


def middle(a, x): return x - a.shape[1] // 2


def hero():
    r = np.hypot((X - CX) * .8, (Y - 44) * 1.2)
    f = 0.95 * np.exp(-r / 44) + 0.08 + 0.10 * (noise(121, 16, .4) - .5) + 0.20 * rays(CX, 48, 20, 9, 130)
    s = scene(f, "0f0a08 24140c 442410 6e3c14 9c5c1a c98529 ecb54a ffe08c")
    figs = empty()
    v = Image.open(f"{PROJECT}/art_src/hero_valeria/source/mortal.png").convert("RGBA").resize((80, 80), Image.BOX).crop((0, 0, 72, 80))
    v = np.array(v.crop(v.getbbox())).astype(float); v[..., 3] = np.where(v[..., 3] > 110, 255, 0)
    team = [(v, 30, 2), (pic("art_src/hero_althea/source/reconstructed/althea_clean_80x80.png"), 142, 1),
            (pic("art_src/hero_samurai64/source/source/samurai_original.png"), 106, 6), (pic("art_src/hero_aldric/source/original_64x64.png"), 68, 7)]
    for a, x, y in team: put(figs, rim(rim(shade(a, 1.18), "ffe08c", 1, -1, .55), "ffe08c", -1, -1, .55), middle(a, x), y)
    return s, glow(CX, 36, 34, "ffb84a", .3), dark(figs, "0f0a08")


def modes():
    h = 22 + 18 * np.abs(X - CX) / CX - 16 * noise(71, 11)[0][None, :] - 8 * noise(72, 4)[3][None, :]   # a wall of fire
    f = np.clip((Y - h) / 46, 0, 1) ** 0.8 * (0.75 + 0.5 * noise(73, 8, 2.2)) + 0.05
    f = np.maximum(f, 0.62 * np.exp(-np.hypot((X - CX) * .8, Y - 28) / 30))
    s = scene(f, "0d0606 220a08 43110b 721c0e a8320f dc5a16 f9922c ffd067")
    figs = empty()
    put(figs, rim(shade(figure("vaelor", True), 0.95), "ff8a2c", 1, -1, 0.7), -22, 1)
    put(figs, rim(shade(figure("veyrath"), 0.95), "ff8a2c", -1, -1, 0.7), 78, 0)
    put(figs, rim(rim(shade(figure("malvok"), 1.3), "ffb04a", 1, -1, 0.85), "ff8a2c", -1, -1, 0.6), 30, 3)
    return s, glow(CX, 34, 36, "ff6a1c", .5), dark(figs, "0d0606")


def shop():
    f = 0.62 * np.exp(-np.hypot((X - CX) * .75, (Y - 24) * 1.1) / 34) + 0.10
    planks = ((X + 4) % 22 < 1) & (Y < 50)
    f = np.where(planks, f * .5, f) * (0.88 + 0.24 * noise(3, 9, .25))
    awning = Y < 9 + 3 * np.abs(np.sin((X - 2) * np.pi / 14))   # the stall's cloth over the wares
    f = np.where(awning, np.where(((X - 2) // 14) % 2 < 1, .50, .16) * (0.8 + .3 * np.exp(-np.abs(X - CX) / 50)), f)
    s = scene(f, "0a0d0b 14201a 1f3427 2c4c35 446a42 6f8a4c a9a95a e6cf82")
    figs = empty()
    rng = np.random.default_rng(8)
    def coin(y, x):
        k = np.clip(1.15 - (y - 44) / 34, 0.2, 1)
        for dx, dy, c in [(-2, 0, "a86a18"), (-1, 0, "f0b93a"), (0, 0, "ffdc72"), (1, 0, "d99a2b"), (2, 0, "7c4a12"), (-1, -1, "ffe58a"), (0, -1, "ffe58a"), (1, -1, "e5ab35"), (-1, 1, "7c4a12"), (0, 1, "8a5414"), (1, 1, "5a330e")]:
            px, py = int(x) + dx, int(y) + dy
            if 0 <= px < N and 0 <= py < N: figs[py, px] = np.append(hexes(c)[0] * k, 255)
    coins = []
    for _ in range(620):
        x = rng.uniform(0, 172); top = 45 + 3 * np.cos(x / 9.0) + 5 * abs(x - CX) / CX
        y = top + rng.exponential(8)
        if y < 74: coins.append((y, x))
    coins.sort()
    for y, x in coins:
        if y < 48: coin(y, x)
    for path, x, tall, y in [("chest", 58, 46, 7), ("chest_gold", 116, 46, 7)]:
        a = pic(f"assets/sprites/ui/big/{path}.png", tall=tall); put(figs, rim(shade(a, 1.2), "ffe58a", 0, -1, .5), middle(a, x), y)
    for path, x, tall, y in [("gem", 21, 24, 27), ("gem", 153, 20, 31)]:
        a = pic(f"assets/sprites/ui/big/{path}.png", tall=tall); put(figs, shade(a, .88), middle(a, x), y)
    for y, x in coins:
        if y >= 48: coin(y, x)
    l = np.maximum(glow(58, 26, 18, "ffce5a", .55), glow(116, 26, 18, "ffce5a", .55))
    for x, y in [(40, 48), (88, 46), (134, 48)]: star(l, x, y, "fff6cf", 2)
    return s, l, dark(figs, "0a0d0b")


def archive():
    f = 0.13 + 0.05 * noise(131, 6) - 0.05 * (((Y % 9) < 1) | (((X + (Y // 9 % 2) * 8) % 17) < 1))
    for cx, w, top in [(CX, 25, -8), (32, 13, 4), (140, 13, 4)]:   # church windows under the moon
        arch = (np.abs(X - cx) < w) & (Y > top + w) & (Y < 52) | (np.hypot(X - cx, Y - top - w) < w) & (Y <= top + w)
        lead = (np.abs(X - cx) < 1) | ((Y - top) % 13 < 1) | (np.abs(np.abs(X - cx) - w * .55) < .8)
        f = np.where(arch, np.where(lead, 0.22, 0.52 + 0.34 * np.exp(-np.hypot(X - CX, Y - 12) / 40)), f)
    f += 0.18 * np.exp(-np.hypot(X - CX, Y - 30) / 36)
    s = scene(f, "080a12 10162a 1b2747 2b4070 4664a0 7093c8 a6c4e6 dcecf8")
    figs = empty()
    b = pic("assets/sprites/ui/big/story.png", tall=54); put(figs, rim(shade(b, 1.12), "ffd98a", 0, -1, .5), middle(b, CX), 0)
    l = glow(CX, 26, 26, "ffb45a", .45)
    for x, h in [(10, 12), (20, 7), (152, 8), (162, 13)]:   # candles
        for y in range(52 - h, 56): figs[y, x - 2:x + 3] = np.append(hexes("d9c9a4" if y > 53 - h else "f3e8c8")[0] * (1 - .35 * (y - 52 + h) / h), 255)
        figs[49 - h:52 - h, x] = np.append(hexes("ffd067")[0], 255); figs[48 - h, x] = np.append(hexes("f9922c")[0], 255)
        g = glow(x, 48 - h, 9, "ff9d3a", .7); l[..., :3] = np.where(g[..., 3:] > l[..., 3:], g[..., :3], l[..., :3]); l[..., 3] = np.maximum(l[..., 3], g[..., 3])
    return s, l, dark(figs, "080a12")


sheet = Image.new("RGBA", (W * 2, H * 2))
for i, paint in enumerate((hero, modes, shop, archive)):
    cell = Image.new("RGBA", (N, N))
    for layer in paint(): cell.alpha_composite(Image.fromarray(np.clip(layer, 0, 255).astype(np.uint8), "RGBA"))
    sheet.paste(cell.crop((0, 0, W, H)), (i % 2 * W, i // 2 * H))
sheet.convert("RGB").quantize(256, dither=Image.Dither.NONE).convert("RGB").save(OUT, optimize=True)
