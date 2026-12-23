"""Part clean-up for the poses far from rest (the kneel). The rest picture stays pixel for pixel the same; only cells that a nearer part covers at
rest may change:
  1. a stray island of a part (a few cells cut off with the wrong part) goes to the part it touches at rest, so it never floats away
  2. holes and lone specks in the covered cells are filled, the flat tan joint discs take the colour of their neighbours
  3. every part grows 2 cells under the parts that cover it, so a turned joint shows no crack
Plus extra parts shown only by the kneeling clips (a scale track hides them everywhere else): "tail_root", a full, scaled tail base, and
"gap_torso" / "gap_pelvis", dark cape cloth behind every see-through hole the kneeling poses would have (found by rendering them)."""
import math
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

INK = (24, 20, 26)
HIDDEN = ("tail_root", "gap_torso", "gap_pelvis")
TAN = np.array((176, 148, 118))


def _load(out: Path, parts: list, g: int, n: int) -> dict:
    d = {}
    for p in parts:
        a = np.asarray(Image.open(out / p["texture"]).convert("RGBA"))[g // 2::g, g // 2::g]
        c = np.zeros((n, n, 4), np.uint8)
        x, y = p["origin"][0] // g, p["origin"][1] // g
        c[y:y + a.shape[0], x:x + a.shape[1]] = a
        d[p["name"]] = c
    return d


def _over(cells: dict, order: list) -> np.ndarray:
    n = next(iter(cells.values())).shape[0]
    im = np.zeros((n, n, 4), np.uint8)
    for k in order:
        m = cells[k][..., 3] > 0
        im[m] = cells[k][m]
    return im


def _spread(c: np.ndarray, want: np.ndarray, src: np.ndarray) -> None:
    """Cells of `want` take the colour of the nearest `src` cell."""
    if not want.any() or not src.any():
        return
    iy, ix = ndimage.distance_transform_edt(~src, return_distances=False, return_indices=True)
    c[want] = c[iy[want], ix[want]]
    c[want, 3] = 255


def clean(out: Path, parts: list, g: int, size: int) -> list:
    n = size // g
    cells = _load(out, parts, g, n)
    order = [p["name"] for p in sorted(parts, key=lambda p: p["z"])]
    before = _over(cells, order)
    four = ndimage.generate_binary_structure(2, 1)
    eight = np.ones((3, 3), bool)
    moved = 0
    for k in order:
        lab, m = ndimage.label(cells[k][..., 3] > 0, eight)
        if m < 2: continue
        big = 1 + int(np.argmax(ndimage.sum(lab > 0, lab, range(1, m + 1))))
        for i in range(1, m + 1):
            if i == big: continue
            isl = lab == i
            ring = ndimage.binary_dilation(isl, eight) & ~isl
            best = max((q for q in order if q != k), key=lambda q: int((ring & (cells[q][..., 3] > 0)).sum()) * 100 + order.index(q))
            vis = isl.copy()
            for q in order[order.index(k) + 1:]: vis &= cells[q][..., 3] == 0
            if vis.any() and (ring & (cells[best][..., 3] > 0)).any():
                cells[best][vis] = cells[k][vis]      # it stays in the picture, on the part it belongs to
                cells[k][isl] = 0
            elif not vis.any():
                cells[k][isl] = 0
            moved += int(isl.sum())
    order = _recut(cells, parts, order, n)
    now = _over(cells, order)
    off = (now != before).any(2)
    print("clean: recut left", int(off.sum()), "cells to set right:", sorted({(int(x), int(y)) for y, x in zip(*np.where(off))})[:60])
    for q in order:                                                    # what the picture showed there stays, on the nearest part
        on = off & (cells[q][..., 3] > 0)
        cells[q][on & (before[..., 3] == 0)] = 0
        cells[q][on & (before[..., 3] > 0)] = before[on & (before[..., 3] > 0)]
    # the lower half of the back spikes was cut with the cape: give it to the spine, or it tears off the shoulder when the cape swings
    yy, xx = np.where(cells["cape"][..., 3] > 0)
    box = np.zeros((n, n), bool)
    box[yy.min():yy.min() + 12, xx.min() + 28:xx.min() + 43] = True
    spk = box & (cells["cape"][..., 3] > 0)
    for q in order[1:]: spk &= cells[q][..., 3] == 0
    cells["spine_1"][spk] = cells["cape"][spk]
    # under everything: the mass of his back, one cell inside the rest outline, so a swinging cape or arm never opens on the background
    sil = before[..., 3] > 0
    ty, tx = np.where(cells["torso"][..., 3] > 0)
    ay, ax = np.where(cells["arm_back"][..., 3] > 0)
    zone = np.zeros((n, n), bool)
    zone[ty.min() - 6:ty.max() + 2, tx.min():max(tx.max(), ax.max()) + 1] = True
    back = np.zeros((n, n, 4), np.uint8)
    back[ndimage.binary_erosion(sil, eight, iterations=1) & zone] = (30, 23, 29, 255)
    bx = np.mod(np.arange(n)[None, :] + np.arange(n)[:, None] // 3, 6)
    back[(back[..., 3] > 0) & (bx == 0)] = (46, 26, 32, 255)
    for i, k in enumerate(order):
        c = cells[k]
        cov = np.zeros((n, n), bool)
        for q in order[i + 1:]: cov |= cells[q][..., 3] > 0
        on = c[..., 3] > 0
        rgb = c[..., :3].astype(int)
        tan = on & cov & (np.abs(rgb - TAN).max(2) < 22) & (ndimage.uniform_filter((np.abs(rgb - TAN).max(2) < 22).astype(float), 3) > 0.6)
        if tan.any(): _spread(c, ndimage.binary_dilation(tan, eight) & on & cov, on & ~ndimage.binary_dilation(tan, eight))
        holes = ndimage.binary_fill_holes(on, four) & ~on & cov
        _spread(c, holes, on)
        on = c[..., 3] > 0
        inner = ndimage.binary_erosion(on, eight)
        lum = c[..., :3].astype(int).sum(2)
        med = ndimage.median_filter(lum, 3)
        speck = inner & cov & (lum < 90) & (med > 110)
        _spread(c, speck, on & ~speck & (lum > 90))
        if k not in ("claw_back", "claw_front", "cleaver", "jaw"):
            thin = k in ("arm_front", "fore_front", "shin_back", "foot_back")
            grow = ndimage.binary_dilation(on, four, iterations=1 if thin else 2) & ~on & cov
            _spread(c, grow, ndimage.binary_erosion(on, four) if ndimage.binary_erosion(on, four).any() else on)
    after = _over(cells, order)
    assert np.array_equal(before[before[..., 3] > 0], after[before[..., 3] > 0]) and np.array_equal(before[..., 3], after[..., 3]), "the rest picture changed"
    res = []
    for p in parts:
        c = cells[p["name"]]
        _save(out, p, c, g)
        res.append(p)
    tp = next(p for p in parts if p["name"] == "torso")
    bp = {"name": "back_fill", "texture": "back_fill.png", "z": -1, "parent": "torso", "pivot": list(tp["pivot"]), "origin": [0, 0]}
    _save(out, bp, back, g)
    res.append(bp)
    res.append(_tail_root(out, parts, cells, g, n))
    print("clean: islands moved", moved, "cells; rest picture identical")
    return res


def _recut(cells: dict, parts: list, order: list, n: int) -> list:
    """Three joints the kit cut in the wrong place (cells of the 160 grid). Returns the new drawing order."""
    Y, X = np.mgrid[0:n, 0:n]
    P = {p["name"]: p for p in parts}

    def take(src: str, dst: str, m: np.ndarray) -> None:
        m = m & (cells[src][..., 3] > 0)
        cells[dst][m] = cells[src][m]
        cells[src][m] = 0
    # 1. the lower jaw: its teeth and cheek bone were on the head, only the chin on the jaw. The whole bone is the jaw now, drawn over the head,
    #    and the head keeps a dark gullet behind it
    head, jaw = cells["head"], cells["jaw"]
    bone = ((Y >= 79) & (Y <= 88) & (X <= 64)) | ((Y >= 77) & (Y <= 80) & (X >= 63) & (X <= 66)) | ((Y >= 75) & (Y <= 77) & (X >= 66) & (X <= 69))
    seen_jaw = bone & (jaw[..., 3] > 0) & (head[..., 3] == 0)
    keep = np.where(seen_jaw[..., None], jaw, 0)
    m = bone & (head[..., 3] > 0)
    keep[m] = head[m]
    throat = (jaw[..., 3] > 0) & (head[..., 3] == 0) & ~bone
    cells["jaw"] = keep.astype(np.uint8)
    head[m] = (28, 12, 18, 255)
    head[m & (X >= 62) & ((X + Y) % 3 == 0)] = (58, 20, 26, 255)
    head[bone & ((Y >= 83) | (X <= 60 + (Y - 79) // 2))] = 0          # nothing in front of the teeth nor under the chin
    # the throat hangs with the skull: corded, darker below, without its tan scraps
    low = throat & (Y >= 88) & (cells["arm_front"][..., 3] > 0)
    head[throat] = (30, 25, 32, 255)
    head[throat & ((X - Y // 2) % 4 == 0)] = (52, 43, 48, 255)
    head[throat & ((X - Y // 2) % 4 == 1)] = (42, 34, 40, 255)
    head[throat & ndimage.binary_dilation(head[..., 3] == 0)] = (*INK, 255)
    head[low] = 0
    # 2. the front knee cap: its upper rim was on the thigh
    cap = (X <= 66) & (Y >= 117) & (Y <= 124)
    m = cap & (cells["thigh_front"][..., 3] > 0) & ((X <= 63) | (Y >= 119 + (X - 62) // 2))
    take("thigh_front", "shin_front", m)
    # 3. a lump of the tail was cut with the back shin
    take("shin_back", "tail_base", (X >= 109) & (Y <= 129))
    P["head"]["z"], P["jaw"]["z"] = P["jaw"]["z"], P["head"]["z"]
    order = [p["name"] for p in sorted(parts, key=lambda p: p["z"])]
    # a round joint under each thigh: a disc looks the same however the knee turns
    for sh, th, cx, cy, r in (("shin_front", "thigh_front", 70.2, 119.3, 8.2), ("shin_back", "thigh_back", 102.5, 127.0, 7.0)):
        d = np.hypot(X + 0.5 - cx, Y + 0.5 - cy)
        free = (cells[sh][..., 3] == 0) & (cells[th][..., 3] > 0) & (d < r)
        cells[sh][free] = (34, 29, 35, 255)
        cells[sh][free & (d < r - 1.2)] = (50, 43, 48, 255)
        cells[sh][free & (d < r - 1.2) & ((X + 2 * Y) % 5 == 0)] = (66, 56, 58, 255)
        cells[sh][free & (d >= r - 1.0)] = (*INK, 255)
    return order


def _save(out: Path, p: dict, c: np.ndarray, g: int) -> None:
    yy, xx = np.where(c[..., 3] > 0)
    x0, x1, y0, y1 = xx.min(), xx.max() + 1, yy.min(), yy.max() + 1
    Image.fromarray(c[y0:y1, x0:x1], "RGBA").resize(((x1 - x0) * g, (y1 - y0) * g), Image.NEAREST).save(out / p["texture"])
    p["origin"] = [int(x0 * g), int(y0 * g)]


def _tail_root(out: Path, parts: list, cells: dict, g: int, n: int) -> dict:
    """A full tail base from the pelvis to the tail's middle joint: thick at the root, plated like the rest of the tail."""
    P = {p["name"]: p for p in parts}
    a = np.array(P["tail_base"]["pivot"], float) / g
    b = np.array(P["tail_mid"]["pivot"], float) / g
    src = cells["tail_mid"]
    px = src[src[..., 3] > 0][:, :3].astype(int)
    lum = px.sum(1)
    pal = [tuple(np.median(px[(lum >= np.percentile(lum, q)) & (lum <= np.percentile(lum, q + 14))], axis=0).astype(int)) for q in (18, 42, 64, 84)]
    L = float(np.hypot(*(b - a)))
    d = (b - a) / L
    nr = np.array((d[1], -d[0]))      # towards his back (up and to the right)
    yy, xx = np.mgrid[0:n, 0:n] + 0.5
    u = (xx - a[0]) * d[0] + (yy - a[1]) * d[1]
    v = (xx - a[0]) * nr[0] + (yy - a[1]) * nr[1]
    s = np.clip(u / L, 0, 1)
    r = 9.5 - 5.4 * s
    end = np.where(u < 0, u, np.where(u > L, u - L, 0.0))
    dist = np.hypot(v, end)
    c = np.zeros((n, n, 4), np.uint8)
    body = dist < r
    c[body] = (*pal[1], 255)
    c[body & (v > 0.30 * r)] = (*pal[2], 255)
    c[body & (v < -0.35 * r)] = (*pal[0], 255)
    band = np.mod(u + 0.35 * np.abs(v), 4.4)
    c[body & (band < 1.0)] = (*pal[0], 255)
    c[body & (band >= 1.0) & (band < 2.0) & (v > 0.1 * r)] = (*pal[3], 255)
    spike = (v > 0) & (v < r + 2.4 * (1 - np.abs(np.mod(u, 8.8) - 4.4) / 2.2)) & (u > 5) & (u < L - 2)
    c[spike & ~body] = (*pal[2], 255)
    full = c[..., 3] > 0
    c[ndimage.binary_dilation(full, np.ones((3, 3), bool)) & ~full] = (*INK, 255)
    p = {"name": "tail_root", "texture": "tail_root.png", "z": P["tail_base"]["z"], "parent": "tail_base", "pivot": list(P["tail_base"]["pivot"]), "origin": [0, 0]}
    _save(out, p, c, g)
    return p


def hide(anims: dict) -> None:
    """Every clip that does not show an extra part keeps it at scale 0."""
    for a in anims.values():
        have = {t["part"] for t in a["tracks"]}
        for h in (*HIDDEN, "claw_up", "claw_hit", *MADE):
            if h not in have: a["tracks"].append({"part": h, "keys": [[0.0, 0, 0, 0, 0, 1, "l"]]})


KNEEL = {"stagger": (0.66, 1.0), "stunned": (0.0, 2.6), "hurt_stunned": (0.0, 0.42), "recover": (0.0, 0.14), "defeated": (0.62, 2.0)}


# the lunges' crouch, thrust and tearing out, the bull's rush, the tail's lash: only the small gaps are filled there (the space under a raised arm is air)
LUNGE = {"aim": {"atk_dash": (0.26, 1.02), "atk_dash_feint": (0.26, 1.32)},
         "thrust": {"atk_dash": (1.16, 1.42), "atk_dash_feint": (1.46, 1.72)},
         "torn": {"atk_dash": (1.46, 1.76), "atk_dash_feint": (1.76, 2.06), "atk_cleave_chain": (0.0, 0.24)},
         "paw": {"atk_horn": (0.26, 0.84)}, "rush": {"atk_horn": (0.92, 1.52)}, "lash": {"atk_tailwhip": (0.56, 0.78)},
         "breath": {"atk_roar": (0.6, 1.29)}, "howl": {"atk_roar": (1.31, 1.98)}, "spent": {"atk_roar": (2.06, 2.24)}}
MADE: list = []   # the gap parts that were needed
SMALL = 130      # half-scale pixels


def lunge_gaps(out: Path, parts: list, anims: dict, make_rig, sample, g: int, size: int) -> list:
    res = []
    for name, windows in LUNGE.items():
        new = gaps(out, [p for p in parts if p["name"] not in HIDDEN], anims, make_rig, sample, g, size, windows, "gap_%s_" % name, SMALL)
        for p in new:
            for clip, (a, b) in windows.items():
                ks = [[0.0, 0, 0, 0, 0, 1, "l"], [a - 0.001, 0, 0, 0, 0, 1, "l"]] if a > 0 else []
                anims[clip]["tracks"].append({"part": p["name"], "keys": ks + [[a, 0, 0, 0, 1, 1, "l"], [b, 0, 0, 0, 1, 1, "l"], [round(b + 0.001, 4), 0, 0, 0, 0, 1, "l"]]})
        res += new
        MADE.extend(p["name"] for p in new)
    return res


def _render(tex: dict, parts: dict, order: list, w: dict, size: int, k: float) -> np.ndarray:
    W = int(size * k)
    m = np.zeros((W, W), bool)
    for n in order:
        if n not in tex: continue
        (px, py), ang = w[n]
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        ox, oy = parts[n]["origin"][0] - parts[n]["pivot"][0], parts[n]["origin"][1] - parts[n]["pivot"][1]
        # output pixel -> texture pixel
        a, b, d, e = c / k, s / k, -s / k, c / k
        im = tex[n].transform((W, W), Image.AFFINE, (a, b, -c * px - s * py - ox, d, e, s * px - c * py - oy), Image.NEAREST)
        m |= np.asarray(im) > 0
    return m


def gaps(out: Path, parts: list, anims: dict, make_rig, sample, g: int, size: int, windows: dict = KNEEL, prefix: str = "gap_", biggest: int = 0) -> list:
    """Two cloth parts filling the enclosed holes of the kneeling poses; one follows the torso, one the pelvis."""
    k = 0.5
    P = {p["name"]: p for p in parts}
    rig = make_rig(P)
    order = [p["name"] for p in sorted(parts, key=lambda p: p["z"])]
    tex = {n: Image.open(out / P[n]["texture"]).convert("RGBA").getchannel("A") for n in order}
    n = size // g
    got = {q: np.zeros((n, n), int) for q in ("torso", "pelvis")}
    inside = {q: np.zeros((n, n), int) for q in got}
    total = 0
    gy, gx = np.mgrid[0:n, 0:n] * g + g / 2.0
    for clip, (t0, t1) in windows.items():
        for t in np.arange(t0, t1 + 0.001, 0.06):
            loc = sample(anims[clip], float(t))
            w = rig.fk(loc, tuple(loc.get("", [0, 0, 0])[:2]))
            m = _render(tex, P, order, w, size, k)
            full = ndimage.binary_fill_holes(m)
            hole = full & ~m
            if biggest:
                lab, cnt = ndimage.label(hole)
                area = np.bincount(lab.ravel(), minlength=cnt + 1)
                hole &= area[lab] <= biggest
            total += 1
            for q in got:
                (px, py), ang = w[q]
                c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                rx, ry = gx - P[q]["pivot"][0], gy - P[q]["pivot"][1]      # rest cell -> where it lies in this pose
                X = np.clip(((px + c * rx - s * ry) * k).astype(int), 0, m.shape[1] - 1)
                Y = np.clip(((py + s * rx + c * ry) * k).astype(int), 0, m.shape[0] - 1)
                split = w["pelvis"][0][1] - 20                              # above the belt: the torso's; below: the pelvis's
                own = (Y / k < split + 14) if q == "torso" else (Y / k > split - 14)
                got[q] += hole[Y, X] & own
                inside[q] += full[Y, X]
    res = []
    for q in got:
        want = got[q] > 0
        want = ndimage.binary_dilation(want, iterations=2) & (inside[q] >= (0.8 if biggest else 0.96) * total)
        lab, m = ndimage.label(want)
        for i in range(1, m + 1):
            if (lab == i).sum() < (6 if biggest else 14): want[lab == i] = False
        yy, xx = np.mgrid[0:n, 0:n]
        c = np.zeros((n, n, 4), np.uint8)
        c[want] = (30, 22, 28, 255)
        c[want & (np.mod(xx + yy // 3, 5) == 0)] = (52, 26, 32, 255)     # folds of the cape
        c[want & (np.mod(xx + yy // 3, 5) == 1)] = (40, 24, 30, 255)
        print("clean:", prefix + q, int(want.sum()), "cells")
        if not want.any(): continue
        p = {"name": prefix + q, "texture": prefix + q + ".png", "z": 0, "parent": q, "pivot": list(P[q]["pivot"]), "origin": [0, 0]}
        _save(out, p, c, g)
        res.append(p)
    return res
