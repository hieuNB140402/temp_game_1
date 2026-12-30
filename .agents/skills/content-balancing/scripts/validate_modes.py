"""data/modes.json checks for validate_data.py: the endgame modes (ModeCatalog.gd, AbyssRun.gd) and the run-rule keys of
mutators, Curses and Abyss rules (RunRules.gd reads them through RunEffects: product / total / total_in / first)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List

try:   # run as a script from this folder, or imported as a package module
    from validate_bounty import validate_bounty
    from validate_bossrush import validate_bossrush
    from validate_survival import validate_survival
    from validate_treasure import equipment_ids, validate_treasure
except ImportError:   # pragma: no cover
    from .validate_bounty import validate_bounty
    from .validate_bossrush import validate_bossrush
    from .validate_survival import validate_survival
    from .validate_treasure import equipment_ids, validate_treasure

MODES = {"ABYSS", "CURSED", "TRIAL", "TREASURE", "BOUNTY", "BOSS_RUSH", "SURVIVAL"}
ROLES = ("NORMAL", "ELITE", "BOSS")
# RunRules.gd: rule keys on top of a run effect, with their allowed range. Multipliers multiply, the others add up.
RULE_RANGES = {
    "enemyAtkMult": (1.0, 2.0), "enemyHpMult": (1.0, 2.0), "enemyTempo": (1.0, 1.5), "healMult": (0.0, 1.0),
    "skillHpCostPct": (0.0, 0.2), "skillDmgPct": (0.0, 1.0), "apGainDelta": (-2, 2), "parryApDelta": (-2, 2), "perfectParryApDelta": (-2, 2),
    "skillsLocked": (0, 1),
}
DEFENSES = ("DODGE", "PARRY")   # defenseOnly: the one defence left (Trial Tower)
HAZARD_RANGES = {"everyTurns": (1, 9), "gapMs": (200, 1500), "leadMs": (500, 2000), "damageMultiplier": (0.1, 3.0)}
VARIANT_RANGES = {"feintChance": (0.0, 0.6), "echoChance": (0.0, 0.6)}
# Keys a run effect may carry besides the rule keys (RunEffects.gd, ModeCatalog.card / AbyssRun).
EFFECT_META = {"id", "name", "desc", "bonuses", "triggers", "timing", "hazard", "sky", "variants", "source", "since",
               "kind", "icon", "rewardPct", "mutator", "floor", "fromPool"}


def _icons(root: Path) -> set:
    """UiKit.ICON_NAMES; empty (the icon check is skipped) when the data is validated outside the project."""
    kit = root / "scenes" / "ui" / "UiKit.gd"
    if not kit.exists():
        return set()
    src = kit.read_text(encoding="utf-8")
    m = re.search(r"ICON_NAMES: Array\[String\] = \[(.*?)\]", src, re.S)
    return set(re.findall(r'"([a-z_]+)"', m.group(1))) if m else set()


def _num_in(v: Any, lo: float, hi: float) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and lo <= v <= hi


def validate_guest(doc: Dict[str, Any], enemy_ids: set, errors: List[str]) -> None:
    """`guest` (ModeCatalog.guest): the last boss among the modes' bosses once `after` is cleared, with his own multipliers in each mode."""
    g = doc.get("guest", {})
    if g.get("enemyId") not in enemy_ids or not re.fullmatch(r"\d+:\d+", str(g.get("after", ""))):
        errors.append("[modes.guest] needs an enemy of enemies.json and the stage (\"5:5\") that brings him")
    for m, v in g.get("modes", {}).items():
        if m not in ("TRIAL", "ABYSS", "TREASURE", "BOSS_RUSH", "SURVIVAL") or not _num_in(v.get("hp"), 0.1, 10.0) or not _num_in(v.get("atk"), 0.1, 10.0):
            errors.append(f"[modes.guest.{m}] must be a mode with bosses of its own, hp and atk in 0.1..10")


def validate_rules(eff: Dict[str, Any], ctx: str, errors: List[str]) -> None:
    """The run-rule keys of one effect (mutator, Curse, Abyss rule): known, and in range."""
    for k, v in eff.items():
        if k in RULE_RANGES:
            lo, hi = RULE_RANGES[k]
            if not _num_in(v, lo, hi):
                errors.append(f"[{ctx}] {k} must be a number in {lo}..{hi}")
        elif k == "sky":   # SkyRule: the moon of chapter 4, the black flames of chapter 5
            if not isinstance(v, dict) or v.get("kind") not in ("moon", "fire") or (v["kind"] == "moon" and not {"wane", "dark", "bright"} >= set(v.get("cycle", ["?"]))):
                errors.append(f"[{ctx}] sky needs kind moon (with a cycle of wane / dark / bright) or fire")
        elif k == "hazard":
            for hk in HAZARD_RANGES:
                if not _num_in((v or {}).get(hk), *HAZARD_RANGES[hk]):
                    errors.append(f"[{ctx}] hazard.{hk} must be a number in {HAZARD_RANGES[hk][0]}..{HAZARD_RANGES[hk][1]}")
            for hk in (v or {}):
                if hk not in HAZARD_RANGES:
                    errors.append(f"[{ctx}] unknown hazard key '{hk}'")
        elif k == "variants":
            for vk, vv in (v or {}).items():
                if vk not in VARIANT_RANGES:
                    errors.append(f"[{ctx}] unknown variants key '{vk}'")
                elif not _num_in(vv, *VARIANT_RANGES[vk]):
                    errors.append(f"[{ctx}] variants.{vk} must be in {VARIANT_RANGES[vk][0]}..{VARIANT_RANGES[vk][1]}")
        elif k == "defenseOnly":
            if v not in DEFENSES:
                errors.append(f"[{ctx}] defenseOnly must be one of {DEFENSES}")
        elif k not in EFFECT_META:
            errors.append(f"[{ctx}] unknown key '{k}'")


def validate_trial(doc: Dict[str, Any], icons: set, enemy_ids: set, mutator_ids: set, stage_keys: set, errors: List[str]) -> None:
    """The Trial Tower (TrialRun.gd): its numbers, the weekly rule library and the slots it must fill, enemies and rewards."""
    tr = doc.get("trial")
    if not isinstance(tr, dict):
        errors.append("[modes] missing the 'trial' block")
        return
    n = tr.get("floors")
    if not isinstance(n, int) or not 3 <= n <= 20:
        errors.append("[modes.trial] floors must be an integer 3..20")
        return
    for k, lo, hi in (("lossesPerWeek", 1, 20), ("adRetriesPerWeek", 0, 30)):
        if not isinstance(tr.get(k), int) or not lo <= tr[k] <= hi:
            errors.append(f"[modes.trial] {k} must be an integer {lo}..{hi}")
    if not _num_in(tr.get("replayGoldPct"), 0, 1):
        errors.append("[modes.trial] replayGoldPct must be 0..1")
    slots = tr.get("slots")
    need: Dict[int, int] = {}
    if not isinstance(slots, list) or len(slots) != n:
        errors.append("[modes.trial] slots needs one list of rule tiers per floor")
    else:
        for i, sl in enumerate(slots):
            if not isinstance(sl, list) or not 1 <= len(sl) <= 2 or any(t not in (1, 2, 3) for t in sl):
                errors.append(f"[modes.trial.slots[{i}]] one or two tiers, each 1..3")
                continue
            for t in sl:
                need[t] = need.get(t, 0) + 1
    for f, role in (tr.get("roles") or {}).items():
        if not str(f).isdigit() or not 1 <= int(f) <= n or role not in ROLES:
            errors.append(f"[modes.trial.roles] '{f}': {role} must be a floor 1..{n} and a role {ROLES}")
    for role in ROLES:
        pool = (tr.get("pools") or {}).get(role)
        if not isinstance(pool, list) or not pool:
            errors.append(f"[modes.trial.pools] {role} needs at least one enemy")
        else:
            for e in pool:
                if e not in enemy_ids:
                    errors.append(f"[modes.trial.pools.{role}] unknown enemy '{e}'")
    if "statScale" in tr:
        errors.append("[modes.trial] statScale is gone: the floors follow the campaign (refStages and scaleMult)")
    refs = tr.get("refStages")
    if not isinstance(refs, list) or len(refs) != n or any(r not in stage_keys for r in refs):
        errors.append(f"[modes.trial.refStages] needs {n} stages of stages.json (\"chapter:stage\", one a floor)")
    sm = tr.get("scaleMult")
    if not (_num_in(sm, 0.3, 3.0) or (isinstance(sm, list) and len(sm) == n and all(_num_in(x, 0.3, 3.0) for x in sm))):
        errors.append(f"[modes.trial.scaleMult] must be a number 0.3..3 (every floor) or {n} numbers 0.3..3 (one a floor)")
    curse_ids = {c.get("id") for c in doc.get("curses", [])}
    ids, have = [], {}
    for i, r in enumerate(tr.get("rules") or []):
        ctx = f"modes.trial.rules[{i}]"
        if not isinstance(r, dict) or sum(k in r for k in ("curse", "mutator", "id")) != 1:
            errors.append(f"[{ctx}] one of 'curse', 'mutator' or 'id'")
            continue
        if "curse" in r:
            if r["curse"] not in curse_ids:
                errors.append(f"[{ctx}] unknown Curse '{r['curse']}'")
            ids.append(r["curse"])
        elif "mutator" in r:
            if r["mutator"] not in mutator_ids:
                errors.append(f"[{ctx}] mutator '{r['mutator']}' is not in expedition.json")
            ids.append("tr_" + str(r["mutator"]).lower())
        else:
            if not str(r["id"]).startswith("tr_"):
                errors.append(f"[{ctx}] a Trial rule id starts with 'tr_'")
            for k in ("name", "desc"):
                if not r.get(k):
                    errors.append(f"[{ctx}] missing '{k}'")
            validate_rules({k: v for k, v in r.items() if k not in ("tier", "excludes")}, ctx, errors)
            ids.append(r["id"])
        if icons and "icon" in r and r["icon"] not in icons:
            errors.append(f"[{ctx}] icon '{r['icon']}' is not in UiKit.ICON_NAMES")
        if r.get("tier") not in (1, 2, 3):
            errors.append(f"[{ctx}] tier must be 1..3")
        else:
            have[r["tier"]] = have.get(r["tier"], 0) + 1
    for i, r in enumerate(tr.get("rules") or []):
        for x in (r.get("excludes") or []) if isinstance(r, dict) else []:
            if x not in ids:
                errors.append(f"[modes.trial.rules[{i}]] excludes unknown rule '{x}'")
    if len(ids) != len(set(ids)):
        errors.append("[modes.trial.rules] a rule is listed twice")
    for t, k in need.items():
        if have.get(t, 0) < k:
            errors.append(f"[modes.trial] the slots need {k} rules of tier {t} a week, the library has {have.get(t, 0)}")
    rw = tr.get("rewards") or {}
    for k in ("gold", "upgradeStones"):
        a = rw.get(k)
        if not isinstance(a, list) or len(a) != n or any(not isinstance(x, int) or x < 0 for x in a):
            errors.append(f"[modes.trial.rewards] {k} needs {n} amounts (integers >= 0)")
    for k in ("gems", "goldenKeys"):
        for f, v in (rw.get(k) or {}).items():
            if not str(f).isdigit() or not 1 <= int(f) <= n or not isinstance(v, int) or v < 0:
                errors.append(f"[modes.trial.rewards.{k}] '{f}' must be a floor 1..{n} with an amount >= 0")
    for f in rw.get("relicRoll") or []:
        if not isinstance(f, int) or not 1 <= f <= n:
            errors.append(f"[modes.trial.rewards.relicRoll] floor {f} must be 1..{n}")


def validate_modes(root: Path, data_dir: Path, enemy_ids: set, stage_keys: set, mutator_ids: set, relic_roles: set, errors: List[str]) -> None:
    path = data_dir / "modes.json"
    if not path.exists():
        errors.append("[modes] data/modes.json is missing")
        return
    doc = json.loads(path.read_text(encoding="utf-8"))
    icons = _icons(root)

    for mode, u in (doc.get("unlocks") or {}).items():
        if mode not in MODES:
            errors.append(f"[modes.unlocks] unknown mode '{mode}'")
        if u.get("stage") not in stage_keys:
            errors.append(f"[modes.unlocks.{mode}] stage '{u.get('stage')}' is not in stages.json")
        if not str(u.get("label", "")).strip():
            errors.append(f"[modes.unlocks.{mode}] needs a label")
    for mode in sorted(MODES - set((doc.get("unlocks") or {}).keys())):
        errors.append(f"[modes.unlocks] mode '{mode}' has no unlock")

    seen = set()
    for c in doc.get("curses", []):
        ctx = f"modes.curse:{c.get('id', '?')}"
        cid = str(c.get("id", ""))
        if not cid.startswith("cu_"):
            errors.append(f"[{ctx}] a Curse id starts with 'cu_' (ExpeditionOverlay routes picks by it)")
        if cid in seen:
            errors.append(f"[{ctx}] duplicate id")
        seen.add(cid)
        for k in ("name", "desc", "kind", "icon", "rewardPct"):
            if k not in c:
                errors.append(f"[{ctx}] missing '{k}'")
        if c.get("kind") not in ("FOE", "SELF"):
            errors.append(f"[{ctx}] kind must be FOE or SELF")
        if icons and c.get("icon") not in icons:
            errors.append(f"[{ctx}] icon '{c.get('icon')}' is not in UiKit.ICON_NAMES")
        if not _num_in(c.get("rewardPct"), 0.05, 0.5):
            errors.append(f"[{ctx}] rewardPct must be 0.05..0.5")
        if "mutator" in c and c["mutator"] not in mutator_ids:
            errors.append(f"[{ctx}] mutator '{c['mutator']}' is not in expedition.json")
        validate_rules(c, ctx, errors)

    cu = doc.get("cursed")   # Cursed Expedition (CursedRun)
    if not isinstance(cu, dict):
        errors.append("[modes] missing the 'cursed' block")
    else:
        mx = cu.get("maxCurses")
        if not isinstance(mx, int) or not 1 <= mx <= 5 or mx > len(doc.get("curses", [])):
            errors.append("[modes.cursed] maxCurses must be an integer 1..5, at most the number of Curses")
        elif not isinstance(cu.get("fullMark"), int) or not 1 <= cu["fullMark"] <= mx:
            errors.append("[modes.cursed] fullMark must be an integer 1..maxCurses")
        if not _num_in(cu.get("fullMarkGemsMult"), 0, 3):
            errors.append("[modes.cursed] fullMarkGemsMult must be 0..3")
    validate_trial(doc, _icons(root), enemy_ids, mutator_ids, stage_keys, errors)
    validate_treasure(doc, _icons(root), enemy_ids, stage_keys, equipment_ids(data_dir), errors)
    validate_bounty(doc, _icons(root), enemy_ids, errors)
    validate_bossrush(doc, _icons(root), enemy_ids, errors)
    validate_guest(doc, enemy_ids, errors)
    validate_survival(doc, _icons(root), enemy_ids, data_dir, errors)
    ab = doc.get("abyss") or {}
    if not ab:
        errors.append("[modes] missing the 'abyss' block")
        return
    for k in ("milestoneEvery", "eliteEvery", "bossEvery"):
        if not isinstance(ab.get(k), int) or ab.get(k) < 2:
            errors.append(f"[modes.abyss] {k} must be an integer >= 2")
    every = int(ab.get("milestoneEvery", 5) or 5)
    for role in ROLES:
        pool = (ab.get("pools") or {}).get(role, [])
        if not pool:
            errors.append(f"[modes.abyss.pools] {role} is empty")
        for eid in pool:
            if eid not in enemy_ids:
                errors.append(f"[modes.abyss.pools.{role}] enemyId '{eid}' not found in enemies.json")
    sc = ab.get("scale") or {}
    for old_key in ("start", "perFloor", "cap"):
        if old_key in sc:
            errors.append(f"[modes.abyss.scale] '{old_key}' is gone: the floors follow the campaign (refStart, refEnd, floorsToEnd, beyondPerFloor, beyondCap, scaleMult)")
    n_stages = len(stage_keys)
    rs, re_ = sc.get("refStart"), sc.get("refEnd")
    if not (isinstance(rs, int) and isinstance(re_, int) and 0 <= rs <= re_ < n_stages):
        errors.append(f"[modes.abyss.scale] refStart and refEnd must be places in stages.json (0..{n_stages - 1}), refStart <= refEnd")
    if not isinstance(sc.get("floorsToEnd"), int) or not 2 <= sc["floorsToEnd"] <= 200:
        errors.append("[modes.abyss.scale] floorsToEnd must be an integer 2..200 (the floor that reaches refEnd)")
    if not (_num_in(sc.get("beyondPerFloor"), 0.0, 0.2) and _num_in(sc.get("beyondCap"), 1.0, 6.0) and _num_in(sc.get("scaleMult"), 0.3, 3.0)):
        errors.append("[modes.abyss.scale] needs beyondPerFloor 0..0.2, beyondCap 1..6 and scaleMult 0.3..3")
    rm = sc.get("roleMult") or {}
    if any(not _num_in(rm.get(r), 0.5, 3.0) for r in ROLES):
        errors.append("[modes.abyss.scale.roleMult] needs NORMAL, ELITE and BOSS within 0.5..3")
    for role, steps in (ab.get("shields") or {}).items():
        floors = [s[0] for s in steps]
        if role not in ROLES or floors != sorted(floors) or not floors or floors[0] != 1:
            errors.append(f"[modes.abyss.shields.{role}] steps must start at floor 1 and rise")
    last = 0
    rule_ids = set()
    for r in ab.get("ladder", []):
        ctx = f"modes.abyss.ladder@{r.get('floor', '?')}"
        if not isinstance(r.get("floor"), int) or r["floor"] <= last:
            errors.append(f"[{ctx}] floors must rise")
        last = int(r.get("floor", last) or last)
        if r.get("fromPool"):
            continue
        for k in ("id", "name", "desc"):
            if k not in r:
                errors.append(f"[{ctx}] missing '{k}'")
        if r.get("id") in rule_ids:
            errors.append(f"[{ctx}] duplicate id '{r.get('id')}'")
        rule_ids.add(r.get("id"))
        validate_rules(r, ctx, errors)
    sg = ab.get("surge") or {}
    if sg:
        if not isinstance(sg.get("from"), int) or sg["from"] <= last or not isinstance(sg.get("every"), int) or sg["every"] < 1:
            errors.append("[modes.abyss.surge] needs 'from' past the ladder's last floor and 'every' >= 1")
        validate_rules({k: v for k, v in sg.items() if k not in ("from", "every")}, "modes.abyss.surge", errors)
    for mid in ab.get("pool", []):
        if mid not in mutator_ids:
            errors.append(f"[modes.abyss.pool] mutator '{mid}' is not in expedition.json")
    rw = ab.get("rewards") or {}
    for k in ("gold", "upgradeStones"):
        if not (isinstance(rw.get(k), list) and len(rw[k]) == 2 and all(_num_in(x, 0, 10000) for x in rw[k])):
            errors.append(f"[modes.abyss.rewards] {k} must be [base, per floor]")
    for role, rr in (rw.get("relicRoll") or {}).items():
        if rr not in relic_roles:
            errors.append(f"[modes.abyss.rewards.relicRoll] role '{rr}' has no Relic drop table")
    ms = ab.get("milestone") or {}
    if not _num_in(ms.get("healPct"), 0.1, 1.0):
        errors.append("[modes.abyss.milestone] healPct must be 0.1..1")
    rar = [s[1] for s in ms.get("blessingRarity", [])]
    if not rar or any(r not in ("COMMON", "RARE", "EPIC") for r in rar):
        errors.append("[modes.abyss.milestone] blessingRarity needs [floor, COMMON|RARE|EPIC] steps")
    fc_last = 0
    for fc in ab.get("firstClear", []):
        f = fc.get("floor")
        if not isinstance(f, int) or f % every != 0 or f <= fc_last:
            errors.append(f"[modes.abyss.firstClear@{f}] floors must rise and fall on a milestone (every {every})")
        fc_last = f if isinstance(f, int) else fc_last
        for k in fc:
            if k not in ("floor", "gems", "gold", "goldenKeys", "relic"):
                errors.append(f"[modes.abyss.firstClear@{f}] unknown reward '{k}'")
