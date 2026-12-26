"""Azkarn's attacks as the game reads them: python wire.py <enemies.json>. His clips: rig/tools/azkarn_<move>.py, his sheets: fx/<move>.py."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
import azkarn_frost as fr_  # noqa: E402
import azkarn_lamps as la  # noqa: E402
import azkarn_miss as mi  # noqa: E402
import azkarn_ninety as ni  # noqa: E402
import azkarn_wind as wi  # noqa: E402

V = "res://assets/sprites/vfx/enemy_azkarn/"
fx = lambda n, at, t, **k: dict({"id": V + n, "at": at, "t": t, "px": 4.96}, **k)
shake = lambda a, b, t, **k: dict({"shake": [a, b], "t": t, "stays": True}, **k)
S = {"stays": True}


def hit(cue, imp, mult, clip, fxs, parry=True, dodge=True, **k):
    return dict({"telegraphCueMs": cue, "impactTimeMs": imp, "damageMultiplier": mult, "canParry": parry, "canDodge": dodge, "statusEffect": None, "clip": clip}, **k, fx=fxs)


def pair(n, at, t, **k): return [fx(n + "_back", at, t, behind=True, **k, **S), fx(n + "_front", at, t, **k, **S)]


MISS = {"id": "atk_azkarn_miss", "name": "A Missed Beat", "intentIcon": "COMBO_2", "phase": 1, "weight": 28, "hits": [
    hit(1050, 1650, 0.55, "atk_miss_1", [{"dim": [0.55, 0.5, 2.1, 0.4], "t": -1.35}, fx("cb_pass", "hero_home", mi.GONE, **S), fx("cb_husk", "hero_home", mi.GONE, **S), fx("cb_seam", "hero_home", -0.52, until="defence", **S), shake(7, 0.12, mi.GONE),
        *pair("cb_split", "hero_home", 0.0), shake(15, 0.24, 0.0), fx("cb_burn_1", "hero_chest", 0.0, on="HIT", **S)], approach="path", path=mi.PATH1),
    hit(2150, 2750, 0.68, "atk_miss_2", [fx("cb_haul", "hero_home", -0.07, **S), shake(22, 0.34, 0.0), fx("cb_burn_2", "hero_chest", 0.0, on="HIT", **S), fx("cb_leave", "hero_home", mi.LEFT, **S), fx("cb_home", "hero_home", mi.BACKIN - 0.25, **S), fx("cb_leave", "hero_home", 0.0, on="PARRY", **S)], approach="path", blink=True, path=mi.PATH2)]}
WIND = {"id": "atk_azkarn_wind", "name": "Winding the Light", "intentIcon": "COMBO_3", "phase": 1, "weight": 24, "hits": [
    hit(1050, 1650, 0.42, "atk_wind_1", [{"dim": [0.50, 0.5, 4.6, 0.5], "t": -1.2}, fx("cw_throw", "hero_home", -0.17, **S), shake(14, 0.22, 0.0), fx("cw_draw", "hero_home", 0.05, **S), fx("cw_hole", "hero_chest", 0.0, on="HIT", **S)], approach="path", path=wi.PATH1),
    hit(2350, 2950, 0.48, "atk_wind_2", [fx("cw_spin", "hero_home", -wi.PRE, **S), fx("cw_tug", "hero_home", 0.0, **S), shake(16, 0.26, 0.0), fx("cw_pluck", "hero_chest", 0.0, on="HIT", **S)], approach="path", path=wi.PATH2, push=-70),
    hit(3650, 4250, 0.72, "atk_wind_3", [fx("cw_load", "hero_home", -wi.PRE, **S), shake(5, 0.35, -0.38), fx("cw_tear", "hero_home", -0.017, **S), shake(26, 0.45, 0.0, stop=0.05), fx("cw_back", "hero_chest", 0.0, on="HIT", **S)], parry=False, approach="path", path=wi.PATH3)]}
FIMP = [2550 + round(g * 1000) for g in fr_.GAPS]
def frozen(k):      # cut k: laid, hanging, and gone when its own blow is settled; its clock is its own blow
    t = fr_.LAY[k - 1] - fr_.GAPS[k - 1]; b = {"behind": True} if k == 4 else {}
    return [fx("ch_lay_%d" % k, "hero_home", t, **S), fx("ch_hang_%d" % k, "hero_home", t + 0.43, loop=True, life=round(-0.24 - (t + 0.43) + 0.02, 3), until="defence", **S), fx("ch_fly_%d" % k, "hero_home", -0.24, **b, **S), *([fx("ch_fly_4f", "hero_home", -0.24, **S)] if k == 4 else []), fx("ch_stab_%d" % k, "hero_chest", 0.0, on="HIT", **S)]
FROST = {"id": "atk_azkarn_frost", "name": "The Frozen Hour", "intentIcon": "COMBO_4", "phase": 1, "weight": 22, "hits": [
    hit(FIMP[0] - 600, FIMP[0], 0.34, "atk_frost_1", [{"dim": [0.55, 0.3, 4.6, 0.5], "t": -2.2}, *[shake(6, 0.12, t) for t in fr_.LAY], *frozen(1), shake(12, 0.2, 0.0)], approach="path", early=True, path=fr_.PATH1),
    hit(FIMP[1] - 550, FIMP[1], 0.34, "atk_frost_2", [*frozen(2), shake(12, 0.2, 0.0)], approach="none"),
    hit(FIMP[2] - 500, FIMP[2], 0.36, "atk_frost_3", [*frozen(3), shake(12, 0.2, 0.0)], approach="none"),
    hit(FIMP[3] - 600, FIMP[3], 0.70, "atk_frost_4", [*frozen(4), shake(5, 0.3, -0.36), shake(28, 0.45, 0.02, stop=0.05)], parry=False, approach="path", path=[[-1.1, 470], [-0.25, 470], [1.4, 470]])]}
LIMP = [3050 + round(g * 1000) for g in la.GAPS]; SPOT = {1: (42, -20), 2: (-33, -64), 3: (37, -80), 4: (1, -86)}; SNUFF = {1: -0.50, 2: -0.50, 3: -0.50, 4: -0.82}; GIVE = -2.02
def caged(k):      # lamp k on the clock of its own blow: hangs from the end of `give` until it gutters, 0.30 s before it goes out
    g, (x, y) = la.GAPS[k - 1], SPOT[k]; t, e = GIVE + 1.10 - g, SNUFF[k] - 0.30; at = {"dx": round(x * 4.96, 1), "dy": round(y * 4.96, 1)}
    return [*([fx("cl_lamp_%d" % k, "hero_home", t, loop=True, life=round(e - t, 3), **at, **S)] if e - t > 0.05 else []), fx("cl_out_%d" % k, "hero_home", e, **at, **S), {"dim": [0.34, 0.06, round(la.GAPS[3] - g - SNUFF[k] - 0.02, 2), 0.35], "t": SNUFF[k]}, fx("cl_burn_%d" % k, "hero_chest", 0.0, on="HIT", **S)]
reach = lambda k: [*caged(k), fx("cl_reach_%d" % k, "hero_home", -0.48, **S), shake(14, 0.22, 0.0)]
LAMPS = {"id": "atk_azkarn_lamps", "name": "The Lamps", "intentIcon": "COMBO_4", "phase": 1, "weight": 22, "hits": [
    hit(LIMP[0] - 600, LIMP[0], 0.36, "atk_lamps_1", [{"dim": [0.50, 0.5, round(la.GAPS[3] + 1.80, 2), 0.35], "t": -2.3}, fx("cl_give", "hero_home", GIVE, **S), fx("cl_melt", "hero_home", la.GONE - 0.01, **S), *reach(1)], approach="none"),
    hit(LIMP[1] - 600, LIMP[1], 0.36, "atk_lamps_2", reach(2), approach="none"),
    hit(LIMP[2] - 600, LIMP[2], 0.38, "atk_lamps_3", reach(3), approach="none"),
    hit(LIMP[3] - 600, LIMP[3], 0.75, "atk_lamps_4", [*caged(4), fx("cl_loom", "hero_home", la.HERE - 0.40, **S), shake(5, 0.3, -0.34), fx("cl_reap", "hero_home", -0.06, **S), shake(28, 0.45, 0.0, stop=0.05)], parry=False, approach="path", path=la.PATH4)]}
each = lambda n, at, t, outs, **k: [fx(n, at, t, on=o, **k) for o in outs]
bolt = lambda h: [fx("eight_bolt_%d" % h, "hero_home", -0.15, until="defence", **S), shake(5, 0.12, 0.0), fx("eight_bite_%d" % h, "hero_home", 0.0, on="HIT", **S), fx("eight_snap", "hero_home", 0.0, on="PARRY", **S), fx("eight_by_%d" % h, "hero_home", 0.0, on="DODGE", **S)]
ALL = ("HIT", "PARRY", "DODGE"); B = {"behind": True}
after = lambda sun, shade: [*each("noon_" + sun, "hero_home", 0.0, ALL, until="defence", **S, **B), *each("noon_" + shade, "hero_home", 0.0, ALL, until="defence", **S, **B)]
NIMP = [3100 + round(g * 1000) for g in ni.GAPS]; G5, L6 = ni.GAPS[4], ni.GAPS[5]
def beat(k):      # his shadow's blow k, with the sun behind it
    return [fx("cn_shade_%d" % k, "hero_home", ni.RISE if k == 1 else -ni.LEAD[k - 1], **S, **B), fx("cn_cut_%d" % k, "hero_home", -0.10, **S), shake(13 + k, 0.24, 0.0), fx("cn_vein_%d" % k, "hero_chest", 0.0, on="HIT", **S)]
def swung(k): return hit(NIMP[k - 1] - min(600, round(1000 * (ni.GAPS[k - 1] - ni.GAPS[k - 2]) - 50)), NIMP[k - 1], (0, 0, .28, .30, .30, .32)[k], "atk_ninety_%d" % k, beat(k), approach="none")
STOP = G5 + 0.60 - L6      # the heart stops, on the last blow's clock
NINETY = {"id": "atk_azkarn_ninety", "name": "The Ninetieth Beat", "intentIcon": "COMBO_6", "phase": 2, "opener": 2, "weight": 16, "hits": [
    hit(NIMP[0] - 600, NIMP[0], 0.28, "atk_ninety_1", [{"dim": [0.86, 0.7, round(L6 + 1.78, 2), 0.5], "t": -2.3}, fx("cn_rise", "hero_home", -2.28, **S, **B), fx("cn_sky", "hero_home", -1.18, loop=True, life=round(1.18 + G5 + 0.40, 2), **S, **B), shake(7, 0.4, -1.65), *beat(1)], approach="none"),
    *[swung(k) for k in range(2, 6)],
    hit(NIMP[5] - 600, NIMP[5], 0.85, "atk_ninety_6", [fx("cn_still", "hero_home", round(STOP, 2), **S, **B), fx("cn_dead", "hero_home", round(STOP + 0.48, 2), loop=True, life=round(-STOP - 0.47, 2), **S, **B), fx("cn_part", "hero_home", -0.01, **S, **B), fx("cn_fall", "hero_home", -0.12, **S),
        shake(32, 0.6, 0.0, stop=0.07), fx("cn_split", "hero_chest", 0.0, on="HIT", **S)], parry=False, approach="path", path=ni.PATH6)]}
ATTACKS = [MISS, WIND, FROST, LAMPS, NINETY]

if __name__ == "__main__":
    p = sys.argv[1]; d = json.load(open(p, encoding="utf-8")); L = d["enemies"] if isinstance(d, dict) and "enemies" in d else d
    e = next(x for x in (L if isinstance(L, list) else L.values()) if x["id"] == "enemy_azkarn"); e["attacks"] = ATTACKS
    Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"); print([a["id"] for a in ATTACKS])
