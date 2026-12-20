"""Huyết Hỏa Đao Khí for the 64 x 64 samurai: two blades of blood-fire (kiếm khí) left in the air by the rising draw cut and the falling diagonal,
crossed into an X that flies at the enemy, and the X burnt into the enemy. Drawn in art pixels (one pixel = one pixel of the samurai, 4.96 pt at x1.5),
written as FxFlip sheets (assets/sprites/vfx/karma/<id>/sheet.png + sheet.json). No rings, halos or domes.

  python -I make_qi_fx.py <game root> [preview.png]

Prints the data/karma_fx.json layers for vfx_karma_wave (every sheet's pivot is the X's centre, so they share one offset from the hero's feet).
"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image

GAME = Path(sys.argv[1])
PX = 6 * 0.8271                       # screen pt per art px (the samurai's x1.5 grid)
ROOT = np.array([35.5, 61.5])         # the samurai's feet in art px
K = 2.0                               # size of the blades (the owner asked for twice the first size); the pixel stays the samurai's
C = np.array([84.0, 28.0])            # where the X forms: in front of him, clear of his body
HALF, W, BULGE = 19.0 * K, 5.2 * K, 3.6 * K   # half length of a blade, its thickness, how far it bows towards the enemy
RAMP = [(26, 4, 10), (64, 8, 18), (122, 14, 22), (196, 30, 26), (246, 98, 38), (255, 178, 74), (255, 240, 196)]   # black-red -> white-hot
CAN = int(80 * K)                     # sheet frame size (art px), the X's centre in the middle
rng = np.random.default_rng(7)


def blade_geo(angle):
    """A blade of fire across C at `angle` (deg, the cut's direction), bowing towards +x: centre curve samples, normals to the convex side."""
    d = np.array([math.cos(math.radians(angle)), math.sin(math.radians(angle))])
    n = np.array([-d[1], d[0]])
    if n[0] < 0:
        n = -n
    p0, p2 = C - d * HALF, C + d * HALF
    p1 = C + n * BULGE * 2.0
    s = np.linspace(0, 1, 400)[:, None]
    pts = (1 - s) ** 2 * p0 + 2 * (1 - s) * s * p1 + s ** 2 * p2
    tan = np.gradient(pts, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    nor = np.stack([-tan[:, 1], tan[:, 0]], 1)
    nor[(nor @ n) < 0] *= -1
    return pts, nor, s[:, 0]


GEO = {"rise": blade_geo(-52.0), "fall": blade_geo(52.0)}   # "/" from the draw cut, "\\" from the falling diagonal


def draw_blade(img, kind, upto=1.0, frame=0, heat=0.0, stretch=0.0, off=(0.0, 0.0), thin=1.0, shift=0):
    """Paints one blade into img (H x W x 4, art px with C at the canvas centre). upto: grown that far along the cut; heat: 0..1 brighter;
    stretch: art px of fire dragged behind (flight); thin: width factor and shift: steps down the ramp (cooling)."""
    pts, nor, s = GEO[kind]
    if kind == "fall":   # the falling cut grows from its top end
        s = 1.0 - s
    o = np.array([CAN / 2, CAN / 2]) - C + np.array(off)
    ys, xs = np.mgrid[0:CAN, 0:CAN]
    q = np.stack([xs + 0.5, ys + 0.5], -1).reshape(-1, 2) - o
    d2 = ((q[:, None, :] - pts[None, ::4, :]) ** 2).sum(-1)
    k = d2.argmin(1) * 4
    c, nn, ss = pts[k], nor[k], s[k]
    side = ((q - c) * nn).sum(1)
    along = ((q - c) * np.stack([nn[:, 1], -nn[:, 0]], 1)).sum(1)
    prof = np.sin(np.pi * np.clip(ss, 0, 1)) ** 0.75
    lead = 0.45 * W * prof * thin
    noise = rng.random(q.shape[0])
    lick = (0.9 + 0.9 * np.sin(ss * 31.0 + frame * 2.1) + 0.6 * np.sin(ss * 13.0 - frame * 1.3)) * prof * thin * K
    trail = 0.55 * W * prof * thin + np.maximum(0, lick) + stretch * K * prof
    inside = (side <= lead) & (side >= -trail) & (np.abs(along) < 1.0) & (ss <= upto) & (prof > 0.08)
    v = np.where(side >= 0, side / np.maximum(lead, 1e-3), side / np.maximum(trail, 1e-3))   # 1 = leading edge, -1 = trailing tip
    idx = np.where(v > 0.55, 6, np.where(v > 0.1, 5, np.where(v > -0.25, 4, np.where(v > -0.55, 3, np.where(v > -0.8, 2, 1)))))
    idx = np.clip(idx + np.where(heat > 0.5, 1, 0) - np.where((v < -0.6) & (noise < 0.35), 1, 0), 0, 6)
    front = (ss > upto - 0.12) & (upto < 1.0)
    idx = np.where(front, 6, idx)   # the growing head is white-hot
    idx = np.clip(idx + shift, 1, 6)
    flat = img.reshape(-1, 4)
    for i in np.nonzero(inside)[0]:
        if flat[i, 3] == 0 or idx[i] > ramp_index(flat[i]):
            flat[i] = (*RAMP[idx[i]], 255)


def ramp_index(px):
    for i, c in enumerate(RAMP):
        if tuple(px[:3]) == c:
            return i
    return -1


def embers(img, kind, frame, count=7, drift=(-1.5, -1.0)):
    count = int(count * K)
    pts, nor, _s = GEO[kind]
    o = np.array([CAN / 2, CAN / 2]) - C
    r = np.random.default_rng(100 + frame * 13 + (0 if kind == "rise" else 7))
    for _ in range(count):
        k = int(r.integers(60, 340))
        p = pts[k] - nor[k] * (W * 0.6 + r.random() * 3.0 * K) + np.array(drift) * K * frame * (0.6 + r.random()) + o
        x, y = int(p[0]), int(p[1])
        if 0 <= x < CAN and 0 <= y < CAN and img[y, x, 3] == 0:
            img[y, x] = (*RAMP[int(r.integers(3, 6))], 255)


def outline(img):
    """Black-red rim pixels round the fire where it borders the empty canvas on the trailing side (reads on the pale sky)."""
    a = img[..., 3] > 0
    ring = ~a & (np.roll(a, 1, 0) | np.roll(a, -1, 0) | np.roll(a, 1, 1) | np.roll(a, -1, 1))
    img[ring] = (*RAMP[0], 255)


def new():
    return np.zeros((CAN, CAN, 4), np.uint8)


def frames_blade(kind):
    out = []
    for g, up in enumerate((0.45, 1.0)):
        im = new(); draw_blade(im, kind, up, g, heat=1.0); outline(im); out.append((im, 25))
    return out


def sheet(fid, frames, loop=False):
    d = GAME / "assets/sprites/vfx/karma" / fid
    d.mkdir(parents=True, exist_ok=True)
    big = Image.new("RGBA", (CAN * len(frames), CAN), (0, 0, 0, 0))
    meta = []
    for i, (im, ms) in enumerate(frames):
        big.paste(Image.fromarray(im), (i * CAN, 0))
        meta.append({"filename": f"{fid} {i}", "frame": {"x": i * CAN, "y": 0, "w": CAN, "h": CAN}, "duration": ms})
    big.save(d / "sheet.png")
    (d / "sheet.json").write_text(json.dumps({"frames": meta, "meta": {"app": "art_src/hero_samurai64/fx/make_qi_fx.py", "image": "sheet.png",
                                                                       "size": {"w": big.width, "h": CAN}, "pivot": [CAN // 2, CAN // 2], "loop": loop}}, indent=1))
    return big


def main():
    built = {}
    # the rising blade: grows with the draw cut (0.28 s), hangs and flickers until the X forms (0.54 s)
    fr = frames_blade("rise")
    for f in range(4):
        im = new(); draw_blade(im, "rise", 1.0, f + 2); outline(im); embers(im, "rise", f); fr.append((im, 52))
    built["qi64_rise"] = sheet("qi64_rise", fr)
    fr = frames_blade("fall")   # the falling blade: grows with the second cut (0.475 s)
    im = new(); draw_blade(im, "fall", 1.0, 3); outline(im); fr.append((im, 20))
    built["qi64_fall"] = sheet("qi64_fall", fr)
    fr = []   # the X: the crossing flares white, then the whole X burns hot (0.53 - 0.61 s)
    for f, (heat, ms) in enumerate(((1.0, 33), (0.0, 47))):
        im = new(); draw_blade(im, "rise", 1.0, 6 + f, heat=heat); draw_blade(im, "fall", 1.0, 6 + f, heat=heat)
        if f == 0:
            cx = CAN // 2
            for k in range(-int(2 * K), int(2 * K) + 1):   # a white-hot cross where the blades meet
                im[cx, cx + k] = (*RAMP[6], 255); im[cx + k, cx] = (*RAMP[6], 255)
        outline(im); fr.append((im, ms))
    built["qi64_x"] = sheet("qi64_x", fr)
    fr = []   # in flight: fire dragged out behind both blades, embers shed
    for f in range(3):
        im = new(); draw_blade(im, "rise", 1.0, 9 + f, stretch=3.0 + f); draw_blade(im, "fall", 1.0, 9 + f, stretch=3.0 + f)
        outline(im); embers(im, "rise", f + 2, 5, (-3.0, 0.0)); embers(im, "fall", f + 2, 5, (-3.0, 0.0)); fr.append((im, 40))
    built["qi64_fly"] = sheet("qi64_fly", fr)
    fr = []   # on the enemy: "/" lands, "\\" lands a frame later, both burn white -> red -> smouldering lines that thin out
    for f, ms in enumerate((33, 33, 40, 50, 60, 70, 80, 90, 100)):
        im = new()
        heat = 1.0 if f < 3 else 0.0
        thin, shift = ((1.0, 0) if f < 3 else (max(0.22, 1.0 - 0.16 * (f - 2)), -(f - 2)))   # cooling: thinner, darker, the lines stay whole
        draw_blade(im, "rise", 1.0, 20 + f, heat=heat, thin=thin, shift=shift)
        if f >= 1:
            draw_blade(im, "fall", 1.0, 20 + f, heat=heat, thin=thin, shift=shift)
        if f < 5:
            outline(im)
        if 1 <= f <= 4:   # sparks thrown out along the arms
            r = np.random.default_rng(50 + f)
            for _ in range(int(18 * K)):
                a = math.radians(float(r.choice([-52, 52, 128, -128])) + float(r.normal(0, 10)))
                dist = (14 + f * 4 + float(r.random()) * 6) * K
                x, y = int(CAN / 2 + math.cos(a) * dist), int(CAN / 2 + math.sin(a) * dist)
                if 0 <= x < CAN and 0 <= y < CAN:
                    im[y, x] = (*RAMP[6 - min(3, f - 1)], 255)
        if f >= 4:
            embers(im, "rise", f, 6, (0.3, -1.8)); embers(im, "fall", f, 6, (0.3, -1.8))
        fr.append((im, ms))
    built["qi64_hit"] = sheet("qi64_hit", fr)
    off = [round(float(c), 1) for c in (C - ROOT) * PX]
    layers = [
        {"fx": "qi64_rise", "anchor": "hero_ground", "dx": off[0], "dy": off[1], "t": 0.28, "px": round(PX, 3), "z": 34},
        {"fx": "qi64_fall", "anchor": "hero_ground", "dx": off[0], "dy": off[1], "t": 0.475, "px": round(PX, 3), "z": 34},
        {"fx": "qi64_x", "anchor": "hero_ground", "dx": off[0], "dy": off[1], "t": 0.53, "px": round(PX, 3), "z": 35},
        {"fx": "qi64_fly", "anchor": "hero_ground", "dx": off[0], "dy": off[1], "t": 0.6, "px": round(PX, 3), "z": 35,
         "to": "enemy_chest", "to_dx": 0, "to_dy": 0, "travel": 0.12},
        {"fx": "qi64_hit", "anchor": "enemy_chest", "t": 0.715, "px": round(PX, 3), "z": 35}]
    print(json.dumps(layers))
    if len(sys.argv) > 2:
        rows = list(built.values())
        wmax = max(r.width for r in rows)
        pv = Image.new("RGBA", (wmax, CAN * len(rows)), (150, 160, 170, 255))
        for i, r in enumerate(rows):
            pv.alpha_composite(r, (0, i * CAN))
        pv.resize((pv.width * 4, pv.height * 4), Image.NEAREST).save(sys.argv[2])


if __name__ == "__main__":
    main()
