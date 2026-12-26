"""The king's attacks as the game reads them: python wire.py <enemies.json>. His clips: rig/tools/king_<move>.py, his sheets: fx/<move>.py."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
import king_decree as de  # noqa: E402
import king_grasp as gr  # noqa: E402
import king_tribute as tr  # noqa: E402
import king_throne as th  # noqa: E402
import king_nights as kn  # noqa: E402
import king_noon as no  # noqa: E402

V = "res://assets/sprites/vfx/enemy_auremont/"
S = {"stays": True}
fx = lambda n, at, t, **k: dict({"id": V + n, "at": at, "t": round(t, 3), "px": 4.963}, **k)
shake = lambda a, b, t, **k: dict({"shake": [a, b], "t": t, "stays": True}, **k)


def hit(imp, mult, clip, fxs, parry=True, cue=600, **k):
    return dict({"telegraphCueMs": imp - cue, "impactTimeMs": imp, "damageMultiplier": mult, "canParry": parry, "canDodge": True, "statusEffect": None, "clip": clip, "approach": "none", "lateMs": 100}, **k, fx=fxs)      # lateMs: an unanswered blow costs HP 0.1 s after the touch, not a dodge window later (the owner; all of his moves)


D0 = 1650; DIMP = [D0 + round(1000 * g) for g in de.GAPS]
both = lambda c, t: [fx("decree_floor_" + c, "hero_home", t, behind=True, **S), fx("decree_" + c, "hero_home", t, **S)]
def poured(n): return [fx("decree_fall_%d" % n, "hero_home", -0.12, until="defence", **S)] + [fx("decree_%s_%d" % (o.lower(), n), "hero_home", 0.0, on=o, **S, **({"event": "gold_on"} if o == "HIT" else {})) for o in ("HIT", "PARRY", "DODGE")]      # the gold the sun lets go of
DECREE = {"id": "atk_auremont_decree", "name": "Royal Decree", "intentIcon": "COMBO_3", "phase": 1, "weight": 26, "hits": [
    hit(DIMP[0], 0.45, "atk_decree_1", [{"dim": [0.45, 0.4, 3.3, 0.6], "t": -1.3, "sky": True}, *both("1", -1.15), *poured(1), shake(16, 0.24, 0.0)]),
    hit(DIMP[1], 0.50, "atk_decree_2", [*both("2", -0.15), *poured(2), shake(20, 0.28, 0.0)], cue=500),
    hit(DIMP[2], 0.85, "atk_decree_3", [*both("hold", 0.45 - de.GAPS[2] + de.GAPS[1]), shake(4, 0.5, -0.75), *both("3", -0.30), fx("decree_crown", "hero_home", 0.0, behind=True, **S), fx("decree_coat", "hero_home", 0.0, on="HIT", event="gold_coat", **S), shake(40, 0.6, 0.0, stop=0.06)], parry=False)]}
GIMP = [1650 + round(1000 * g) for g in gr.GAPS]; G2, G3, G4 = gr.GAPS[1:]
def touch(path):     # the hand stays on him for a picture: the blow is judged up to 1/60 s after the touch
    i = next(n for n, p in enumerate(path) if p[0] >= 0); return path[:i + 1] + [[0.02, path[i][1]]] + [p for p in path[i + 1:] if p[0] > 0.02]
def held(k, mult, fxs, cue, parry=True, **q): return hit(GIMP[k], mult, "atk_grasp_%d" % (k + 1), fxs, parry, cue, **dict({"approach": "path", "path": touch(gr.path(k))}, **q))
def bite(x, y): return fx("grasp_bite", "hero_home", 0.0, dx=x, dy=y, on="HIT", event="gold_on", **S)      # on him, where the hand is, as the HP goes
GRASP = {"id": "atk_auremont_grasp", "name": "The Hand That Holds the Sun", "intentIcon": "COMBO_4", "phase": 1, "weight": 24, "hits": [
    held(0, 0.38, [{"dim": [0.45, 0.4, round(1.15 + G4 + 0.5, 2), 0.5], "t": -1.15, "sky": True}, fx("grasp_1", "hero_home", -1.15, **S), bite(16, -150), shake(16, 0.24, 0.0)], 600, early=True),
    held(1, 0.38, [fx("grasp_2", "hero_home", -0.14, **S), bite(8, -214), shake(16, 0.24, 0.0)], 500),
    held(2, 0.45, [fx("grasp_3", "hero_home", -0.20, **S), bite(12, -122), shake(20, 0.28, 0.0)], 550),
    held(3, 0.90, [fx("grasp_hold", "hero_home", round(1.62 - G4, 3), **S), shake(4, 0.6, -0.80), fx("grasp_4", "hero_home", -0.14, **S), fx("grasp_spear", "hero_home", 0.0, dx=-14, dy=-148, behind=True, on="HIT", event="gold_through", **S), fx("grasp_floor", "hero_home", -0.05, behind=True, **S), shake(34, 0.55, 0.0, stop=0.06)], 600, parry=False)]}
TIMP = [1650 + round(1000 * g) for g in tr.GAPS]; TLEAD = (0.95, 0.60, 0.50, 1.30)      # fx/tribute.py LEAD
def pair(n, t, **k): return [fx("tribute_%s_b" % n, "hero_home", t, behind=True, **k), fx("tribute_%s_f" % n, "hero_home", t, **k)]
def owed(k, mult, cue, extra=(), parry=True, **q):
    n = k + 1; big = k == 3
    return hit(TIMP[k], mult, "atk_tribute_%d" % n, [*extra, *pair("open_%d" % n, -TLEAD[k], until="defence"), *[e for o in ("HIT", "PARRY", "DODGE") for e in pair("%s_%d" % (o.lower(), n), 0.0, on=o, **S)],
        fx("tribute_river_%d" % n, "hero_home", 0.02, on="HIT", **S), shake(30 if big else 17, 0.5 if big else 0.25, 0.0)], parry, cue, **dict({"approach": "path", "path": tr.path(k), "drain": 0.6 if big else 0.4, "drainEvent": "tribute_drain"}, **q))
TRIBUTE = {"id": "atk_auremont_tribute", "name": "Tribute", "intentIcon": "COMBO_4", "phase": 1, "weight": 22, "hits": [
    owed(0, 0.36, 600, [{"dim": [0.38, 0.4, round(1.1 + tr.B4 + 0.5, 2), 0.5], "t": -1.1, "sky": True}], early=True), owed(1, 0.40, 550), owed(2, 0.45, 480, parry=False),
    owed(3, 0.85, 650, [fx("tribute_pit", "hero_home", -TLEAD[3] - 0.12, behind=True, **S), shake(4, 0.7, -0.85)])]}
HIMP = [2750 + round(1000 * g) for g in th.GAPS]; HG = th.GAPS
def tap(k, mult, cue, extra=(), parry=True, **q):
    n = k + 1; big = k == 3
    return hit(HIMP[k], mult, "atk_throne_%d" % n, [*extra, fx("throne_idle", "hero_home", 0.03 - (HG[k] - HG[k - 1]) if k else -1.12, behind=True, loop=True, life=round((HG[k] - HG[k - 1] if k else 1.12) + 0.45, 2), **S),
        fx("throne_run_%d" % n, "hero_home", -th.TAP, behind=True, **S), fx("throne_pillar_%d" % n, "hero_home", 0.0, **S), bite(0, -150), shake(5, 0.12, -th.TAP), shake(30 if big else 17, 0.5 if big else 0.25, 0.0, **({"stop": 0.05} if big else {}))], parry, cue, **dict({"approach": "none"}, **q))
THRONE = {"id": "atk_auremont_throne", "name": "The Ash Throne", "intentIcon": "COMBO_5", "phase": 1, "weight": 20, "hits": [
    tap(0, 0.36, 620, [{"dim": [0.40, 0.5, round(2.1 + HG[4] + 0.6, 2), 0.6], "t": -2.1, "sky": True}, fx("throne_rise", "hero_home", -2.10, behind=True, **S), shake(12, 0.55, -2.05)], early=True), tap(1, 0.36, 420), tap(2, 0.45, 600), tap(3, 0.70, 700, parry=False),
    hit(HIMP[4], 0.85, "atk_throne_5", [fx("throne_idle", "hero_home", 0.03 - (HG[4] - HG[3]), behind=True, loop=True, life=round(HG[4] - HG[3] - 0.03 - 0.55, 2), **S), fx("throne_break_b", "hero_home", -0.55, behind=True, **S), shake(6, 0.45, -0.6),
        fx("throne_break_f", "hero_home", round(-0.55 + 18 / 60, 3), **S), shake(38, 0.6, 0.0, stop=0.06)], True, 800, approach="none")]}
NIMP = [2100 + round(1000 * g) for g in kn.GAPS]; NG = kn.GAPS; NLEAD = (1.60, 0.30, 0.22, 0.18, 0.30, 0.26)      # fx/nights.py LEAD
def night(k, mult, cue, extra=(), parry=True, **q):
    n = k + 1; big = k == 5; R = {"until": "relay", "stays": True}; lay = [fx("nights_%d_f" % n, "hero_home", -NLEAD[k], **R)] + ([fx("nights_%d_b" % n, "hero_home", -NLEAD[k], behind=True, **R)] if k in (1, 3, 4) else [])
    return hit(NIMP[k], mult, "atk_nights_%d" % n, [*extra, *lay, *([] if big else [fx("nights_bite" if k in (1, 3, 4) else "grasp_bite", "hero_home", 0.0, dx=0, dy=-158, on="HIT", event="gold_on", **S)]), shake(36 if big else 16, 0.6 if big else 0.22, 0.0, **({"stop": 0.06} if big else {}))], parry, cue, **dict({"approach": "none"}, **q))
NIGHTS = {"id": "atk_auremont_nights", "name": "Two Nights", "intentIcon": "COMBO_6", "phase": 1, "weight": 18, "hits": [
    night(0, 0.32, 620, [{"dim": [0.45, 0.5, round(1.6 + NG[5] + 0.5, 2), 0.6], "t": -1.6, "sky": True}], early=True), night(1, 0.32, 420, parry=False), night(2, 0.36, 520), night(3, 0.36, 330, parry=False),
    night(4, 0.45, 600, [shake(4, 0.7, -0.9)], parry=False), night(5, 0.80, 500, [shake(6, 0.25, -0.3), fx("nights_shut", "hero_home", 0.0, until="defence"), fx("nights_shell", "hero_home", 0.0, on="HIT", event="gold_shell", **S), *[fx("nights_burst", "hero_home", 0.0, on=o, **S) for o in ("PARRY", "DODGE")]])]}
OG = no.GAPS; OIMP = [3150 + round(1000 * g) for g in OG]; SUN = {"dx": 57 * 4.963, "dy": -58 * 4.963, "behind": "enemy", "until": "relay", "stays": True}      # fx/noon.py SX, SY
sun = lambda n, t, life: fx("noon_" + n, "hero_home", t, loop=True, life=life, **SUN)
def noon(k, mult, cue, extra=(), parry=True, **q):
    n = k + 1; big = k == 3
    return hit(OIMP[k], mult, "atk_noon_%d" % n, [*extra, fx("noon_lash_%d" % n, "hero_home", -0.26, **S), bite(0, -150), shake(26 if big else 15, 0.4 if big else 0.2, 0.0, **({"stop": 0.05} if big else {}))], parry, cue, **dict({"approach": "none"}, **q))
NOON = {"id": "atk_auremont_noon", "name": "The Sun That Never Sets", "intentIcon": "COMBO_9", "phase": 2, "weight": 34, "hits": [
    noon(0, 0.28, 640, [{"dim": [0.0, 0.5, round(2.7 + OG[8] + 0.9, 2), 0.7], "t": -2.7, "sky": True, "dawn": [1.0, 2.3]}, fx("noon_rise", "hero_home", -2.65, **{**SUN, "dy": 0}), shake(7, 1.4, -2.6), sun("day", -0.02, 2.4)], early=True),
    noon(1, 0.28, 420, [sun("day", -0.30, 2.4)]), noon(2, 0.34, 560, [sun("day", -0.30, 2.9)]), noon(3, 0.55, 650, [sun("day", -0.30, 2.4)], parry=False),
    noon(4, 0.32, 620, [fx("noon_close", "hero_home", round(2.70 - OG[4], 3), **SUN), {"dim": [0.62, 0.9, round(OG[8] - 3.6, 2), 0.35], "t": round(2.75 - OG[4], 3), "dawn": [0.0, 0.9]}, sun("dark", -0.46, 2.2)]),
    noon(5, 0.32, 400, [sun("dark", -0.27, 2.0)], parry=False), noon(6, 0.32, 340, [sun("dark", -0.27, 2.0)]), noon(7, 0.36, 310, [sun("dark", -0.27, 3.4)], parry=False),
    hit(OIMP[8], 1.10, "atk_noon_9", [fx("noon_draw", "hero_home", -1.35, behind=True, loop=True, life=1.05, **S), shake(5, 1.0, -1.3), fx("noon_fall", "hero_home", -0.30, until="relay", **S), fx("noon_floor", "hero_home", 0.0, behind=True, **S),
        {"dim": [0.0, 0.1, 0.1, 0.1], "t": 0.0, "dawn": [1.25, 0.05], "stays": True}, {"dim": [0.0, 0.1, 0.1, 0.1], "t": 0.22, "dawn": [0.0, 0.7], "stays": True}, shake(44, 0.8, 0.0, stop=0.08)], False, 750, approach="none")]}
ATTACKS = [DECREE, GRASP, TRIBUTE, THRONE, NIGHTS, NOON]

if __name__ == "__main__":      # only his own entry is written again, the rest of the file keeps its bytes
    p = Path(sys.argv[1]); s = p.read_text(encoding="utf-8"); at = s.rindex("{", 0, s.index('"id": "enemy_auremont"')); e, end = json.JSONDecoder().raw_decode(s, at)
    e["attacks"] = ATTACKS; pad = s[s.rindex("\n", 0, at) + 1:at]; t = json.dumps(e, ensure_ascii=False, indent=2).replace("\n", "\n" + pad); s = s[:at] + t + s[end:]
    json.loads(s); p.write_text(s, encoding="utf-8"); print([a["id"] for a in ATTACKS])
