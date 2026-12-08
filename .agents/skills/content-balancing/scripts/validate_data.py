#!/usr/bin/env python3
"""Schema & cross-reference validator for Blade Pulse res://data/*.json files."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Set

REQUIRED_POSES = ("idle", "telegraph", "strike", "parry_dodge", "hurt", "defeated")
MANDATORY_SFX = (
    "sfx_cue_parryable.wav",
    "sfx_cue_unblockable.wav",
    "sfx_parry_clang.wav",
    "sfx_dodge_whoosh.wav",
    "sfx_guard_break.wav",
)
VALID_SLOTS = {"WEAPON", "ARMOR", "RING", "TALISMAN"}
VALID_RARITIES = {"COMMON", "RARE", "EPIC"}


def load_json(path: Path, errors: List[str]) -> Dict[str, Any]:
    if not path.exists():
        errors.append(f"Missing required JSON file: {path}")
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"Invalid JSON in {path}: {exc}")
        return {}


def check_keys(obj: Dict[str, Any], required: List[str], ctx: str, errors: List[str]) -> None:
    for key in required:
        if key not in obj:
            errors.append(f"[{ctx}] missing required field '{key}'")


def validate(data_dir: Path, assets_dir: Path | None) -> List[str]:
    errors: List[str] = []

    heroes_doc = load_json(data_dir / "heroes.json", errors)
    skills_doc = load_json(data_dir / "skills.json", errors)
    enemies_doc = load_json(data_dir / "enemies.json", errors)
    equip_doc = load_json(data_dir / "equipment.json", errors)
    boxes_doc = load_json(data_dir / "lootboxes.json", errors)
    stages_doc = load_json(data_dir / "stages.json", errors)

    skill_ids: Set[str] = set()
    for sk in skills_doc.get("skills", []):
        ctx = f"skills:{sk.get('id', '?')}"
        check_keys(sk, ["id", "name", "type", "apCost", "apGain", "damageMultiplier", "breakDamage"], ctx, errors)
        if "id" in sk:
            skill_ids.add(sk["id"])
        if "qtePrompts" in sk:
            errors.append(f"[{ctx}] deprecated 'qtePrompts' must be removed")

    hero_ids: Set[str] = set()
    for h in heroes_doc.get("heroes", []):
        ctx = f"heroes:{h.get('id', '?')}"
        check_keys(
            h,
            ["id", "name", "archetype", "unlockType", "baseStats", "basicAttackId", "counterAttackId", "skillIds"],
            ctx,
            errors,
        )
        if "id" in h:
            hero_ids.add(h["id"])
        bs = h.get("baseStats", {})
        check_keys(
            bs,
            ["maxHp", "attack", "defense", "critRate", "critDamage", "startAp", "maxAp", "parryWindowMs", "dodgeWindowMs"],
            f"{ctx}.baseStats",
            errors,
        )
        for ref_key in ("basicAttackId", "counterAttackId"):
            ref = h.get(ref_key)
            if ref and ref not in skill_ids:
                errors.append(f"[{ctx}] {ref_key}='{ref}' not found in skills.json")
        for sid in h.get("skillIds", []):
            if sid not in skill_ids:
                errors.append(f"[{ctx}] skillId '{sid}' not found in skills.json")

    enemy_ids: Set[str] = set()
    for e in enemies_doc.get("enemies", []):
        ctx = f"enemies:{e.get('id', '?')}"
        check_keys(e, ["id", "name", "tier", "baseStats", "attacks"], ctx, errors)
        if "id" in e:
            enemy_ids.add(e["id"])
        check_keys(e.get("baseStats", {}), ["maxHp", "attack", "defense", "maxBreakGauge"], f"{ctx}.baseStats", errors)
        for atk in e.get("attacks", []):
            actx = f"{ctx}.attack:{atk.get('id', '?')}"
            check_keys(atk, ["id", "intentIcon", "phase", "weight", "hits"], actx, errors)
            prev_impact = -1
            for idx, hit in enumerate(atk.get("hits", [])):
                hctx = f"{actx}.hit[{idx}]"
                check_keys(hit, ["telegraphCueMs", "impactTimeMs", "damageMultiplier", "canParry", "canDodge"], hctx, errors)
                cue = hit.get("telegraphCueMs", 0)
                imp = hit.get("impactTimeMs", 0)
                if cue >= imp:
                    errors.append(f"[{hctx}] telegraphCueMs ({cue}) must be < impactTimeMs ({imp})")
                if prev_impact >= 0 and imp <= prev_impact:
                    errors.append(f"[{hctx}] impactTimeMs ({imp}) must increase monotonically after {prev_impact}")
                prev_impact = imp

    for eq in equip_doc.get("equipmentTemplates", []):
        ctx = f"equipment:{eq.get('id', '?')}"
        check_keys(eq, ["id", "name", "slot", "baseRarity", "baseStats", "statGrowthPerLevel", "passivesByRarity"], ctx, errors)
        if eq.get("slot") not in VALID_SLOTS:
            errors.append(f"[{ctx}] invalid slot '{eq.get('slot')}'")
        if eq.get("baseRarity") not in VALID_RARITIES:
            errors.append(f"[{ctx}] invalid baseRarity '{eq.get('baseRarity')}'")

    for box in boxes_doc.get("lootboxes", []):
        ctx = f"lootboxes:{box.get('id', '?')}"
        check_keys(box, ["id", "cost", "dropWeights", "pityConfig"], ctx, errors)

    for st in stages_doc.get("stages", []):
        ctx = f"stages:ch{st.get('chapter', '?')}_st{st.get('stage', '?')}"
        check_keys(st, ["chapter", "stage", "waves", "rewards"], ctx, errors)
        for w_idx, wave in enumerate(st.get("waves", [])):
            eid = wave if isinstance(wave, str) else wave.get("enemyId")
            if eid and eid not in enemy_ids:
                errors.append(f"[{ctx}.wave[{w_idx}]] enemyId '{eid}' not found in enemies.json")

    if assets_dir is not None:
        for uid in sorted(hero_ids | enemy_ids):
            for pose in REQUIRED_POSES:
                p = assets_dir / "sprites" / "units" / uid / f"{pose}.png"
                if not p.exists():
                    errors.append(f"[assets] missing unit sprite: {p}")
        for sfx_name in MANDATORY_SFX:
            p = assets_dir / "audio" / "sfx" / sfx_name
            if not p.exists():
                errors.append(f"[assets] missing mandatory SFX: {p}")

    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate Blade Pulse JSON configs and optional assets.")
    parser.add_argument("--data-dir", default="data", help="Path to res://data directory")
    parser.add_argument("--check-assets", default=None, help="Optional path to assets directory to verify sprites & SFX")
    args = parser.parse_args()

    errs = validate(Path(args.data_dir), Path(args.check_assets) if args.check_assets else None)
    if errs:
        print(f"Validation FAILED with {len(errs)} error(s):")
        for e in errs:
            print(f"  - {e}")
        sys.exit(1)
    print("Validation PASSED with 0 errors.")


if __name__ == "__main__":
    main()
