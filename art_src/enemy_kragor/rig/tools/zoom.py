"""Crop of a 128 image at xS with a 4 px grid and coordinates. python -I zoom.py <img> <x0,y0,x1,y1> <S> <out.png> <font>"""
import sys
from PIL import Image, ImageDraw, ImageFont
img = Image.open(sys.argv[1]).convert("RGBA"); x0, y0, x1, y1 = map(int, sys.argv[2].split(",")); S = int(sys.argv[3])
font = ImageFont.truetype(sys.argv[5], 13)
bg = Image.new("RGBA", img.size, (70, 70, 80, 255)); bg.alpha_composite(img)
c = bg.crop((x0, y0, x1, y1)).resize(((x1 - x0) * S, (y1 - y0) * S), Image.NEAREST)
d = ImageDraw.Draw(c)
for x in range(x0, x1 + 1):
    if x % 4 == 0:
        d.line([((x - x0) * S, 0), ((x - x0) * S, c.height)], fill=(255, 255, 0, 120) if x % 8 else (255, 100, 0, 200))
        if x % 8 == 0: d.text(((x - x0) * S + 2, 1), str(x), fill=(255, 255, 0), font=font)
for y in range(y0, y1 + 1):
    if y % 4 == 0:
        d.line([(0, (y - y0) * S), (c.width, (y - y0) * S)], fill=(255, 255, 0, 120) if y % 8 else (255, 100, 0, 200))
        if y % 8 == 0: d.text((1, (y - y0) * S + 2), str(y), fill=(255, 255, 0), font=font)
c.save(sys.argv[4])
