"""data/modes.json `bossrush` checks for validate_modes.py: Boss Rush (BossRushRun.gd, BossRushOverlay.gd)."""

from __future__ import annotations

import re
from typing import Any, Dict, List

HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
FIRST_KEYS = {"relic", "goldenKeys", "gems"}   # what a first clear may add (BossRushRun.finish)
STATS = ("maxHp", "attack", "defense", "maxBreakGauge")


def _num(v: Any, lo: float, hi: float) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and lo <= v <= hi


def validate_bossrush(doc: Dict[str, Any], icons: set, enemy_ids: set, errors: List[str]) -> None:
    br = doc.get("bossrush")
    if not isinstance(br, dict):
        errors.append("[modes] missing the 'bossrush' block")
        return
    ctx = "[modes.bossrush]"
    bosses = br.get("bosses")
    if not isinstance(bosses, list) or not bosses:
        errors.append(f"{ctx} bosses must list at least one enemy")
        bosses = []
    for eid in bosses:
        if eid not in enemy_ids:
            errors.append(f"{ctx}.bosses enemy '{eid}' is not in enemies.json")
    if len(set(bosses)) != len(bosses):
        errors.append(f"{ctx}.bosses has a repeat")
    mx = br.get("maxBosses")
    if not isinstance(mx, int) or not 2 <= mx <= 5:
        errors.append(f"{ctx} maxBosses must be an integer 2..5")
    fin = br.get("finale")
    if not isinstance(fin, dict):
        errors.append(f"{ctx} needs a finale")
        fin = {}
    if fin.get("enemyId") not in enemy_ids:
        errors.append(f"{ctx}.finale enemyId '{fin.get('enemyId')}' is not in enemies.json")
    if fin.get("enemyId") in bosses:
        errors.append(f"{ctx}.finale is also in bosses")
    if not str(fin.get("title", "")).strip():
        errors.append(f"{ctx}.finale needs a title")
    if not HEX.match(str(fin.get("tint", ""))):
        errors.append(f"{ctx}.finale tint must be #rrggbb")
    if not (isinstance(fin.get("shieldBonus", 0), int) and 0 <= fin.get("shieldBonus", 0) <= 3):
        errors.append(f"{ctx}.finale shieldBonus must be an integer 0..3")
    en = fin.get("enemy", {})
    bs = en.get("baseStats") if isinstance(en, dict) else None
    if bs is not None and not (isinstance(bs, dict) and all(_num(bs.get(k), 1, 5000) for k in STATS)):
        errors.append(f"{ctx}.finale enemy.baseStats needs {', '.join(STATS)} (1..5000)")
    if isinstance(en, dict):
        if "phase2ThresholdHpRatio" in en and not _num(en["phase2ThresholdHpRatio"], 0.1, 0.9):
            errors.append(f"{ctx}.finale enemy.phase2ThresholdHpRatio must be 0.1..0.9")
        fz = en.get("frenzy")
        if fz is not None and not (isinstance(fz, dict) and isinstance(fz.get("phase"), int) and _num(fz.get("speed"), 1.0, 2.0)):
            errors.append(f"{ctx}.finale enemy.frenzy needs an integer phase and a speed 1..2")
    if not _num(br.get("statScale"), 0.5, 2.0):
        errors.append(f"{ctx} statScale must be 0.5..2")
    pick = br.get("pick") or {}
    if pick.get("blessingRarity") not in ("COMMON", "RARE", "EPIC"):
        errors.append(f"{ctx}.pick blessingRarity must be COMMON, RARE or EPIC")
    if not _num(pick.get("healPct"), 0.05, 1.0) or not _num(pick.get("spoilsPct"), 0.0, 3.0):
        errors.append(f"{ctx}.pick needs healPct 0.05..1 and spoilsPct 0..3")
    variants = br.get("variants")
    if not isinstance(variants, list) or not variants:
        errors.append(f"{ctx} variants must list at least one")
        return
    ids = [v.get("id") for v in variants]
    if "NORMAL" not in ids:
        errors.append(f"{ctx}.variants needs NORMAL")
    if len(set(ids)) != len(ids):
        errors.append(f"{ctx}.variants has a repeated id")
    n_curses = len(doc.get("curses", []))
    for i, v in enumerate(variants):
        vc = f"{ctx}.variants[{i}]"
        for k in ("name", "desc"):
            if not str(v.get(k, "")).strip():
                errors.append(f"{vc} needs '{k}'")
        if icons and v.get("icon") not in icons:   # empty outside the project (the check is skipped, as the other modes do)
            errors.append(f"{vc} icon '{v.get('icon')}' is not a UI icon")
        if not HEX.match(str(v.get("color", ""))):
            errors.append(f"{vc} color must be #rrggbb")
        if "statScale" in v and not _num(v["statScale"], 0.5, 2.0):
            errors.append(f"{vc} statScale must be 0.5..2")
        if "enemyTempo" in v and not _num(v["enemyTempo"], 1.0, 1.6):
            errors.append(f"{vc} enemyTempo must be 1..1.6")
        if "curses" in v and not (isinstance(v["curses"], int) and 1 <= v["curses"] <= min(5, n_curses)):
            errors.append(f"{vc} curses must be an integer 1..5, at most the number of Curses")
        if not _num(v.get("rewardMult"), 0.1, 6.0):
            errors.append(f"{vc} rewardMult must be 0.1..6")
        if not (isinstance(v.get("gems"), int) and 0 <= v["gems"] <= 500):
            errors.append(f"{vc} gems must be an integer 0..500")
        fc = v.get("firstClear", {})
        if not isinstance(fc, dict) or not fc or set(fc) - FIRST_KEYS:
            errors.append(f"{vc} firstClear must hold some of {sorted(FIRST_KEYS)}")
        need = v.get("needs")
        if need is not None and (need not in ids or need == v.get("id")):
            errors.append(f"{vc} needs '{need}' is not another variant")
