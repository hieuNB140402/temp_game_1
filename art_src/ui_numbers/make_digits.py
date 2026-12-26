"""The digits of the damage numbers (scenes/battle/DamageNumber.gd): an own set in the spirit of Art Nouveau lettering, tall, with thick and thin strokes, low or high waists and
curled ends, drawn as strokes of changing width and cut to pixels of the fighters' own size (5 points).
  python3 -I art_src/ui_numbers/make_digits.py assets/sprites/ui/numbers/digits.png [preview.png]
The sheet: 11 cells across (0 to 9, +), CW x CH each; rows: the hero's blow (amber), a critical one (ember, larger), a blow taken (blood), a heal (green).
It prints each row's widths and foot: they go into DamageNumber.gd."""
import sys
import numpy as np
from PIL import Image, ImageDraw

S = 12      # the drawing is made S times larger
# strokes: lists of (x, y, width); the pen goes smoothly through the points. The digit stands between y 4 and y 29.
G = {
 '0': [[(10.5,4.6,1.7),(5.6,8.0,3.6),(4.3,16.5,4.6),(5.8,25.0,3.6),(10.5,28.6,1.7),(15.2,25.2,3.0),(16.8,16.5,3.4),(15.2,8.0,3.0),(10.5,4.6,1.7)]],
 '1': [[(3.6,11.0,1.4),(6.6,9.2,1.8),(9.3,4.8,2.4)],[(9.6,4.6,3.2),(9.4,14.0,4.2),(9.5,28.4,4.4)],[(5.0,28.7,1.4),(9.5,28.2,2.0),(14.0,28.7,1.4)]],
 '2': [[(4.9,11.6,3.6),(4.6,8.4,2.2),(8.6,4.7,2.0),(13.4,6.2,3.6),(14.2,11.2,4.2),(10.8,17.6,3.0),(5.6,24.0,2.0),(3.8,27.8,2.2)],[(3.8,27.6,2.4),(8.6,26.4,3.0),(13.2,28.6,3.2),(17.0,26.2,1.6),(17.2,23.8,1.2)]],
 '3': [[(4.6,9.0,3.4),(6.2,5.4,1.8),(10.6,4.7,2.4),(13.6,8.2,3.6),(11.8,12.4,2.6),(8.2,14.2,1.6)],[(8.2,14.2,1.6),(13.4,15.0,2.8),(15.8,20.6,4.6),(12.8,27.2,3.4),(7.6,28.7,1.8),(4.2,26.0,2.4),(4.6,23.2,3.4)]],
 '4': [[(11.6,4.6,1.8),(7.8,12.6,2.2),(3.4,21.4,2.4)],[(3.2,21.8,2.4),(9.6,21.0,2.4),(17.6,21.6,1.6)],[(12.8,12.6,2.6),(12.6,20.0,4.4),(12.8,28.6,3.8)]],
 '5': [[(15.6,4.4,1.4),(11.6,5.8,3.0),(6.8,5.2,2.6)],[(6.8,5.2,2.0),(5.8,10.0,2.2),(5.2,14.6,2.0)],[(5.2,14.6,1.8),(10.0,12.4,2.4),(15.0,15.8,4.0),(15.4,22.2,4.6),(11.4,27.8,2.8),(6.6,28.5,1.8),(4.0,25.8,2.6),(4.6,23.4,3.2)]],
 '6': [[(15.4,7.2,3.0),(13.4,4.7,1.6),(9.4,6.0,2.2),(5.4,12.4,3.8),(4.5,20.4,4.6),(6.8,27.0,3.2),(11.0,28.6,1.9),(15.2,25.4,3.2),(15.8,20.4,3.6),(12.4,15.6,2.2),(7.8,16.8,1.4),(5.4,20.0,1.4)]],
 '7': [[(3.4,9.0,1.4),(4.2,5.8,2.4),(9.0,6.4,3.2),(13.2,5.4,2.6),(16.4,4.6,1.8)],[(16.2,4.8,1.8),(12.2,13.2,2.8),(9.4,21.4,4.0),(8.8,28.6,4.4)]],
 '8': [[(10.2,14.8,2.2),(5.8,10.8,3.2),(6.4,6.2,2.6),(10.4,4.6,1.7),(14.2,6.6,2.6),(14.2,10.8,2.8),(10.2,14.8,2.6),(5.4,19.6,3.4),(5.0,24.6,4.0),(10.2,28.7,1.9),(15.6,24.8,3.8),(15.2,19.4,3.6),(10.2,14.8,2.2)]],
 '9': [[(5.4,26.2,3.0),(7.4,28.6,1.6),(11.4,27.2,2.2),(15.4,20.8,3.8),(16.3,12.8,4.6),(14.0,6.4,3.2),(9.8,4.7,1.9),(5.6,7.8,3.2),(5.0,12.8,3.6),(8.4,17.6,2.2),(13.0,16.4,1.4),(15.4,13.2,1.4)]],
}
TONES = [  # outline, shade, body, light, glint
 [(38,16,12),(158,82,24),(226,146,46),(250,196,92),(255,240,196)],
 [(56,8,8),(206,58,20),(255,124,34),(255,206,96),(255,255,236)],
 [(26,4,10),(120,14,26),(196,34,44),(238,92,84),(255,204,188)],
]


def curve(pts, n=26):
    p = np.array(pts, float); q = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); out = []
    for i in range(1, len(q)-2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = q[i-1], q[i], q[i+1], q[i+2]
            out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(p[-1]); return out


def glyph(strokes, k, fat, h, w):
    im = Image.new('L', (w*S, h*S)); d = ImageDraw.Draw(im)
    for s in strokes:
        for x, y, t in curve(s):
            r = max(.62, t/2*k*fat)*S; x, y = x*k + 1.0, (y - 4)*k + 2.0
            d.ellipse([x*S-r, y*S-r, x*S+r, y*S+r], fill=255)
    return np.asarray(im, float).reshape(h, S, w, S).mean((1, 3))/255 > .44


def paint(m, tone, foot):
    h, w = m.shape; out = np.zeros((h, w, 4), np.uint8); sh = lambda a, dy, dx: np.roll(np.roll(a, dy, 0), dx, 1)
    ring = m.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (2, 0)): ring |= sh(m, dy, dx)
    line, dark, body, light, glint = tone
    out[ring] = (*line, 255)
    y = np.arange(h)[:, None]*np.ones((1, w))
    out[m] = (*body, 255)
    out[m & (y > foot*.66)] = (*dark, 255)                    # flat tones, no dither: the pixels are the fighters'
    out[m & ~sh(m, 1, 0) & (y < foot*.62)] = (*light, 255)
    out[m & ~sh(m, 1, 0) & (y < 3)] = (*glint, 255)
    return out


# a blow, a critical one (larger letters, never larger pixels), a blow taken, a heal
SIZES = [(.60, 1.02), (.80, 1.0), (.60, 1.02), (.60, 1.02)]
TONES.append([(8,26,16),(30,112,62),(74,190,96),(170,240,140),(236,255,214)])
CW, CH = 19, 26
G['+'] = [[(3.0,17.0,3.4),(15.0,17.0,3.4)],[(9.0,10.6,3.4),(9.0,23.4,3.4)]]
if __name__ == '__main__':
    sheet = np.zeros((CH*4, CW*11, 4), np.uint8)
    for r, (k, fat) in enumerate(SIZES):
        adv = []
        for i, c in enumerate('0123456789+'):
            m = glyph(G[c], k, fat, CH, CW); x = np.where(m.any(0))[0]; m = np.roll(m, 1-x[0], 1); adv.append(int(x[-1]-x[0]+1))
            foot = int(np.where(m.any(1))[0].max()) if c != '+' else foot
            sheet[r*CH:(r+1)*CH, i*CW:(i+1)*CW] = paint(m, TONES[r], foot)
        print('row', r, 'WIDTH', adv, 'foot', foot)
    im = Image.fromarray(sheet); im.save(sys.argv[1]); print(im.size)
    if len(sys.argv) > 2:
        bg = Image.new('RGBA', im.size, (70, 78, 84, 255)); bg.alpha_composite(im); bg.resize((im.width*7, im.height*7), 0).save(sys.argv[2])
