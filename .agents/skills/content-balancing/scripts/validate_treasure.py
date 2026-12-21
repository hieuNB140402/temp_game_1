"""data/modes.json `treasure` checks for validate_modes.py: Treasure Hunt (TreasureRun.gd, TreasureMapGen.gd, TreasureEvents.gd)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

NODE_TYPES = {"BATTLE", "ELITE", "TRAP", "CHEST", "MERCHANT", "ALTAR"}
ROLES = ("NORMAL", "ELITE", "BOSS")
LOOT_KINDS = ("BATTLE", "ELITE", "BOSS", "CHEST", "TRAP_PERFECT")
CURRENCIES = ("gold", "upgradeStones", "gems", "standardKeys")
TRAP_KINDS = ("fire", "blade")   # HazardFx draws "fire", TrapFx "blade"


def _num(v: Any, lo: float, hi: float) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and lo <= v <= hi


def _span(v: Any, lo: float, hi: float) -> bool:
    return isinstance(v, list) and len(v) == 2 and all(isinstance(x, int) and lo <= x <= hi for x in v) and v[0] <= v[1]


def validate_treasure(doc: Dict[str, Any], icons: set, enemy_ids: set, stage_keys: set, equip_ids: set, errors: List[str]) -> None:
    tr = doc.get("treasure")
    if not isinstance(tr, dict):
        errors.append("[modes] missing the 'treasure' block")
        return
    ctx = "[modes.treasure]"
    for k, lo, hi in (("mapsPerDay", 1, 5), ("adMapsPerDay", 0, 5)):
        if not isinstance(tr.get(k), int) or not lo <= tr[k] <= hi:
            errors.append(f"{ctx} {k} must be an integer {lo}..{hi}")
    if not _num(tr.get("fallKeepPct"), 0.0, 1.0):
        errors.append(f"{ctx} fallKeepPct must be 0..1")
    rows = tr.get("rows")
    if not isinstance(rows, list) or len(rows) < 4:
        errors.append(f"{ctx} rows must list at least 4 rows")
        rows = []
    for i, r in enumerate(rows):
        rc = f"{ctx}.rows[{i}]"
        if i in (0, len(rows) - 1):
            want = "START" if i == 0 else "BOSS"
            if not isinstance(r, dict) or r.get("type") != want:
                errors.append(f"{rc} must be {{\"type\": \"{want}\"}}")
            continue
        if not isinstance(r, dict) or not _span(r.get("n"), 1, 3):
            errors.append(f"{rc} needs n: [min, max] within 1..3")
            continue
        w = r.get("weights")
        if not isinstance(w, dict) or not w or any(k not in NODE_TYPES or not _num(v, 0.01, 100) for k, v in w.items()):
            errors.append(f"{rc} weights must map node types {sorted(NODE_TYPES)} to positive numbers")
    if not isinstance(tr.get("maxSameInRow"), int) or not 1 <= tr["maxSameInRow"] <= 3:
        errors.append(f"{ctx} maxSameInRow must be an integer 1..3")
    if not _num(tr.get("linkReach"), 0.2, 1.0) or not _num(tr.get("extraLinkChance"), 0.0, 1.0):
        errors.append(f"{ctx} linkReach must be 0.2..1 and extraLinkChance 0..1")
    tiers = tr.get("tiers")
    if not isinstance(tiers, list) or not tiers:
        errors.append(f"{ctx} tiers must be a non-empty list")
        tiers = []
    for i, t in enumerate(tiers):
        tc = f"{ctx}.tiers[{i}]"
        if not isinstance(t, dict) or t.get("id") != i + 1:
            errors.append(f"{tc} id must be {i + 1} (tiers in order)")
            continue
        if t.get("stage") not in stage_keys:
            errors.append(f"{tc} stage '{t.get('stage')}' is not a stage")
        if not isinstance(t.get("name"), str) or not t["name"] or not isinstance(t.get("label"), str):
            errors.append(f"{tc} needs a name and a lock label")
        for k, lo, hi in (("loot", 0.5, 5.0), ("trapLeadMult", 0.5, 1.5), ("relicChance", 0.0, 0.5)):
            if not _num(t.get(k), lo, hi):
                errors.append(f"{tc} {k} must be {lo}..{hi}")
        if "statScale" in t:
            errors.append(f"{tc} statScale is gone: the tier follows the campaign node of refStage (scaleMult by role)")
        if "refStage" in t and t["refStage"] not in stage_keys:
            errors.append(f"{tc} refStage '{t['refStage']}' is not a stage")
        for k, lo, hi in (("scaleMult", 0.3, 3.0), ("shields", 0, 5)):
            m = t.get(k)
            if not isinstance(m, dict) or any(not _num(m.get(r), lo, hi) for r in ROLES):
                errors.append(f"{tc} {k} needs NORMAL, ELITE and BOSS within {lo}..{hi}")
        pools = t.get("pools")
        if not isinstance(pools, dict) or any(not isinstance(pools.get(r), list) or not pools[r] for r in ROLES):
            errors.append(f"{tc} pools needs NORMAL, ELITE and BOSS enemy lists")
        else:
            for r in ROLES:
                for e in pools[r]:
                    if e not in enemy_ids:
                        errors.append(f"{tc} pools.{r}: unknown enemy '{e}'")
        gear = t.get("gear")
        if not isinstance(gear, list) or not gear or any(g not in equip_ids for g in gear):
            errors.append(f"{tc} gear must list equipment template ids")
    loot = tr.get("loot") or {}
    for k in LOOT_KINDS:
        lk = loot.get(k)
        if not isinstance(lk, dict) or "gold" not in lk:
            errors.append(f"{ctx}.loot needs '{k}' with gold")
            continue
        for c in CURRENCIES:
            if c in lk and not _span(lk[c], 0, 5000):
                errors.append(f"{ctx}.loot.{k}.{c} must be [min, max]")
        for c in ("gemsChance", "keyChance", "gearChance"):
            if c in lk and not _num(lk[c], 0.0, 1.0):
                errors.append(f"{ctx}.loot.{k}.{c} must be 0..1")
        if "relicMult" in lk and not _num(lk["relicMult"], 0.0, 10.0):
            errors.append(f"{ctx}.loot.{k}.relicMult must be 0..10")
    ch = tr.get("chest") or {}
    if not _num(ch.get("cursedChance"), 0.0, 1.0) or not _num(ch.get("cursedMult"), 1.0, 5.0):
        errors.append(f"{ctx}.chest needs cursedChance 0..1 and cursedMult 1..5")
    tp = tr.get("traps") or {}
    if not _span(tp.get("count"), 1, 8) or not _num(tp.get("maxHpPct"), 0.01, 0.5) or not _num(tp.get("firstCueMs"), 200, 4000) or not _num(tp.get("gapMs"), 700, 4000):
        errors.append(f"{ctx}.traps needs count [min, max] 1..8, maxHpPct 0.01..0.5, firstCueMs 200..4000, gapMs 700..4000")
    kinds = tp.get("kinds")
    if not isinstance(kinds, dict) or not kinds or any(k not in TRAP_KINDS or not _num((v or {}).get("leadMs"), 350, 1500) for k, v in kinds.items()):
        errors.append(f"{ctx}.traps.kinds must map {TRAP_KINDS} to a leadMs 350..1500")
    wares = tr.get("merchant")
    seen = set()
    if not isinstance(wares, list) or not wares:
        errors.append(f"{ctx}.merchant must list wares")
        wares = []
    for i, w in enumerate(wares):
        wc = f"{ctx}.merchant[{i}]"
        if not isinstance(w, dict) or not w.get("id") or w["id"] in seen:
            errors.append(f"{wc} needs a unique id")
            continue
        seen.add(w["id"])
        if not w.get("name") or not w.get("desc") or not _num(w.get("price"), 1, 100000):
            errors.append(f"{wc} needs a name, a desc and a price")
        if icons and w.get("icon") not in icons:
            errors.append(f"{wc} icon '{w.get('icon')}' is not in UiKit's icon sheet")
        if sum(1 for k in ("healPct", "rarity", "standardKeys", "relic") if k in w) != 1:
            errors.append(f"{wc} must do one thing: healPct, rarity, standardKeys or relic")
    al = tr.get("altar") or {}
    if not _num(al.get("bloodPct"), 0.05, 0.9) or al.get("blessingRarity") not in ("COMMON", "RARE", "EPIC"):
        errors.append(f"{ctx}.altar needs bloodPct 0.05..0.9 and a blessingRarity")


def equipment_ids(data_dir: Path) -> set:
    return {str(e.get("id")) for e in json.loads((data_dir / "equipment.json").read_text(encoding="utf-8")).get("equipmentTemplates", [])}
