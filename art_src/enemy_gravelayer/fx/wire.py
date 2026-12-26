"""Writes the Gravelayer into <project>/data/enemies.json: his numbers and his attacks (times, ways and effects come from the clips). The effect rows below are the first ones (2026-12-26): run tools_port/wire_fx.py <project> rest tamp stone after it.
Usage: python -I wire.py <project> <rig.json>"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
import gl_attacks as ga  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import headstone  # noqa: E402
from rigpath import RigPath  # noqa: E402

X, Y, _ = headstone.middle(RigPath(sys.argv[2]), ga.FREE_3)          # where the headstone leaves his hands (art px off his ground point)

V = "res://assets/sprites/vfx/enemy_gravelayer/"
STATS = {"maxHp": 250, "attack": 36, "defense": 12, "maxBreakGauge": 90}


def fx(n: str, at: str, t: float, **k) -> dict: return {"id": V + n, "at": at, "t": t, "px": 4.96, **k}
def shake(px: float, s: float, t: float, **k) -> dict: return {"shake": [px, s], "t": t, **k}


def hit(clip: str, at: int, cue: int, dmg: float, f: list, **k) -> dict: return {"telegraphCueMs": cue, "impactTimeMs": at, "damageMultiplier": dmg, "canParry": True, "canDodge": True, "statusEffect": None, "clip": clip, "fx": f, **k}


ATTACKS = [
    {"id": "atk_gravelayer_rest", "name": "Lay to Rest", "intentIcon": "HEAVY", "phase": 1, "weight": 20, "reach": ga.REACH_1, "hits": [hit("atk_rest_1", 1620, 900, 1.2, [
        fx("fist_dust", "base", ga.UP_1), fx("land", "base", ga.DOWN_1), shake(12, 0.2, ga.DOWN_1), {"flare": "9beefc", "at": "fist_far", "t": -0.4, "size": 90}, fx("rest_fall", "base", -0.16),
        fx("rest_back", "hero_home", 0.045, behind=True, stays=True), fx("rest_front", "hero_home", 0.045, stays=True), shake(17, 0.28, 0.045, stays=True), fx("rest_hit", "hero_chest", 0.0, on="HIT"), shake(6, 0.12, 0.48, stays=True)],
        approach="march", early=True, march=ga.WAY_1)]},
    {"id": "atk_gravelayer_tamp", "name": "Tamp the Earth", "intentIcon": "COMBO_2", "phase": 1, "weight": 20, "reach": ga.REACH_2, "hits": [
        hit("atk_tamp_1", 1440, 700, 0.55, [fx("fist_dust", "base", ga.UP_2), fx("land", "base", ga.DOWN_2), shake(8, 0.15, ga.DOWN_2), {"flare": "9beefc", "at": "fist_near", "t": -0.34, "size": 80}, fx("tamp_fall_1", "base", -0.14),
            fx("tamp_1_back", "hero_home", 0.03, behind=True, stays=True), fx("tamp_1_front", "hero_home", 0.03, stays=True), shake(10, 0.18, 0.03, stays=True), fx("tamp_hit", "hero_chest", 0.0, on="HIT")], approach="march", early=True, march=ga.WAY_2),
        hit("atk_tamp_2", 1440 + int((ga.JOIN_2 + ga.LEAD_2) * 1000), 1780, 0.7, [{"flare": "9beefc", "at": "fist_far", "t": -0.21, "size": 95}, fx("tamp_fall_2", "base", -0.14),
            fx("tamp_2_back", "hero_home", 0.03, behind=True, stays=True), fx("tamp_2_front", "hero_home", 0.03, stays=True), shake(19, 0.3, 0.03, stays=True), fx("tamp_hit", "hero_chest", 0.0, on="HIT"), shake(6, 0.12, 0.48, stays=True)], approach="none")]},
    {"id": "atk_gravelayer_stone", "name": "Headstone", "intentIcon": "SNIPE", "phase": 1, "weight": 20, "approach": "none", "hits": [hit("atk_stone_1", 1770, 900, 1.1, [
        fx("stone_hole_back", "base", ga.OUT_3, behind="enemy"), fx("stone_held", "base", ga.OUT_3), fx("stone_hole_front", "base", ga.OUT_3), shake(8, 0.15, ga.OUT_3), shake(5, 0.12, -1.06), {"flare": "9beefc", "at": "head_top", "dy": -90, "t": -0.62, "size": 90},
        fx("stone_fly", "base", ga.FREE_3, dx=round(X * 4.96, 1), dy=round(Y * 4.96, 1), to="hero_chest", travel=headstone.FLY, arc=46, loop=True, life=headstone.FLY, until="defence"),
        fx("stone_bite", "hero_chest", 0.0, until="defence"), fx("stone_burst", "hero_chest", 0.0, on="HIT"), {"event": "stone_break", "t": 0.0, "on": "HIT"}, {"event": "stone_split", "t": 0.0, "on": "PARRY"}, {"event": "stone_past_by", "t": 0.0, "on": "DODGE"}, shake(15, 0.25, 0.0, on="HIT"), fx("stone_cut", "hero_chest", 0.0, on="PARRY"), fx("stone_past", "hero_home", 0.0, on="DODGE", dy=-190), shake(9, 0.18, 0.13, on="DODGE")])]},
]


ENTER = [{"fx": V + "cairn_stone", "anchor": "enemy_ground", "dx": 0, "dy": 0, "t": 0.0, "px": 4.963, "behind": "enemy"}, {"fx": V + "cairn_dust", "anchor": "enemy_ground", "dx": 0, "dy": 0, "t": 0.0, "px": 4.963, "between": True}]


ENTRY = {"id": "enemy_gravelayer", "name": "Gravelayer", "tier": "NORMAL", "rank": "B", "baseStats": STATS, "phase2ThresholdHpRatio": 0.0, "attacks": ATTACKS}


def main() -> None:
    f = Path(sys.argv[1]) / "data/karma_fx.json"; t = f.read_text(); k = json.loads(t); k["layers"]["state_enemy_gravelayer_enter"] = ENTER; f.write_text(json.dumps(k, ensure_ascii=False, indent=1) + "\n")
    p = Path(sys.argv[1]) / "data/enemies.json"; s = p.read_text(); d = json.loads(s); L = d["enemies"] if isinstance(d, dict) else d
    e = ENTRY
    ix = [i for i, q in enumerate(L) if q["id"] == e["id"]]
    if ix: L[ix[0]] = e
    else: L.append(e)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n"); print("wired", len(ATTACKS), "attacks")


if __name__ == "__main__": main()
