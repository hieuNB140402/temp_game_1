"""Althea's clips for rig.json: the kit's own keys (source/atlas/althea_skeleton.json, 12 fps, linear) on the game's time line.

  idle          the kit's loop: the body x2 (1.33 s), the Cinderfire at the kit's own 12 fps
  hurt          the kit's hurt; its slide back (root x) is the game's own knock-back (26 pt = the kit's 5 px)
  parry_dodge   the kit's dodge (0.5 s); its 16 px slide is the game's own step back (78 pt)
  parry         the kit's parry, the staff in front of the chest by 0.08 s (the kit's frame 2: the blades meet at CLASH_LEAD_SEC), then as the kit
  defeated      the kit's die: she stands, closes her eyes, the orb dims, the flame goes out; "fade" drives the ash (RigSwap)
  basic         the kit's ba_wick_flick as it is; counter: the same flick from the parry's pose, its wind-up cut to 0.1 s

A remap is [(kit frame, new t), ...]; keys between are put on it linearly. The kit drops the hips without moving the legs, which would push
the soles into the floor: where she stands (no knee bend) the thighs give that back, so the feet stay planted.
"""
import althea_moves

KIT, SLOT, G = {}, {}, [6]
LEGS = ("leg_back_upper", "leg_front_upper")
FLAME = ["s_cinderfire_idle_%d" % i for i in range(6)]


def setup(anims, grid, slots):
    KIT.update(anims)
    SLOT.update(slots)
    G[0] = grid


def _t(remap, f):
    for (f0, t0), (f1, t1) in zip(remap, remap[1:]):
        if f <= f1:
            return round(t0 + (t1 - t0) * (f - f0) / (f1 - f0), 4)
    return remap[-1][1]


def _at(keys, f, field, rest):
    prev = keys[0]
    if f <= prev["f"]:
        return prev.get(field, rest)
    for k in keys[1:]:
        if f <= k["f"]:
            u = (f - prev["f"]) / (k["f"] - prev["f"])
            a, b = prev.get(field, rest), k.get(field, rest)
            return [x + (y - x) * u for x, y in zip(a, b)] if isinstance(a, list) else a + (b - a) * u
        prev = k
    return prev.get(field, rest)


def clip(name, remap, dur, loop=False, drop_root_x=True, blend=None, flame=True):
    a = KIT[name]
    g = G[0]
    tr = {b: [dict(k) for k in ks] for b, ks in a["tracks"].items()}
    tr.pop("skirt_front", None); tr.pop("skirt_back", None)            # one with the gown (RigDrape)
    planted = "leg_back_upper" not in tr
    if planted and "hips" in tr:                                   # the crossed legs of the gown: the hips' way is taken up by the knees; standing she floats, so down is up
        if name == "idle":
            tr["hips"] = [dict(k, pos=[k["pos"][0], -k["pos"][1]]) for k in tr["hips"]]
        else:
            for bone in ("leg_back_upper", "leg_back_lower", "leg_front_upper", "leg_front_lower"):
                tr[bone] = [{"f": k["f"], "rot": althea_moves.pose({"hx": k["pos"][0], "hy": k["pos"][1]})[bone][2]} for k in tr["hips"]]
    f_lo, f_hi = remap[0][0], remap[-1][0]
    tracks = []
    for bone, ks in tr.items():
        fs = sorted({f for f in [k["f"] for k in ks] + [r[0] for r in remap] if f_lo <= f <= f_hi})
        keys = []
        for f in fs:
            p, r, s = _at(ks, f, "pos", [0, 0]), _at(ks, f, "rot", 0), _at(ks, f, "scale", [1, 1])
            x = 0 if bone == "root" and drop_root_x else p[0]
            keys.append([_t(remap, f), round(x * g, 3), round(p[1] * g, 3), round(r, 3), round(s[0], 3), round(s[1], 3), "l"])
        tracks.append({"part": "" if bone == "root" else bone, "keys": keys})
    out = {"duration": dur, "loop": loop, "tracks": tracks}
    if blend is not None:
        out["blend"] = blend
    swap = {}
    for slot, pairs in a.get("swaps", {}).items():
        if slot == "cinderfire" and flame:
            continue
        swap[SLOT[slot]] = [[_t(remap, max(f_lo, f)), "s_" + n] for f, n in pairs if f <= f_hi]
    if flame:   # the flame never stops: the kit's six frames at its own 12 fps, whatever the body's time line
        n = int(round(dur * 12))
        swap[SLOT["cinderfire"]] = [[round(i / 12.0, 4), FLAME[i % 6]] for i in range(n)]
    out["swap"] = swap
    zt = {}
    for ov in a.get("z_overrides", []):
        for slot, z in ov["slots"].items():
            part = SLOT[slot] if slot != "staff_astrolabe" else "staff"
            names = [part] + (["s_staff_orb_bright", "s_staff_orb_dim"] if slot == "staff_orb" else [])
            for part in names:
                zt[part] = [[_t(remap, ov["f_start"]), _t(remap, min(ov["f_end"] + 1, f_hi)), z]]
    if zt:
        out["zt"] = zt
    return out


SKILLS = {"s01": "s01_wardens_spark", "s02": "s02_gilded_aegis", "s03": "s03_moonmark_bolt", "s04": "s04_cinder_lash", "s05": "s05_searing_shackle",
          "s06": "s06_crimson_mend", "s07": "s07_mirror_vigil", "s08": "s08_rift_execution", "s09": "s09_sanctum_renewal",
          "s10": "s10_astral_judgement", "s11": "s11_eclipse_crucible", "s12": "s12_sovereign_crescent", "ult": "ult_sanctum_waning_moon"}   # as the kit has them, on its own 12 fps


# the owner's pose for every skill that lifts her off the ground: one leg bent, its foot crossed over the other, as if she flew. She stays up until the
# effects are over (AIR: the clip time she starts to come down; the kit lets her sink from the cast on) and lands on both feet.
AIR = {"s08": 1.1, "s10": 1.4, "s12": 1.65, "ult": 2.05}
FLY = [20, -48, -3, 2]   # front thigh, front shin, back thigh, back shin (degrees; + turns the foot back)


def fly(kit):
    """The kit's clip with the hips held up and the legs posed."""
    a = dict(KIT[kit])
    tr = {b: [dict(k) for k in ks] for b, ks in a["tracks"].items()}
    n, hips = a["frames"], tr["hips"]
    up = min(k["pos"][1] for k in hips)
    top = [k["f"] for k in hips if k["pos"][1] == up][0]
    tr["hips"] = [k for k in hips if k["f"] <= top + 1] + [{"f": (top + n - 3) / 2, "pos": [0, up - 1]}, {"f": n - 3, "pos": [0, up]}, {"f": n - 1, "pos": [0, 0]}]
    for bone, deg in zip(("leg_front_upper", "leg_front_lower", "leg_back_upper", "leg_back_lower"), FLY):
        tr[bone] = [{"f": 0, "rot": 0}, {"f": top - 1, "rot": deg * 0.7}, {"f": top, "rot": deg}, {"f": (top + n - 3) / 2, "rot": deg * 0.92}, {"f": n - 3, "rot": deg}, {"f": n - 1, "rot": 0}]
    a["tracks"] = tr
    return a


def build():
    f = 1 / 12.0
    out = {}
    out["idle"] = clip("idle", [(0, 0.0), (8, 16 * f)], round(16 * f, 4), loop=True)
    # the idle's keys stop at frame 7; frame 8 is frame 0 again
    for t in out["idle"]["tracks"]:
        if t["keys"][-1][0] >= 16 * f - 1e-3:
            t["keys"].pop()
    out["hurt"] = clip("hurt", [(0, 0.0), (3, 3 * f)], round(4 * f, 4), blend=0.03, flame=False)
    out["parry_dodge"] = clip("dodge", [(0, 0.0), (2, 0.11), (3, 0.31), (5, 0.5)], 0.52, blend=0.04)
    out["parry"] = clip("parry", [(0, 0.0), (2, 0.08), (3, 0.17), (5, 0.52)], 0.56, blend=0.0)
    zt = out["parry"]["zt"]
    for p in zt:
        zt[p][0][0] = 0.03
    out["defeated"] = clip("die", [(0, 0.0), (13, 13 * f)], round(14 * f, 4), flame=False)
    d = KIT["die"]["dissolve_effect"]
    out["defeated"]["fx"] = {"fade": [[0.0, 0.0, "l"], [round(d["f_start"] * f, 4), 0.0, "l"], [round((d["f_end"] + 1) * f, 4), 1.0, "l"]]}
    out["basic"] = clip("ba_wick_flick", [(0, 0.0), (7, 7 * f)], round(8 * f, 4))
    out["counter"] = clip("ba_wick_flick", [(0, 0.0), (2, 0.1), (3, 0.16), (7, 0.5)], 0.58)
    for name, kit in SKILLS.items():
        n = KIT[kit]["frames"]
        if name in AIR:
            KIT["fly_" + name] = fly(kit)
            t = AIR[name]
            if name == "ult":                                # the owner's design: 580 ms of gathering, then the hits
                out[name] = clip("fly_" + name, [(0, 0.0), (4, 0.48), (5, 0.58), (n - 4, 1.62), (n - 3, t), (n - 1, t + 2 * f)], round(t + 3 * f, 4))
                continue
            out[name] = clip("fly_" + name, [(0, 0.0), (n - 4, (n - 4) * f), (n - 3, t), (n - 1, t + 2 * f)], round(t + 3 * f, 4))
            continue
        out[name] = clip(kit, [(0, 0.0), (n - 1, (n - 1) * f)], round(n * f, 4))
    out.update(althea_moves.moves(G[0], FLAME))      # the moves redone with the owner
    return out
