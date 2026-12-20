"""data/modes.json `survival` checks for validate_modes.py: Survival Arena (SurvivalRun.gd, EnemyAffixes.gd, AffixHud.gd)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List

HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
FIRST_KEYS = {"relic", "goldenKeys", "gems"}   # what a first-ever milestone may add (SurvivalRun.on_clear)
# the affixes EnemyAffixes knows, and the numbers each takes
AFFIXES = {
    "REGEN": {"below": (0.1, 0.9), "healPct": (0.05, 0.6)},
    "GUARD": {"cut": (0.05, 0.9)},
    "FURY": {"atkMult": (1.05, 2.5)},
    "HEX": {"apDrain": (0, 3), "bleedAtk": (0.0, 0.5), "bleedTurns": (1, 5)},
    "SWIFT": {"tempo": (1.05, 2.0)},
}
# the share the desc must name, as a percent (GUARD's cut; FURY's and SWIFT's multiplier minus one; REGEN's heal and threshold)
PCT_SHOWN = {"REGEN": ["below", "healPct"], "GUARD": ["cut"], "FURY": ["atkMult"], "SWIFT": ["tempo"]}


def _num(v: Any, lo: float, hi: float) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and lo <= v <= hi


def validate_survival(doc: Dict[str, Any], icons: set, enemy_ids: set, data_dir: Path, errors: List[str]) -> None:
    sv = doc.get("survival")
    if not isinstance(sv, dict):
        errors.append("[modes] missing the 'survival' block")
        return
    ctx = "[modes.survival]"
    mains = sv.get("mains", [sv.get("main")])   # SurvivalRun.main_of draws one for each plain wave
    if not isinstance(mains, list) or not mains or any(m not in enemy_ids for m in mains):
        errors.append(f"{ctx} mains must list enemies of enemies.json")
    bosses = sv.get("bosses")
    if not isinstance(bosses, list) or not bosses or any(b not in enemy_ids for b in bosses):
        errors.append(f"{ctx} bosses must list enemies of enemies.json")
    if not isinstance(sv.get("bossEvery"), int) or sv["bossEvery"] < 2:
        errors.append(f"{ctx} bossEvery must be an integer >= 2")
    if not _num(sv.get("statScale"), 0.1, 3.0):
        errors.append(f"{ctx} statScale must be 0.1..3")
    g = sv.get("growth") or {}
    if not _num(g.get("perWave"), 0.0, 0.3) or not _num(g.get("cap"), 0.0, 10.0) or (0 < g.get("cap", 0) < 1.0):
        errors.append(f"{ctx}.growth needs perWave 0..0.3 and cap 0 (none) or 1..10")
    rc = sv.get("rules") or {}
    if not isinstance(rc.get("from"), int) or rc.get("from") < 2 or not isinstance(rc.get("every"), int) or rc.get("every") < 1:
        errors.append(f"{ctx}.rules needs integers from >= 2 and every >= 1")
    steps = sv.get("affixCount")
    last_from = 0
    if not isinstance(steps, list) or not steps:
        errors.append(f"{ctx}.affixCount must list {{from, count}} steps")
        steps = []
    for i, st in enumerate(steps):
        if not isinstance(st, dict) or not isinstance(st.get("from"), int) or st["from"] <= last_from or not isinstance(st.get("count"), int) or not 0 <= st["count"] <= len(AFFIXES):
            errors.append(f"{ctx}.affixCount[{i}] needs a rising integer from >= 1 and a count 0..{len(AFFIXES)}")
            continue
        last_from = st["from"]
    affixes = sv.get("affixes")
    if not isinstance(affixes, list) or not affixes:
        errors.append(f"{ctx} affixes must list the enemy's affixes")
        affixes = []
    if steps and isinstance(steps[-1], dict) and isinstance(steps[-1].get("count"), int) and steps[-1]["count"] > len(affixes):
        errors.append(f"{ctx}.affixCount asks for more affixes than are listed ({len(affixes)})")
    seen: set = set()
    for i, a in enumerate(affixes):
        ac = f"{ctx}.affixes[{i}]"
        if not isinstance(a, dict):
            errors.append(f"{ac} must be an object")
            continue
        aid = a.get("id")
        if aid not in AFFIXES or aid in seen:
            errors.append(f"{ac} id must be one of {sorted(AFFIXES)}, once")
            continue
        seen.add(aid)
        if not a.get("name") or not a.get("desc") or "'" in str(a.get("name")) + str(a.get("desc")):
            errors.append(f"{ac} needs a name and a desc (no apostrophes: the font lacks them)")
        if icons and a.get("icon") not in icons:
            errors.append(f"{ac} icon '{a.get('icon')}' is not a UiKit icon")
        if not HEX.match(str(a.get("color", ""))):
            errors.append(f"{ac} color must be #rrggbb")
        for k, (lo, hi) in AFFIXES[aid].items():
            if not _num(a.get(k), lo, hi):
                errors.append(f"{ac} {k} must be {lo}..{hi}")
        for k in PCT_SHOWN.get(aid, []):
            v = a.get(k)
            if _num(v, 0.0, 10.0):
                pct = f"{round((v - 1.0 if v > 1.0 else v) * 100)}%"
                if pct not in str(a.get("desc", "")):
                    errors.append(f"{ac} desc must name its {k} ({pct})")
    bt = sv.get("between") or {}
    if not _num(bt.get("healPct"), 0.0, 1.0) or not isinstance(bt.get("pickEvery"), int) or bt.get("pickEvery", 0) < 1:
        errors.append(f"{ctx}.between needs healPct 0..1 and an integer pickEvery >= 1")
    if not isinstance(bt.get("maxBlessings"), int) or bt.get("maxBlessings", 0) < 0:
        errors.append(f"{ctx}.between.maxBlessings must be an integer >= 0 (0: no cap)")
    pk = bt.get("pick") or {}
    if pk.get("blessingRarity") not in ("COMMON", "RARE", "EPIC") or not _num(pk.get("healPct"), 0.0, 1.0) or not _num(pk.get("spoilsPct"), 0.0, 2.0):
        errors.append(f"{ctx}.between.pick needs a blessingRarity, healPct 0..1 and spoilsPct 0..2")
    ms = sv.get("milestones")
    if not isinstance(ms, list) or not ms:
        errors.append(f"{ctx} milestones must list the paying waves")
        ms = []
    last = 0
    for i, m in enumerate(ms):
        mc = f"{ctx}.milestones[{i}]"
        w = m.get("wave") if isinstance(m, dict) else None
        if not isinstance(w, int) or w <= last:
            errors.append(f"{mc} wave must be an integer, rising")
            continue
        last = w
        if not _num(m.get("rewardMult"), 0.1, 10) or not isinstance(m.get("gems", 0), int) or not isinstance(m.get("goldenKeys", 0), int):
            errors.append(f"{mc} needs rewardMult 0.1..10 and whole gems / goldenKeys")
        fr = m.get("first", {})
        if not isinstance(fr, dict) or set(fr) - FIRST_KEYS:
            errors.append(f"{mc}.first may only add {sorted(FIRST_KEYS)}")
