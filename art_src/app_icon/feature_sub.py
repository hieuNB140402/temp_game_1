"""Adds "Parry RPG" under the name on feature A, in the picture's own 2 px cells (Pillow only).
Usage: python3 feature_sub.py <feature without it> <out png>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../assets/fonts/GrenzeGotisch[wght].ttf')
RAMP = ['fff0c0', 'ffe0a0', 'ffc870', 'f7a448', 'd8742a', 'a84a1c']   # gold, lit from above
W, H, CX, TOP = 150, 44, 268, 104
f = ImageFont.truetype(FONT, 27); f.set_variation_by_axes([900])
big = Image.new('L', (W * 4, H * 4)); g = f.font_variant(size=27 * 4); g.set_variation_by_axes([900])
ImageDraw.Draw(big).text((W * 2, H * 2), 'Parry RPG', font=g, fill=255, anchor='mm')
m = big.resize((W, H), Image.BOX).point(lambda v: 255 if v > 118 else 0)
box = m.getbbox(); o = Image.new('RGBA', (W, H))
edge = m.filter(ImageFilter.MaxFilter(5)); low = Image.new('L', (W, H)); low.paste(edge, (0, 1))
for e in (edge, low): o.paste((8, 5, 10, 255), (0, 0), e)
px, mp = o.load(), m.load()
for y in range(box[1], box[3]):
    for x in range(W):
        if mp[x, y]:
            t = (y - box[1]) / 24 * 5; i = int(t) + (1 if (t % 1) > (.3 if (x + y) % 2 else .75) else 0)
            if not mp[x, y - 1]: i = 0
            elif not mp[x, y + 1]: i = max(i, 4)
            px[x, y] = tuple(bytes.fromhex(RAMP[min(i, 5)])) + (255,)
a = Image.open(sys.argv[1]).convert('RGB'); o = o.resize((W * 2, H * 2), 0); a.paste(o, (CX - W, TOP - box[1] * 2 + 10), o); a.save(sys.argv[2], optimize=True); print(a.size, a.mode)
