"""Hand edits on the picture cells ("y x letters", '.' leaves a cell), the faces, and the limbs the guard hides, drawn from the same few shades."""
import math

from cells64 import CELL, UNIT

PAL = {"mortal": {"K": "1a121b", "s": "f8d4b9", "S": "e99c8e", "q": "c46f62", "r": "7c2026", "o": "4e3735", "O": "39282b", "G": "c6905c", "d": "47474f", "a": "6f7078", "A": "a9a9b1", "W": "e8e4dd", "g": "e8b46c", "n": "976840", "v": "2a2325", "c": "503838", "C": "39282b"},
       "corrupted": {"K": "150b11", "s": "f8d3b5", "S": "df8e7f", "q": "a8483f", "r": "5a1420", "o": "38171f", "O": "240f16", "G": "68242b", "d": "31111b", "a": "49161f", "A": "7b1220", "W": "b51d28", "g": "951625", "n": "44131d", "v": "1e0e14", "c": "38171f", "C": "240f16"}}
EDITS = {"mortal": {}, "corrupted": {}}
FACES = {k: {"head_shut": "14 26 sKsssK|13 27 KK", "head_hurt": "14 26 SKssSK|17 28 rr"} for k in PAL}


def limb(p, q, w0, w1, look, over=(1.4, 1.2)):
    """A round limb from p to q (picture cells), w0 > w1 half widths, lit from above. look: plate (bands of bronze), sleeve (skin, then leather)."""
    L = math.dist(p, q); ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L; rows = []
    for y in range(-6, 64):
        for x in range(0, 60):
            dx, dy = x + 0.5 - p[0], y + 0.5 - p[1]; t = dx * ux + dy * uy; d = dx * -uy + dy * ux
            if ux < 0 or (abs(ux) < 0.3 and d == 0): d = -d
            k = t / L; w = w0 + (w1 - w0) * max(0.0, min(1.0, k)); end = max(-t - over[0] + w, t - L - over[1] + w, 0.0); r = math.hypot(d, end)
            if t < -over[0] or t > L + over[1] or r > w: continue
            if r > w - 0.85: c = "K"
            elif look == "sleeve": c = ("s" if d < 0.3 else "S") if k < 0.62 else ("g" if d < 0 else "n") if k < 0.76 else ("c" if d < 0.2 else "C")
            else: c = ("g" if d < 0 else "n") if 0.12 < k < 0.24 or 0.80 < k < 0.92 else "W" if d < -0.5 and 0.35 < k < 0.6 else "A" if d < -0.1 else "a" if d < 0.7 else "d"
            rows.append(f"{y} {x} {c}")
    return "|".join(rows)


SH_N, EL_N, HA_N = (22.6, 22.0), (24.2, 30.6), (35.6, 34.4)
SH_F, EL_F, HA_F = (33.4, 22.4), (35.0, 28.2), (38.8, 31.8)
HIDDEN = {"upper_f": limb(SH_F, EL_F, 2.3, 2.1, "sleeve"), "fore_f": limb(EL_F, HA_F, 2.2, 1.8, "plate"), "hand_f": limb((38.0, 31.0), (39.6, 32.4), 2.1, 2.0, "plate"),
          "upper_n": limb(SH_N, EL_N, 2.6, 2.2, "sleeve"), "fore_n": limb(EL_N, HA_N, 2.4, 1.9, "plate"), "hand_n": limb((35.0, 34.0), (36.4, 34.8), 2.1, 2.0, "plate")}


def carry(runs, old, new, sx=1.0, sy=1.0, lean=0.0):
    """A picture drawn for the older, finer figure brought onto these cells: its joint `old` lands on `new`; lean = cells of shear per row."""
    k = UNIT / CELL; src = {}
    for r in runs.replace("\n", "").split("|"):
        y, x, s = r.split(" "); src.update({(int(x) + i, int(y)): c for i, c in enumerate(s) if c not in "._"})
    out = {}
    for y in range(-8, 64):
        for x in range(0, 60):
            ny = (y + 0.5 - new[1]) / (k * sy); nx = (x + 0.5 - new[0] - lean * (y + 0.5 - new[1])) / (k * sx); c = src.get((math.floor(old[0] + nx), math.floor(old[1] + ny)))
            if c: out[x, y] = c
    for (x, y) in list(out):
        if any((x + a, y + b) not in out for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): out[x, y] = "K"
    return "|".join(f"{y} {x} {c}" for (x, y), c in out.items())


# Her body with no arm before it: one picture in every pose (cells the guard shows keep the owner's art). The corset is the dark leather and bronze of the belt under
# it, as wide as the belt; WAIST is the same corset on the hips, under the chest's lower edge, so that the two never part when she bends.
CHEST = ("20 24 KdaaKsKKadaK|21 24 KdaAaSKaAadK|22 24 KdaAssssAadK|23 24 KgASssssAAgK|24 24 KdaAAaaAAadK|25 24 KdAAAaAAAdK|26 24 KdddaaaadK|27 24 KOdddddddK|28 24 KOcOOnOcOK"
         "|29 25 KccOnOcvK|30 25 KcdOnOdvK|31 24 KOccOgOcvK|32 24 KOcdOnOdvK")
WAIST = "28 25 OcOOnOcO|29 25 KccOnOcvK|30 24 KOcdOnOdvK|31 23 KOOccOgOcvK|32 23 OOOcdOnOdvvK"
HIP_F = "33 32 ngK|34 34 AK|35 34 gaK|36 35 dK"   # the plate on her right hip, up to the belt, where the hands hide it
BODY = {"torso": CHEST, "hips": WAIST, "tasset_f": HIP_F}
# slot, what it is painted on (cut: the bare part, full: with what lies under its neighbours, "": nothing), rows
KNEEL = {
    "thigh_f_up": ("thigh_f", "full", ""),
    "thigh_n_down": ("thigh_n", "full", ""), "shin_n_down": ("shin_n", "full", ""), "shin_f_up": ("shin_f", "full", ""),
    "torso_w": ("torso", "full", ""), "torso_up": ("torso", "full", ""),
    "hips_w": ("hips", "full", ""), "thigh_n_w": ("thigh_n", "full", ""), "upper_n_w": ("upper_n", "full", ""), "shin_n_w": ("shin_n", "full", ""), "thigh_f_w": ("thigh_f", "full", ""),
}


def _along(p, q, n):
    d = math.dist(p, q); return (p[0] + (q[0] - p[0]) * n / d, p[1] + (q[1] - p[1]) * n / d)


for _n, _u in (("fore_f_across", 15.5), ("fore_f_long", 10.3)): KNEEL[_n] = ("fore_f", "", limb(EL_F, _along(EL_F, HA_F, _u * UNIT / CELL), 2.3, 1.8, "plate"))
# both arms over her head, one on each side of the face; they ride on the chest (slots raise_n, raise_f)
KNEEL["raise_n_up"] = ("raise_n", "", limb(SH_N, (20.4, 12.6), 2.5, 2.1, "sleeve") + "|" + limb((20.4, 12.6), (27.3, 1.4), 2.3, 1.8, "plate")
                       + "|20 20 KSsssS|21 20 KKSssSq|22 20 _KSSSq|23 22 KSq|24 23 KK")   # the armpit runs into her side
KNEEL["raise_f_up"] = ("raise_f", "", limb(SH_F, (35.4, 12.8), 2.3, 2.0, "sleeve") + "|" + limb((35.4, 12.8), (29.6, 0.6), 2.2, 1.8, "plate") + "|18 30 OOO|19 30 OOO|18 36 K|19 35 K")
HANDS_UP = (28.4, 0.6)   # where those two arms end
for _n in ("upper_n", "fore_n", "pauldron_n", "upper_f", "fore_f", "pauldron_f"): KNEEL[_n + "_none"] = (_n, "", "")   # the arm's own pieces, out of sight meanwhile
OVER = {"fore_f_across": "pauldron_f"}   # a picture that lies as high in the stack as another slot
