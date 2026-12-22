"""The skill screen's stone frames as one pixel atlas (nine patches), drawn on a 2 px grid.
   python -I make_frames.py <out png>      prints the regions for scenes/ui/StoneFrame.gd"""
import sys
import numpy as np
from PIL import Image, ImageDraw
P = 2; PAD = 12
INK = (10, 8, 14)
PAL = {  # highlight, light, body, shade, deep
 'stone': [(226,176,160),(150,116,118),(92,70,82),(56,42,54),(30,23,32)],
 'gold':  [(255,246,200),(255,212,104),(222,138,40),(142,72,20),(66,30,12)],
 'pick':  [(255,255,240),(255,232,150),(250,166,52),(178,88,22),(84,36,12)],
 'call':  [(230,255,232),(150,238,166),(76,184,102),(34,104,54),(14,48,26)],
}
rng = np.random.default_rng(11)

class Cell:
    def __init__(s, w, h, pal):
        s.w, s.h, s.p = w, h, PAL[pal]
        s.im = Image.new('RGBA', (w+2*PAD, h+2*PAD), (0,0,0,0)); s.d = ImageDraw.Draw(s.im)
    def arr(s): return np.array(s.im)
    def put(s, a): s.im = Image.fromarray(a.astype(np.uint8), 'RGBA'); s.d = ImageDraw.Draw(s.im)

def dist_oct(w, h, cut):
    y, x = np.mgrid[-PAD:h+PAD, -PAD:w+PAD] + 0.5
    dx = np.minimum(x, w-x); dy = np.minimum(y, h-y)
    return np.minimum(np.minimum(dx, dy), (dx+dy-cut)/1.3), x, y

def dist_hex(w, h, k):
    y, x = np.mgrid[-PAD:h+PAD, -PAD:w+PAD] + 0.5
    dx = np.minimum(x, w-x); dy = np.minimum(y, h-y); m = h/2; n = np.hypot(m, k)
    return np.minimum(dy, (dx*m - k*np.abs(y-m)*0 - k*(m-dy))/n), x, y

def rails(c, d, x, y, bands, face=True):
    """bands: palette index per art pixel from the outside in (-1 ink). Lit from the top left, chipped at random."""
    a = c.arr(); h, w = d.shape
    i = np.floor(d).astype(int)
    lit = (np.minimum(x, y*1.0) < np.minimum(c.w-x, c.h-y))
    for k, b in enumerate(bands):
        m = i == k
        if b < 0: a[m] = (*INK, 255); continue
        bb = np.full(d.shape, b)
        if b == 1: bb = np.where(lit, 1, 2)
        r = rng.random(d.shape)
        if b in (1, 2): bb = np.where(r < 0.06, 0, np.where(r > 0.88, 3, bb))   # worn edges and cracks
        cols = np.array([(*q, 255) for q in c.p])
        a[m] = cols[bb][m]
    inside = i >= len(bands)
    if face:
        f = np.zeros((h, w, 4)); f[...] = (19, 15, 23, 255)
        r = rng.random((h, w)); f[r < 0.03] = (27, 22, 32, 255); f[r > 0.975] = (13, 10, 17, 255)
        a[inside] = f[inside]
        s = i == len(bands); a[s] = (11, 9, 14, 255)
    else: a[inside] = 0
    c.put(a)

def shard(c, pts, ridge=None, flip=lambda q: q):
    """A faceted splinter: ink edge, a lit half above the ridge, a shaded half below."""
    q = [(p[0]+PAD, p[1]+PAD) for p in map(flip, pts)]
    for ox, oy in ((1,0),(-1,0),(0,1),(0,-1)): c.d.polygon([(a+ox, b+oy) for a, b in q], fill=(*INK,255), outline=(*INK,255))
    c.d.polygon(q, fill=(*c.p[2],255), outline=(*c.p[3],255))
    if ridge:
        up = [(p[0]+PAD, p[1]+PAD) for p in map(flip, ridge)]
        c.d.polygon(up, fill=(*c.p[1],255)); c.d.line(up[:2], fill=(*c.p[0],255))
        c.d.point(up[0], fill=(*c.p[0],255))

def corners(c, fn):
    W, H = c.w-1, c.h-1
    for f in (lambda q: q, lambda q: (W-q[0], q[1]), lambda q: (q[0], H-q[1]), lambda q: (W-q[0], H-q[1])): fn(f)

def clamp(c, s=1.0, only=None):
    def one(f):
        shard(c, [(-1,8*s),(8*s,-1),(10*s,3*s),(3*s,10*s)], [(0,8*s),(8*s,0),(9*s,2*s),(2*s,9*s)], f)
    corners(c, one)

def crystal(c):
    def one(f):
        for t in (lambda q: q, lambda q: (q[1], q[0])):
            g = lambda q, t=t: f(t(q))
            shard(c, [(14,9),(27,10),(19,14),(13,17)], [(15,10),(25,10),(18,12)], g)
            shard(c, [(8,-3),(20,-4),(24,0),(40,3),(26,6),(12,8)], [(10,-2),(20,-3),(38,3),(18,2)], g)
            shard(c, [(22,-1),(27,-5),(31,1)], [(24,-1),(27,-4),(28,0)], g)
        shard(c, [(-5,14),(3,3),(14,-5),(19,3),(12,12),(3,19)], [(-3,13),(13,-3),(16,2),(2,16)], f)
        shard(c, [(3,6),(6,3),(10,7),(7,10)], [(4,6),(6,4),(8,6)], f)
    corners(c, one)

def glow(c, d, col, n=10, top=150):
    a = c.arr(); o = (d < 0) & (a[..., 3] == 0)
    k = np.clip(1 + d/n, 0, 1)**1.6*top
    k = np.round(k/22)*22
    a[o] = np.stack([np.full(d.shape, v) for v in (*col,)] + [k], -1)[o]; c.put(a)

cells = {}
W = 136
c = Cell(W, W, 'stone'); d, x, y = dist_oct(W, W, 12); rails(c, d, x, y, [-1,1,2,3,-1,4,2,-1]); crystal(c); cells['panel'] = (c, 44)
c = Cell(100, 100, 'stone'); d, x, y = dist_oct(100, 100, 9); rails(c, d, x, y, [-1,1,2,3,-1]); clamp(c, 1.25); cells['band'] = (c, 20)
for n, pal, full in [(n+o, pal, not o) for n, pal in (('card','stone'),('card_on','gold'),('card_pick','pick'),('card_call','call')) for o in ('', '_open')]:   # _open: hollow, to lie over a picture
    c = Cell(80, 80, pal); d, x, y = dist_oct(80, 80, 6); rails(c, d, x, y, [-1,1,2,-1], full)
    if n[:9] in ('card_pick','card_call'): glow(c, d, (255,138,42) if 'pick' in n else (95,207,122))
    clamp(c, 0.8); cells[n] = (c, 12)
c = Cell(80, 80, 'stone'); d, x, y = dist_oct(80, 80, 6); rails(c, d, x, y, [-1,3,4,-1]); cells['slot'] = (c, 12)
for n, h in (('plaque',55),('plate',66)):
    w = 200; k = h*0.42; c = Cell(w, h, 'stone'); d, x, y = dist_hex(w, h, k); rails(c, d, x, y, [-1,1,2,3,-1,4,2,-1])
    m = h/2
    for f in (lambda q: q, lambda q: (w-1-q[0], q[1])):
        shard(c, [(-11,m),(4,m-4),(4,m+4)], [(-9,m),(4,m-3),(4,m)], f)
        for s in (-1, 1):
            g = lambda q, s=s: f((q[0], m+s*q[1]))
            shard(c, [(k*.55-9, m*.62),(k*.55+3, m*.45),(k*.55+4, m*.72)], [(k*.55-8, m*.62),(k*.55+3, m*.48),(k*.55+3, m*.6)], g)
            shard(c, [(-1,0),(k-2,m),(k+12,m),(k+5,m-6),(11,0)], [(1,0),(k-1,m-1),(k+6,m-2),(6,0)], g)
        shard(c, [(-3,m),(4,m-6),(10,m),(4,m+6)], [(-1,m),(4,m-4),(8,m)], f)
    cells[n] = (c, int(k)+22)
def gemcell(w, h, side):
    c = Cell(w, h, 'stone'); cx, cy = w//2, h//2
    for f in (lambda q: q, lambda q: (2*cx-q[0], q[1])):
        for pts, r in side: shard(c, pts, r, f)
    gw, gh = 6, 9
    for r, col in ((3, INK),(2, PAL['gold'][3]),(1, PAL['gold'][1]),(0,(214,32,52))):
        c.d.polygon([(cx+PAD,cy+PAD-gh-r),(cx+PAD+gw+r,cy+PAD),(cx+PAD,cy+PAD+gh+r),(cx+PAD-gw-r,cy+PAD)], fill=(*col,255))
    c.d.polygon([(cx+PAD,cy+PAD-gh),(cx+PAD,cy+PAD+gh),(cx+PAD-gw,cy+PAD)], fill=(140,14,34,255))
    c.d.polygon([(cx+PAD,cy+PAD-6),(cx+PAD+2,cy+PAD-2),(cx+PAD,cy+PAD+1),(cx+PAD-2,cy+PAD-2)], fill=(255,176,160,255)); return c
cy = 13
cells['crest'] = (gemcell(72, 26, [([(34,cy-6),(20,cy-3),(2,cy),(20,cy+4),(34,cy+7)], [(33,cy-5),(4,cy),(33,cy)]), ([(28,cy-3),(20,cy-10),(33,cy-8)], [(27,cy-4),(21,cy-9),(32,cy-7)])]), 0)
cells['clasp'] = (gemcell(26, 60, [([(12,2),(5,16),(8,24),(12,24)], [(11,4),(7,16),(11,20)]), ([(12,57),(5,43),(8,35),(12,35)], [(11,55),(6,43),(11,38)])]), 0)
S = 420; sheet = Image.new('RGBA', (S, 700), (0,0,0,0)); px = py = rowh = 0; reg = {}
for n, (c, m) in sorted(cells.items(), key=lambda q: -q[1][0].h):
    w, h = c.im.size
    if px+w > S: px, py, rowh = 0, py+rowh+1, 0
    sheet.paste(c.im, (px, py)); reg[n] = (px*P, py*P, w*P, h*P, (m+PAD)*P); px += w+1; rowh = max(rowh, h)
sheet = sheet.crop((0, 0, S, py+rowh)); sheet.resize((sheet.width*P, sheet.height*P), 0).save(sys.argv[1], optimize=True)
for n, r in reg.items(): print(f'\t"{n}": [Rect2({r[0]}, {r[1]}, {r[2]}, {r[3]}), {r[4]}.0],')
