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
HUNT = {"id": "atk_syzareth_hunt", "name": "Hunting Shadow", "intentIcon": "COMBO_2", "phase": 1, "maxPhase": 1, "weight": 30, "hits": [
    hit(900, 1500, 0.55, "atk_hunt_1", [{"dim": [0.5, 0.5, 2.6, 0.5], "t": -1.6}, fx("hunt", "hero_home", -1.45, until="defence", **P), fx("drain", "hero_home", -0.50, until="defence", **P), shake(4, 0.12, -1.2), shake(4, 0.12, -0.92), shake(9, 0.22, -0.5), shake(12, 0.2, 0.0),
        *[fx("hunt_fall", "hero_home", 0.0, on=o, **SP) for o in ("HIT", "DODGE")], fx("hunt_cut", "hero_home", 0.0, on="PARRY", **SP), *both("gash_1", "hero_chest", 0.0, on="HIT", **P)], approach="none"),
    hit(1900, 2650, 0.7, "atk_hunt_2", [shake(7, 0.16, -0.56), fx("mire_back", "hero_home", -0.79, dx=hu.R2, behind="enemy", **SP), fx("mire_front", "hero_home", -0.79, dx=hu.R2, **SP), shake(16, 0.26, -0.43), {"dim": [0.85, 0.05, 0.04, 0.3], "t": -0.07, "stays": True}, fx("slam", "base", -0.10, **SP),
        *both("gouge", "hero_home", 0.0, **SP), shake(24, 0.42, 0.0, stop=0.06), *both("gash_2", "hero_chest", 0.0, on="HIT", **P)], approach="path", path=hu.PATH2)]}
F = {"forms": True}     # a second set of the sheet for the twin form
PF, SF = dict(P, **F), dict(SP, **F)
PF, SF = dict(PF, px=2.48), dict(SF, px=2.48)      # his tail: half the hero's pixel, nearer to his own
swing = lambda n, x: [fx("lash_%d" % n, "hero_home", -0.34, until="defence", **PF), *[fx("lash_%d_out" % n, "hero_home", 0.0, on=o, **SF) for o in ("HIT", "DODGE")], fx("lash_%d_off" % n, "hero_home", 0.0, on="PARRY", **SF), shake(7, 0.16, -0.34), shake(11, 0.18, 0.0), *both("gash_t%d" % n, "hero_chest", 0.0, on="HIT", **dict(PF, px=4.96))]
THROUGH = {"id": "atk_syzareth_through", "name": "Tail Through the Dark", "intentIcon": "COMBO_3", "phase": 1, "weight": 24, "approach": "none", "hits": [
    hit(650, 1350, 0.4, "atk_through_1", [{"dim": [0.5, 0.4, 3.1, 0.5], "t": -1.45}, fx("home", "base", tr.OUT, behind="enemy", until="stagger", **SF), shake(14, 0.24, -0.90), fx("under", "hero_home", -0.62, behind=True, until="stagger", **dict(SF, px=4.96)), *swing(1, 1)]),
    hit(1620, 1970, 0.45, "atk_through_2", swing(2, -1)),
    hit(2350, 3050, 0.7, "atk_through_3", [*[dict(e, until="stagger") for e in both("spear", "hero_home", -0.86, **SF)], shake(4, 0.7, -0.75), {"dim": [0.85, 0.05, 0.04, 0.35], "t": -0.06, "stays": True}, shake(24, 0.42, 0.0, stop=0.06), *both("gash_t3", "hero_chest", 0.0, on="HIT", **dict(PF, px=4.96))], parry=False)]}
DF, DS = dict(P, **F), dict(SP, **F)
rip = lambda n: [fx("tongue_%d" % n, "hero_home", -0.36, until="defence", **DF), *[fx("tongue_%d_out" % n, "hero_home", 0.0, on=o, **DS) for o in ("HIT", "DODGE")], fx("tongue_%d_off" % n, "hero_home", 0.0, on="PARRY", **DS), fx("theft", "hero_home", 0.0, on="HIT", **DS), shake(10 + 3 * n, 0.2, 0.0)]
DEVOUR = {"id": "atk_syzareth_devour", "name": "Devour the Light", "intentIcon": "COMBO_3", "phase": 1, "weight": 22, "approach": "none", "hits": [
    hit(760, 1500, 0.4, "atk_devour_1", [fx("maw", "base", -1.0, until="stagger", **dict(DS, px=2.48)), fx("pull", "hero_home", -0.95, behind=True, until="stagger", **DS), shake(12, 0.2, -0.93), {"dim": [0.42, 0.5, 2.2, 0.25], "t": -0.9, "stays": True}, *rip(1)]),
    hit(1740, 2080, 0.4, "atk_devour_2", [{"dim": [0.35, 0.3, 1.1, 0.12], "t": -0.2, "stays": True}, *rip(2)]),
    hit(2650, 3430, 0.75, "atk_devour_3", [shake(8, 0.12, -0.80), {"dim": [0.8, 0.12, 1.12, 0.35], "t": -0.74, "stays": True}, shake(3, 0.5, -0.56), fx("roar_back", "hero_home", -0.10, behind=True, **DS), fx("roar_front", "hero_home", -0.10, **DS), shake(24, 0.6, -0.05, stop=0.05), *both("gash_d", "hero_chest", 0.0, on="HIT", **DF)], parry=False)]}
hang = lambda n, t, m, **k: fx("wing_%s" % m, "wing_%s_root" % "lllr"[n - 1], t, behind=True, tie=True, turn=n, **k)
wall = lambda n, t: [hang(n, t, n, until="defence", **P), *[hang(n, 0.0, "%d_out" % n, on=o, **SP) for o in ("HIT", "DODGE")], hang(n, 0.0, "%d_off" % n, on="PARRY", **SP), fx("stroke_%d" % n, "hero_home", -0.075, **SP), shake(9, 0.14, -0.10), shake(15, 0.22, 0.0), *both("gash_n%d" % n, "hero_chest", 0.0, on="HIT", **P)]
CLOSING = {"id": "atk_syzareth_closing", "name": "The Closing Night", "intentIcon": "COMBO_4", "phase": 1, "maxPhase": 1, "weight": 20, "approach": "none", "hits": [
    hit(760, 1450, 0.35, "atk_closing_1", [{"dim": [0.5, 0.6, 1.9, 0.3], "t": -1.1, "stays": True}, *wall(1, cg.GROW)]),
    hit(1680, 2050, 0.35, "atk_closing_2", wall(2, -0.37)),
    hit(2380, 2850, 0.45, "atk_closing_3", [hang(4, -0.54, 4, **SP), hang(3, -0.54, 3, **SP), {"dim": [1.0, 0.22, 2.25, 0.2], "t": 0.10, "stays": True}, fx("stroke_3", "hero_home", -0.075, **SP), shake(24, 0.4, 0.0, stop=0.04), *both("gash_n3", "hero_chest", 0.0, on="HIT", **P)]),
    hit(3900, 4750, 0.8, "atk_closing_4", [fx("eyes", "hero_home", -1.28, behind=True, **SP), shake(4, 0.25, -0.26), fx("jaws", "hero_home", -0.26, until="defence", **P), *[fx("bite", "hero_home", 0.0, on=o, **SP) for o in ("HIT", "DODGE")], shake(26, 0.45, 0.0, stop=0.05), fx("lift", "hero_home", 0.62, behind=True, **SP), *both("gash_n4", "hero_chest", 0.0, on="HIT", **P)], parry=False)]}
big = lambda w, name, t, turn, **k: fx(name, "hero_home", t, slot=w, turn=turn, **k)
palm = lambda n, t: [big("gold", "gold_%d" % n, t, n, **SP), *[big("gold", "gold_%d_out" % n, 0.0, n, on=o, **SP) for o in ("HIT", "DODGE")], big("gold", "gold_%d_off" % n, 0.0, n, on="PARRY", **SP), fx("quake_%d" % n, "hero_home", 0.0, behind=True, **SP), *both("gash_h%d" % n, "hero_chest", 0.0, on="HIT", **P)]
rake = lambda n, t: [big("silver", "silver_%d" % n, t, n, **SP), shake(9, 0.16, -0.06), *both("gash_h%d" % n, "hero_chest", 0.0, on="HIT", **P)]
AWAY = {"until": "stagger"}
HANDS = {"id": "atk_syzareth_hands", "name": "The Two Hands", "intentIcon": "COMBO_5", "phase": 2, "weight": 26, "approach": "none", "hits": [
    hit(820, 1550, 0.35, "atk_hands_1", [{"dim": [0.55, 0.5, 3.6, 0.5], "t": -1.1, "stays": True}, *[fx("tear_" + w, "hero_home", -1.0, dx=x, dy=-98 * 4.96, behind=True, **SP, **AWAY) for w, x in (("g", 30 * 4.96), ("s", -25 * 4.96))],
        *[fx("cuff_" + w, "cuff_" + a, -1.02, tie=True, **SP, **AWAY) for w, a in (("g", "l"), ("s", "r"))], shake(8, 0.16, -1.0), *palm(1, -0.86), shake(16, 0.24, 0.0)]),
    hit(1790, 2150, 0.35, "atk_hands_2", rake(2, -0.42), parry=False),
    hit(2330, 2620, 0.4, "atk_hands_3", rake(3, -0.31), parry=False),
    hit(3000, 3450, 0.5, "atk_hands_4", [*palm(4, -0.53), shake(24, 0.34, 0.0, stop=0.05)]),
    hit(3860, 4350, 0.7, "atk_hands_5", [big("gold", "gold_5", -0.60, 5, **SP), big("silver", "silver_5", -0.60, 5, **SP), *[big(w, w + "_5_out", 0.0, 5, on=o, **SP) for o in ("HIT", "DODGE") for w in ("gold", "silver")], fx("quake_5", "hero_home", 0.0, behind=True, **SP), shake(26, 0.4, 0.0, stop=0.05), *both("gash_h5", "hero_chest", 0.0, on="HIT", **P)], parry=False)]}
half = lambda n: [fx("slash_u%d" % n, "hero_home", -0.07, **SP), shake(9 + n, 0.18, 0.0), *both("gash_u%d" % n, "hero_chest", 0.0, on="HIT", **P)]
HALVES = {"id": "atk_syzareth_halves", "name": "Two Halves", "intentIcon": "COMBO_5", "phase": 2, "weight": 22, "approach": "none", "hits": [
    hit(1080, 1750, 0.35, "atk_halves_1", [{"dim": [0.55, 0.5, 4.0, 0.5], "t": -1.5, "stays": True}, shake(4, 0.4, -1.4), fx("rend", "core", hv.RIP - 1.75, **SP), shake(18, 0.3, hv.RIP - 1.75, stop=0.05), fx("streak", "hero_home", hv.RIP - 1.75, behind=True, **SP), *half(1)], parry=False),
    hit(1960, 2300, 0.35, "atk_halves_2", half(2)),
    hit(2480, 2800, 0.4, "atk_halves_3", half(3), parry=False),
    hit(3000, 3350, 0.45, "atk_halves_4", half(4)),
    hit(3950, 4500, 0.75, "atk_halves_5", [fx("strain", "hero_home", -0.86, **SP), shake(4, 0.5, -0.6), fx("shut", "hero_home", 0.0, **SP), fx("quake_5", "hero_home", 0.0, behind=True, **SP), shake(26, 0.42, 0.0, stop=0.05), *both("gash_u5", "hero_chest", 0.0, on="HIT", **P)], parry=False)]}
I = ec.IMPACT
HALF = dict(S, px=2.48)      # fx/ending.py: half cells
WOUND = {1: "u4", 2: "u3", 3: "h1", 4: "u1", 5: "u2", 6: "u5"}
LEAD6 = {1: 0.44, 2: 0.40, 3: 0.34, 4: 0.30, 5: 0.26, 6: 0.26}      # as in fx/eclipse.py
dusk = lambda n, cue, m, *more: hit(cue, int(I[n] * 1000), m, "atk_syzygy_%d" % n, [*more, fx("rim_%d" % n, "hero_home", -LEAD6[n], behind=True, **SP), shake(9 + 2 * n, 0.17, 0.0), *both("gash_" + WOUND[n], "hero_chest", 0.0, on="HIT", **P)])
SYZYGY = {"id": "atk_syzareth_syzygy", "name": "Syzygy", "intentIcon": "COMBO_7", "phase": 2, "weight": 63, "approach": "none", "hits": [
    dusk(1, 1300, 0.25, {"dim": [0.45, 0.8, 3.6, 0.3], "t": -1.6, "stays": True}, shake(14, 0.35, ec.PULL - I[1], stop=0.04), fx("snuff", "hero_home", ec.PULL - I[1], behind=True, **SP, until="stagger"), fx("corona", "hero_home", -I[1] + 0.01, behind="enemy", **SP, until="stagger")),
    dusk(2, 2140, 0.25), dusk(3, 2740, 0.25), dusk(4, 3240, 0.25), dusk(5, 3660, 0.25), dusk(6, 4000, 0.35, {"dim": [1.0, 0.2, 2.42, 0.1], "t": 0.10, "stays": True}),
    hit(5400, 6300, 1.2, "atk_syzygy_7", [shake(10, 0.2, ec.GONE - I[7]), fx("sky_eclipse", "hero_home", -1.10, behind=True, **SP, until="stagger"), shake(4, 0.3, -1.0), shake(5, 0.4, -0.42), fx("fall_back", "hero_home", -0.12, behind=True, **SP), fx("fall_front", "hero_home", -0.12, **SP),
        shake(30, 0.6, 0.0, stop=0.07), fx("dawn", "hero_home", 0.30, behind=True, **HALF), fx("undone", "hero_chest", 0.0, on="HIT", px=2.48)], parry=False)]}
CHANGE = {"clip": "awaken", "ms": 4820}      # his second form: a scene before his turn, no attack (EnemyMoves)
ATTACKS = [HUNT, THROUGH, DEVOUR, CLOSING, HANDS, HALVES, SYZYGY]
if __name__ == "__main__":       # only his own entry is rewritten, the rest of the file stays as it is
    p = sys.argv[1]; t = open(p).read(); i = t.rindex("    {", 0, t.index('"id": "enemy_syzareth"')); e, n = json.JSONDecoder().raw_decode(t[i + 4:]); e["attacks"] = ATTACKS; e["change"] = CHANGE
    t = t[:i] + "\n".join("    " + x for x in json.dumps(e, ensure_ascii=False, indent=2).split("\n")) + t[i + 4 + n:]; json.loads(t); open(p, "w").write(t); print([a["id"] for a in e["attacks"]])
