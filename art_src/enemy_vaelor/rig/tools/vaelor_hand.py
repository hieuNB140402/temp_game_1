"""Vaelor's free gauntlet, drawn open for the rake (the kit only has the closed fist): the raised claw and the striking claw, each drawn the way it is
seen, on the rig grid, in the kit's colours (the same drawing as art_src/enemy_malvok/rig/tools/malvok_hand.py). Hidden (scale 0) in every clip that
does not swap them in (vaelor_solve.clip swap=...). Look at them: python -I vaelor_hand.py <out.png>"""
import sys

import numpy as np
from PIL import Image

INK, DARK, MID, LIT = (20, 15, 21), (36, 26, 32), (62, 44, 49), (98, 74, 70)
HORN = [(88, 60, 50), (150, 116, 86), (200, 166, 124)]
S = 6                       # drawing samples a cell

# wrist, then palm outline points, then fingers: [knuckle, joint, talon root, talon tip], cells; the far ones first
UP = {"size": (24, 27), "wrist": (13.5, 23.5), "palm": [(9.6, 14.6), (16.6, 14.0), (17.4, 18.0), (16.4, 21.4), (15.6, 25.0), (11.6, 25.0), (10.6, 21.6), (9.4, 19.0)],
      "fingers": [[(16.2, 15.4), (18.8, 11.6), (18.6, 7.8), (15.6, 4.2)], [(14.2, 14.8), (15.4, 9.6), (13.8, 5.6), (10.0, 2.4)],
                  [(11.8, 14.8), (11.4, 9.8), (9.2, 6.6), (5.0, 4.6)], [(10.2, 16.4), (7.6, 12.8), (5.0, 10.8), (1.0, 10.6)],
                  [(10.6, 20.4), (7.4, 19.0), (5.4, 17.4), (2.4, 17.8)]]}
HIT = {"size": (27, 24), "wrist": (22.5, 8.0), "palm": [(24.0, 6.2), (24.0, 10.0), (20.4, 11.8), (17.6, 14.0), (13.4, 13.0), (12.8, 8.6), (16.4, 5.4)],
       "fingers": [[(14.6, 8.2), (9.8, 6.6), (6.4, 7.8), (3.2, 11.4)], [(13.8, 10.0), (8.8, 10.2), (6.2, 12.6), (4.4, 17.0)],
                   [(14.6, 12.2), (10.8, 14.0), (9.2, 17.0), (9.0, 21.4)], [(17.0, 13.0), (14.8, 16.2), (14.2, 18.8), (15.2, 22.4)],
                   [(19.6, 11.6), (19.2, 14.8), (18.8, 16.8), (20.0, 19.8)]]}


SMALL = 0.84                # his gauntlet is smaller than Malvok's claw
for _h in (UP, HIT):
    _h["size"] = tuple(int(np.ceil(v * SMALL)) + 1 for v in _h["size"])
    _h["wrist"] = tuple(v * SMALL + 0.5 for v in _h["wrist"])
    _h["palm"] = [(x * SMALL + 0.5, y * SMALL + 0.5) for x, y in _h["palm"]]
    _h["fingers"] = [[(x * SMALL + 0.5, y * SMALL + 0.5) for x, y in f] for f in _h["fingers"]]

def _seg(X, Y, a, b, ra, rb):
    """Mask of a tapering stroke, how far along it each sample is, and the signed side (negative = the upper left, where the light is)."""
    d = (b[0] - a[0], b[1] - a[1])
    L2 = d[0] ** 2 + d[1] ** 2
    u = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / L2, 0, 1)
    dx, dy = X - a[0] - u * d[0], Y - a[1] - u * d[1]
    r = ra + (rb - ra) * u
    return dx * dx + dy * dy <= r * r, u, (dx + dy) / np.maximum(r, 0.3)


def draw(h: dict) -> np.ndarray:
    """RGBA cells. Each piece is laid with its own ink line, so the fingers stay apart where they cross the palm."""
    w, hh = h["size"]
    out = np.zeros((hh, w, 4), np.uint8)
    yy, xx = np.mgrid[0:hh * S, 0:w * S]
    X, Y = (xx + 0.5) / S, (yy + 0.5) / S
    mean = lambda m: m.reshape(hh, S, w, S).mean(axis=(1, 3))

    def lay(on: np.ndarray, rgb: np.ndarray, ink: bool = True) -> None:
        if ink:
            p = np.pad(on, 1)
            ring = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~on
            out[ring] = (*INK, 255)
        out[on, :3] = rgb[on]; out[on, 3] = 255

    def shade(side: np.ndarray, cols) -> np.ndarray:
        v = side.reshape(hh, S, w, S).mean(axis=(1, 3))
        c = np.empty((hh, w, 3), np.uint8); c[:] = cols[1]
        c[v < -0.35] = cols[0]; c[v > 0.45] = cols[2]
        return c

    pts = h["palm"]
    m = np.zeros(X.shape, bool)                                     # even-odd fill
    for i in range(len(pts)):
        (x1, y1), (x2, y2) = pts[i - 1], pts[i]
        m ^= ((y1 > Y) != (y2 > Y)) & (X < (x2 - x1) * (Y - y1) / ((y2 - y1) or 1e-9) + x1)
    on = mean(m) >= 0.5
    cx, cy = np.mean([p[0] for p in pts]), np.mean([p[1] for p in pts])
    lay(on, shade((X - cx + Y - cy) / 5.0, (LIT, MID, DARK)))
    wx, wy = h["wrist"]                                              # the wrist: dark sinew with bone ridges running on from the forearm's plate
    kx, ky = cx - wx, cy - wy
    L = (kx * kx + ky * ky) ** 0.5
    for y, x in zip(*np.nonzero(on)):
        along = ((x + 0.5 - wx) * kx + (y + 0.5 - wy) * ky) / L
        across = ((x + 0.5 - wx) * -ky + (y + 0.5 - wy) * kx) / L
        if along < 2.6:
            out[y, x, :3] = HORN[1] if abs(across) < 0.55 and along < 1.6 else HORN[0] if abs(across) < 1.1 else DARK if (x + y) % 3 else INK
    for k, r, j, t in h["fingers"]:
        for a, b, ra, rb in ((k, r, 1.35, 1.2), (r, j, 1.2, 1.05)):
            f, _, side = _seg(X, Y, a, b, ra, rb)
            lay(mean(f) >= 0.5, shade(np.where(f, side, 0), (LIT, MID, DARK)))
        f, u, side = _seg(X, Y, j, t, 1.05, 0.34)
        lay(mean(f) >= 0.36, shade(np.where(f, side, 0), (HORN[2], HORN[1], HORN[0])))
        for q, c in ((k, HORN[0]), (r, HORN[1])):                   # bony knuckles
            out[int(q[1]), int(q[0])] = (*c, 255)
    open_air = np.pad(out[..., 3] == 0, 1, constant_values=True)    # a gap closed in by the fingers is shadow, not a hole
    seen = np.zeros_like(open_air); seen[0, 0] = True
    while True:
        p = np.pad(seen, 1)
        grown = open_air & (p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:])
        if (grown == seen).all(): break
        seen = grown
    out[(open_air & ~seen)[1:-1, 1:-1]] = (*INK, 255)
    return out


def add(out_dir, parts: list, g: int) -> list:
    fore, claw = next(p for p in parts if p["name"] == "arm_front_forearm"), next(p for p in parts if p["name"] == "hand_front")
    new = []
    for name, h in (("claw_up", UP), ("claw_hit", HIT)):
        a = draw(h)
        Image.fromarray(a, "RGBA").resize((a.shape[1] * g, a.shape[0] * g), 0).save(out_dir / f"{name}.png")
        o = [round((claw["pivot"][i] - h["wrist"][i] * g) / g) * g for i in (0, 1)]
        new.append({"name": name, "texture": f"{name}.png", "z": claw["z"], "parent": fore["name"], "pivot": list(claw["pivot"]), "origin": o})
    return new


def hide(anims: dict) -> None:
    for a in anims.values():
        have = {t["part"] for t in a["tracks"]}
        for h in ("claw_up", "claw_hit"):
            if h not in have: a["tracks"].append({"part": h, "keys": [[0.0, 0, 0, 0, 0, 0, "l"]]})


if __name__ == "__main__":
    s = Image.new("RGB", (1100, 560), (90, 96, 104)); x = 10
    for h in (UP, HIT):
        a = Image.fromarray(draw(h), "RGBA")
        b = a.resize((a.width * 19, a.height * 19), 0); s.paste(b, (x, 10), b); x += b.width + 30
    s.save(sys.argv[1])
