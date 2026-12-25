"""Where named points of the rig are during a clip, in cells of 4.96 pt from the floor under him."""
import math

import numpy as np


def points(rig: dict, clip: str, t: float, names: tuple) -> dict:
    P = {p["name"]: p for p in rig["parts"]}; pose = {}
    for tr in rig["anims"][clip]["tracks"]:
        ks = [[*k[:1], *([v for v in k[1:] if not isinstance(v, str)] + [0, 0, 0])[:3]] for k in tr["keys"]]; j = next((i for i in range(1, len(ks)) if t <= ks[i][0]), len(ks) - 1); a, b = ks[max(0, j - 1)], ks[j]; u = max(0., min(1., (t - a[0]) / max(1e-6, b[0] - a[0]))); pose[tr["part"]] = [a[i] + (b[i] - a[i]) * u for i in (1, 2, 3)]
    def world(n: str) -> np.ndarray:
        dx, dy, r = pose.get(n, (0, 0, 0)); c, s = math.cos(math.radians(r)), math.sin(math.radians(r))
        if n == "": return np.array([[c, -s, dx], [s, c, dy], [0, 0, 1]])
        par = P[n]["parent"]; px, py = P[par]["pivot"] if par else (0, 0); return world(par) @ np.array([[c, -s, P[n]["pivot"][0] - px + dx], [s, c, P[n]["pivot"][1] - py + dy], [0, 0, 1]])
    k = rig["display"] / 4.96; g = rig["ground"]; out = {}
    for q in names: n, loc = rig["fx_points"][q]; x, y, _ = world(n) @ (loc[0], loc[1], 1); out[q] = ((x - g[0]) * k, (y - g[1]) * k)
    return out
