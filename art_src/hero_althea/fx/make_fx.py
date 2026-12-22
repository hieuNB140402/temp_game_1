"""Althea's effect sheets for FxFlip (sheet.png + sheet.json), cut out of the kit's own sheets (../source/vfx).

The kit draws a whole action in one fixed cell (hand, flight and enemy together), and 15 of its 19 sheets run into the cell's edge. Here each
sheet is split into what happens at her, what flies, and what happens on the enemy, every piece keeps the kit's pixels, and what the edge cut
off is put back:
  radial   a ring: a lost pixel takes what the ring shows at the same distance from its middle
  mirror   a symmetric figure: a lost pixel takes its mirror image
Usage: python -I make_fx.py <source/vfx> <out dir>
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
F = 83   # ms a frame: the kit's 12 fps


def cells(name):
    p = next(SRC.glob(name + "_*f.png"))
    n = int(re.search(r"_(\d+)f$", p.stem)[1])
    a = np.asarray(Image.open(p).convert("RGBA"))
    w = a.shape[1] // n
    return [a[:, i * w:(i + 1) * w].copy() for i in range(n)]


def window(cell, cx, cy, l, t, r, b):
    """The cell's pixels in the window (cx-l .. cx+r, cy-t .. cy+b), and which of them lie outside the cell (lost)."""
    h, w = cell.shape[:2]
    out, lost = np.zeros((t + b + 1, l + r + 1, 4), np.uint8), np.ones((t + b + 1, l + r + 1), bool)
    x0, y0 = int(np.floor(cx)) - l, int(np.floor(cy)) - t
    for y in range(out.shape[0]):
        for x in range(out.shape[1]):
            if 0 <= y0 + y < h and 0 <= x0 + x < w:
                out[y, x], lost[y, x] = cell[y0 + y, x0 + x], False
    return out, lost, (cx - x0, cy - y0)


def radial(win, lost, c):
    ys, xs = np.mgrid[0:win.shape[0], 0:win.shape[1]]
    d = np.round(np.hypot(xs + 0.5 - c[0], ys + 0.5 - c[1])).astype(int)
    n = 0
    for k in np.unique(d[lost]):
        seen = win[(d == k) & ~lost]
        on = seen[seen[:, 3] > 0]
        if len(seen) and len(on) > len(seen) * 0.4:
            win[(d == k) & lost] = np.median(on, 0).astype(np.uint8)
            n += int(((d == k) & lost).sum())
    return n


def ring_centre(cell, x0=0):
    ys, xs = np.nonzero(cell[:, x0:, 3] > 60)
    return x0 + (xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2


def save(name, frames, pivot, ms=F, loop=False):
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    h, w = frames[0].shape[:2]
    sheet = np.concatenate(frames, 1)
    Image.fromarray(sheet, "RGBA").save(d / "sheet.png")
    fr = [{"filename": "%s %d" % (name, i), "frame": {"x": i * w, "y": 0, "w": w, "h": h}, "duration": ms if isinstance(ms, int) else ms[i]} for i in range(len(frames))]
    (d / "sheet.json").write_text(json.dumps({"frames": fr, "meta": {"image": "sheet.png", "size": {"w": w * len(frames), "h": h}, "loop": loop, "pivot": [round(float(p), 2) for p in pivot]}}, indent=1))
    rim = [i for i, f in enumerate(frames) if max(f[0, :, 3].max(), f[-1, :, 3].max(), f[:, 0, 3].max(), f[:, -1, 3].max()) > 8]
    print("%-14s %2d x %3dx%-3d %s" % (name, len(frames), w, h, "TOUCHES THE EDGE in %s" % rim if rim else "clear of the edge"))


def rings(name, cs, c, r, **kw):
    fr, back = [], 0
    for cell in cs:
        win, lost, cc = window(cell, c[0], c[1], r, r, r, r)
        back += radial(win, lost, cc)
        fr.append(win)
    print("   %s: %d px put back" % (name, back))
    save(name, fr, cc, **kw)


def main():
    # Wick Flick: the gather in her palm, the comet (carried by the game to wherever the enemy stands), the burst on the enemy
    c = cells("ba_wick_flick")
    rings("wick_gather", c[0:1], ring_centre(c[0]), 14)
    comet = []
    for cell in c[1:4]:
        ys, xs = np.nonzero(cell[..., 3] > 0)
        hx = xs.max()                                      # the needle's point, the front of the comet
        comet.append(window(cell, hx + 0.5, 44.5, 50, 14, 4, 14))
    for (w, lost, _), (w2, lost2, _) in zip(comet, comet[1:]):   # the first frame's tail was cut by the cell: the next frame has it
        m = lost & ~lost2
        w[m] = w2[m]
    save("wick_comet", [w for w, _, _ in comet], (50 - 10, 14.5), ms=55, loop=True)
    hit = (102.5, 44.5)
    rings("wick_burst", c[4:8], hit, 34)
    # states
    p = cells("parry_spark")
    rings("parry_spark", p[:7], (32.5, 32.5), 33)
    rings("hurt_burst", cells("hurt_burst"), (20.5, 20.5), 26)
    d = [window(x, 20, 22, 26, 22, 26, 10)[0] for x in cells("dodge_dust")]
    save("dodge_dust", d, (26, 25))
    a = [window(x, 36, 46, 38, 50, 38, 47)[0] for x in cells("die_ash")]
    save("die_ash", a, (38, 50 + 36))



def mirror(win, lost, c):
    """Lost pixels of a figure that is the same left and right take their mirror image."""
    n = 0
    for y, x in zip(*np.nonzero(lost)):
        m = int(round(2 * c[0] - x - 1))
        if 0 <= m < win.shape[1] and not lost[y, m] and win[y, m, 3] > 0:
            win[y, x] = win[y, m]
            lost[y, x] = False
            n += 1
    return n


def split(name, cs, c, l, t, r, b, heal=(), **kw):
    """Cells cut to a window round c; heal: per frame "r" (rings), "m" (mirror) or both."""
    fr, back = [], 0
    for i, cell in enumerate(cs):
        win, lost, cc = window(cell, c[0], c[1], l, t, r, b)
        h = heal[i] if i < len(heal) else ""
        if "m" in h:
            back += mirror(win, lost, cc)
        if "r" in h:
            back += radial(win, lost, cc)
        fr.append(win)
    print("   %s: %d px put back" % (name, back))
    save(name, fr, cc, **kw)
    return fr


def group2():
    # S01 Warden's Spark: the orb gathers, flies in an arc, bursts and leaves three flames
    c = cells("s01_wardens_spark")
    split("spark_gather", c[0:2], (18.5, 42.5), 16, 16, 16, 16)
    orb = [window(x, cx, cy, 44, 20, 18, 20)[0] for x, (cx, cy) in zip(c[2:6], ((29.0, 37.0), (50.5, 29.5), (71.5, 29.5), (92.5, 37.0)))]
    save("spark_orb", orb, (44.5, 20.5), ms=60, loop=True)
    split("spark_burst", c[6:10], (102.5, 46.5), 40, 40, 40, 40, ("", "r", "r", "r"))
    # S02 Gilded Aegis: whole, the kit's cell holds it
    split("aegis", cells("s02_gilded_aegis"), (48.0, 48.0), 50, 50, 50, 50)
    # S03 Moonmark Bolt: two charms wait, fly one after the other, cut twice and close into the mark
    c = cells("s03_moonmark_bolt")
    split("charm_high", c[0:2], (20.5, 14.5), 9, 9, 9, 9, loop=True)
    split("charm_low", c[0:2], (20.5, 36.5), 9, 9, 9, 9, loop=True)
    fr = [window(x, 102.5, 44.5, 34, 30, 34, 30)[0] for x in c[3:10]]
    fr[0][:, :20] = 0                                       # the second charm's trail belongs to its flight
    save("moonmark", fr, (34.5, 30.5))
    hold = window(c[7], 102.5, 44.5, 18, 17, 18, 17)[0]
    hold[..., 3] = (hold[..., 3] * 0.8).astype(np.uint8)
    for y, x in zip(*np.nonzero(hold[..., 3])):             # the mark alone, without the sparks still flying off it
        if np.hypot(x - 18.5, y - 17.5) > 16.5:
            hold[y, x] = 0
    save("moonmark_hold", [hold], (18.5, 17.5), ms=1000, loop=True)
    # S04 Cinder Lash: the ribbon gathers, two whips, then the crescent wave over a ring of runes
    c = cells("s04_cinder_lash")
    split("lash_gather", c[0:2], (20.0, 44.5), 20, 24, 22, 24)
    split("lash_low", c[2:4], (102.5, 44.5), 90, 40, 30, 46)
    split("lash_mid", c[4:6], (102.5, 44.5), 90, 44, 30, 40)
    wave = []
    for i, cell in enumerate(c[6:12]):
        win, lost, cc = window(cell, 102.5, 46.5, 60, 42, 42, 42)
        was = lost.copy()
        radial(win, lost, cc)
        if i == 2:                                          # the wave runs off the cell here: its front is last frame's, 15 px on
            prev = window(c[7], 102.5, 46.5, 60, 42, 42, 42)[0]
            sh = np.zeros_like(prev)
            sh[:, 15:] = prev[:, :-15]
            solid = was & (sh[..., 3] > 200)
            win[solid] = sh[solid]
        wave.append(win)
    save("lash_wave", wave, cc)
    # S05 Searing Shackle: the circle under the enemy, the chains that cross and snap tight, the shatter
    c = cells("s05_searing_shackle")
    split("shackle", c[0:8], (101.0, 73.0), 40, 62, 40, 16, ("m",) * 8)
    split("shackle_break", c[8:12], (101.0, 48.0), 50, 50, 50, 50, ("r",) * 4)



def cap(cell):
    """A dark shape with a bright outline that the cell's right edge cut open: one more column closes the outline."""
    out = np.pad(cell, ((0, 0), (0, 2), (0, 0)))
    w = cell.shape[1]
    rim = cell[(cell[..., 3] > 200) & (cell[..., 0] > 150) & (cell[..., 2] > 90)]
    col = np.median(rim, 0).astype(np.uint8) if len(rim) else np.array([190, 110, 150, 255], np.uint8)
    out[:, w][cell[:, -1, 3] > 200] = col
    return out


def group3():
    # S06 Crimson Mend: whole, the kit's cell holds it
    split("mend", cells("s06_crimson_mend"), (48.0, 48.0), 52, 52, 52, 52)
    # S07 Mirror of the Vigil and the Spellmirror's answer: the mirror, the beam (stretched by the game from the mirror to the enemy), the ring
    for src, name, a, b, e in (("s07_mirror_vigil", "mirror", 2, 7, 10), ("spellmirror_counter", "answer", 1, 5, 8)):
        c = cells(src)
        cx = 26.5 if name == "mirror" else 22.5
        ms = F if name == "mirror" else 71
        glass = []
        for x in c:
            x = x.copy()
            x[:, 38 if name == "mirror" else 31:] = 0
            glass.append(window(x, cx, 44.5, 16, 24, 16, 24)[0])
        save(name, glass, (16.5, 24.5), ms=ms)
        beam = []
        for x in c[a:b]:
            x = x.copy()
            x[:, :36 if name == "mirror" else 30] = 0
            beam.append(window(x, 34.5, 44.5, 6, 30, 98, 30)[0])
        save(name + "_beam", beam, (6.5, 30.5), ms=ms)
        split(name + "_ring", c[b:e], (102.5, 44.5), 34, 34, 34, 34, ("r",) * 3, ms=ms)
        if name == "mirror":
            hold = glass[-1].copy()
            hold[..., 3] = (hold[..., 3] * 0.7).astype(np.uint8)
            save("mirror_hold", [hold], (16.5, 24.5), ms=1000, loop=True)
    # S08 Rift Execution: four rifts, a moon shard, a charm, the X, the blast
    split("rift", [cap(x) for x in cells("s08_rift_execution")], (110.5, 52.5), 60, 56, 60, 56, ("", "", "", "", "", "", "", "r", "r", "r", "r", ""))
    # S09 Sanctum Renewal: the mandala, the wave, the three lights that come back
    c = cells("s09_sanctum_renewal")
    man = []
    for x in c:
        x = x.copy()
        x[:, 54:] = 0
        ys, xs = np.mgrid[0:x.shape[0], 0:x.shape[1]]
        x[np.hypot(xs + 0.5 - 26.5, ys + 0.5 - 52.5) > 28.5] = 0
        win, lost, cc = window(x, 26.5, 52.5, 30, 30, 30, 30)
        mirror(win, lost, cc)
        man.append(win)
    save("mandala", man, cc)
    wv = c[3].copy()
    wv[:, :56] = 0
    ys, xs = np.nonzero(wv[..., 3] > 0)
    save("renewal_wave", [window(wv, (xs.min() + xs.max() + 1) / 2, 52.5, 28, 40, 28, 40)[0]], (28.5, 40.5), ms=1000, loop=True)
    sparks = c[6].copy()
    sparks[:, :60] = 0
    for i, (y0, y1) in enumerate(((16, 40), (42, 62), (64, 90))):
        part = np.zeros_like(sparks)
        part[y0:y1] = sparks[y0:y1]
        ys, xs = np.nonzero(part.max(-1) > 235)
        k = window(part, xs.min() + 3.5, float(np.median(ys)) + 0.5, 8, 8, 8, 8)[0]
        yy, xx = np.mgrid[0:17, 0:17]
        k[np.hypot(xx - 8, yy - 8) > 6.5] = 0                # the light alone: its trail is the three the game sends one after another
        save("siphon_%d" % i, [k], (8.5, 8.5), ms=1000, loop=True)



def tip(win, y, up, n, sharp=0.75):
    """A flame the kit cut off flat at row y: its last row goes on for n more rows, each narrower than the one before."""
    d = -1 if up else 1
    xs = np.nonzero(win[y, :, 3] > 200)[0]
    a, b = xs.min(), xs.max()
    mid, half = (a + b) / 2, (b - a) / 2
    for k in range(1, n + 1):
        h = half * (1 - k / (n + 1)) ** sharp
        for x in range(int(np.ceil(mid - h)), int(np.floor(mid + h)) + 1):
            if win[y + d * k, x, 3] < 200:
                win[y + d * k, x] = win[y, int(round(mid + (x - mid) * half / max(h, 0.5)))]


def bolt(win, pts, alpha, off):
    """Lightning in the kit's two colours: a light core with a tan edge under it."""
    from PIL import ImageDraw
    im = Image.fromarray(win, "RGBA")
    d = ImageDraw.Draw(im)
    q = [(x - off[0], y - off[1]) for x, y in pts]
    d.line([(x, y + 1) for x, y in q], fill=(176, 146, 84, int(alpha * 170)))
    d.line(q, fill=(255, 246, 214, int(alpha * 255)))
    return np.asarray(im).copy()


def quiet(win, lost, c, rows=None, side=None, quad=False, gap=8):
    """A round blast without what flies through it: the rows of the slash, and the side the crescent covers, are taken as lost and put back."""
    ys, xs = np.mgrid[0:win.shape[0], 0:win.shape[1]]
    bad = lost.copy()
    if side:
        bad |= (xs > c[0] - gap) if side == "r" else (xs < c[0] + 10)
    if quad:
        bad |= ys < c[1] + 9
    if rows:
        bad |= (ys >= rows[0]) & (ys <= rows[1])
    win[bad] = 0
    for flip in ("x", "y") if quad else ("x",):              # the clean part, mirrored
        for y, x in zip(*np.nonzero(bad)):
            my, mx = (y, int(round(2 * c[0] - x - 1))) if flip == "x" else (int(round(2 * c[1] - y - 1)), x)
            if 0 <= mx < win.shape[1] and 0 <= my < win.shape[0] and not bad[my, mx]:
                win[y, x] = win[my, mx]
        b2 = bad.copy()
        for y, x in zip(*np.nonzero(bad)):
            my, mx = (y, int(round(2 * c[0] - x - 1))) if flip == "x" else (int(round(2 * c[1] - y - 1)), x)
            if 0 <= mx < win.shape[1] and 0 <= my < win.shape[0] and not bad[my, mx]:
                b2[y, x] = False
        bad = b2
    radial(win, bad, c)


def group4():
    # S10 Astral Judgement: the three portals and the three meteors (all on the enemy); the moon shards fly by themselves, one for each Moonwick spent
    c = cells("s10_astral_judgement")
    clean = {}
    for i in range(9, 14):
        x = c[i].copy()
        band = c[13 if i == 11 else i][:20].copy()           # the portals; frame 11's lie under a shard's trail
        band[:, :68] = 0
        if i == 9:
            x[20:42, :82] = 0
            x[:20, :68] = 0
        else:
            x[:] = 0
            x[:20] = band
        clean[i] = x
    fr = []
    for i, x in enumerate(c):
        win, lost, cc = window(clean.get(i, x), 108.5, 52.5, 50, 56, 50, 56)
        if i != 9:
            lost[26:] = False                                # only the portals reach the edge; the first meteors fall left of the middle
        mirror(win, lost, cc)
        fr.append(win)
    save("judgement", fr, cc)
    k = c[12].copy()
    for y in range(56, 62):
        k[y, 112 + y - 56:117 + y - 56] = 0                  # the next shard's trail
    k[67:] = 0
    k[:20] = 0
    save("moon_shard", [window(k, 122.5, 58.5, 34, 32, 14, 14)[0]], (34.5, 32.5), ms=1000, loop=True)
    # S11 Eclipse Crucible: circle, chains, three fires, the dark sun and its blast; the light that comes back to her flies by itself
    c = cells("s11_eclipse_crucible")
    fr = []
    for i, x in enumerate(c):
        x = x.copy()
        if i in (4, 6, 7):
            top = int(np.nonzero((x[:, 95:122, 3] > 200).sum(1) >= 7)[0].min())
            tip(x, top, True, {4: 6, 6: 7, 7: 5}[i], 0.6)
        if i >= 12:
            x[:66] = 0
        win, lost, cc = window(x, 108.5, 48.5, 56, 56, 56, 56)
        if i in (10, 11):                                    # the light and its trail: what the ring shows on the other side
            ys, xs = np.mgrid[0:win.shape[0], 0:win.shape[1]]
            hole = (xs < cc[0] - 3) & (ys < cc[1] - 1) & (ys > cc[1] - (12 if i == 10 else 24)) & (xs > cc[0] - (17 if i == 10 else 38))
            win[hole] = 0
            hole |= lost
            mirror(win, hole, cc)
            lost &= hole
        mirror(win, lost, cc)
        radial(win, lost & (np.mgrid[0:win.shape[0], 0:win.shape[1]][0] < 60), cc) if i in (10, 11) else 0
        if i == 6:                                           # the bolt that ran off the cell dies out
            y = 28 - (48 - 56)
            for j in range(9):
                win[y, 143 - 52 + j] = (255, 246, 214, int(220 * (1 - j / 9)))
        fr.append(win)
    save("crucible", fr, cc)
    s = c[13]
    save("ward_light", [window(s, 28.5, 48.5, 9, 9, 9, 9)[0] * (np.hypot(*(np.mgrid[0:19, 0:19] - 9)) < 7.5)[..., None].astype(np.uint8)], (9.5, 9.5), ms=1000, loop=True)
    # S12 Sovereign Crescent: the moon behind her; the rain, the fire, the crossed blades; the two detonations; the slash, the bolt, the wave, the dark sun
    c = cells("s12_sovereign_crescent")
    moon = []
    for x in c[0:8]:
        x = x.copy()
        x[:, 76:] = 0
        moon.append(window(x, 30.5, 54.5, 32, 52, 48, 52)[0])
    save("sovereign_moon", moon, (32.5, 52.5))
    hit = []
    for i, x in enumerate(c[0:8]):
        x = x.copy()
        x[:, :76] = 0
        win, lost, cc = window(x, 132.5, 54.5, 54, 66, 54, 50)
        if i == 2:                                           # the trails that came in from above the cell go on up
            for x0 in np.nonzero(x[0, :, 3] > 8)[0]:
                for j in range(1, 9):
                    win[12 - j, x0 - 78 - int(round(j * 0.75))] = (*x[0, x0][:3], int(x[0, x0][3] * (1 - j / 9)))
        if i in (3, 4):
            win[:12 + 6] = 0                                 # one stray pixel at the cell's rim
            tip(win, 13 + 12, True, 5 if i == 3 else 12, 0.8)
        if i == 6:
            win[:12 + 20] = 0
            tip(win, 72 + 12, False, 4, 0.4)
        rim = np.ones(win.shape[:2], bool)
        rim[2:-2, 2:-2] = False
        win[rim | ((win[..., 3] < 40) & (np.arange(win.shape[1])[None] < 8))] = 0   # the last of the moon's glow
        hit.append(win)
    save("sovereign_rain", hit[0:6], cc)
    save("hex_burst", [hit[6], hit[6]], cc, ms=[F, 40])
    save("mark_burst", [hit[7], hit[7]], cc, ms=[F, 40])
    # the wave: the moon behind her comes loose (frame 0, without the circle inside it) with the pink crescent in its wake (frame 12, the one that
    # nothing crosses, at its full strength again)
    ys, xs = np.mgrid[0:108, 0:176]
    m = c[0].copy()
    m[(xs > 74) | (np.hypot(xs + 0.5 - 29.7, ys + 0.5 - 52.5) > 43.6) | (np.hypot(xs + 0.5 - 30.5, ys + 0.5 - 52.5) < 26) | (m[..., 3] < 60)] = 0
    pk = c[12].copy()
    ring = np.abs(np.hypot(xs + 0.5 - 132.5, ys + 0.5 - 54.5) - 52) < 3
    pk[(xs < 142) | (xs > 173) | ring | (np.hypot(xs - 132, ys - 54.5) < 14)] = 0
    pk[(pk[..., 2].astype(int) > pk[..., 0].astype(int) + 25)] = 0     # the purple crescent's own rim
    pk[(np.hypot(xs + 0.5 - 128.2, ys + 0.5 - 54.5) < 33.5) | (np.hypot(xs + 0.5 - 136.8, ys + 0.5 - 54.5) > 37.6)] = 0   # sparks and dust round it
    for y in range(48, 61):                                  # the slash and the bolt cross it here
        pk[y] = pk[47 if y < 54 else 61]
    pk[..., 3] = np.clip(pk[..., 3].astype(float) * 255 / max(1, np.percentile(pk[..., 3][pk[..., 3] > 0], 95)), 0, 255).astype(np.uint8)
    a, _, _ = window(m, 38.5, 52.5, 44, 50, 44, 50)
    right = np.nonzero(pk[..., 3] > 60)[1].max()
    b, _, _ = window(pk, right - (72 - 22) + 38.5, 54.5, 44, 50, 44, 50)
    wave = np.where(a[..., 3:] > 60, a, b)
    fr = []
    for f in (1, 1, 1, 0.75, 0.4):
        w = wave.copy()
        w[..., 3] = (w[..., 3] * f).astype(np.uint8)
        fr.append(np.pad(w, ((2, 2), (2, 2), (0, 0))))
    save("sovereign_wave", fr, (46.5, 52.5))
    line = []
    for i, x0 in ((8, 120), (9, 2), (10, 2), (11, 2), (12, 2)):
        col = np.median(c[i][46:64, x0:x0 + 5], 1).astype(np.uint8)
        col[(col[:, 3] < 60) if i < 12 else (col[:, 3] < 20)] = 0
        s = np.repeat(col[:, None], 300, 1)
        fade = np.clip(np.minimum(np.arange(300), np.arange(300)[::-1]) / 14, 0, 1)
        s[..., 3] = (s[..., 3] * fade).astype(np.uint8)
        line.append(s)
    save("sovereign_slash", line, (150, 9))
    P = [(0.95, [[(12, 48), (24, 47), (37, 47), (50, 51), (62, 53), (82, 52), (97, 54), (132, 54)]]),
         (0.95, [[(12, 48), (33, 52), (72, 53), (82, 52), (87, 51), (97, 53), (132, 54)], [(82, 55), (89, 63), (100, 65), (112, 70)]]),
         (0.9, [[(12, 48), (37, 48), (53, 52), (75, 53), (92, 57), (132, 58)], [(100, 57), (112, 66), (124, 69)]]),
         (0.6, [[(12, 48), (32, 49), (53, 55), (70, 57), (132, 58)], [(78, 55), (95, 43), (113, 32)], [(100, 50), (121, 31)]]),
         (0.35, [[(12, 49), (30, 47), (50, 49), (74, 52), (103, 56), (117, 60), (132, 58)], [(74, 50), (95, 36), (117, 24), (133, 19)]])]
    fr = []
    for a, ls in P:
        w = np.zeros((62, 132, 4), np.uint8)
        for l in ls:
            w = bolt(w, l, a, (6, 14))
        fr.append(w)
    save("sovereign_bolt", fr, (6.5, 38.5))
    fr = []
    for i in range(9, 13):
        win, lost, cc = window(c[i], 132.5, 54.5, 58, 58, 58, 58)
        was = win.copy()
        quiet(win, lost, cc, (cc[1] - 6, cc[1] + 8), {9: "l"}.get(i, "r"), i > 10)
        sun = np.hypot(*(np.mgrid[0:117, 0:117] + 0.5 - 58.5)) < {9: 16.2, 10: 14.2, 11: 12.2, 12: 10.2}[i]
        win[sun] = was[sun]                                  # it stands before the slash: whole already
        fr.append(win)
    for i in range(13, 16):
        win, lost, cc = window(c[i], 132.5, 54.5, 58, 58, 58, 58)
        mirror(win, lost, cc)
        fr.append(win)
    for x in fr:
        x[:, -1] = 0
        x[0] = 0
    save("sovereign_nova", fr, cc)



def ultimate():
    # Sanctum of the Waning Moon: the eclipse over the enemy, the chain, the four charms, the pillar; then the golden moon closes and all of it shatters
    c = cells("ult_sanctum_waning_moon")
    sky = []
    for x in c[1:8]:                                         # the eclipse, its top put back from its bottom
        x = x.copy()
        x[40:] = 0
        x[:, :112] = 0
        win, lost, cc = window(x, 132.5, 16.5, 25, 25, 25, 25)
        if len(sky) in (2, 3):                               # the chain hangs from it here
            sky.append(sky[1].copy())
            continue
        for y, xx in zip(*np.nonzero(lost)):
            my = int(round(2 * cc[1] - y - 1))
            if 0 <= my < win.shape[0]:
                win[y, xx] = win[my, xx]
        sky.append(win)
    save("eclipse", sky[1:], cc, loop=True)
    fr = []
    for i in range(1, 11):
        x = c[i].copy()
        if i == 1:
            x[:, :112] = 0                                   # her embers fly there by themselves
        win, lost, cc = window(x, 132.5, 60.5, 56, 76, 56, 58)
        win[8:17, 34:79] = np.where(win[8:17, 34:79, 3:] > 0, win[8:17, 34:79], 0)
        top = sky[min(i - 1, 6)]
        for y in range(0, 8):                                # rows above the cell
            row = top[y + 1, 3:48]
            win[y + 8, 34:79] = np.where(row[:, 3:] > 0, row, win[y + 8, 34:79])
        l2 = lost.copy()
        l2[:100] = False
        mirror(win, l2, cc)
        fr.append(win)
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
    for w in fr[7:]:                                         # the kit's shaft starts flat at the middle of the eclipse: carry it on behind her moon and let it dissolve
        for x in range(w.shape[1]):
            for y in range(2, 32):
                col = [tuple(int(v) for v in q) for q in w[56 + y % 2:100:2, x] if q[3] > 200]
                if len(col) < 12 or (w[y, x, 3] <= 8 and y < 18 and bayer[y % 4, x % 4] >= y - 2):
                    continue
                k = float(w[y, x, 3]) / 255.0                # what is there already stays on top of it
                stripe = np.array(max(set(col), key=col.count), float)   # the plain stripe of this column, without the lightning
                w[y, x, :3] = np.round(w[y, x, :3] * k + stripe[:3] * (1.0 - k))
                w[y, x, 3] = 255
        e = sky[6]
        box = w[7:7 + e.shape[0], 31:31 + e.shape[1]]
        e = e[:box.shape[0], :box.shape[1]]
        box[:] = np.where(e[:, :, 3:] > 200, e, box)         # the whole eclipse in front of it
    save("pillar", fr[7:], cc, ms=[150, 110, 110])           # by itself: the game draws it 1.2 times as big (the owner's wish)
    up, y0, tall = 16, 50, []                                # so the eclipse hangs 16 px higher; the chain gets two more turns (8 px each)
    for w in fr[:7]:
        tall.append(np.concatenate([w[:y0], w[y0:y0 + 8], w[y0:y0 + 8], w[y0:]], 0))
    save("sanctum", tall, (cc[0], cc[1] + up), ms=[140, 140, 150, 130, 130, 130, 130])
    ys, xs = np.mgrid[0:120, 0:176]
    # the golden moon: the gold of frame 11 round the pink and white crescents of frame 13 (21 px on, where no ring crosses them); lower half, mirrored
    d = np.hypot(xs + 0.5 - 112.9, ys + 0.5 - 60.5)
    low = np.zeros_like(c[11])
    low[:, :-21] = c[13][:, 21:]
    low[..., 3] = np.clip(low[..., 3].astype(int) * 255 // 200, 0, 255).astype(np.uint8)
    low = np.where((d >= 41)[..., None], c[11], low)
    low[(d > 49.5) | (np.hypot(xs + 0.5 - 101.4, ys + 0.5 - 60.5) < 31.5) | (xs < 100) | (low[..., 3] < 60)] = 0
    for y in range(60, 69):
        low[y] = low[69]
    for y in range(60, 116):
        low[120 - y] = low[y]
    low[:5] = 0
    win = window(low, 132.5, 60.5, 34, 54, 34, 54)[0]
    fr = []
    for f in (1, 1, 1, 0.7, 0.35):
        w = win.copy()
        w[..., 3] = (w[..., 3] * f).astype(np.uint8)
        fr.append(w)
    save("golden_moon", fr, (34.5, 54.5))
    k = c[0].copy()
    ks, kx = np.nonzero(k.min(-1) > 235)
    save("ult_ember", [window(k, kx[0] + 0.5, ks[0] + 0.5, 6, 6, 6, 6)[0] * (np.hypot(*(np.mgrid[0:13, 0:13] - 6)) < 5.5)[..., None].astype(np.uint8)], (6.5, 6.5), ms=1000, loop=True)
    fr = []
    for i in range(11, 15):
        win, lost, cc = window(c[i], 132.5, 60.5, 72, 72, 72, 72)
        quiet(win, lost, cc, (cc[1] - 7, cc[1] + 7), "r", False, 14 if i == 11 else 30)
        if i == 11:                                          # the moon's own scraps round the first ring
            yy, xx = np.mgrid[0:win.shape[0], 0:win.shape[1]]
            win[np.hypot(xx + 0.5 - cc[0], yy + 0.5 - cc[1]) > 26] = 0
        fr.append(win)
    save("requiem", fr, cc)


def small():
    st = SRC / "status_icons_and_auras"
    (OUT / "icons").mkdir(parents=True, exist_ok=True)
    for k in ("moonwick", "hexburn", "moonmark", "ward", "iron_veil", "astral_might", "spellmirror", "enfeeble", "fracture"):
        Image.open(st / ("status_%s.png" % k)).save(OUT / "icons" / (k + ".png"))
    for src, name, n in (("moonwick_wisp_4f", "moonwick", 4), ("cinderfire_idle_6f", "hexflame", 6)):
        a = np.asarray(Image.open(SRC.parent / "parts/variants" / (src + ".png")).convert("RGBA"))
        w = a.shape[1] // n
        fr = [np.pad(a[:, i * w:(i + 1) * w], ((1, 1), (1, 1), (0, 0))) for i in range(n)]
        save(name, fr, (w / 2 + 1, a.shape[0] / 2 + 1 if n == 4 else a.shape[0] + 1), ms=110 if n == 4 else F, loop=True)


main()
group2()
group3()
group4()
ultimate()
small()
