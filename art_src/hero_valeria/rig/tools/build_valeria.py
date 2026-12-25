"""Build Valeria Veyr as a hero CutoutRig from the owner's two combat pictures, every cell kept (figure.py).
python -I build_valeria.py <source dir> <out rig dir> [dark]   (_*.png in <out> are for review only, leave them out of the game)
A unit of the clips is G rig px, a cell of the pictures CELL: at DISPLAY that is the pixel of every other hero (4.963 pt)."""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import valeria_anims  # noqa: E402
from cells64 import C, CELL, OX, OY, U  # noqa: E402
from edits import KNEEL, OVER  # noqa: E402
from figure import Z, build  # noqa: E402
from sword import TIP  # noqa: E402
from valeria_pose import JOINTS, solve  # noqa: E402

G, DISPLAY = 6, float(os.environ.get("VAL_SCALE", "0.709"))
REACH = 70 / 60   # the clips are written for a 60 cell figure
MARGIN, SKY = 40, 25   # pose units of room round the picture for swings and leaps; SKY: she stands that much lower in the frame, for the sword over her head in a leap
SIZE = (80 + 2 * MARGIN) * G
FLOOR, STAND_X = 78.0, 37.0
FPS = 60
TOL = (0.03, 0.03, 0.04, 0.002, 0.002)


def to_rig(x, y):
    return [round((MARGIN + x) * G, 3), round((MARGIN + SKY + y) * G, 3)]


def grown(pose):
    return {k: (v[0] * REACH, v[1] * REACH, *v[2:]) if isinstance(v, tuple) else v for k, v in pose.items()}


def thin(keys):
    if len(keys) < 3: return keys
    out, i = [keys[0]], 0
    while i < len(keys) - 1:
        j = i + 1
        while j + 1 < len(keys):
            a, b = keys[i], keys[j + 1]; span = b[0] - a[0]
            if any(abs(a[c + 1] + (b[c + 1] - a[c + 1]) * (k[0] - a[0]) / span - k[c + 1]) > TOL[c] for k in keys[i + 1:j + 1] for c in range(5)): break
            j += 1
        out.append(keys[j]); i = j
    return out


def bake(dur, loop, fn, name):
    n = int(round(dur * FPS)); tr = {k: [] for k in JOINTS}; worst = {}
    for i in range(n + 1):
        s = solve(grown(fn(0.0 if loop and i == n else i * dur / n)))
        for k, v in s.stretch.items(): worst[k] = max(worst.get(k, 1), v)
        for k, (dx, dy, r, sx) in s.out.items():
            if tr[k]:   # the short way round from the key before
                q = tr[k][-1][3]; r = q + (r - q + 180) % 360 - 180
            tr[k].append([round(i * dur / n, 4), round(dx * G, 3), round(dy * G, 3), round(r, 3), sx, 1, "l"])
    for k, v in tr.items():   # a joint that went all the way round ends a turn off: take it out in one instant, or the next clip would unwind it on screen
        w = 360.0 * round(v[-1][3] / 360.0)
        if w and not loop:
            m = max(range(len(v) - 1), key=lambda i: abs(v[i + 1][3] - v[i][3]))
            late = [[*q[:3], round(q[3] - w, 3), *q[4:]] for q in v[m:]]; late[0][0] = round(v[m][0] + 0.0004, 4); tr[k] = v[:m + 1] + late
    print(name, "stretch", {k: round(v, 3) for k, v in worst.items() if v > 1.001})
    return {"duration": dur, "loop": loop, "tracks": [{"part": k, "keys": thin(v)} for k, v in tr.items() if any(abs(q[1]) + abs(q[2]) + abs(q[3]) + abs(q[4] - 1) > 0.02 for q in v)]}


def slot_of(picture): return KNEEL[picture][0] if picture in KNEEL else picture.split("_")[0]


def main():
    dark = "dark" in sys.argv[3:]; a, parts, heads, off = build(sys.argv[1], dark); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    lst = []
    order = list(JOINTS)
    def add(name, n, cells):
        im = Image.fromarray(cells); b = im.getbbox() or (38, 38, 39, 39); im = im.crop(b); im.resize((im.width * CELL, im.height * CELL), 0).save(out / (name + ".png"))
        lst.append({"name": name, "texture": name + ".png", "z": Z.index(OVER.get(name, n)) + 1, "parent": JOINTS[n][0] if name == n else n, "pivot": to_rig(*JOINTS[n][1]), "origin": to_rig(*U(b[0] - OX, b[1] - OY))})

    for n in order: add(n, n, parts[n])
    for face, cells in heads.items(): add(face, slot_of(face), cells)
    im = Image.fromarray(a).crop((16 + OX, 3 + OY, 38 + OX, 25 + OY)); im.resize((22 * CELL, 22 * CELL), 0).save(out / "portrait.png")
    ground = [round(c * DISPLAY, 4) for c in to_rig(STAND_X, FLOOR)]
    p = JOINTS["blade"][1]
    rig = {"ghost": "#00000000", "counter_step": list(valeria_anims.COUNTER_STEP), "counter_air": {"height": 295}, "enter": {"path": valeria_anims.enter_path(), "dim": [0.55, 0.04, 1.84, 0.12], "shakes": valeria_anims.ENTER_SHAKES}, "size": SIZE, "scale": DISPLAY, "filter": "linear", "grid": CELL, "offset": [-ground[0], -ground[1]], "ground": ground,
           "blade": {"tip": [round((TIP[0] - p[0]) * G, 2), round((TIP[1] - p[1]) * G, 2)]}, "parts": lst, "strike_reach": 233, "ash": {"edge": ["#FFD9A6", "#E8323E", "#86101F"] if not dark else ["#FF5A5A", "#C01834", "#5A1E78"], "top": 396 + SKY * G, "bottom": 716 + SKY * G}, "swaps": {n: [n, *[k for k in heads if slot_of(k) == n]] for n in dict.fromkeys(map(slot_of, heads))}}
    rig["anims"] = {n: {**bake(d, l, f, n), **(x[0] if x else {})} for n, (d, l, f, *x) in valeria_anims.CLIPS.items()}
    def upright(clip, picture, r):   # None: turned back every moment by just what its slot has turned
        if r is not None: return [[0.0, 0.0, 0.0, r, 1, 1, "l"]]
        d, _, f = valeria_anims.CLIPS[clip][:3]; n = int(round(d * FPS)); out = []
        for i in range(n + 1):
            a = -solve(grown(f(i * d / n))).w[slot_of(picture)][2]; a = (a + 180) % 360 - 180; a += 360 if a < -90 else 0
            out.append([round(i * d / n, 4), 0.0, 0.0, round(a, 3), 1, 1, "l"])
        return out
    for clip, c in rig["anims"].items():   # pictures drawn as they stand on the screen, turned back against their slot
        c["tracks"] += [{"part": k, "keys": upright(clip, k, r)} for k, r in c.pop("upright", {}).items()]
    (out / "rig.json").write_text(json.dumps(rig, separators=(",", ":")))
    print("parts", len(lst), "anims", len(rig["anims"]), "rest %d px off" % off)


if __name__ == "__main__":
    main()
