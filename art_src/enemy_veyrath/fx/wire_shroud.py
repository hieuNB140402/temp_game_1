"""Puts the smoke effects (reaper.py and the rest) into his attacks: python wire_shroud.py <project> [attack ids]. Only the `fx` lists change (and the picture of the knot he throws): no time, number or name."""
import json
import sys
from pathlib import Path

ROOT, ONLY = Path(sys.argv[1]), sys.argv[2:]
DIR, PX = "res://assets/sprites/vfx/enemy_veyrath/", 4.96
FMT = None


def fx(name, at, t, **k): return {"id": DIR + name, "at": at, "t": t, "px": PX, **({"stays": True} if "on" not in k else {}), **k}
def shake(t, a, s, stop=0.0): return {"shake": [a, s], "t": t, **({"stop": stop} if stop else {}), "stays": True}


SCYTHE = [
    [fx("sh_gust", "base", -0.98), shake(-0.96, 5, 0.12), {"ghosts": 4, "t": -0.86, "stays": True}, fx("sh_wake", "under", -0.8), fx("sh_wake", "under", -0.62), fx("sh_wake", "under", -0.45),
     fx("rp_fall", "base", -0.13), fx("sh_knee", "sole", -0.02), fx("rp_pit_back", "hero_ground", 0.0, behind=True), fx("rp_pit_front", "hero_ground", 0.0), shake(0.02, 14, 0.28, 0.06)],
    [fx("sh_gust", "base", -0.02), fx("rp_rip", "base", -0.085), fx("rp_torn_back", "hero_ground", 0.0, behind=True, on="HIT"), fx("rp_torn_front", "hero_ground", 0.0, on="HIT"), shake(0.0, 12, 0.26, 0.05),
     fx("sh_knee", "sole", 0.5)]]
GLIDE = [fx("sh_gust", "base", -0.98), shake(-0.96, 5, 0.12), {"ghosts": 4, "t": -0.86, "stays": True}, fx("sh_wake", "under", -0.8), fx("sh_wake", "under", -0.62), fx("sh_wake", "under", -0.45)]
REND = [
    [*GLIDE, fx("rc_claw", "base", -0.08), fx("sh_knee", "sole", -0.02), shake(0.0, 8, 0.14, 0.04), fx("rc_wound_back", "hero_chest", 0.0, behind=True, on="HIT"), fx("rc_wound_front", "hero_chest", 0.0, on="HIT")],
    [fx("rc_stab", "base", -0.085), fx("rc_furrow", "hero_ground", -0.09, behind=True), shake(0.0, 11, 0.2, 0.05), fx("rc_soul", "hero_chest", 0.0, behind=True, on="HIT")],
    [fx("rc_slam", "base", -0.14), fx("rc_ribs_back", "hero_ground", 0.0, behind=True), fx("rc_ribs_front", "hero_ground", 0.0), shake(0.0, 17, 0.32, 0.07), fx("sh_gust", "base", 0.14), fx("sh_knee", "sole", 0.5)]]
GALE = [
    [fx("bw_gather", "base", -1.05), fx("sh_gust", "base", -0.17), shake(-0.12, 8, 0.2), fx("bw_wave_back", "hero_ground", -0.16, behind=True), fx("bw_wave_front", "hero_ground", -0.16), shake(0.02, 10, 0.18)],
    [fx("bw_twist_back", "hero_home", -0.42, behind=True), fx("bw_twist_front", "hero_home", -0.42), shake(-0.2, 6, 0.3), shake(0.0, 10, 0.18), fx("bw_haul", "hero_ground", 0.0, on="HIT"), fx("sh_gust", "base", 0.33)],
    [fx("sh_gust", "base", -0.52), {"ghosts": 5, "t": -0.22, "stays": True}, fx("bw_cut", "base", -0.13), fx("bw_fall_back", "hero_ground", 0.0, behind=True), fx("bw_fall_front", "hero_ground", 0.0), shake(0.0, 16, 0.3, 0.07),
     fx("sh_gust", "base", 0.29), fx("sh_knee", "sole", 0.58)]]
SOUL = [
    [fx("se_well", "hero_home", -0.9, behind=True), fx("se_draw", "eye_glow_near", -0.42, speed=1.6), fx("se_rend_back", "hero_ground", 0.0, behind=True, on="HIT"), fx("se_rend_front", "hero_ground", 0.0, on="HIT"), {"shake": [8, 0.16], "t": 0.0, "on": "HIT"}],
    [fx("se_draw", "eye_glow_near", -0.21, speed=3.2), fx("se_rend_back", "hero_ground", 0.0, behind=True, on="HIT"), fx("se_rend_front", "hero_ground", 0.0, on="HIT"), {"shake": [8, 0.16], "t": 0.0, "on": "HIT"}],
    [fx("se_well", "hero_home", -0.6, behind=True), fx("se_draw", "scythe_gem", -0.31, speed=2.4), shake(0.0, 7, 0.14), fx("se_hold_back", "hero_home", 0.0, behind=True, on="HIT"), fx("se_hold_front", "hero_home", 0.0, on="HIT")],
    [shake(0.0, 7, 0.24)]]
def hits(n): return [fx("vf_hit%d_back" % n, "hero_ground", 0.0, behind=True, on="HIT"), fx("vf_hit%d_front" % n, "hero_ground", 0.0, on="HIT")]


FRENZY = [
    [fx("sh_gust", "base", -0.94), shake(-0.92, 5, 0.12), {"ghosts": 4, "t": -0.82, "stays": True}, fx("sh_wake", "under", -0.76), fx("sh_wake", "under", -0.58), fx("sh_wake", "under", -0.41), fx("vf_1", "base", -0.09), *hits(1), shake(0.0, 7, 0.14, 0.03)],
    [fx("vf_2", "base", -0.08), *hits(2), shake(0.0, 8, 0.15, 0.03)],
    [fx("vf_3", "base", -0.08), *hits(3), fx("sh_knee", "base", -0.02), shake(0.0, 9, 0.16, 0.04)],
    [fx("vf_4", "base", -0.06), *hits(4), shake(0.0, 10, 0.18, 0.04)],
    [fx("sh_gust", "base", -0.47), {"ghosts": 4, "t": -0.44, "stays": True}, {"ghosts": 4, "t": -0.07, "stays": True}, fx("vf_5", "base", -0.11), fx("vf_floor_back", "hero_home", 0.0, behind=True), fx("vf_floor_front", "hero_home", 0.0), shake(0.0, 16, 0.3, 0.08),
     fx("vf_coffin_back", "hero_ground", 0.0, behind=True, on="HIT"), fx("vf_coffin_front", "hero_ground", 0.0, on="HIT"), {"shake": [15, 0.26], "t": 0.18, "on": "HIT"}, {"shake": [11, 0.24], "t": 0.52, "on": "HIT"}, fx("sh_gust", "base", 0.31), fx("sh_knee", "sole", 0.6)]]
GRAVE = [
    [fx("sh_gust", "base", -1.06), fx("gy_1", "base", -0.5), shake(-0.4, 6, 0.16), {"mist": "roll", "t": -0.4, "travel": 0.4, "stays": True}, fx("gy_field_back", "hero_home", -0.3, behind=True), fx("gy_field_front", "hero_home", -0.3),
     shake(-0.28, 6, 0.3), fx("gy_rain", "hero_home", -0.36, loop=True, life=4.1), fx("gy_tide_back", "base", -0.4, behind=True, to="hero_ground", travel=0.4, dx=-150, to_dx=40), fx("gy_tide_front", "base", -0.4, to="hero_ground", travel=0.4, dx=-150, to_dx=40),
     fx("gy_choke_back", "hero_ground", 0.0, behind=True, on="HIT"), fx("gy_choke_front", "hero_ground", 0.0, on="HIT"), shake(-0.02, 8, 0.2)],
    [fx("gy_spears_back", "hero_home", -0.54, behind=True), fx("gy_spears_front", "hero_home", -0.54), shake(-0.42, 5, 0.4), shake(0.0, 13, 0.24, 0.05)],
    [fx("gy_3", "base", -0.21), fx("gy_run", "hero_home", -0.45, dx=330, dy=6), fx("gy_run", "hero_home", -0.38, dx=170, dy=6), shake(-0.25, 7, 0.14), shake(-0.18, 8, 0.16), fx("gy_spears_back", "hero_home", -0.54, behind=True), fx("gy_spears_front", "hero_home", -0.54),
     shake(0.0, 14, 0.26, 0.06), fx("gy_risen_back", "hero_ground", 0.0, behind=True, on="HIT"), fx("gy_risen_front", "hero_ground", 0.0, on="HIT"), {"shake": [9, 0.2], "t": 0.2, "on": "HIT"}],
    [fx("sh_knee", "sole", -0.66), fx("gy_4", "base", -0.28), {"phantom": 1, "t": -0.2, "travel": 0.2, "stays": True}, shake(0.0, 11, 0.2, 0.04), fx("gy_reap_back", "hero_ground", 0.0, behind=True, on="HIT"), fx("gy_reap_front", "hero_ground", 0.0, on="HIT")]]
def took(n, at="hero_ground"): return [fx("ne_%s_back" % n, at, 0.0, behind=True, on="HIT"), fx("ne_%s_front" % n, at, 0.0, on="HIT")]


NIGHT = [
    [fx("sh_gust", "base", -0.72), fx("se_draw", "scythe_gem", -0.72, speed=1.2), shake(-0.2, 7, 0.2), fx("ne_burst_back", "hero_home", 0.0, behind=True), fx("ne_burst_front", "hero_home", 0.0), shake(0.0, 14, 0.28, 0.06)],
    [fx("sh_gust", "base", -0.25), {"ghosts": 5, "t": -0.24, "stays": True}, fx("ne_2", "base", -0.08), *took("hit2"), shake(0.0, 9, 0.16, 0.03)],
    [fx("ne_3", "base", -0.06), fx("sh_gust", "base", 0.0), *took("hit3"), shake(0.0, 11, 0.2, 0.05)],
    [{"ghosts": 3, "t": -0.5, "stays": True}, fx("sh_gust", "base", -0.13), fx("ne_quills_back", "hero_home", -0.3, behind=True), fx("ne_quills_front", "hero_home", -0.3), shake(-0.04, 8, 0.26), *took("hit4")],
    [{"ghosts": 4, "t": -0.26, "stays": True}, fx("ne_5", "base", -0.09), fx("rp_torn_back", "hero_ground", 0.0, behind=True, on="HIT"), fx("rp_torn_front", "hero_ground", 0.0, on="HIT"), shake(0.0, 11, 0.2, 0.05)],
    [fx("sh_gust", "base", -0.66), {"ghosts": 4, "t": -0.62, "stays": True}, fx("sh_gust", "base", -0.48), fx("se_draw", "scythe_gem", -0.42, speed=1.6), {"ghosts": 5, "t": -0.07, "stays": True}, fx("ne_6", "base", -0.11), fx("ne_rent_back", "hero_home", -0.03, behind=True), fx("ne_rent_front", "hero_home", -0.03),
     fx("vf_floor_back", "hero_home", 0.0, behind=True), fx("vf_floor_front", "hero_home", 0.0), shake(0.0, 20, 0.4, 0.1), fx("ne_pillar_back", "hero_ground", 0.04, behind=True, on="HIT"), fx("ne_pillar_front", "hero_ground", 0.04, on="HIT"), {"shake": [12, 0.4], "t": 0.2, "on": "HIT"},
     fx("sh_gust", "base", 0.4), fx("sh_knee", "sole", 0.69)]]
ALL = {"atk_veyrath_scythe": SCYTHE, "atk_veyrath_rend": REND, "atk_veyrath_gale": GALE, "atk_veyrath_souleye": SOUL, "atk_veyrath_frenzy": FRENZY, "atk_veyrath_grave": GRAVE, "atk_veyrath_nightfall": NIGHT}

if __name__ == "__main__":
    p = ROOT / "data/enemies.json"; raw = p.read_text(); d = json.loads(raw); e = d["enemies"] if isinstance(d, dict) and "enemies" in d else d
    v = e["enemy_veyrath"] if isinstance(e, dict) else next(x for x in e if x["id"] == "enemy_veyrath")
    for a in v["attacks"]:
        if a["id"] in ALL and (not ONLY or a["id"] in ONLY):
            for h, f in zip(a["hits"], ALL[a["id"]], strict=True): h["fx"] = f; [s.update(id=DIR + "ne_knot") for s in h.get("shots", []) if s["id"].endswith("night_knot")]
    ind = 1 if raw.split("\n")[1].startswith(" ") and not raw.split("\n")[1].startswith("  ") else 2 if raw.split("\n")[1].startswith("  ") else "\t"
    out = json.dumps(d, indent=ind, ensure_ascii=False) + ("\n" if raw.endswith("\n") else ""); same = json.dumps(json.loads(raw), indent=ind, ensure_ascii=False) + ("\n" if raw.endswith("\n") else "") == raw
    print("format kept:", same); p.write_text(out)
