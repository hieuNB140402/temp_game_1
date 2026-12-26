"""The Pyre Eater's attacks, written into <project>/data/enemies.json. Usage: python wire.py <project>"""
import json, sys
V = "res://assets/sprites/vfx/enemy_pyre_eater/"; HERO = 4.96; HIS = 3.1
def fx(n, at, t, px=HERO, **k): return {"id": V + n, "at": at, "t": t, "px": px, **k}
def shake(a, s, t=0.0, **k): return {"shake": [a, s], "t": t, **k}
def flare(at, t, size, col="ffb050"): return {"flare": col, "at": at, "t": t, "size": size}
def hit(cue, at, dmg, clip, *f, **k): return {"telegraphCueMs": cue, "impactTimeMs": at, "damageMultiplier": dmg, "canParry": True, "canDodge": True, "statusEffect": None, "clip": clip, **k, "fx": list(f)}
REACH = 146
LEAP = {"id": "atk_pyre_leap", "name": "Falling Pyre", "intentIcon": "COMBO_2", "phase": 1, "weight": 20, "reach": REACH, "hits": [
    hit(850, 1400, 1.0, "atk_leap_1", shake(3, 0.16, -1.36), fx("kick", "base", -1.17), shake(9, 0.16, -1.17), fx("leap_up", "base", -1.12, HIS), fx("doom", "hero_home", -1.0, behind=True, dy=2),
        fx("leap_fall", "hero_home", -0.32, HIS, dx=REACH, stays=True), fx("crash_back", "hero_home", 0.0, dx=18, dy=4, behind=True, stays=True), fx("crash_front", "hero_home", 0.0, dx=18, dy=4, stays=True), shake(24, 0.42, stop=0.07), approach="march", early=True, march=[[-1.05, 0.0], [-0.5, 1.0]]),
    hit(2050, 2500, 0.8, "atk_leap_2", fx("seams", "hero_home", -0.58, dx=18, dy=4, behind=True), shake(5, 0.5, -0.45), fx("pyres_back", "hero_home", -0.04, dx=18, dy=4, behind=True, stays=True), fx("pyres_front", "hero_home", -0.04, dx=18, dy=4, stays=True), shake(16, 0.4), fx("scorch", "hero_chest", 0.0, on="HIT"), approach="none")]}
B = "atk_breath_%d"
def fire(k, t): return [fx("stream_%d" % k, "base", t, behind=True, stays=True), fx("root_%d" % k, "base", t, stays=True), fx("part_%d" % k, "base", 0.0, stays=True)]
BREATH = {"id": "atk_pyre_breath", "name": "Open Mouth", "intentIcon": "COMBO_3", "phase": 1, "weight": 20, "approach": "none", "hits": [
    hit(560, 1080, 0.6, B % 1, fx("draw_in", "base", -0.94), *fire(1, -0.24), shake(6, 0.42, -0.14), fx("scorch", "hero_chest", 0.0, dy=70, on="HIT")),
    hit(1340, 1830, 0.6, B % 2, *fire(2, -0.5), shake(6, 0.5, -0.4), fx("scorch", "hero_chest", 0.0, on="HIT")),
    hit(2630, 3190, 1.0, B % 3, shake(3, 0.4, -0.72), fx("choke", "base", -0.84), {"dim": [0.45, 0.2, 0.14, 0.1], "t": -0.42}, *fire(3, -0.08), shake(24, 0.5, -0.02, stop=0.06), fx("scorch", "hero_chest", 0.0, on="HIT"))]}
K = "atk_rake_%d"
RAKE = {"id": "atk_pyre_rake", "name": "Rake the Coals", "intentIcon": "COMBO_2", "phase": 1, "weight": 20, "reach": REACH, "hits": [
    hit(420, 900, 0.8, K % 1, fx("dig", "base", -0.69, dx=-136, dy=2), shake(7, 0.14, -0.69), fx("furrow", "hero_home", -0.46, dy=6, behind=True, stays=True), fx("spray", "hero_home", -0.46, dy=6, stays=True), shake(4, 0.3, -0.42),
        fx("rip_back", "hero_home", -0.1, dy=4, behind=True, stays=True), fx("rip_front", "hero_home", -0.1, dy=4, stays=True), fx("embers", "hero_home", 0.0, dy=4, stays=True), shake(13, 0.24), fx("gash", "hero_chest", 0.0, dy=20, on="HIT"), approach="march", early=True, march=[[-0.46, 0.0], [-0.16, 1.0]]),
    hit(1130, 1620, 1.0, K % 2, fx("smite_back", "hero_home", -0.1, dy=4, behind=True, stays=True), fx("smite_front", "hero_home", -0.1, dy=4, stays=True), shake(20, 0.36, stop=0.06), fx("gash", "hero_chest", 0.0, dy=30, flip=True, on="HIT"), approach="none")]}
ALL = [LEAP, BREATH, RAKE]
ENTRY = {"id": "enemy_pyre_eater", "name": "Pyre Eater", "tier": "NORMAL", "rank": "B", "baseStats": {"maxHp": 250, "attack": 36, "defense": 12, "maxBreakGauge": 120}, "phase2ThresholdHpRatio": 0.0, "attacks": ALL}


def layer(n, t, **k): return {"fx": V + n, "anchor": "enemy_ground", "dx": 0, "dy": 0, "t": t, "px": 4.963, **k}      # his entrance, data/karma_fx.json
ENTER = [layer("fall_back", 0.0, behind="enemy"), layer("fall_front", 0.0, between=True), {**layer("crash_back", 0.3, behind="enemy"), "dx": -16, "dy": 4}, {**layer("crash_front", 0.3, between=True), "dx": -16, "dy": 4}, layer("left", 0.3, between=True), layer("drink", 0.58)]
if __name__ == "__main__":
    p = sys.argv[1] + "/data/enemies.json"; d = json.load(open(p)); e = next(x for x in d["enemies"] if x["id"] == "enemy_pyre_eater"); e["attacks"] = ALL; json.dump(d, open(p, "w"), ensure_ascii=False, indent=2)
