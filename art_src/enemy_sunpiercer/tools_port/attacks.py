"""OLD since Task 20.183 (the effect rows are wire_fx.py's now; the numbers still hold). The Sunpiercer's attacks for data/enemies.json (wire.py). t: s from the impact; the clips are in rig/tools/archer_attacks.py, the sheets in fx/."""
V = "res://assets/sprites/vfx/enemy_sunpiercer/"; PX = 4.96


def sheet(n: str, at: str, t: float, **k) -> dict: return {"id": V + n, "at": at, "t": t, "px": PX, **k}


def arrow(t: float, at: str = "muzzle") -> dict: return sheet("arrow_fly", at, t, to="hero_chest", travel=-t, aim=True, loop=True, life=-t, until="defence")   # loop + life: it is gone the moment it arrives


EVENT = {k: [{"event": k, "t": 0.0, "on": on}] for k, on in (("arrow_burst", "HIT"), ("arrow_stone", "DODGE"), ("sun_burst", "HIT"))}   # their sounds, the moment the blow is settled (tools/audio/sunpiercer_cues.json)


def past(on: str = "DODGE") -> dict: return sheet("arrow_past", "hero_home", 0.0, dy=-196, to="hero_home", to_dx=-760, to_dy=-116, travel=0.26, aim=True, loop=True, life=0.26, on=on)


UP, FALL, SLOPE = (0.62, 0.90, 1.24), (1700, 2150, 2750), (0, 760)   # archer_attacks.SKY_UP; the blows; an arrow comes straight down on him from this far above (the owner: vertical)


def falling(k: int, cue: int) -> dict:
    """One of the three arrows that come down: it left the bow long before (0.05 s: where the clip starts)."""
    rot = -90.0; up = sheet("arrow_past", "muzzle", 0.05 + UP[k] - FALL[k] / 1000.0, to="muzzle", to_dx=-640, to_dy=-711, travel=0.27, aim=True, loop=True, life=0.27)
    fx = [up, {"flare": "ffd27a", "at": "hero_home", "dx": SLOPE[0] * 0.9, "dy": -190 - SLOPE[1] * 0.9, "t": -0.38, "size": 90}, sheet("arrow_past", "hero_home", -0.2, dx=SLOPE[0], dy=-190 - SLOPE[1], to="hero_home", to_dy=-190, travel=0.2, aim=True, loop=True, life=0.2, until="defence"),
          sheet("arrow_bite", "hero_home", 0.0, dy=-190, rot=rot, until="defence"), sheet("arrow_hit", "hero_home", 0.0, dy=-190, rot=rot, on="HIT"), {"shake": [6, 0.14], "on": "HIT"}, *EVENT["arrow_burst"], sheet("arrow_break", "hero_home", 0.0, dx=0, dy=-262, on="PARRY"), sheet("sky_stuck", "hero_home", 0.0, behind=True, on="DODGE"), {"shake": [4, 0.1], "on": "DODGE"}, *EVENT["arrow_stone"]]
    return {"telegraphCueMs": cue, "impactTimeMs": FALL[k], "damageMultiplier": 0.3, "canParry": True, "canDodge": True, "statusEffect": None, "fx": fx, **({"clip": "atk_ssky_1"} if k == 0 else {})}


ATTACKS = [{"id": "atk_sunpiercer_shot", "name": "Emberstring Shot", "intentIcon": "SNIPE", "phase": 1, "weight": 20, "approach": "none", "hits": [
    {"telegraphCueMs": 450, "impactTimeMs": 1200, "damageMultiplier": 1.0, "canParry": True, "canDodge": True, "statusEffect": None, "clip": "atk_sshot", "fx": [
        {"flare": "ffd27a", "at": "muzzle", "t": -0.34, "size": 70}, arrow(-0.22), sheet("arrow_bite", "hero_home", 0.0, dy=-190, until="defence"), sheet("arrow_hit", "hero_home", 0.0, dy=-190, on="HIT"), sheet("arrow_break", "hero_home", 0.0, dx=66, dy=-200, on="PARRY"), past(), {"shake": [9, 0.18], "on": "HIT"}, *EVENT["arrow_burst"]]}]},
    {"id": "atk_sunpiercer_homing", "name": "Homing Shaft", "intentIcon": "COMBO_2", "phase": 1, "weight": 20, "approach": "none", "hits": [
        {"telegraphCueMs": 450, "impactTimeMs": 1200, "damageMultiplier": 0.5, "canParry": True, "canDodge": True, "statusEffect": None, "clip": "atk_shome_1", "fx": [
            {"flare": "ffd27a", "at": "muzzle", "t": -0.36, "size": 70}, sheet("home_thread", "hero_home", -0.22, behind=True, until="stagger", stays=True), arrow(-0.22),
            sheet("arrow_bite", "hero_home", 0.0, dy=-190, until="defence"), sheet("arrow_hit", "hero_home", 0.0, dy=-190, on="HIT"), {"shake": [6, 0.14], "on": "HIT"}, *EVENT["arrow_burst"], past(on="HIT"), sheet("arrow_break", "hero_home", 0.0, dx=66, dy=-200, on="PARRY"),
            sheet("arrow_past", "hero_home", 0.0, dy=-230, to="hero_home", to_dx=-620, to_dy=-640, travel=0.3, aim=True, loop=True, life=0.3, on="PARRY"), past()]},
        {"telegraphCueMs": 1680, "impactTimeMs": 2150, "damageMultiplier": 0.7, "canParry": False, "canDodge": True, "statusEffect": None, "clip": "atk_shome_2", "graveDodge": "over", "fx": [
            {"flare": "ffd27a", "at": "hero_home", "dx": -214, "dy": -190, "t": -0.36, "size": 120}, sheet("arrow_past", "hero_home", -0.2, dx=-420, dy=-190, to="hero_home", to_dy=-190, travel=0.2, aim=True, loop=True, life=0.2, until="defence"),
            sheet("arrow_bite", "hero_home", 0.0, dy=-190, flip=True, until="defence"), sheet("arrow_hit", "hero_home", 0.0, dy=-190, flip=True, on="HIT"), {"shake": [10, 0.2], "on": "HIT"}, *EVENT["arrow_burst"],
            *[sheet("arrow_past", "hero_home", 0.0, dy=-190, to="ring_d", travel=s, aim=True, loop=True, life=s, on=o) for o, s in (("HIT", 0.11), ("DODGE", 0.27))]]}]},
    {"id": "atk_sunpiercer_sky", "name": "Shoot Down the Sun", "intentIcon": "COMBO_3", "phase": 1, "weight": 20, "approach": "none", "hits": [falling(0, 1250), falling(1, 1700), falling(2, 2300),
        {"telegraphCueMs": 3430, "impactTimeMs": 3900, "damageMultiplier": 1.0, "canParry": False, "canDodge": True, "statusEffect": None, "clip": "atk_ssky_2", "graveDodge": "over", "fx": [
            {"dim": [0.66, 0.4, 0.75, 0.6], "t": -1.0}, {"flare": "ffd27a", "at": "muzzle", "t": -0.3, "size": 130},
            sheet("sun_fly", "muzzle", -0.19, to="hero_chest", travel=0.19, aim=True, loop=True, life=0.19, until="defence"), sheet("sun_bite", "hero_home", 0.0, dy=-190, until="defence"), sheet("sun_hit", "hero_home", 0.0, dy=-190, on="HIT"), {"shake": [15, 0.3], "on": "HIT"}, *EVENT["sun_burst"],
            sheet("sun_past", "hero_home", 0.0, dy=-190, to="hero_home", to_dx=-800, to_dy=-176, travel=0.26, aim=True, loop=True, life=0.26, on="DODGE")]}]}]
