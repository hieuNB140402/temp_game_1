"""The stud the volume sliders are dragged by, drawn as flat facets lit from the upper left, in art pixels (shown at 2x like the bars): at rest, then held.
<venv python> -I art_src/ui_stone/make_thumb.py assets/sprites/ui/slider_thumb.png   (spear is the one the owner chose; star and claw were the others)"""
import sys
import numpy as np
from PIL import Image, ImageDraw

W, H = 31, 35
C = np.array([15.0, 17.0])
INK = (12, 11, 15)
STEEL = ["1d212a", "2c323d", "424a58", "5d6675", "838d9c", "b4bdc9"]
BRONZE = ["2e1b12", "50311f", "774c30", "a06d45", "c99761", "efcb94"]
EMBER = ["4a0f08", "8a1e0b", "c93c10", "f0691c", "ff9d3a", "ffdc86"]
LIGHT = np.array([-0.55, -0.83])
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def tone(ramp, a, b, lift=0.0):
    """The flat tone of the facet over the edge a-b, by the way that edge faces."""
    n = np.array([b[1] - a[1], a[0] - b[0]], float); m = (np.array(a) + b) / 2 - C
    if n @ m < 0: n = -n
    k = (n / (np.hypot(*n) + 1e-6)) @ LIGHT
    return rgb(ramp[int(np.clip(round(2.4 + 2.4 * k + lift), 0, 5))])


def ring(d, outer, inner, ramp, lift=0.0):
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        d.polygon([tuple(outer[i]), tuple(outer[j]), tuple(inner[j]), tuple(inner[i])], fill=tone(ramp, outer[i], outer[j], lift))


def mirror(right):
    """A closed outline from the points of its right half, top to bottom."""
    return [np.array(p, float) for p in right] + [np.array((30 - x, y), float) for x, y in reversed(right) if x != 15]


def shrink(p, kx, ky): return [C + (q - C) * (kx, ky) for q in p]


def draw(kind):
    m = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(m)
    if kind == "spear":     # a pointed plate between two short side blades
        blade = mirror([(15, 9), (23, 12), (29, 17), (23, 22), (15, 25)])
        ring(d, blade, shrink(blade, .5, .3), STEEL, .4)
        plate = mirror([(15, 1), (19, 7), (24, 11), (24, 23), (19, 27), (15, 33)])
    elif kind == "star":    # four blades crossed behind a square set on its tip
        for right in ([(15, 0), (18, 13), (15, 34)],): 
            b = mirror(right); ring(d, b, [np.array((15, q[1] * .7 + 5.1)) for q in b], STEEL, .6)
        side = [np.array(p, float) for p in [(0, 17), (13, 13), (17, 13), (30, 17), (17, 21), (13, 21)]]; ring(d, side, [np.array((q[0] * .7 + 4.5, 17)) for q in side], STEEL, .6)
        for sx in (-1, 1):
            for sy in (-1, 1):
                t = C + (sx * 10, sy * 11); d.polygon([tuple(t), tuple(C + (sx * 8, sy * 3)), tuple(C + (sx * 3, sy * 8))], fill=rgb(BRONZE[2 if sx > 0 or sy > 0 else 4]))
        plate = mirror([(15, 6), (24, 17), (15, 28)])
    else:                   # a shield plate whose four corners run out into claws
        plate = mirror([(15, 4), (19, 6), (26, 1), (25, 9), (28, 17), (25, 25), (26, 33), (19, 28), (15, 30)])
    inner = shrink(plate, .76, .78); bed = shrink(plate, .66, .68)
    ring(d, plate, inner, BRONZE, .3); ring(d, inner, bed, STEEL, -1.2); d.polygon([tuple(q) for q in bed], fill=rgb(STEEL[1]))
    if kind == "claw": ring(d, bed, shrink(plate, .4, .4), STEEL, 0)
    gem = mirror([(15, 9), (19, 13), (19, 21), (15, 25)] if kind != "star" else [(15, 10), (20, 17), (15, 24)])
    d.polygon([tuple(q) for q in shrink(gem, 1.3, 1.16)], fill=INK)
    table = shrink(gem, .45, .5); ring(d, gem, table, EMBER, .5); d.polygon([tuple(q) for q in table], fill=rgb(EMBER[4]))
    d.point([(14, 14), (14, 15), (13, 15)], fill=(255, 246, 214)); d.point([(17, 20)], fill=rgb(EMBER[5]))
    a = np.array(m)
    if kind == "spear":     # rivets, and the notches of the plate
        for x, y in [(15, 5), (15, 29)]: a[y, x] = (*rgb(BRONZE[5]), 255); a[y + 1, x] = (*INK, 255)
        for x in (8, 22):
            for y in (13, 21): a[y, x] = (*rgb(STEEL[5]), 255); a[y + 1, x] = (*INK, 255)
    solid = a[..., 3] > 0   # one dark line all around
    near = solid.copy()
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]: near |= np.roll(solid, (dy, dx), (0, 1))
    edge = near & ~solid; a[edge] = (*INK, 255)
    return Image.fromarray(a)


if __name__ == "__main__":
    m = draw(sys.argv[2] if len(sys.argv) > 2 else "spear")
    a = np.array(m).astype(float); a[..., :3] = np.where(a[..., :3].max(axis=-1, keepdims=True) > 20, a[..., :3] * .8 + 51, a[..., :3])   # held: lighter
    sheet = Image.new("RGBA", (W * 4, H * 2))
    for i, face in enumerate((m, Image.fromarray(a.astype(np.uint8)))): sheet.paste(face.resize((W * 2, H * 2), Image.NEAREST), (W * 2 * i, 0))
    sheet.save(sys.argv[1], optimize=True)
