"""data/relics.json checks for validate_data.py: the Relics (RelicVault.gd, RelicEffects.gd) and their slots, costs and drops."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List

RARITIES = ("COMMON", "RARE", "EPIC")
# RelicEffects.gd: the hook keys a Relic's effect can carry, with their fields; "bonuses" go through RunEffects.mods().
HOOKS = {
    "perfectParryBreak": {"break"}, "perfectParryStrike": {"atk", "engrave"}, "perfectDodge": {"ap", "dmg"},
    "counter": {"dmg", "break"}, "stanceDealt": {"stances", "dmg"}, "basicBleed": {"atk", "turns"},
    "bleedBreak": {"break"}, "bleedHeal": {"heal"}, "reflect": {"pct"},
}
BONUS_KEYS = {"atkPct", "defPct", "maxHpPct", "critRate", "critDamage", "breakMult", "lifestealRatio", "karmaBurnPct", "executeThreshold", "executeGoldPct"}
STANCES = {"ASH", "INFERNO", "PURGATORY", "REALM"}
DROP_ROLES = {"ELITE", "BOSS", "CHAPTER_BOSS"}


def _icons(root: Path) -> set:
    """UiKit.ICON_NAMES; empty (the icon check is skipped) when the data is validated outside the project."""
    kit = root / "scenes" / "ui" / "UiKit.gd"
    if not kit.exists():
        return set()
    src = kit.read_text(encoding="utf-8")
    m = re.search(r"ICON_NAMES: Array\[String\] = \[(.*?)\]", src, re.S)
    return set(re.findall(r'"([a-z_]+)"', m.group(1))) if m else set()


def _leaves(d: Dict[str, Any], out: Dict[str, Any]) -> None:
    for k, v in d.items():
        if isinstance(v, dict):
            _leaves(v, out)
        else:
            out[k] = v


def validate_relics(data_dir: Path, stage_keys: set, taken_names: set, errors: List[str]) -> None:
    path = data_dir / "relics.json"
    if not path.exists():
        errors.append("[relics] data/relics.json is missing")
        return
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        errors.append(f"[relics] bad JSON: {e}")
        return
    max_lvl = doc.get("maxLevel")
    if not isinstance(max_lvl, int) or not 1 <= max_lvl <= 10:
        errors.append("[relics] maxLevel must be an int 1..10")
        return
    last_floor = 0
    for i, s in enumerate(doc.get("slots", [])):
        if s.get("unlock") == "stage":
            if s.get("stageKey") not in stage_keys:
                errors.append(f"[relics] slots[{i}] stageKey '{s.get('stageKey')}' is no stage")
        elif s.get("unlock") == "abyssFloor":
            if not isinstance(s.get("floor"), int) or s["floor"] <= last_floor:
                errors.append(f"[relics] slots[{i}] floor must rise slot by slot")
            else:
                last_floor = s["floor"]
        else:
            errors.append(f"[relics] slots[{i}] unlock must be 'stage' or 'abyssFloor'")
        if not s.get("label"):
            errors.append(f"[relics] slots[{i}] needs a label")
    for r in RARITIES:
        steps = doc.get("upgradeCost", {}).get(r, [])
        if len(steps) != max_lvl - 1:
            errors.append(f"[relics] upgradeCost.{r} needs {max_lvl - 1} steps")
        prev = (0, 0)
        for j, c in enumerate(steps):
            cur = (c.get("upgradeStones", 0), c.get("gold", 0))
            if not all(isinstance(x, int) and x > 0 for x in cur) or cur[0] < prev[0] or cur[1] < prev[1]:
                errors.append(f"[relics] upgradeCost.{r}[{j}] must be positive and never cheaper than the step before")
            prev = cur
        if not isinstance(doc.get("duplicateEmber", {}).get(r), int) or doc["duplicateEmber"][r] <= 0:
            errors.append(f"[relics] duplicateEmber.{r} must be a positive int")
    for role, d in doc.get("drops", {}).items():
        if role not in DROP_ROLES:
            errors.append(f"[relics] drops: unknown role '{role}'")
        if not isinstance(d.get("chance"), (int, float)) or not 0.0 <= d["chance"] <= 1.0:
            errors.append(f"[relics] drops.{role}.chance must be 0..1")
        w = d.get("weights", {})
        if not w or any(k not in RARITIES or not isinstance(v, (int, float)) or v < 0 for k, v in w.items()) or sum(w.values()) <= 0:
            errors.append(f"[relics] drops.{role}.weights must weigh the rarities")
    ids, names = set(), set()
    icons = _icons(data_dir.parent)
    for i, rel in enumerate(doc.get("relics", [])):
        rid = rel.get("id", "")
        ctx = f"[relics] {rid or i}"
        if not rid.startswith("rl_") or rid in ids:
            errors.append(f"{ctx}: id must start with rl_ and be unique")
        ids.add(rid)
        name = rel.get("name", "")
        if not name or name in names or name in taken_names:
            errors.append(f"{ctx}: name '{name}' is empty or already used by a Relic, Blessing or gear")
        names.add(name)
        if rel.get("rarity") not in RARITIES:
            errors.append(f"{ctx}: rarity must be one of {RARITIES}")
        if icons and rel.get("icon") not in icons:
            errors.append(f"{ctx}: icon '{rel.get('icon')}' is not in UiKit.ICON_NAMES")
        eff = rel.get("effect", {})
        if not eff:
            errors.append(f"{ctx}: no effect")
        for k, v in eff.items():
            if k == "bonuses":
                for b in v:
                    if b not in BONUS_KEYS:
                        errors.append(f"{ctx}: unknown bonus '{b}'")
            elif k not in HOOKS:
                errors.append(f"{ctx}: unknown effect '{k}'")
            else:
                for f in v:
                    if f not in HOOKS[k]:
                        errors.append(f"{ctx}: {k} has no field '{f}'")
                if "stances" in v and not set(v["stances"]) <= STANCES:
                    errors.append(f"{ctx}: unknown stance in {v['stances']}")
        leaves: Dict[str, Any] = {}
        _leaves(eff, leaves)
        for k, v in leaves.items():
            if isinstance(v, list) and v and all(isinstance(x, (int, float)) for x in v) and len(v) != max_lvl:
                errors.append(f"{ctx}: '{k}' lists {len(v)} values, not one per level ({max_lvl})")
        for key in re.findall(r"\{(\w+)%?\}", rel.get("desc", "")):
            if key not in leaves:
                errors.append(f"{ctx}: the text names {{{key}}}, which the effect does not have")
    first = doc.get("firstRelic", {})
    if first and (first.get("id") not in ids or first.get("stageKey") not in stage_keys):
        errors.append("[relics] firstRelic must name a Relic and a stage")
