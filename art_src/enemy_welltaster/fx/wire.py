"""Writes the Welltaster into a project's data/enemies.json: python -I wire.py <project>. His attacks as data, timed from their clips. The effect rows here are the first ones (2026-12-26): run tools_port/wire_fx.py <project> sip rope well after it."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
import wt_attacks as wa  # noqa: E402

V = "res://assets/sprites/vfx/enemy_welltaster/"
ROW = {"id": "enemy_welltaster", "name": "Welltaster", "tier": "NORMAL", "rank": "B", "baseStats": {"maxHp": 250, "attack": 36, "defense": 12, "maxBreakGauge": 120}, "phase2ThresholdHpRatio": 0.0}


def fx(n: str, at: str, t: float, **k) -> dict: return {"id": V + n, "at": at, "t": t, "px": 4.96, **k}
def own(n: str, t: float, **k) -> dict: return {"id": V + n, "at": "base", "t": t, "px": 3.31, "stays": True, "until": "stagger", **k}      # a part of him, drawn: it goes only with a Break
def shake(px: float, s: float, t: float, **k) -> dict: return {"shake": [px, s], "t": t, **k}
def hit(clip: str, at: int, cue: int, dmg: float, f: list, **k) -> dict: return {"telegraphCueMs": cue, "impactTimeMs": at, "damageMultiplier": dmg, "canParry": True, "canDodge": True, "statusEffect": None, "clip": clip, "fx": f, **k}


AT_2 = round(wa.START_2 * 1000) + 10
AT_1 = round(wa.START_1 * 1000) + 10
GALE = [fx("well_wind", "chest", -wa.FLY_3, to="hero_chest", travel=wa.FLY_3, aim=True, loop=True, life=wa.FLY_3, until="defence"), fx("well_struck", "hero_chest", 0.0, on="HIT"), shake(8, 0.15, 0.0, on="HIT"),
        fx("well_wind", "hero_home", 0.0, dy=-190, to="hero_home", to_dx=-330, to_dy=-150, travel=0.18, loop=True, life=0.18, on="DODGE", behind=True), fx("well_struck", "hero_chest", 0.0, on="PARRY", behind=True)]
AT_3 = round(wa.START_3 * 1000) + 10
GAP_3, GAP_4 = round((wa.JOIN_3 + wa.LEAD_3) * 1000), round((wa.JOIN_3 + wa.LEAD_4) * 1000)
ATTACKS: list = [
    {"id": "atk_welltaster_sip", "name": "A Sip", "intentIcon": "COMBO_2", "phase": 1, "weight": 20, "reach": wa.REACH_1, "hits": [
        hit("atk_sip_1", AT_1, 760, 0.7, [{"flare": "8aec54", "at": "palm", "t": -0.98, "size": 90}, dict(fx("gust", "base", wa.GO_1), px=3.31), dict(fx("gust", "base", 0.0, stays=True), px=3.31), fx("sip_skim", "hero_home", -0.42), fx("sip_rise", "hero_home", -0.1, stays=True), fx("sip_hit", "hero_chest", 0.0, on="HIT"), shake(9, 0.16, 0.0, on="HIT")],
            approach="march", early=True, march=wa.WAY_1),
        hit("atk_sip_2", AT_1 + round((wa.JOIN_1 + wa.LEAD_1) * 1000), AT_1 + 420, 0.9, [fx("sip_draw", "palm", -0.36), fx("sip_back", "hero_home", -0.02, behind=True, stays=True), fx("sip_front", "hero_home", -0.02, stays=True), shake(14, 0.24, 0.0, stays=True)], approach="none")]},
    {"id": "atk_welltaster_rope", "name": "The Well Rope", "intentIcon": "COMBO_2", "phase": 1, "weight": 20, "approach": "none", "hits": [
        hit("atk_rope_1", AT_2, 820, 0.7, [own("rope_1", wa.OUT_2, behind=True), own("rope_1_front", wa.OUT_2, behind="enemy"), {"flare": "8aec54", "at": "tail_tip", "t": wa.OUT_2 - 0.1, "size": 80}, shake(4, 0.3, -0.5), fx("rope_hook", "hero_ground", 0.0, on="HIT"), shake(9, 0.16, 0.0, on="HIT")], push=-40),
        hit("atk_rope_2", AT_2 + round((wa.JOIN_2 + wa.LEAD_2) * 1000), AT_2 + 420, 0.9, [own("rope_2", -wa.LEAD_2, behind="enemy"), fx("rope_slam_back", "hero_home", 0.02, behind=True, stays=True), fx("rope_slam", "hero_home", 0.02, stays=True), shake(14, 0.24, 0.02, stays=True)])]},
    {"id": "atk_welltaster_well", "name": "The Bottom of the Well", "intentIcon": "COMBO_3", "phase": 1, "weight": 20, "approach": "none", "hits": [
        hit("atk_well_1", AT_3, 860, 0.55, [dict(fx("gust", "base", -1.0), px=3.31), *GALE]),
        hit("atk_well_2", AT_3 + GAP_3, AT_3 + 260, 0.55, GALE),
        hit("atk_well_3", AT_3 + GAP_3 + GAP_4, AT_3 + GAP_3 + 560, 1.0, [dict(fx("spill", "palm", -0.84, stays=True), px=3.31), fx("well_back", "hero_home", wa.OPEN_3, behind=True, stays=True), fx("well_front", "hero_home", wa.OPEN_3, stays=True), fx("well_over", "hero_home", 0.0, on="HIT"), shake(5, 0.35, wa.OPEN_3 + 0.12), shake(4, 0.3, -0.35), shake(17, 0.3, 0.0, stays=True)])]},
]


HOME = lambda n, **k: dict({"fx": "res://assets/sprites/vfx/enemy_welltaster/" + n, "anchor": "enemy_ground", "dx": 0, "dy": 0, "t": 0.0, "px": 4.963}, **k)
ENTER = [HOME("home_back", behind="enemy"), HOME("home_front", between=True)]


ENTRY = dict(ROW, attacks=ATTACKS)


def main() -> None:
    f = Path(sys.argv[1]) / "data/karma_fx.json"; L = [x for x in f.read_text().split("\n") if '"state_enemy_welltaster_enter"' not in x]; i = next(k for k, x in enumerate(L) if '"state_enemy_gravelayer_enter"' in x)
    L.insert(i, L[i][: len(L[i]) - len(L[i].lstrip())] + '"state_enemy_welltaster_enter": ' + json.dumps(ENTER) + ","); f.write_text("\n".join(L)); json.loads(f.read_text())
    f = Path(sys.argv[1]) / "data/enemies.json"; d = json.loads(f.read_text()); e = d["enemies"]; e[:] = [x for x in e if x["id"] != ROW["id"]]
    i = next(k for k, x in enumerate(e) if x["id"] == "enemy_azkarn"); e.insert(i, dict(ROW, attacks=ATTACKS)); f.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__": main()
