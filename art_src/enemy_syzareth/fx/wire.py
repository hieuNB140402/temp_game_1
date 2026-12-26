"""Syzareth's attacks as the game reads them: python wire.py <enemies.json> [indent]   (also prints which clips they need). His clips: rig/tools/syzareth_<move>.py, his sheets: fx/<move>.py."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'rig/tools'))
import syzareth_hunt as hu
import syzareth_through as tr
import syzareth_devour as dv
import syzareth_closing as cg
import syzareth_hands as hd
import syzareth_halves as hv
import syzareth_eclipse as ec
V = "res://assets/sprites/vfx/enemy_syzareth/"
fx = lambda n, at, t, **k: dict({"id": V + n, "at": at, "t": t, "px": 3.31}, **k)
both = lambda n, at, t, **k: [fx(n + "_back", at, t, behind=True, **k), fx(n + "_front", at, t, **k)]
shake = lambda a, b, t, **k: dict({"shake": [a, b], "t": t, "stays": True}, **k)
S = {"stays": True}
def hit(cue, imp, mult, clip, fxs, parry=True, dodge=True, **k):
    return dict({"telegraphCueMs": cue, "impactTimeMs": imp, "damageMultiplier": mult, "canParry": parry, "canDodge": dodge, "statusEffect": None, "clip": clip}, **k, fx=fxs)
P = {"px": 4.96}        # the hero's pixel
SP = dict(S, **P)
bend = lambda n, at, t, **k: fx(n + "_bend", at, t, behind="field", **dict(P, **k))       # a sheet that pulls the arena's own picture (fx/bend.py), under both fighters
HUNT = {"id": "atk_syzareth_hunt", "name": "Hunting Shadow", "intentIcon": "COMBO_2", "phase": 1, "maxPhase": 1, "weight": 30, "hits": [
    hit(900, 1500, 0.55, "atk_hunt_1", [{"dim": [0.42, 0.5, 2.6, 0.5], "t": -1.6}, bend("hs_walk", "hero_home", -1.45, until="defence"), fx("hs_walk", "hero_home", -1.45, until="defence", **P), shake(4, 0.12, -1.2), shake(4, 0.12, -0.92), shake(9, 0.22, -0.5), shake(26, 0.34, 0.0),
        *[r for o in ("HIT", "DODGE") for r in (bend("hs_fold", "hero_home", 0.0, on=o, **S), fx("hs_fold", "hero_home", 0.0, on=o, **SP))], bend("hs_cut", "hero_home", 0.0, on="PARRY", **S), fx("hs_cut", "hero_home", 0.0, on="PARRY", **SP),
        bend("hs_hit1", "hero_chest", 0.0, on="HIT"), fx("hs_blind1", "hero_home", 0.0, on="HIT", behind="field", **P), fx("hs_hit1", "hero_chest", 0.0, on="HIT", **P)], approach="none"),
    hit(1900, 2650, 0.7, "atk_hunt_2", [shake(7, 0.16, -0.56), bend("hs_well", "hero_home", -0.79, dx=hu.R2, **S), fx("hs_well", "hero_home", -0.79, dx=hu.R2, behind="enemy", **SP), fx("hs_well_lip", "hero_home", -0.79, dx=hu.R2, **SP), shake(16, 0.26, -0.43),
        bend("hs_rip", "base", -0.10, **S), fx("hs_rip", "base", -0.10, **SP), fx("hs_world2", "hero_home", 0.0, behind="field", **SP), fx("hs_floor_back", "hero_home", 0.0, behind=True, **SP), fx("hs_floor_front", "hero_home", 0.0, **SP), shake(40, 0.55, 0.0, stop=0.06),
        fx("hs_hit2", "hero_chest", 0.0, on="HIT", **P)], approach="path", path=hu.PATH2)]}
F = {"forms": True}     # a second set of the sheet for the twin form
PF, SF = dict(P, **F), dict(SP, **F)
PF, SF = dict(PF, px=2.48), dict(SF, px=2.48)      # his tail: half the hero's pixel, nearer to his own
TF, TS = dict(P, **F), dict(SP, **F)
AWAY = {"until": "stagger"}
swing = lambda n: [fx("tt_lash_%d" % n, "hero_home", -0.34, until="defence", **PF), *[fx("tt_lash_%d_out" % n, "hero_home", 0.0, on=o, **SF) for o in ("HIT", "DODGE")], fx("tt_lash_%d_off" % n, "hero_home", 0.0, on="PARRY", **SF), shake(9, 0.16, -0.34), shake(20, 0.28, 0.0), bend("tt_hit_%d" % n, "hero_chest", 0.0, on="HIT"), fx("tt_hit_%d" % n, "hero_chest", 0.0, on="HIT", **TF)]
THROUGH = {"id": "atk_syzareth_through", "name": "Tail Through the Dark", "intentIcon": "COMBO_3", "phase": 1, "weight": 24, "approach": "none", "hits": [
    hit(650, 1350, 0.4, "atk_through_1", [{"dim": [0.42, 0.4, 3.1, 0.5], "t": -1.45}, bend("tt_home", "base", tr.OUT, dx=33 * 4.96, **S, **AWAY), fx("tt_home", "base", tr.OUT, behind="enemy", **SF, **AWAY), shake(20, 0.3, -0.90), bend("tt_under", "hero_home", -0.62, **AWAY), fx("tt_under", "hero_home", -0.62, behind=True, **TS, **AWAY), *swing(1)]),
    hit(1620, 1970, 0.45, "atk_through_2", swing(2)),
    hit(2350, 3050, 0.7, "atk_through_3", [bend("tt_spear", "hero_home", -0.86, **S, **AWAY), *[fx("tt_spear_back", "hero_home", -0.86, behind=True, **SF, **AWAY), fx("tt_spear_front", "hero_home", -0.86, **SF, **AWAY)], shake(5, 0.7, -0.75), fx("tt_world", "hero_home", 0.0, behind="field", **TS), shake(40, 0.55, 0.0, stop=0.06), fx("tt_hit_3", "hero_chest", 0.0, on="HIT", **TF)], parry=False)]}
over = lambda n, t, **k: fx(n + "_bend", "hero_home", t, behind="over", **dict(P, **k))      # bends the fighters too
grip = lambda n: [fx("dl_tongue_%d" % n, "hero_home", -0.36, until="defence", **TF), *[fx("dl_tongue_%d_out" % n, "hero_home", 0.0, on=o, **TS) for o in ("HIT", "DODGE")], fx("dl_tongue_%d_off" % n, "hero_home", 0.0, on="PARRY", **TS), over("dl_theft_%d" % n, 0.0, on="HIT"), shake(20 + 4 * n, 0.3, 0.0)]
DEVOUR = {"id": "atk_syzareth_devour", "name": "Devour the Light", "intentIcon": "COMBO_3", "phase": 1, "weight": 22, "approach": "none", "hits": [
    hit(760, 1500, 0.4, "atk_devour_1", [fx("dl_maw", "base", -1.0, until="stagger", **dict(TS, px=2.48)), bend("dl_pull", "hero_home", -1.0, **S, **AWAY), shake(16, 0.26, -0.93), {"dim": [0.35, 0.5, 0.9, 0.25], "t": -0.9, "stays": True}, *grip(1)]),
    hit(1740, 2080, 0.4, "atk_devour_2", [{"dim": [0.55, 0.3, 1.0, 0.12], "t": -0.4, "stays": True}, *grip(2)]),
    hit(2650, 3430, 0.75, "atk_devour_3", [shake(10, 0.14, -0.80), {"dim": [0.94, 0.12, 0.62, 0.05], "t": -0.78, "stays": True}, shake(4, 0.5, -0.56), fx("dl_roar", "hero_home", -0.10, behind="field", **TS), fx("dl_roar_front", "hero_home", -0.10, **TS), shake(40, 0.7, -0.02, stop=0.05), over("dl_blown", 0.0, on="HIT")], parry=False)]}
hang = lambda n, t, m, **k: fx("cn_wing_%s" % m, "wing_%s_root" % "lllr"[n - 1], t, behind=True, tie=True, turn=n, **k)
press = lambda n: over("cn_press_%d" % n, 0.0, on="HIT")
wall = lambda n, t: [hang(n, t, n, until="defence", **P), *[hang(n, 0.0, "%d_out" % n, on=o, **SP) for o in ("HIT", "DODGE")], hang(n, 0.0, "%d_off" % n, on="PARRY", **SP), bend("cn_fold_%d" % n, "hero_home", -0.14, **S), fx("cn_stroke_%d" % n, "hero_home", -0.075, **SP), shake(9, 0.14, -0.10), shake(26, 0.32, 0.0), press(n)]
CLOSING = {"id": "atk_syzareth_closing", "name": "The Closing Night", "intentIcon": "COMBO_4", "phase": 1, "maxPhase": 1, "weight": 20, "approach": "none", "hits": [
    hit(760, 1450, 0.35, "atk_closing_1", [{"dim": [0.42, 0.6, 1.9, 0.3], "t": -1.1, "stays": True}, *wall(1, cg.GROW)]),
    hit(1680, 2050, 0.35, "atk_closing_2", wall(2, -0.37)),
    hit(2380, 2850, 0.45, "atk_closing_3", [hang(4, -0.54, 4, **SP), hang(3, -0.54, 3, **SP), {"dim": [1.0, 0.40, 2.06, 0.04], "t": 0.0, "stays": True}, fx("cn_shut", "hero_home", -0.14, behind="field", **SP), fx("cn_stroke_3", "hero_home", -0.075, **SP), shake(34, 0.5, 0.0, stop=0.05), press(3)]),
    hit(3900, 4750, 0.8, "atk_closing_4", [fx("cn_rings", "hero_home", -1.28, behind=True, **SP), shake(5, 0.25, -0.26), fx("cn_jaws", "hero_home", -0.26, until="defence", **P), *[fx("cn_bite", "hero_home", 0.0, on=o, **SP) for o in ("HIT", "DODGE")], fx("cn_open", "hero_home", 0.0, behind="field", **SP), shake(40, 0.55, 0.0, stop=0.06), shake(16, 0.3, 0.66), press(4)], parry=False)]}
big = lambda w, name, t, turn, **k: fx(name, "hero_home", t, slot=w, turn=turn, **k)
crush = lambda n: over("th_press_%d" % n, 0.0, on="HIT")
palm = lambda n, t: [big("gold", "th_gold_%d" % n, t, n, **SP), *[big("gold", "th_gold_%d_out" % n, 0.0, n, on=o, **SP) for o in ("HIT", "DODGE")], big("gold", "th_gold_%d_off" % n, 0.0, n, on="PARRY", **SP), fx("th_sink_%d" % n, "hero_home", -0.10, behind="field", **SP), fx("th_quake_%d" % n, "hero_home", 0.0, behind=True, **SP), crush(n)]
nails = lambda n, t: [big("silver", "th_silver_%d" % n, t, n, **SP), fx("th_rake_%d" % n, "hero_home", -0.09, behind="field", **SP), shake(12, 0.16, -0.06), shake(22, 0.28, 0.0), crush(n)]
HANDS = {"id": "atk_syzareth_hands", "name": "The Two Hands", "intentIcon": "COMBO_5", "phase": 2, "weight": 26, "approach": "none", "hits": [
    hit(820, 1550, 0.35, "atk_hands_1", [{"dim": [0.42, 0.5, 3.6, 0.5], "t": -1.1, "stays": True}, bend("th_tears", "hero_home", -1.0, **S, **AWAY), *[fx("th_tear_" + w, "hero_home", -1.0, dx=x, dy=-98 * 4.96, behind=True, **SP, **AWAY) for w, x in (("g", 30 * 4.96), ("s", -25 * 4.96))],
        *[fx("th_cuff_" + w, "cuff_" + a, -1.02, tie=True, **SP, **AWAY) for w, a in (("g", "l"), ("s", "r"))], shake(10, 0.2, -1.0), *palm(1, -0.86), shake(26, 0.34, 0.0)]),
    hit(1790, 2150, 0.35, "atk_hands_2", nails(2, -0.42), parry=False),
    hit(2330, 2620, 0.4, "atk_hands_3", nails(3, -0.31), parry=False),
    hit(3000, 3450, 0.5, "atk_hands_4", [*palm(4, -0.53), shake(38, 0.46, 0.0, stop=0.05)]),
    hit(3860, 4350, 0.7, "atk_hands_5", [big("gold", "th_gold_5", -0.60, 5, **SP), big("silver", "th_silver_5", -0.60, 5, **SP), *[big(w, "th_" + w + "_5_out", 0.0, 5, on=o, **SP) for o in ("HIT", "DODGE") for w in ("gold", "silver")], fx("th_crush", "hero_home", -0.16, behind="field", **SP), fx("th_quake_5", "hero_home", 0.0, behind=True, **SP), shake(42, 0.55, 0.0, stop=0.06), crush(5)], parry=False)]}
world = lambda n, t: fx("uv_world_%d" % n, "hero_home", t, behind="field", slot="world", turn=n, **SP, **AWAY)
half = lambda n: [fx("uv_slash_u%d" % n, "hero_home", -0.07, **SP), world(n, -0.05), shake(24 + 2 * n, 0.3, 0.0), over("uv_press_%d" % n, 0.0, on="HIT")]
HALVES = {"id": "atk_syzareth_halves", "name": "Two Halves", "intentIcon": "COMBO_5", "phase": 2, "weight": 22, "approach": "none", "hits": [
    hit(1080, 1750, 0.35, "atk_halves_1", [{"dim": [0.30, 0.5, 4.0, 0.5], "t": -1.5, "stays": True}, shake(5, 0.45, -1.4), world(0, hv.RIP - 1.75), fx("uv_line", "base", hv.RIP - 1.75, **SP), shake(32, 0.4, hv.RIP - 1.75, stop=0.05), fx("uv_streak", "hero_home", hv.RIP - 1.75, behind=True, **SP), *half(1)], parry=False),
    hit(1960, 2300, 0.35, "atk_halves_2", half(2)),
    hit(2480, 2800, 0.4, "atk_halves_3", half(3), parry=False),
    hit(3000, 3350, 0.45, "atk_halves_4", half(4)),
    hit(3950, 4500, 0.75, "atk_halves_5", [fx("uv_strain", "hero_home", -0.86, **SP), world(5, -0.86), shake(6, 0.6, -0.7), fx("uv_line", "hero_home", 0.0, **SP), shake(44, 0.6, 0.0, stop=0.06), fx("uv_split", "hero_home", 0.0, on="HIT", behind="over", **P)], parry=False)]}
I = ec.IMPACT
LEAD6 = {1: 0.44, 2: 0.40, 3: 0.34, 4: 0.30, 5: 0.26, 6: 0.26}      # as in fx/eclipse.py
left = lambda n, t: fx("sg_world_%d" % n, "hero_home", t, behind="field", slot="world", turn=n, **SP, **AWAY)
dusk = lambda n, cue, m, *more: hit(cue, int(I[n] * 1000), m, "atk_syzygy_%d" % n, [*more, left(n, 0.0), fx("sg_rim_%d" % n, "hero_home", -LEAD6[n], behind=True, **SP), shake(16 + 3 * n, 0.24, 0.0), over("sg_press_%d" % n, 0.0, on="HIT")])
SYZYGY = {"id": "atk_syzareth_syzygy", "name": "Syzygy", "intentIcon": "COMBO_7", "phase": 2, "weight": 63, "approach": "none", "hits": [
    dusk(1, 1300, 0.25, left(0, 0.50 - I[1]), shake(16, 0.4, ec.PULL - I[1], stop=0.04)),
    dusk(2, 2140, 0.25), dusk(3, 2740, 0.25), dusk(4, 3240, 0.25), dusk(5, 3660, 0.25), dusk(6, 4000, 0.35),
    hit(5400, 6300, 1.2, "atk_syzygy_7", [shake(10, 0.2, ec.GONE - I[7]), left(7, -1.10), shake(5, 0.4, -0.42), fx("sg_ring", "hero_home", -0.12, **SP), shake(48, 0.8, 0.0), fx("sg_taken", "hero_home", 0.0, on="HIT", behind="over", **P)], parry=False)]}
CHANGE = {"clip": "awaken", "ms": 4820}      # his second form: a scene before his turn, no attack (EnemyMoves)
ATTACKS = [HUNT, THROUGH, DEVOUR, CLOSING, HANDS, HALVES, SYZYGY]
if __name__ == "__main__":       # only his own entry is rewritten, the rest of the file stays as it is
    p = sys.argv[1]; t = open(p).read(); i = t.rindex("    {", 0, t.index('"id": "enemy_syzareth"')); e, n = json.JSONDecoder().raw_decode(t[i + 4:]); e["attacks"] = ATTACKS; e["change"] = CHANGE
    t = t[:i] + "\n".join("    " + x for x in json.dumps(e, ensure_ascii=False, indent=2).split("\n")) + t[i + 4 + n:]; json.loads(t); open(p, "w").write(t); print([a["id"] for a in e["attacks"]])
