"""Aldric's pictures beyond the kit (review round 3, 2026-12-23) and the cloth: dress(rig, src, out, marches) is called by build_aldric.py on the finished rig.

  blade_*       the kit's own sword redrawn on the pixel grid for every 7.5 degrees (aldric_sword.py); the clip shows the one nearest to its angle ("swap")
  pelvis        the mail skirt under the belt: thighs that open wide stay joined to the body
  thigh_*       a round mail top over the hip joint
  left arm      upper_arm_l2 / forearm_l2 / pauldron_l2, the sword arm's armour mirrored, worn while the shield shows its front (the kit's own left arm is
                the sliver that shows beside the shield's back)
  arm_mail_r    the mail sleeve under the sword arm's plates, from the armpit to the elbow, and elbow_r, the joint's round cap: no gap when the arm goes out
  tabard        cut into three strips on their own joints (tabard_lower, tabard_2, tabard_3); the lower two hang and trail by a small simulation
"""
import math
import pickle
from pathlib import Path

import numpy as np
from PIL import Image

import aldric_defeat
import aldric_sword

INK, MAIL, MAIL_L, MAIL_D = "1b1522", "312d35", "48444c", "221d28"
CUTS = (7, 14)                                  # the tabard's rows where a strip begins
ALT = ("pauldron_l", "upper_arm_l", "forearm_l")


def rgb(h): return (int(h[:2], 16), int(h[2:4], 16), int(h[4:], 16), 255)


def art(src, name): 
    a = np.asarray(Image.open(Path(src) / "parts" / (name + ".png")).convert("RGBA")).copy()
    a[..., 3] = np.where(a[..., 3] > 128, 255, 0); return a


def big(a, g): return Image.fromarray(a, "RGBA").resize((a.shape[1] * g, a.shape[0] * g), Image.NEAREST)


def turned(a, g, pivot, deg):
    """The art turned about pivot (art px) at rig resolution; returns the picture and where the pivot is in it (rig px)."""
    im = big(a, g * 4); w, h = im.size; r = int(math.hypot(w, h)) + 8
    c = Image.new("RGBA", (2 * r, 2 * r)); c.paste(im, (int(round(r - pivot[0] * g * 4)), int(round(r - pivot[1] * g * 4))))
    q = np.asarray(c.rotate(-deg, Image.NEAREST)).astype(np.float32); q[..., :3] *= q[..., 3:] / 255
    n = 2 * r // 4 * 4; q = q[:n, :n].reshape(n // 4, 4, n // 4, 4, 4).mean((1, 3)); al = q[..., 3:]
    q[..., :3] = np.where(al > 0, q[..., :3] * 255 / np.maximum(al, 1), 0)
    o = Image.fromarray(q.round().clip(0, 255).astype(np.uint8), "RGBA"); b = o.getbbox()
    return o.crop(b), (r / 4 - b[0], r / 4 - b[1])


INSIDE = 18.0                                  # hand to the wound when it is run into the enemy
BURIED = 26.0                                  # hand to floor (art px) when the sword is driven in
STEP, TURNS = 7.5, 48                           # a picture of the sword for every so many degrees


def swords(kit, g, pivot):
    """[(angle, picture turned back to the joint's rest frame, the hand's place)]: number 0 is the kit's own."""
    m = aldric_sword.model(kit, pivot); out = [(aldric_sword.REST, big(kit, g), (pivot[0] * g, pivot[1] * g))]
    for k in range(1, TURNS):
        d = aldric_sword.REST + k * STEP; a, pv = aldric_sword.crop(*aldric_sword.draw(m, d)); out.append((d, *turned(a, g, pv, aldric_sword.REST - d)))
    return out


def _seen(anim, P):
    """Which of the sword's pictures is nearest to its angle on the screen, over the clip: [[t, part], ...]."""
    tr = {t["part"]: t["keys"] for t in anim["tracks"] if "keys" in t}; chain = [""]; n = "blade"
    while n: chain.append(n); n = P[n]["parent"]
    d = anim["duration"]; m = int(round(d * 120)); out = []; now = None
    for i in range(m + 1):
        t = min(i * d / m, d - 1e-5); a = sum(_spin(tr[p], t) for p in chain if p in tr) / STEP
        if now is None or abs((a - now + TURNS / 2) % TURNS - TURNS / 2) > 0.62:   # past the half way by a little, so that it does not flicker
            now = int(round(a)) % TURNS; out.append([round(i * d / m, 4), "blade" if now == 0 else "blade_%d" % now])
    return out


def pelvis():
    rows = [15, 17, 19, 19, 19, 19, 19, 19, 19, 18, 17, 15, 12, 8]
    a = np.zeros((len(rows), 19, 4), np.uint8)
    for y, w in enumerate(rows):
        x0 = (19 - w) // 2
        for x in range(x0, x0 + w):
            edge = x in (x0, x0 + w - 1) or y == len(rows) - 1
            a[y, x] = rgb(INK if edge else MAIL_L if (x + 2 * y) % 5 == 0 else MAIL_D if (x + y) % 2 else MAIL)
    return a


def sleeve(l, r0, r1):
    """A mail tube of length l, radius r0 at the top joint and r1 at the lower one; returns it and the top joint's place."""
    m = int(math.ceil(max(r0, r1))) + 1; h = int(math.ceil(l)) + 2 * m; a = np.zeros((h, 2 * m, 4), np.uint8)
    for y in range(h):
        for x in range(2 * m):
            v = y + 0.5 - m; k = min(1.0, max(0.0, v / l)) if l else 0.0; d = math.hypot(x + 0.5 - m, v - k * l) - (r0 + (r1 - r0) * k)
            if d < 0: a[y, x] = rgb(INK if d > -1 else MAIL_L if (x + 2 * y) % 5 == 0 else MAIL_D if (x + y) % 2 else MAIL)
    return a, (m, m)


def capped(a, px):
    """Four rows of mail over the thigh's top edge, round about the hip joint at column px."""
    up = 3; w = a.shape[1]; o = np.zeros((a.shape[0] + up, w, 4), np.uint8); o[up:] = a
    for y in range(up + 1):
        for x in range(w):
            d = math.hypot(x + 0.5 - (px + 0.5), y - (up + 1))
            if x < 7 and d < 4.2: o[y, x] = rgb(MAIL if d < 3.2 else INK)
    for x in range(1, 6): o[up, x] = rgb(MAIL)
    return o, up


def _spin(keys, t):
    if t <= keys[0][0]: return keys[0][3]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0]); return a[3] + (b[3] - a[3]) * u
    return keys[-1][3]


def _hang(anim, speed, gust=0.0):
    """Tracks of the two lower strips: each turns toward straight down and the wind of his run, springing after the strip above it."""
    tr = {t["part"]: t["keys"] for t in anim["tracks"] if "keys" in t}
    zero = [[0, 0, 0, 0]]; dur = anim["duration"]; n = int(round(dur * 120)); loop = anim.get("loop", False)
    top = [sum(_spin(tr.get(p, zero), i * dur / n) for p in ("", "hips", "tabard_lower")) for i in range(n + 1)]
    out = []; above = top
    for k, (w, z, blow, keep) in enumerate(((17.0, 0.5, 0.012, 0.6), (13.0, 0.42, 0.022, 0.65))):
        th, om = above[0] * keep if loop else 0.0, 0.0; line = []; h = dur / n / 4
        for lap in range(4 if loop else 1):
            line = []
            for i in range(n + 1):
                goal = above[i] * keep + max(-30.0, min(30.0, blow * speed(i * dur / n))) + gust * (k + 1) * (math.sin(math.tau * i / n) + 0.45 * math.sin(math.tau * 2 * i / n + 1.1))
                for _ in range(4): om += (w * w * (goal - th) - 2 * z * w * om) * h; th += om * h
                line.append(th)
        if not loop:   # home at rest, so that the idle takes over without a jump
            line = [v * min(1.0, (n - i) / (0.12 / dur * n)) for i, v in enumerate(line)]
        lim = 13.0; rel = [max(-lim, min(lim, v - a)) for v, a in zip(line, above)]
        if not loop: rel = [v * min(1.0, i / 8) for i, v in enumerate(rel)]
        if loop: rel[-1] = rel[0]
        out.append([[round(i * dur / n, 4), 0, 0, round(v, 3), 1, 1, "l"] for i, v in enumerate(rel)])
        above = [a + v for a, v in zip(above, rel)]
    return out


def dress(rig, src, out, marches):
    g = rig["grid"]; P = {p["name"]: p for p in rig["parts"]}; out = Path(out)
    def child(name, slot, pic, piv, z=None):
        pic.save(out / (name + ".png")); s = P[slot]
        rig["parts"].append({"name": name, "texture": name + ".png", "z": s["z"] if z is None else z, "parent": slot, "pivot": s["pivot"], "origin": [round(s["pivot"][0] - piv[0], 2), round(s["pivot"][1] - piv[1], 2)]})
    # the sword
    kit = art(src, "sword"); pv = ((P["blade"]["pivot"][0] - P["blade"]["origin"][0]) / g, (P["blade"]["pivot"][1] - P["blade"]["origin"][1]) / g)
    big(kit, g).save(out / "sword.png")
    memo = out.parent / "_swords.pkl"; code = Path(aldric_sword.__file__).read_bytes()               # drawing them takes ten seconds: kept beside the out folder
    made = pickle.loads(memo.read_bytes()) if memo.exists() else (None, None)                       # (our own file)
    if made[0] != code: made = (code, swords(kit, g, pv)); memo.write_bytes(pickle.dumps(made))
    for k, (d, pic, piv) in enumerate(made[1]):
        if k: child("blade_%d" % k, "blade", pic, piv)
    d = aldric_defeat.LEAN; a, q = aldric_sword.crop(*aldric_sword.draw(aldric_sword.model(kit, pv), d, cut=BURIED)); child("blade_plant", "blade", *turned(a, g, q, aldric_sword.REST - d))   # driven into the floor
    a, q = aldric_sword.crop(*aldric_sword.draw(aldric_sword.model(kit, pv), 0.0, cut=INSIDE)); child("blade_in", "blade", *turned(a, g, q, aldric_sword.REST))   # run into the enemy
    # hips
    a = pelvis(); child("pelvis", "hips", big(a, g), (9.5 * g, 4 * g), 10)
    for s in "lr":
        p = P["thigh_" + s]; a, up = capped(art(src, "thigh_" + s), (p["pivot"][0] - p["origin"][0]) / g); big(a, g).save(out / p["texture"]); p["origin"] = [p["origin"][0], p["origin"][1] - up * g]
    # under the sword arm's plates
    (x0, y0), (x1, y1) = P["upper_arm_r"]["pivot"], P["forearm_r"]["pivot"]; l = math.hypot(x1 - x0, y1 - y0) / g
    a, q = sleeve(l, 4.4, 3.3); pic, piv = turned(a, g, q, math.degrees(math.atan2(y1 - y0, x1 - x0)) - 90.0); child("arm_mail_r", "upper_arm_r", pic, piv, 15)
    a, q = sleeve(0.0, 3.2, 3.2); child("elbow_r", "forearm_r", big(a, g), (q[0] * g, q[1] * g), P["upper_arm_r"]["z"])
    # the shield arm in full armour
    ua = art(src, "upper_arm_r")[:, ::-1]; fa = art(src, "forearm_r")[:, ::-1]; pa = art(src, "pauldron_r")[:, ::-1]
    child("upper_arm_l2", "upper_arm_l", big(ua, g), ((10 - 6.5) * g, 3.5 * g))
    pic, piv = turned(fa, g, (8 - 3.0, 1.0), -32.0); child("forearm_l2", "forearm_l", pic, piv)
    child("pauldron_l2", "pauldron_l", big(pa, g), ((12 - 7.0) * g, 6.5 * g))
    rig["swaps"] = {**{p: [p, p + "2"] for p in ALT}, "blade": ["blade"] + ["blade_%d" % k for k in range(1, TURNS)] + ["blade_plant", "blade_in"]}
    # the tabard
    a = art(src, "tabard_lower"); t = P["tabard_lower"]; ox, oy = t["origin"]; px = t["pivot"][0]; parent = "tabard_lower"
    big(a[:CUTS[0] + 1], g).save(out / "tabard_lower.png")
    for name, y0, y1 in (("tabard_2", CUTS[0] - 1, CUTS[1] + 1), ("tabard_3", CUTS[1] - 1, a.shape[0])):
        big(a[y0:y1], g).save(out / (name + ".png"))
        rig["parts"].append({"name": name, "texture": name + ".png", "z": t["z"], "parent": parent, "pivot": [px, oy + (y0 + 1) * g], "origin": [ox, oy + y0 * g]}); parent = name
    for name, an in rig["anims"].items():
        m = marches.get(name)
        def speed(s, m=m):   # rig px a second he moves over the stones, to the enemy
            if m is None: return 0.0
            q = [k for k in m if k[0] <= s] or [m[0]]; i = min(len(q), len(m) - 1); lo = max(0, i - 3)
            return (m[i][1] - m[lo][1]) / max(1e-6, m[i][0] - m[lo][0]) * 70.4 * g
        lo2, lo3 = _hang(an, speed, 2.2 if name == "idle" else 0.0)
        an["tracks"] += [{"part": "tabard_2", "keys": lo2}, {"part": "tabard_3", "keys": lo3}]
        zt = an.get("zt", {}); on = zt.get("upper_arm_l")
        if on:   # the arm comes in front of him with the shield's front face
            an["swap"] = {p: sorted([[iv[0], p + "2"] for iv in on] + [[iv[1], p] for iv in on]) for p in ALT}
            for p in ALT: zt[p + "2"] = zt.get(p, on)
        for q in ("arm_mail_r", "elbow_r"):
            if "upper_arm_r" in zt: zt[q] = [[u, v, z - (q[0] == "a")] for u, v, z in zt["upper_arm_r"]]
        seen = _seen(an, P); plant = an.pop("plant", None)
        if plant is not None: seen = [q for q in seen if q[0] < plant] + [[plant, "blade_plant"]]
        for t0, t1, pic in an.pop("cuts", []):
            after = [q for q in seen if q[0] <= t1][-1][1]; seen = [q for q in seen if q[0] < t0] + [[round(t0, 4), pic], [round(t1, 4), after]] + [q for q in seen if q[0] > t1]
        if len(seen) > 1 or seen[0][1] != "blade": an.setdefault("swap", {})["blade"] = seen
