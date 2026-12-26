"""The calm skill pictures: one figure, one clear shape, a plain ground in the branch's colour; no enemy, no loose sparks.
usage: calm.py <raw captures of tools/rig/skill_art_shot.gd> <project> <out dir> [skill ids without sk_]
(a skill marked "solo" is read from <raw captures>_solo, filmed with SOLO=1: the effects without the hero)
calm_spec.py says, per skill, the frame and the two crops (raw px of the 1080 x 900 band)."""
import json, os, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calm_spec import SPEC
RAW, PRJ, OUT = sys.argv[1:4]
KEEP = 700   # raw px: a loose piece smaller than this is a spark or a chip, and goes


def tints():
    t = {}
    for tree in json.load(open(PRJ + '/data/skill_tree.json'))['trees'].values():
        col = {b['id']: b['color'] for b in tree['branches']}
        for n in tree['nodes']: t[n['skillId'][3:]] = col[n['branch']]
    t.update(aldric_basic='#C9C2B0', hellfire_basic='#FF7A2B', althea_basic='#E68BFF', valeria_basic='#FF6A5E')
    return t


def ground(w, h, tint, cx, cy, r):
    """One dark colour, a little lighter behind the subject; soft, on 6 px blocks, so no edge of it can be read as a shape."""
    c = np.array([int(tint[i:i + 2], 16) for i in (1, 3, 5)], float); c = c / c.max() * 255
    y, x = np.mgrid[0:h, 0:w]; x = x // 6 * 6 + 3; y = y // 6 * 6 + 3
    k = (.09 + .20 * np.exp(-(((x - cx) / r) ** 2 + ((y - cy) / r) ** 2) * 1.9))[..., None]
    return np.array([10, 8, 13]) * (1 - k) + c * k


def alone(a, sid, frame):
    """The film without the hero, laid on this one: the two may be a frame and a shake of the camera apart."""
    best = None
    for f in range(frame - 2, frame + 3):
        b = np.asarray(Image.open('%s_solo/sk_%s/f_%03d.png' % (RAW, sid, f)).convert('RGB')).astype(int)
        for step, r in ((4, 24), (1, 3)):
            c = (0, 0) if step == 4 else at[1:]; got = []
            for dy in range(c[0] - r, c[0] + r + 1, step):
                for dx in range(c[1] - r, c[1] + r + 1, step): got.append((np.minimum(np.abs(a[60:-60:5, 60:-60:5] - np.roll(b, (dy, dx), (0, 1))[60:-60:5, 60:-60:5]).sum(2), 90).mean(), dy, dx))
            at = min(got)
        if best is None or at[0] < best[0]: best = (*at, b, f)
    print(sid, 'laid on frame', best[4], 'shift', best[1:3], 'rest', round(best[0], 2)); return np.roll(best[3], best[1:3], (0, 1))


def layer(sid, frame, keep, solo, holes, own=0, back=1.0, shadow=0):
    a = np.asarray(Image.open('%s/sk_%s/f_%03d.png' % (RAW + ('_solo' if solo else ''), sid, frame)).convert('RGB')).astype(int)
    g = np.median(a[-60:, :200].reshape(-1, 3), 0)   # a dimmed screen has its own black
    m = np.abs(a - g).sum(2) > 7
    if shadow: m &= a.max(2) > 14   # her shadow on a darkened floor goes
    lab, n = nd.label(nd.binary_dilation(m, iterations=5))   # pieces that nearly touch belong together
    size = nd.sum(m, lab, range(n + 1)); big = size >= keep
    m &= big[lab]
    if own: lab, n = nd.label(m); m &= (nd.sum(m, lab, range(n + 1)) >= own)[lab]   # single flakes and chips go, even beside the figure
    if back < 1:   # men and walls step back so the hero stands out: he is what differs from the film without him (SOLO=1)
        b = alone(a, sid, frame); q = np.abs(a - b).sum(2) > 24; q = nd.binary_closing(q, iterations=3); lab, n = nd.label(q); q &= (nd.sum(q, lab, range(n + 1)) >= 1500)[lab]
        a = np.where(q[..., None], a, g + (a - g) * back).astype(int)
    gaps, n = nd.label(~m); size = nd.sum(~m, gaps, range(n + 1))   # the black of an armour or an eclipse is part of the figure
    return a, m | ((size < holes)[gaps] & ~m)


def cut(img, cx, cy, w, h, tw, th):
    x, y = round(cx - w / 2), round(cy - h / 2)
    c = img.crop((x, y, x + round(w), y + round(h)))
    return c.resize((tw, th), Image.NEAREST if w <= tw else Image.BOX)


def one(job):
    sid, tint = job; sp = SPEC[sid]; keep = sp.get('keep', KEEP)
    a, m = layer(sid, sp['f'], keep, sp.get('solo'), sp.get('holes', 1500), sp.get('own', 0), sp.get('back', 1.0), sp.get('shadow', 0)); tint = sp.get('tint', tint)
    ys, xs = np.nonzero(m); x0, x1 = np.percentile(xs, [.3, 99.7]); y0, y1 = np.percentile(ys, [.3, 99.7])
    big = sp.get('big') or ((x0 + x1) / 2, (y0 + y1) / 2, min(860, max(340, max(x1 - x0, y1 - y0) * 1.12)))
    sm = sp.get('small') or (big[0], big[1], min(1000, max(big[2] * 1.02, min(y1 - y0, big[2]) * 1.35)))
    P = 400   # room round the band, so a crop near its edge stays centred
    for (cx, cy, w), h, size, name in ((big, big[2], (372, 372), ''), (sm, sm[2] * 144 / 232, (232, 144), '_s')):
        if m[:, 0].any() and not sp.get('free'): cx = max(cx, w / 2)   # what the film's own edge cuts is cut by the picture's edge too
        if m[:, -1].any(): cx = min(cx, 1080 - w / 2)
        if m[0].any(): cy = max(cy, h / 2)
        g = ground(1080 + 2 * P, 900 + 2 * P, tint, cx + P, cy + P, w * .62)
        g[P:P + 900, P:P + 1080][m] = a[m]
        im = cut(Image.fromarray(g.clip(0, 255).astype('uint8')), cx + P, cy + P, w, h, *size)
        im.quantize(96 if not name else 64, dither=0).save('%s/sk_%s%s.png' % (OUT, sid, name), optimize=True)
    return sid, [round(v) for v in big], [round(v) for v in sm]


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); T = tints(); ids = sys.argv[4:] or list(SPEC)
    with Pool(8) as p:
        for r in p.imap(one, [(s, T[s]) for s in ids]): print(*r)
