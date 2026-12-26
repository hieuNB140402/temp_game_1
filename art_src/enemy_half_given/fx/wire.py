"""The Half-Given's data, written into <project>/data (enemies.json, karma_fx.json). Usage: python wire.py <project> The effect rows of the attacks here are the first ones (2026-12-26): run tools_port/wire_fx.py <project> loose blood finish after it."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "rig" / "tools"))
import given_blood as blood  # noqa: E402
import given_enter as enter  # noqa: E402
import given_finish as finish  # noqa: E402
import given_loose as loose  # noqa: E402

V, HIS = "res://assets/sprites/vfx/enemy_half_given/", 3.1
def fx(n, at, t=0.0, px=4.963, **k): return {"id": V + n, "at": at, "t": t, "px": px, **k}
def shake(px, s, t=0.0, **k): return {"shake": [px, s], "t": t, **k}
def hit(cue, at, dmg, clip, *f, **k): return {"telegraphCueMs": cue, "impactTimeMs": at, "damageMultiplier": dmg, "canParry": True, "canDodge": True, "statusEffect": None, "clip": clip, **k, "fx": list(f)}
def ms(s): return int(round(s * 1000))
def two(n, t, **k): return [fx(n + "_back", "hero_home", t, behind=True, stays=True, **k), fx(n + "_front", "hero_home", t, stays=True, **k)]
T1, T2 = loose.HIT_1, loose.HIT_1 + loose.GAP
LOOSE = {"id": "atk_half_loose", "name": "Broken Loose", "intentIcon": "COMBO_2", "phase": 1, "weight": 20, "reach": 235, "hits": [
    hit(600, ms(T1), 0.8, "atk_loose_1", fx("kick", "base", loose.UP_AT - T1), shake(6, 0.14, loose.UP_AT - T1), *two("hew", -0.135), shake(22, 0.36, stop=0.06), fx("cloven", "hero_chest", 0.0, dy=10, on="HIT"), approach="march", early=True, march=loose.MARCH[1]),
    hit(ms(T2) - 420, ms(T2), 0.5, "atk_loose_2", *two("rip", -0.14), shake(15, 0.26, stop=0.05), fx("ripped", "hero_chest", 0.0, dy=10, on="HIT"), approach="none")]}
B1 = blood.HIT_1; B2 = B1 + blood.G2; B3 = B2 + blood.G3
BLOOD = {"id": "atk_half_blood", "name": "Blood Stands Up", "intentIcon": "COMBO_3", "phase": 1, "weight": 20, "approach": "none", "hits": [
    hit(ms(B1) - 480, ms(B1), 0.35, "atk_blood_1", shake(3, 0.14, blood.FLING - B1), fx("fling_front", "hero_home", blood.FLING - 0.04 - B1), fx("pool", "hero_home", blood.FLING + 0.16 - B1, behind=True, stays=True), *two("row1", -0.09), shake(12, 0.24, stop=0.04), fx("pierced", "hero_chest", 0.0, dy=20, on="HIT")),
    hit(ms(B2) - 420, ms(B2), 0.35, "atk_blood_2", *two("row2", -0.09), shake(12, 0.24, stop=0.04), fx("pierced", "hero_chest", 0.0, dy=20, flip=True, on="HIT")),
    hit(ms(B3) - 500, ms(B3), 0.6, "atk_blood_3", {"dim": [0.34, 0.24, 0.10, 0.2], "t": -0.36}, *two("great", -0.09), shake(22, 0.4, stop=0.06), fx("impaled", "hero_chest", 0.0, dy=10, on="HIT"))]}
F1 = finish.HIT_1; F2 = F1 + finish.G2; F3 = F2 + finish.G3
FINISH = {"id": "atk_half_finish", "name": "Finish It", "intentIcon": "COMBO_3", "phase": 1, "weight": 20, "approach": "none", "hits": [
    hit(ms(F1) - 480, ms(F1), 0.4, "atk_finish_1", *two("door1", -0.46), shake(14, 0.24, stop=0.05), fx("run_through", "hero_chest", 0.0, dy=10, on="HIT")),
    hit(ms(F2) - 460, ms(F2), 0.4, "atk_finish_2", fx("door2", "hero_home", -0.42, stays=True), shake(14, 0.24, stop=0.05), fx("impaled", "hero_chest", 0.0, dy=0, on="HIT")),
    hit(ms(F3) - 520, ms(F3), 0.7, "atk_finish_3", {"dim": [0.40, 0.26, 0.12, 0.24], "t": -0.42}, fx("door3", "hero_home", -0.50, stays=True), shake(24, 0.42, stop=0.06), fx("severed", "hero_chest", 0.0, dy=10, on="HIT"))]}
ALL = [LOOSE, BLOOD, FINISH]
ENTRY = {"id": "enemy_half_given", "name": "Half-Given", "tier": "NORMAL", "rank": "B", "baseStats": {"maxHp": 250, "attack": 38, "defense": 12, "maxBreakGauge": 100}, "phase2ThresholdHpRatio": 0.0, "attacks": ALL}
def layer(n, t, px=HIS, **k): return {"fx": V + n, "anchor": "enemy_ground", "dx": 0, "dy": 0, "t": t, "px": px, **k}      # his entrance, data/karma_fx.json
ENTER = [layer("gate_back", 0.0, behind="enemy"), layer("gate_front", 0.0, between=True), layer("loosed", enter.CUT - 0.05, between=True)]
if __name__ == "__main__":
    p = sys.argv[1] + "/data/enemies.json"; d = json.load(open(p)); L = d["enemies"]; old = next(x for x in L if x["id"] == "enemy_sunpiercer"); e = next((x for x in L if x["id"] == ENTRY["id"]), None)
    if e is None: e = {}; L.append(e)
    e.clear(); e.update(ENTRY); e["attacks"] = ALL or old["attacks"]; json.dump(d, open(p, "w"), ensure_ascii=False, indent=2)
    if ENTER: p = sys.argv[1] + "/data/karma_fx.json"; d = json.load(open(p)); d["layers"]["state_enemy_half_given_enter"] = ENTER; json.dump(d, open(p, "w"), ensure_ascii=False, indent=2)
