"""Homing Shaft since Task 20.183 (the arrow itself is cinder.py's): python -I tether.py <vfx dir> <source dir> <rig dir> [names]   60 fps, 4.96 pt a cell, pivot = the hero's stand unless said
  ember_line     behind him: the live cord between his fist and the arrow, from 0.22 s before the first blow: it is dragged out, whips, hangs smouldering, is torn straight, and runs home with the arrow
  ember_pierced  the first blow: through him, cracks and coals out of his back   ember_glance  parried: it skids off the shield   ember_drawn  the second: it is dragged through him from behind
  ember_home     at the ring in his chest: the arrow goes back in   (pivot = the ring)"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1] / "rig/tools")]
import cinder as cd  # noqa: E402
from archer_attacks import BACK_HIT, HOME_END, HOME_HIT  # noqa: E402
from cinder import COAL, DEEP, FIRE, GO, GOLD, HOT, LONG, RED, WHITE, Ash, Coals, Cracks, Pic, burst, shaft, sparks, spray, ss, streak  # noqa: E402

PX, SHOW, FAR = 4.96, 0.70, 561.6   # a cell, the rig's display scale, how far apart the two stand
LEAD, SECOND, CATCH = 0.22, 0.95, 0.235; YANK = SECOND - BACK_HIT + 0.18; CHEST = -190 / PX


class Where:
    """Where a point of the rig is in a clip, in cells from the hero's stand."""
    def __init__(self, rd: Path): self.r = json.loads((rd / "rig.json").read_text()); self.P = {p["name"]: p for p in self.r["parts"]}

    def pose(self, clip: str, t: float) -> dict:
        out = {}
        for tr in self.r["anims"][clip]["tracks"]:
            ks = [[k[0], *(list(k[1:-1] if isinstance(k[-1], str) else k[1:]) + [0, 0, 0, 1, 1][len(k) - (2 if isinstance(k[-1], str) else 1):])] for k in tr["keys"]]; j = next((i for i in range(1, len(ks)) if t <= ks[i][0]), len(ks) - 1); p, q = ks[max(0, j - 1)], ks[j]; u = min(1.0, max(0.0, (t - p[0]) / max(1e-6, q[0] - p[0]))); out[tr["part"]] = tuple(p[i] + (q[i] - p[i]) * u for i in range(1, 6))
        return out

    def mat(self, pose: dict, n: str) -> np.ndarray:
        p = self.P[n]; q = self.P[p["parent"]]["pivot"] if p["parent"] else (0, 0); dx, dy, r, sx, sy = pose.get(n, (0, 0, 0, 1, 1)); c, s = math.cos(math.radians(r)), math.sin(math.radians(r)); m = np.array([[c * sx, -s * sy, p["pivot"][0] - q[0] + dx], [s * sx, c * sy, p["pivot"][1] - q[1] + dy], [0, 0, 1]]); return self.mat(pose, p["parent"]) @ m if p["parent"] else m

    def at(self, clip: str, t: float, point: str) -> tuple: n, (x, y) = self.r["fx_points"][point]; v = self.mat(self.pose(clip, t), n) @ (x, y, 1); g = self.r["ground"]; return (FAR + (v[0] - g[0]) * SHOW) / PX, (v[1] - g[1]) * SHOW / PX


W0 = Where(Path(sys.argv[3])) if len(sys.argv) > 3 else None
RING = W0.at("atk_shome_2", BACK_HIT + CATCH, "ring_d") if W0 else (100, -40)
BACK = (-12.0, CHEST + (RING[1] - CHEST) * -12.0 / RING[0]); LEN = math.hypot(RING[0] - BACK[0], RING[1] - BACK[1]); FAST = LEN / CATCH   # cells a second, the whole way home
DIR = ((RING[0] - BACK[0]) / LEN, (RING[1] - BACK[1]) / LEN)


def line():
    W, H, X0, Y0 = 214, 104, 60, 98; fr = []; rng = np.random.default_rng(5); drip = [(rng.uniform(.02, .98), rng.uniform(.05, YANK - .05), rng.uniform(.3, .55)) for _ in range(34)]; shed = [(rng.uniform(0, 1), rng.normal(0, 60), rng.uniform(-90, 60), rng.uniform(.15, .42)) for _ in range(46)]; END = LEAD + SECOND + CATCH + .10
    for i in range(int(END * 60)):
        t = i / 60 - LEAD; f = Pic(W, H, X0, Y0); T = HOME_HIT + t; hx, hy = W0.at("atk_shome_1", T, "nock") if T < HOME_END else W0.at("atk_shome_2", T - HOME_END, "nock"); s = t - SECOND; haul = t >= YANK
        if haul and s > CATCH - .02: break
        if s > -.2: d = FAST * s; ax, ay = BACK[0] + DIR[0] * d, BACK[1] + DIR[1] * d
        elif haul: ax, ay = BACK[0] + DIR[0] * -60, BACK[1] + DIR[1] * -60
        else: tip = 18 - GO * 60 * t; ax = max(-66, tip + LONG - 3); ay = CHEST - .105 * ax; k = ss(t, .18, .45); ay += k * (BACK[1] - 60 * DIR[1] - ay)
        L = math.hypot(hx - ax, hy - ay); n = max(2, int(L * 1.5))
        if hx - ax < 2: fr.append(f); continue
        u = np.arange(n + 1) / n; env = np.sin(np.pi * u)
        if haul: q = t - YANK; amp = 5.5 * math.exp(-q * 9); y = hy + (ay - hy) * u + env * amp * np.sin(u * 22 - q * 75) + (1 - ss(q, 0, .07)) * env * 9
        else: loose = ss(t, -.1, .30); y = hy + (ay - hy) * u + env * (6 * loose * (1 + .35 * math.sin(t * 5))) + env * (1.2 + 4.2 * loose * math.exp(-max(0, t - .1) * 2.2)) * np.sin(u * 13 - t * 21) + env * 1.2 * np.sin(u * 31 - t * 9)
        x = hx + (ax - hx) * u; hot = .35 + .25 * np.sin(u * 26 + t * 19) + .2 * np.sin(u * 61 - t * 31); hot = hot + (0 if not haul else .35 + .8 * np.exp(-((u - (t - YANK) / .11) / .07) ** 2) + .25 * math.exp(-(t - YANK) * 5)); slope = np.abs(np.gradient(y) / (np.abs(np.gradient(x)) + 1e-6))
        for j in range(n + 1):
            h = hot[j]; g = cd.GR[(j * 3 + int(t * 40)) % 64, (j * 7) % 256]
            f.dot(x[j], y[j] + 1, RED if h > .3 else DEEP if not haul or g > .3 else RED)
            if haul and h > .7 or h > .85: f.dot(x[j], y[j] - 1, FIRE)
            f.dot(x[j], y[j], HOT if h > 1.05 else WHITE if h > .82 else GOLD if h > .52 else FIRE if h > .22 or g > .6 else RED)
        for a, b, life in drip:   # it smoulders: crumbs of it fall
            r = t - b
            if 0 < r < life and not haul: j = int(a * n); f.dot(x[j] + 2 * math.sin(a * 40 + r * 9), y[j] + 2 + 110 * r * r, (GOLD, FIRE, RED, cd.ASH1)[min(3, int(r / life * 4))])
        if haul: sparks(f, [(YANK + .11 * a, hx + (ax - hx) * a, hy + (ay - hy) * a, math.atan2(vy, vx), math.hypot(vx, vy), life) for a, vx, vy, life in shed], t)
        for a, b, c in ((0, 0, WHITE), (1, 0, GOLD), (-1, 0, GOLD), (0, 1, GOLD), (0, -1, GOLD)): f.dot(hx + a, hy + b, c)
        fr.append(f)
    cd.out("ember_line", fr)


def pierced():
    rng = np.random.default_rng(33); fr = []; cr = Cracks(rng, 5, 8, 0, 0, 1.); S = spray(rng, 8, 13, -1, -.35, .55, (90, 280), (.1, .28)) + spray(rng, 20, -13, 1, math.pi - .1, .24, (180, 520), (.14, .4), .03); co = Coals(rng, 9, -14, 1, math.pi - .2, .45, (70, 240), born=.04, size=(1, 3)); ash = [Ash(rng, 26, -18, 1, 3, (-150, -10), .04, (.3, .7)), Ash(rng, 10, 14, -1, 3, (40, -20), .0, (.3, .5))]
    for i in range(54):
        t = i / 60; f = Pic(132, 100, 74, 54)
        for a in ash: a.draw(f, t)
        if t < .42: cr.draw(f, min(1, t / .07) * 1.4, .8 * (1 - ss(t, .12, .42)) + .1)
        burst(f, -15, 1, 6, t - .035, 8, .3, (-22, 2), 1.7); sparks(f, S, t); co.draw(f, t); fr.append(f)
    cd.out("ember_pierced", fr)


def glance():
    rng = np.random.default_rng(12); fr = []; S = spray(rng, 26, 0, 0, -2.0, .75, (140, 520), (.1, .36)) + spray(rng, 10, 0, 0, .3, .6, (80, 240), (.1, .25)); co = Coals(rng, 7, 2, 0, -1.2, .9, (80, 220), 40, (1, 3))
    for i in range(44):
        t = i / 60; f = Pic(120, 110, 60, 64); burst(f, 0, 0, 7, t, 6, .28, (-6, -14), 1.); sparks(f, S, t); co.draw(f, t); fr.append(f)
    cd.out("ember_glance", fr)


def drawn():
    a0 = math.atan2(DIR[1], DIR[0]); rng = np.random.default_rng(44); fr = []; cr = Cracks(rng, 8, 14, 0, 0, 1.1); S = spray(rng, 8, -13, 0, math.pi, .6, (80, 240), (.1, .26)) + spray(rng, 34, 13, 0, a0, .30, (200, 640), (.14, .46)); co = [Coals(rng, 16, 14, 0, a0 - .5, .45, (90, 330), born=.0), Coals(rng, 6, 0, 0, -1.4, .7, (60, 170), born=.02, size=(2, 4))]; ash = [Ash(rng, 60, 20, 0, 4, (230, 0), .01, (.35, .9), 6), Ash(rng, 20, 0, 0, 6, (30, -30), .02, (.3, .6), 6)]
    for i in range(66):
        t = i / 60; f = Pic(170, 100, 54, 54)
        for a in ash: a.draw(f, t)
        if t < .5: cr.draw(f, min(1, t / .06) * 1.4, 1.0 * (1 - ss(t, .1, .5)) + .1)
        burst(f, 16, 0, 10, t, 3, .4, (34, 0), 2.0); burst(f, 0, 0, 9, t - .02, 7, .3, (8, 2)); sparks(f, S, t); [c.draw(f, t) for c in co]; fr.append(f)
    cd.out("ember_drawn", fr)


def home():
    a0 = math.atan2(DIR[1], DIR[0]); rng = np.random.default_rng(3); fr = []; S = spray(rng, 18, 0, 0, math.pi, .9, (70, 260), (.1, .32), .06)
    for i in range(26):
        t = i / 60; f = Pic(84, 50, 60, 25); d = FAST * t; keep = f.x * DIR[0] + f.y * DIR[1] < 0
        if d < LONG: shaft(f, DIR[0] * d, DIR[1] * d, a0, LONG, .6); f.a[~keep] = 0
        if t < .12: r = np.hypot(f.x, f.y); R = 3 + 26 * t; f.put((np.abs(r - R) < 1.1) & (cd.grit(f.x + 30, f.y + 30) > .25), GOLD if t < .06 else FIRE); f.put(r < 2.6 - 14 * t, HOT)
        sparks(f, S, t); fr.append(f)
    cd.out("ember_home", fr)


ALL = {"ember_line": line, "ember_pierced": pierced, "ember_glance": glance, "ember_drawn": drawn, "ember_home": home}
if __name__ == "__main__":
    cd.OUT = Path(sys.argv[1]); print("ring", RING, "back", BACK, "cells a frame", FAST / 60)
    for k in [z for z in sys.argv[4:] if z in ALL] or ALL: ALL[k]()
