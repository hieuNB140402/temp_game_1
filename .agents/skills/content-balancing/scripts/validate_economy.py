"""data/economy.json checks for validate_data.py (Economy.gd, RetentionSystem.gd, InventoryManager.gd; docs/ai_specs/03_data_and_signals.md).

Every economy number that is not in stages / skill_tree / lootboxes / heroes / relics / modes / equipment lives in this file; the game reads it
through DataManager.get_economy() and tools/sim/economy_sim.py reads the same file. Also: the quests' rewards."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

CURRENCIES = ("gold", "gems", "upgradeStones", "standardKeys", "goldenKeys", "hellEmber")
GEAR_RANKS = ("R", "SR", "S", "SS", "SSS")
SECTIONS = ("startWallet", "afk", "dailyLogin", "dailyAdOffers", "weeklyAdTiers", "weeklyAdWindowSeconds", "upgrade", "stageRun", "heroTrialSeconds")
AFK_KEYS = ("maxSeconds", "goldPerMinBase", "goldPerMinPerStage", "stonesPerMinBase", "stonesPerMinPerStage")
UPGRADE_KEYS = ("goldPerLevel", "stonesBase", "stonesPerLevel", "maxLevel", "relief")
RELIEF_KEYS = ("perDay", "maxMissingGold", "maxMissingStones")
STAGE_RUN_KEYS = ("eliteStones", "bloodPactFallback", "firstWin", "repeat")


def _num(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) or (isinstance(v, float) and v == int(v))


def _walk_negative(node: Any, path: str, errors: List[str]) -> None:
    """Every number in the file is >= 0, and none is a string, bool or null where a number goes (a string value is allowed only under _doc)."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "_doc":
                continue
            _walk_negative(v, f"{path}.{k}", errors)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk_negative(v, f"{path}[{i}]", errors)
    elif isinstance(node, bool) and not path.endswith((".big", ".pick")):
        errors.append(f"[economy] {path}: a number is expected, not a boolean")
    elif isinstance(node, (int, float)) and not isinstance(node, bool):
        if node < 0:
            errors.append(f"[economy] {path}: {node} is negative")
    elif isinstance(node, str) and not path.endswith((".id", ".currency", ".fastForwardOfferId", ".pickGear", ".gear", ".group", ".icon", ".title")):
        errors.append(f"[economy] {path}: {node!r} is a string; numbers are plain JSON numbers")


def _reward(row: Dict[str, Any], ctx: str, errors: List[str]) -> None:
    if row.get("currency") not in CURRENCIES:
        errors.append(f"[{ctx}] currency {row.get('currency')!r} must be one of {', '.join(CURRENCIES)}")
    if not _int(row.get("amount")) or row.get("amount", 0) <= 0:
        errors.append(f"[{ctx}] amount must be a positive whole number")


def validate_economy(data_dir: Path, errors: List[str]) -> None:
    path = data_dir / "economy.json"
    if not path.exists():
        errors.append("[economy] data/economy.json is missing")
        return
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"[economy] invalid JSON: {exc}")
        return
    for key in SECTIONS:
        if key not in doc:
            errors.append(f"[economy] missing required key '{key}'")
    _walk_negative({k: v for k, v in doc.items() if k != "_doc"}, "economy", errors)

    wallet = doc.get("startWallet", {})
    for cur in CURRENCIES:
        if not _int(wallet.get(cur)):
            errors.append(f"[economy.startWallet] {cur} must be a whole number >= 0")
    for cur in wallet:
        if cur not in CURRENCIES:
            errors.append(f"[economy.startWallet] unknown currency '{cur}'")

    afk = doc.get("afk", {})
    for key in AFK_KEYS:
        if not _num(afk.get(key)):
            errors.append(f"[economy.afk] {key} must be a number")
    if not _int(afk.get("maxSeconds")) or afk.get("maxSeconds", 0) <= 0:
        errors.append("[economy.afk] maxSeconds must be a whole number > 0")
    offer_ids = [o.get("id") for o in doc.get("dailyAdOffers", [])]
    if afk.get("fastForwardOfferId") not in offer_ids:
        errors.append("[economy.afk] fastForwardOfferId must name one of the dailyAdOffers")

    login = doc.get("dailyLogin", {})
    days = login.get("days", [])
    if len(days) != 28:
        errors.append(f"[economy.dailyLogin] days must have 28 entries, got {len(days)}")
    for i, row in enumerate(days):
        if row.get("day") != i + 1:
            errors.append(f"[economy.dailyLogin.days[{i}]] day must be {i + 1}")
        _reward(row, f"economy.dailyLogin.days[{i}]", errors)
        if "extra" in row:
            _reward(row["extra"], f"economy.dailyLogin.days[{i}].extra", errors)
    for n in login.get("newcomer", {}).get("amounts", []):
        _reward({"currency": login["newcomer"].get("currency"), "amount": n}, "economy.dailyLogin.newcomer", errors)
    last_days = 0
    for i, row in enumerate(login.get("milestones", [])):
        _reward(row, f"economy.dailyLogin.milestones[{i}]", errors)
        if not _int(row.get("days")) or row["days"] <= last_days:
            errors.append(f"[economy.dailyLogin.milestones[{i}]] days must rise")
        last_days = row.get("days", last_days)
    if not _int(login.get("repeat", {}).get("every")) or login["repeat"]["every"] < 1:
        errors.append("[economy.dailyLogin.repeat] every must be a whole number >= 1")
    _reward(login.get("repeat", {}), "economy.dailyLogin.repeat", errors)
    for key in [login.get("pickGear")] + [m["gear"] for m in login.get("milestones", []) if "gear" in m]:
        if key not in ("R", "SR", "S", "SS", "SSS"):
            errors.append(f"[economy.dailyLogin] {key!r} is not a gear rank")

    tasks = doc.get("dailyTasks", {})
    groups = [t.get("group") for t in tasks.get("pool", [])]
    count = 0
    for g, n in tasks.get("draw", {}).items():
        count += n
        if groups.count(g) < n + (1 if g == "goal" else 0):
            errors.append(f"[economy.dailyTasks] group {g} has too few tasks")
    if len({t.get("id") for t in tasks.get("pool", [])}) != len(groups) or not groups:
        errors.append("[economy.dailyTasks] the pool needs unique ids")
    for t in tasks.get("pool", []):
        if not _int(t.get("need")) or t.get("need", 0) < 1:
            errors.append(f"[economy.dailyTasks.{t.get('id')}] need must be a whole number >= 1")
    for i, row in enumerate(tasks.get("chests", [])):
        _reward(row, f"economy.dailyTasks.chests[{i}]", errors)
        if row.get("points", 0) > count * tasks.get("points", 0):
            errors.append(f"[economy.dailyTasks.chests[{i}]] a day cannot reach {row.get('points')} points")
    if not _int(login.get("adMultiplier")) or login.get("adMultiplier", 0) < 1:
        errors.append("[economy.dailyLogin] adMultiplier must be a whole number >= 1")

    seen = set()
    for i, row in enumerate(doc.get("dailyAdOffers", [])):
        ctx = f"economy.dailyAdOffers[{i}]"
        if not row.get("id") or row["id"] in seen:
            errors.append(f"[{ctx}] id must be present and unique ({row.get('id')!r})")
        seen.add(row.get("id"))
        _reward(row, ctx, errors)
        if not _int(row.get("limitPerDay")) or row.get("limitPerDay", 0) < 0:
            errors.append(f"[{ctx}] limitPerDay must be a whole number >= 0")
    if not doc.get("dailyAdOffers"):
        errors.append("[economy.dailyAdOffers] needs at least one offer (the Home + buttons read the gold and gems ones)")

    last = 0
    for i, row in enumerate(doc.get("weeklyAdTiers", [])):
        ctx = f"economy.weeklyAdTiers[{i}]"
        _reward(row, ctx, errors)
        ads = row.get("ads", 0)
        if not _int(ads) or ads <= last:
            errors.append(f"[{ctx}] ads must be a whole number above the tier before it (ascending, got {ads!r} after {last})")
        last = ads if _num(ads) else last
    if not doc.get("weeklyAdTiers"):
        errors.append("[economy.weeklyAdTiers] needs at least one tier")
    if not _int(doc.get("weeklyAdWindowSeconds")) or doc.get("weeklyAdWindowSeconds", 0) <= 0:
        errors.append("[economy] weeklyAdWindowSeconds must be a whole number > 0")

    up = doc.get("upgrade", {})
    for key in UPGRADE_KEYS:
        if key not in up:
            errors.append(f"[economy.upgrade] missing required key '{key}'")
    for key in ("goldPerLevel", "stonesBase", "stonesPerLevel"):
        if not _int(up.get(key)):
            errors.append(f"[economy.upgrade] {key} must be a whole number >= 0")
    if not _int(up.get("maxLevel")) or up.get("maxLevel", 0) < 1:
        errors.append("[economy.upgrade] maxLevel must be a whole number >= 1")
    for rank, cap in (up.get("maxLevelByRank") or {}).items():
        if rank not in GEAR_RANKS or not _int(cap) or cap < 1:
            errors.append(f"[economy.upgrade.maxLevelByRank] {rank}={cap!r}: a gear rank (R..SSS) and a whole number >= 1")
    for key in RELIEF_KEYS:
        if not _int((up.get("relief") or {}).get(key)):
            errors.append(f"[economy.upgrade.relief] {key} must be a whole number >= 0")

    run = doc.get("stageRun", {})
    for key in STAGE_RUN_KEYS:
        if key not in run:
            errors.append(f"[economy.stageRun] missing required key '{key}'")
    first = run.get("firstWin") or {}
    for key in ("goldMult", "stonesMult", "emberMult"):
        if not _num(first.get(key)) or first.get(key, 0) < 1:
            errors.append(f"[economy.stageRun.firstWin] {key} must be a number >= 1")
    for key in ("gear", "bossRelic"):
        if not _int(first.get(key)):
            errors.append(f"[economy.stageRun.firstWin] {key} must be a whole number >= 0")
    pct = (run.get("repeat") or {}).get("goldPct")
    if not _num(pct) or not 0.0 <= pct <= 1.0:
        errors.append("[economy.stageRun.repeat] goldPct must be 0..1")
    torches = doc.get("torches") or {}
    for key, least in (("max", 1), ("minutesEach", 1), ("adsPerDay", 0)):
        if not _int(torches.get(key)) or torches.get(key, -1) < least:
            errors.append(f"[economy.torches] {key} must be a whole number >= {least}")
    if not _int(run.get("eliteStones")):
        errors.append("[economy.stageRun] eliteStones must be a whole number >= 0")
    fb = run.get("bloodPactFallback") or {}
    for key in ("gold", "upgradeStones"):
        if not _int(fb.get(key)):
            errors.append(f"[economy.stageRun.bloodPactFallback] {key} must be a whole number >= 0")
    mr = doc.get("modeRewards", {})
    for key in ("goldMult", "stonesMult", "gemsMult"):
        v = mr.get(key)
        if not _num(v) or not (0 < v <= 10):
            errors.append(f"[economy.modeRewards] {key} must be a number above 0 and at most 10")
    if not _int(doc.get("heroTrialSeconds")) or doc.get("heroTrialSeconds", 0) <= 0:
        errors.append("[economy] heroTrialSeconds must be a whole number > 0")

    quests_path = data_dir / "quests.json"
    if quests_path.exists():
        ids = set()
        for i, q in enumerate(json.loads(quests_path.read_text(encoding="utf-8")).get("quests", [])):
            ctx = f"quests[{i}:{q.get('id', '?')}]"
            if not q.get("id") or q["id"] in ids:
                errors.append(f"[{ctx}] id must be present and unique")
            ids.add(q.get("id"))
            _reward(q, ctx, errors)
    stages_path = data_dir / "stages.json"
    if stages_path.exists():
        for st in json.loads(stages_path.read_text(encoding="utf-8")).get("stages", []):
            if "equipmentDropChance" in (st.get("rewards") or {}):
                errors.append(f"[stages {st.get('chapter')}-{st.get('stage')}] rewards.equipmentDropChance is gone: a first win drops economy.json stageRun.firstWin.gear pieces")
