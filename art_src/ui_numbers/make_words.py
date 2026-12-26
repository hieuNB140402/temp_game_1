"""The words of the defence in the game's own letters (the damage digits' hand: tall, thick and thin strokes, blade ends): PARRY and DODGE on their buttons (DefenseFace),
PARRY, DODGE and PERFECT over the hero (DefenseWord). One picture a word; a swept cut runs out of the last letter and under the word.
  python3 -I art_src/ui_numbers/make_words.py assets/sprites/ui/words [preview.png]
The files: parry.png, dodge.png (buttons), perfect_parry.png (gold), perfect_dodge.png (ice), small_parry.png, small_dodge.png (a plain defence), gain.png (+1 to +9, a cell each, set to the right: the energy icon follows)."""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_digits import G  # noqa: E402  the damage numbers' own digits

S = 12      # the drawing is made S times larger
# letter: (advance, strokes); a stroke is (x, y, width)... with the pen going smoothly through the points. A letter stands between y 4 and y 29.
L = {
 'P': (17.5, [[(1.2,6.6,.6),(4.2,5.0,2.4),(6.6,5.6,3.0)], [(6.4,4.6,3.2),(6.0,14,4.4),(6.2,24,4.2),(5.4,31.0,.8)],
              [(6.2,6.4,1.4),(11.0,4.4,2.6),(15.4,8.6,4.4),(14.4,14.4,3.4),(10.0,17.6,2.0),(7.0,16.6,1.0)]]),
 'A': (17.5, [[(9.8,2.6,.8),(8.0,9,2.0),(4.8,20,2.4),(1.2,29.4,1.0)], [(9.4,3.4,2.4),(11.6,12,4.4),(13.8,23,4.6),(17.6,29.2,1.0)],
              [(1.6,21.6,.7),(7.0,19.6,2.0),(14.0,20.4,1.4)]]),
 'R': (18.0, [[(1.2,6.6,.6),(4.2,5.0,2.4),(6.6,5.6,3.0)], [(6.4,4.6,3.2),(6.0,14,4.4),(6.2,24,4.2),(5.2,29.4,1.4)],
              [(6.2,6.4,1.4),(10.8,4.4,2.6),(14.8,8.2,4.2),(13.4,13.6,3.0),(8.0,16.2,1.4)], [(8.4,16.0,1.8),(12.0,20.0,4.2),(14.6,26.0,4.0),(19.2,29.6,.8)]]),
 'Y': (17.0, [[(.8,6.4,.6),(3.4,4.8,3.2),(6.2,10.0,4.6),(9.6,16.4,3.6)], [(16.8,2.8,.7),(14.4,8.0,2.2),(10.4,15.6,2.8),(9.2,22.0,4.4),(8.6,29.0,2.4)]]),
 'D': (18.5, [[(1.0,6.8,.6),(4.0,5.0,2.4),(6.6,5.6,3.0)], [(6.4,4.6,3.2),(6.0,15,4.4),(6.2,27.6,3.4)],
              [(5.8,6.0,1.4),(11.4,5.0,2.8),(16.2,11.4,4.6),(15.8,20.4,4.4),(11.0,27.4,2.8),(3.0,28.6,1.0)]]),
 'O': (18.5, [[(12.4,3.4,.8),(6.6,6.6,3.6),(4.2,15.6,4.8),(6.0,25.0,4.0),(10.6,28.4,1.8),(15.6,24.6,3.4),(16.8,15.4,4.2),(14.0,7.0,3.0),(9.0,4.6,1.2)]]),
 'G': (18.0, [[(16.4,9.4,2.6),(14.4,5.2,1.8),(9.6,4.8,2.2),(5.0,11,4.2),(4.4,19,4.8),(7.4,26.6,3.6),(12.2,28.2,2.0),(15.2,25.0,3.0),(15.2,18.4,4.0)], [(10.0,18.6,.8),(14.0,17.0,2.2),(18.4,17.8,.8)]]),
 'E': (16.0, [[(6.0,4.6,3.0),(5.6,14,4.6),(6.0,27.2,3.6)], [(1.0,7.0,.6),(5.0,5.0,2.4),(10.4,6.4,2.8),(15.6,3.8,.8)], [(5.8,15.8,1.4),(10.0,15.0,2.4),(13.8,16.8,.8)],
              [(5.6,27.0,2.6),(10.4,27.8,3.0),(15.8,23.8,.8)]]),
 'F': (15.0, [[(6.0,4.6,3.0),(5.6,14,4.6),(5.8,24,4.2),(4.8,31.0,.8)], [(1.0,7.0,.6),(5.0,5.0,2.4),(10.4,6.4,3.0),(16.4,3.6,.8)], [(5.8,16.0,1.4),(10.0,15.2,2.6),(14.0,17.2,.8)]]),
 'C': (16.0, [[(15.8,9.0,3.0),(13.6,5.0,1.8),(9.0,5.2,2.4),(5.0,11,4.2),(4.4,19,4.8),(7.4,26.4,3.6),(11.6,28.2,2.2),(16.4,23.6,.8)]]),
 'T': (15.0, [[(.4,8.4,.6),(3.0,5.4,3.0),(8.0,6.4,3.2),(13.0,5.2,2.4),(17.0,3.0,.7)], [(8.4,6.0,3.0),(8.0,16,4.6),(8.2,24.6,4.0),(7.0,30.4,.8)]]),
}
# outline, deep, shade, body, light, glint
GOLD = [(30,14,10),(108,46,16),(172,92,26),(232,156,48),(252,208,104),(255,246,212)]
ICE = [(10,16,32),(38,62,104),(70,112,156),(136,184,212),(204,232,242),(255,255,255)]   # the moon's own light, as on DODGE

POWER = [(8,12,48),(26,40,132),(38,78,206),(82,150,250),(164,218,255),(255,255,255)]   # the energy icon's blue
for c, a in zip('0123456789+', (18, 13, 18, 17.5, 18, 17.5, 17.5, 16.5, 17.5, 18, 17.5)): L[c] = (a, G[c])


def curve(pts, n=30):
    p = np.array(pts, float); q = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); out = []
    for i in range(1, len(q)-2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = q[i-1], q[i], q[i+1], q[i+2]
            out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(p[-1]); return out


def word(text, k, sweep, caps=1.0, pad=5):
    """The word as a mask of pixels. `caps`: how much larger its first letter is. `sweep`: the cut under it, (start, end) as shares of the width, or None."""
    x, runs = 0.0, []
    for i, c in enumerate(text):
        adv, st = L[c]; m = caps if i == 0 else 1.0
        for s in st: runs.append([(x + px*m, 29 - (29-py)*m, w*(1 + (m-1)*.6)) for px, py, w in s])
        x += adv*m
    if sweep:
        a, b = sweep[0]*x, sweep[1]*x; low = sweep[2] if len(sweep) > 2 else 0.0
        runs.append([(a, 36.4+low, 1.6), (a + (b-a)*.3, 35.2+low, 2.1), (a + (b-a)*.68, 33.9+low, 2.7), (b, 31.0+low, 1.6)])
    top = 29 - 27*caps
    w, h = int(x*k) + pad*2 + 4, int((41-top)*k) + pad*2
    im = Image.new('L', (w*S, h*S)); d = ImageDraw.Draw(im)
    for s in runs:
        for px, py, t in curve(s):
            r = max(.34, t/2*k)*S; X, Y = (px*k + pad)*S, ((py-top)*k + pad)*S
            d.ellipse([X-r, Y-r, X+r, Y+r], fill=255)
    m = np.asarray(im, float).reshape(h, S, w, S).mean((1, 3))/255 > .46
    seen = np.zeros_like(m)                       # crumbs of a stroke's thin end are no letters
    for y0, x0 in zip(*np.where(m)):
        if seen[y0, x0]: continue
        part, todo = [], [(y0, x0)]; seen[y0, x0] = True
        while todo:
            y, q = todo.pop(); part.append((y, q))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if m[y+dy, q+dx] and not seen[y+dy, q+dx]: seen[y+dy, q+dx] = True; todo.append((y+dy, q+dx))
        if len(part) < 9:
            for p in part: m[p] = False
    base = (29-top)*k + pad
    return m, (4-top)*k + pad, base


def paint(m, top, base, tone):
    h, w = m.shape; out = np.zeros((h, w, 4), np.uint8)
    def sh(a, dy, dx): return np.roll(np.roll(a, dy, 0), dx, 1)
    ring = m.copy()
    for dy, dx in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1),(2,0),(2,1),(2,-1)): ring |= sh(m, dy, dx)
    line, deep, dark, body, light, glint = tone
    out[ring] = (*line, 255)
    y = (np.arange(h)[:, None]*np.ones((1, w)) - top)/(base-top); x = np.ones((h, 1))*np.arange(w)[None]
    cut = y + .05*np.where((x.astype(int)//3) % 2, 1, -1)            # the tones meet on a broken edge, as beaten metal
    out[m] = (*body, 255); out[m & (cut > .56)] = (*dark, 255); out[m & (cut > .86)] = (*deep, 255)
    under = y > 1.06
    out[m & under] = (*body, 255); out[m & under & ~sh(m, -1, 0)] = (*dark, 255)
    edge = m & ~sh(m, 1, 0); left = m & ~sh(m, 0, 1)
    out[(edge | left) & (y < .52)] = (*light, 255); out[edge & under] = (*light, 255)
    out[edge & (y < .1)] = (*glint, 255)
    ys, xs = np.where(ring); return out[ys.min():ys.max()+1, xs.min():xs.max()+1]


WORDS = {'parry': ('PARRY', .80, (.10, 1.02), 1.14, GOLD), 'dodge': ('DODGE', .80, (.10, 1.02), 1.14, ICE),
         'perfect_parry': (('PERFECT', .43), ('PARRY', .54, (.08, 1.04, 1.4), 1.14), GOLD), 'perfect_dodge': (('PERFECT', .43), ('DODGE', .54, (.08, 1.04, 1.4), 1.14), ICE),   # two lines
         'small_parry': ('PARRY', .43, None, 1.12, GOLD), 'small_dodge': ('DODGE', .43, None, 1.12, ICE)}


def picture(spec):
    if isinstance(spec[0], str): return paint(*word(*spec[:4]), spec[4])
    a = paint(*word(*spec[0], None, 1.1), spec[2]); b = paint(*word(*spec[1]), spec[2])
    lap = 1; w = max(a.shape[1], b.shape[1]); out = np.zeros((a.shape[0]+b.shape[0]-lap, w, 4), np.uint8)
    for im, y in ((b, a.shape[0]-lap), (a, 0)):
        x = (w-im.shape[1])//2; part = out[y:y+im.shape[0], x:x+im.shape[1]]; on = im[..., 3] > 0; part[on] = im[on]
    return out


if __name__ == '__main__':
    ims = []
    for n, spec in WORDS.items():
        im = Image.fromarray(picture(spec)); im.save(f'{sys.argv[1]}/{n}.png'); print(n, im.size); ims.append(im)
    nine = [Image.fromarray(paint(*word(f'+{n}', .52, None), POWER)) for n in range(1, 10)]
    w, h = max(i.width for i in nine), max(i.height for i in nine); im = Image.new('RGBA', (w*9, h))
    for n, i in enumerate(nine): im.paste(i, (w*(n+1)-i.width, h-i.height))
    im.save(f'{sys.argv[1]}/gain.png'); print('gain', im.size, 'cell', w, h); ims.append(im)
    if len(sys.argv) > 2:
        z = 7; bg = Image.new('RGBA', (max(i.width for i in ims)*z + 20, sum(i.height*z + 14 for i in ims)), (58, 62, 68, 255)); y = 6
        for i in ims: b = i.resize((i.width*z, i.height*z), 0); bg.alpha_composite(b, (10, y)); y += b.height + 14
        bg.save(sys.argv[2])
