"""data/modes.json `bounty` checks for validate_modes.py: Bounty Hunt (BountyRun.gd, BountyWatch.gd)."""

from __future__ import annotations

import re
from typing import Any, Dict, List

COUNTED = {"turns": (2, 30), "hits": (0, 20), "perfects": (1, 12)}   # BountyWatch counts these; the number is per tier
KILL = {"execution"}   # checked on the kill
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def _num(v: Any, lo: float, hi: float) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and lo <= v <= hi


def validate_bounty(doc: Dict[str, Any], icons: set, enemy_ids: set, errors: List[str]) -> None:
    bo = doc.get("bounty")
    if not isinstance(bo, dict):
        errors.append("[modes] missing the 'bounty' block")
        return
    ctx = "[modes.bounty]"
    targets = bo.get("targets")
    if not isinstance(targets, list) or not targets:
        errors.append(f"{ctx} targets must list at least one enemy")
        targets = []
    for eid in targets:
        if eid not in enemy_ids:
            errors.append(f"{ctx}.targets enemy '{eid}' is not in enemies.json")
    if len(set(targets)) != len(targets):
        errors.append(f"{ctx}.targets has a repeat")
    tiers = bo.get("tiers")
    if not isinstance(tiers, list) or not 1 <= len(tiers) <= 5:
        errors.append(f"{ctx} tiers must list 1..5 tiers")
        tiers = []
    tier_ids = []
    for i, t in enumerate(tiers):
        tc = f"{ctx}.tiers[{i}]"
        tid = t.get("id")
        if not isinstance(tid, str) or not tid:
            errors.append(f"{tc} needs an id")
        tier_ids.append(tid)
        if not str(t.get("name", "")).strip():
            errors.append(f"{tc} needs a name")
        if not _num(t.get("statScale"), 0.5, 2.0):
            errors.append(f"{tc} statScale must be 0.5..2.0")
        if not isinstance(t.get("conditions"), int) or not 1 <= t["conditions"] <= 3:
            errors.append(f"{tc} conditions must be an integer 1..3")
        if not _num(t.get("rewardMult"), 0.1, 5.0):
            errors.append(f"{tc} rewardMult must be 0.1..5")
        if not isinstance(t.get("hellEmber", 0), int) or not 0 <= t.get("hellEmber", 0) <= 50:
            errors.append(f"{tc} hellEmber must be a whole number 0..50")
        if "gems" in t and not (isinstance(t["gems"], int) and 0 <= t["gems"] <= 500):
            errors.append(f"{tc} gems must be an integer 0..500")
        if not HEX.match(str(t.get("color", ""))):
            errors.append(f"{tc} color must be #rrggbb")
    if len(set(tier_ids)) != len(tier_ids):
        errors.append(f"{ctx}.tiers has a repeated id")
    if targets and len(tiers) > len(targets):
        errors.append(f"{ctx} more tiers than targets: a target would be wanted twice a day")
    curse_ids = {c.get("id") for c in doc.get("curses", [])}
    traits = bo.get("traits")
    if not isinstance(traits, list) or len(traits) < max(1, len(tiers)):
        errors.append(f"{ctx} traits must list at least one a tier")
        traits = []
    seen = set()
    for i, t in enumerate(traits):
        tc = f"{ctx}.traits[{i}]"
        if not str(t.get("id", "")).startswith("bt_") or t.get("id") in seen:
            errors.append(f"{tc} id must start with 'bt_' and be unique")
        seen.add(t.get("id"))
        if not str(t.get("epithet", "")).strip():
            errors.append(f"{tc} needs an epithet")
        if not HEX.match(str(t.get("tint", ""))):
            errors.append(f"{tc} tint must be #rrggbb")
        if "curse" in t:
            if t["curse"] not in curse_ids:
                errors.append(f"{tc} curse '{t['curse']}' is not in modes.curses")
        else:
            for k in ("name", "desc", "icon"):
                if not str(t.get(k, "")).strip():
                    errors.append(f"{tc} without a curse needs '{k}'")
            if not (isinstance(t.get("shieldBonus"), int) and 1 <= t["shieldBonus"] <= 4):
                errors.append(f"{tc} without a curse needs shieldBonus 1..4")
        if icons and "icon" in t and t["icon"] not in icons:
            errors.append(f"{tc} icon '{t['icon']}' is not in UiKit.ICON_NAMES")
    rule_ids = {r.get("id") for r in (doc.get("trial") or {}).get("rules", []) if "id" in r}
    conds = bo.get("conditions")
    if not isinstance(conds, list) or not conds:
        errors.append(f"{ctx} conditions must not be empty")
        conds = []
    cids = {c.get("id") for c in conds}
    for i, c in enumerate(conds):
        cc = f"{ctx}.conditions[{i}:{c.get('id', '?')}]"
        cid = c.get("id")
        allowed = c.get("tiers", tier_ids)
        for t in allowed:
            if t not in tier_ids:
                errors.append(f"{cc} tier '{t}' is not a tier")
        for x in c.get("excludes", []):
            if x not in cids:
                errors.append(f"{cc} excludes unknown condition '{x}'")
        if "rule" in c:
            if c["rule"] not in rule_ids:
                errors.append(f"{cc} rule '{c['rule']}' is not a Trial Tower rule with an id")
            continue
        if cid not in COUNTED and cid not in KILL:
            errors.append(f"{cc} BountyWatch does not know '{cid}' (counted: {sorted(COUNTED)}, on the kill: {sorted(KILL)})")
            continue
        for k in ("name", "desc", "icon"):
            if not str(c.get(k, "")).strip():
                errors.append(f"{cc} needs '{k}'")
        if icons and c.get("icon") not in icons:
            errors.append(f"{cc} icon '{c.get('icon')}' is not in UiKit.ICON_NAMES")
        if cid in COUNTED:
            lo, hi = COUNTED[cid]
            if "%d" not in str(c.get("desc", "")) or ("short" in c and "%d" not in str(c["short"])):
                errors.append(f"{cc} desc (and short, if any) must hold %d for its number")
            n = c.get("n") or {}
            for t in allowed:
                if not (isinstance(n.get(t), int) and lo <= n[t] <= hi):
                    errors.append(f"{cc} n.{t} must be an integer {lo}..{hi}")
    for t in tier_ids:   # every tier must be able to draw its conditions
        need = next((x.get("conditions", 1) for x in tiers if x.get("id") == t), 1)
        pool = [c for c in conds if t in c.get("tiers", tier_ids)]
        if len(pool) < need:
            errors.append(f"{ctx} tier {t} draws {need} conditions from only {len(pool)}")
    ac = bo.get("allClear")
    if not isinstance(ac, dict) or not ac:
        errors.append(f"{ctx} allClear must give something")
    else:
        for k, v in ac.items():
            if k not in ("gold", "upgradeStones", "gems", "goldenKeys") or not (isinstance(v, int) and 0 < v <= 1000):
                errors.append(f"{ctx}.allClear {k} must be a currency with an integer 1..1000")
