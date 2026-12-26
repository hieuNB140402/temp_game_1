"""The pictures of the ending (scenes/tutorial/Ending.gd, data/cutscenes.json, scenes "end_..."):
  altar        what is left of the nameless altar: the candles burnt down, the swords of those who obeyed standing black round it, and the one Valeria laid down, clean
  soft_sun     the small pale sun of the ending
  day_moon     the crescent, pale, for Althea
  fallen_0..2  a man of the vanguard (far, middle, near) who stands with his great shield until the morning lets him go: his spear sinks, then he is ash and rises into the light
<venv python> -I art_src/tutorial/ending.py <out: assets/sprites/tutorial> <out: assets/sprites/vfx/ending> [altar | fallen | moon | sun]
then art_src/enemy_veyrath/fx/pack.py assets/sprites/vfx/ending. An art pixel is 4 px for the altar (the backgrounds' own), 4.963 for the men (the heroes')."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "ui_modes"), str(ROOT / "hero_aldric" / "fx"), str(ROOT / "hero_aldric" / "rig" / "tools")]


# ------------------------------------------------------------------ the altar
def altar():
    import event_props as P
    from event_props import BLOOD, BONE, CLOTH, GOLD, G, IRON, STONE, Thing, X, Y, box, masonry, noise, rubble, skull

    def sword(o, x, y, ang, long, dirty, seed):
        """Point down in the stone at (x, y), leaning by ang; its hilt above."""
        s, c = math.sin(ang), math.cos(ang); a = (X - x) * s - (Y - y) * c; b = (X - x) * c + (Y - y) * s; n = noise(seed, 3)
        o.lay((a > -1) & (a < long + 1) & (np.abs(b) < 2.2), .02, IRON); o.lay((a >= 0) & (a < long) & (np.abs(b) < 1.4), .30 - .10 * np.sign(b) + .2 * (n - .5), IRON)
        if dirty: o.lay((a >= 0) & (a < long * .74) & (np.abs(b) < 1.4) & (n > .34), .26 + .16 * (b < 0), BLOOD)
        o.lay((np.abs(a - long) < 1.6) & (np.abs(b) < 6.4), .02, IRON); o.lay((np.abs(a - long) < .9) & (np.abs(b) < 5.6), .40 - .02 * b, IRON); o.lay((a > long + 1) & (a < long + 8) & (np.abs(b) < 1.1), .22 + .12 * (np.mod(a, 2) < 1), CLOTH); o.lay(np.hypot(a - long - 9, b) < 1.7, .42, IRON)

    o = Thing(); T = G - 30; n = noise(70, 6)
    for x, y, ang, long, sd in ((-59, G - 1, -.02, 33, 1), (-50, G - 3, .12, 38, 2), (49, G - 3, -.10, 36, 3), (58, G - 1, .04, 31, 4)): sword(o, x, y, ang, long, True, sd)
    back = (np.maximum(np.hypot(X - 11, (Y - T + 20) * .95), np.hypot(X + 11, (Y - T + 20) * .95)) < 33) & (np.abs(X) < 22) & (Y < T) | ((np.abs(X) < 22) & (Y > T - 20) & (Y < T))
    o.lay(back, masonry(13, 9, 71, 6, T) * .84 + .05, STONE); e = back & ~(np.roll(back, 3, 0) & np.roll(back, 2, 1) & np.roll(back, -2, 1)); o.lay(e, .56 - .010 * X + .2 * (n - .5), STONE)
    r = np.hypot(X, Y - T + 28); a = np.arctan2(Y - T + 28, X); rays = (np.abs(np.mod(a / np.pi * 8, 1) - .5) < .22) & (r > 11) & (r < 13.4 + 2 * (np.floor(a / np.pi * 8) % 2)); o.lay(back & rays, .62, STONE)
    o.lay(back & (np.abs(r - 8.2) < 1.3), .70 - .014 * X + .15 * (n - .5), STONE); o.lay(back & (r < 7), .05 + .05 * n, STONE)
    crack = back & (np.abs(X - 3 - 5 * (noise(91, 5) - .5) - .28 * (Y - T + 28)) < .8); o.lay(crack, .03, STONE)                                  # the dead sun has split
    o.lay(box(-48, G - 5, 48, G), masonry(15, 5, 72, 0, G - 5, .44), STONE); o.lay(box(-43, G - 10, 43, G - 6), masonry(12, 5, 73, 4, G - 10, .46), STONE)
    o.lay(box(-37, T + 5, 37, G - 11), masonry(10, 5, 74, 2, T + 5, .34), STONE)
    for x in (-25, -8.5, 8.5, 25):
        f = np.abs(X - x); m = (f < 6) & (Y > T + 6 + 5.5 * (f / 6) ** 2.1) & (Y < G - 11); o.lay(m, .04 + .008 * (Y - T), STONE); rim = (f < 7.2) & (Y > T + 5 + 5 * (f / 7.2) ** 2.1) & (Y < G - 11) & ~m; o.lay(rim, .54 - .03 * (X - x) / 2, STONE)
    for x in (-25, 25): skull(o, x, G - 11, .9)
    o.lay(box(-42, T, 42, T + 4), .60 - .09 * (Y - T) + .22 * (noise(75, 5) - .5) - .0018 * X, STONE); o.lay(box(-42, T + 5, 42, T + 5), .05, STONE)
    for x, l, w in [(-26, 12, 1), (-17, 21, 1), (-9, 8, .5), (3, 25, 1), (12, 10, .5), (19, 17, 1), (27, 7, .5)]:                                     # dry, all of it
        o.lay((np.abs(X - x - .7 * np.sin(Y / 4 + x)) <= w) & (Y >= T + 1) & (Y < T + l), .24 - .004 * (Y - T) + .10 * (X < x), BLOOD)
    for x, h, w in ((-40, 3, 3), (-36, 2, 2), (33, 2, 2), (36, 4, 3), (41, 2, 2)): o.lay(box(x, T - h, x + w - 1, T - 1), .60 - .16 * (X - x) / w, BONE); o.lay(box(x + w // 2, T - h - 1, x + w // 2, T - h - 1), .06, BONE)
    y0 = T - 2                                                                                                                                      # hers: not a mark on it
    o.lay((np.abs(Y - y0) <= 2) & (X > -23) & (X < 27), .02, IRON); o.lay((np.abs(Y - y0) <= 1) & (X >= -22) & (X < 25 - 2.4 * np.abs(Y - y0)), .86 - .20 * (Y - y0) + .06 * (n - .5), IRON); o.lay((Y == y0) & (X > -20) & (X < 20), .60, IRON)
    o.lay((np.abs(X + 24) < 1.6) & (np.abs(Y - y0 + 1) < 6), .02, IRON); o.lay((np.abs(X + 24) < 1.1) & (np.abs(Y - y0 + 1) < 5), .58, GOLD); o.lay((X < -25) & (X > -33) & (np.abs(Y - y0) < 1.1), .34 + .16 * (np.mod(X, 2) < 1), CLOTH); o.lay(np.hypot(X + 34, Y - y0) < 1.9, .62, GOLD)
    rubble(o, [(-66, 4, 4), (38, 5, 4), (66, 3, 3)], 80); return o.picture(66).astype(np.uint8)


# ------------------------------------------------------------------ the fallen
FW, FH, FX, FG, FPS = 116, 190, 40, 178, 24
GO = 0.75                                    # his spear sinks first, then he goes


def fallen(rank, seed):
    import ash as ASH
    from cuts3 import Frame
    from phalanx import FAR, GHOST, MID, NEAR, great, spear
    SH = (FH, FW); im, on = (great(17, 38, FAR), great(17, 40, MID), great(18, 41, NEAR))[rank]; h, w = on.shape; im = im * 0.72 + ASH.ashen(im) * 0.28; deep, con = ((0.46, 0.72), (0.26, 0.88), (0.12, 1.0))[rank]
    man, solid = ASH.still(SH, FX, FG, seed % 4, deep, con, kind="guard")(0.0)
    def pic(t):
        u = min(1.0, max(0.0, t / GO)); u = u * u * (3 - 2 * u); f = Frame(FW, FH); spear(f, FX - 9, FG - 4, -88.5 + 24 * u, 74 if rank else 66, 1.0, GHOST)
        f.a[solid] = np.concatenate([np.clip(man[solid], 0, 255).astype(np.uint8), np.full((solid.sum(), 1), 255, np.uint8)], 1); y0, x0 = FG - h + 1, int(FX + 6 - w / 2)
        f.a[y0:y0 + h, x0:x0 + w][on] = np.concatenate([im[on].astype(np.uint8), np.full((on.sum(), 1), 255, np.uint8)], 1); return f.a[..., :3].astype(float), f.a[..., 3] > 0
    b = ASH.Body(SH, pic, (0, FG - 74, FW, FG), -9.0, 0.1, GO, 1.15, seed, 3, 3, 0.0, 1); r = np.random.default_rng(seed); _, o = pic(GO + 0.3); ys, xs = np.nonzero(o); pick = r.random(len(ys)) < 0.17
    G = [(x, y, b.B[y, x], r.uniform(0.9, 1.7), r.uniform(10, 44), r.uniform(58, 118), r.uniform(0, 6.3), r.uniform(2, 6), int(r.integers(2, 6)), 1 + int(r.random() < 0.35)) for y, x in zip(ys[pick], xs[pick])]; out = []
    for i in range(int(3.7 * FPS)):
        t = i / FPS; f = Frame(FW, FH); b.draw(f, t)
        for x, y, t0, life, vx, vy, ph, sw, tone, big in G:                       # up, slowly at first, and to the light at the right; paler as it rises, then gone
            u = (t - t0) / life
            if not 0 <= u < 1: continue
            px, py = int(x + vx * u ** 1.5 + sw * math.sin(ph + u * 5) * u), int(y - vy * u ** 1.35); c = ASH.RAMP[min(5, tone + int(u * 2.4))]; c = c * (1 - 0.35 * u) + np.array((255, 226, 176)) * 0.35 * u; k = big if u < 0.6 else 1
            if u > 0.82 and (px + py + i) % 2: continue
            f.a[max(0, py):max(0, py + k), max(0, px):max(0, px + k)] = (*c.astype(np.uint8), 255)
        out.append(f)
    return out


# ------------------------------------------------------------------ the moon by day
def day_moon():
    """The game's own crescent as it hangs in a morning sky: its lit side to the sun at the right, its dark part only sky."""
    im = np.array(Image.open(ROOT.parent / "assets/sprites/vfx/sky/moon_0.png").convert("RGBA")).astype(float)[:, ::-1]; g = im[..., :3].mean(-1) * (im[..., 3] > 0)
    u = np.clip((g - 96) / 90, 0, 1); a = np.round(u * 4) / 4; c = np.array((214, 216, 222.)) * (1 - u[..., None]) + np.array((250, 248, 240.)) * u[..., None]
    return np.dstack([np.where(a[..., None] > 0, c, 0), a * 235]).astype(np.uint8)


# ------------------------------------------------------------------ the sun of a quiet morning
def soft_sun(n=24, S=74):
    """Small and pale, no fire: a disc in three tones and a glow round it in flat steps that breathes a little."""
    from cuts3 import Frame
    y, x = np.mgrid[0:S, 0:S] + 0.5 - S / 2; r, a = np.hypot(x, y), np.arctan2(y, x); out = []
    for i in range(n):
        p = math.tau * i / n; f = Frame(S, S); wob = 0.5 * np.sin(5 * a + p) + 0.5 * np.sin(8 * a - 2 * p + 1.3); b = 0.8 * math.sin(p)
        for rad, al, c in ((34 + b, 20, (255, 224, 168)), (26 + b, 34, (255, 230, 178)), (19 + b * 0.7, 62, (255, 236, 190))): f.a[r < rad + wob * 1.5] = (*c, al)
        for rad, c in ((12.4, (247, 214, 148)), (11.0, (252, 232, 184)), (8.2, (255, 247, 222))): f.a[r + 0.25 * wob < rad] = (*c, 255)
        out.append(f)
    return out


if __name__ == "__main__":
    what = sys.argv[3:] or ["altar", "fallen", "moon", "sun"]
    if "moon" in what: Image.fromarray(day_moon()).save(Path(sys.argv[1]) / "day_moon.png")
    if "altar" in what: Path(sys.argv[1]).mkdir(parents=True, exist_ok=True); Image.fromarray(altar()).save(Path(sys.argv[1]) / "altar.png")
    if "fallen" in what:
        from cuts3 import save
        for k in range(3): save(Path(sys.argv[2]), "fallen_%d" % k, fallen(k, 3 + 7 * k), FPS, (FX, FG))
    if "sun" in what:
        from cuts3 import save
        save(Path(sys.argv[2]), "soft_sun", soft_sun(), 8, (37, 37), True)
