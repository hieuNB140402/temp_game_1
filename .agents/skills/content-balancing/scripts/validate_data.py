#!/usr/bin/env python3
"""Schema & cross-reference validator for Blade Pulse res://data/*.json files."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Set

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_relics import validate_relics  # noqa: E402
from validate_modes import validate_modes, validate_rules  # noqa: E402
from validate_economy import validate_economy  # noqa: E402
from validate_shop import validate_shop  # noqa: E402

REQUIRED_POSES = ("idle", "telegraph", "strike", "parry_dodge", "hurt", "defeated")
MANDATORY_SFX = (
    "sfx_cue_parryable.wav",
    "sfx_cue_unblockable.wav",
    "sfx_parry_clang.wav",
    "sfx_dodge_whoosh.wav",
    "sfx_guard_break.wav",
)
VALID_SLOTS = {"WEAPON", "ARMOR", "RING", "TALISMAN"}
VALID_RARITIES = {"COMMON", "RARE", "EPIC"}   # blessings and Relics
UNIT_RANKS = {"B", "A", "S", "SS"}   # heroes and enemies (SS: the last boss) (docs/ai_specs/10_redesign.md section 2)
GEAR_RANKS = ["R", "SR", "S", "SS", "SSS"]   # gear: the rank belongs to the item
GEAR_SIGNATURES = {"BLOOD_OATH", "MOONWOUND", "LINGERING_FLAME", "HEARTPIERCER", "BLOOD_WARD", "NIGHT_COVER", "SANCTUM_GRACE", "DEMON_THORNS", "BLOODTHIRST",
                   "STAR_CLUSTER", "ABYSS_CALL", "VIOLET_THORNS", "RISING_FURY", "BROKEN_GUARD", "SOUL_DRAIN", "YIN_YANG"}
VALID_MUTATORS = {"NONE", "POISON_MIASMA", "BLIND_FOG", "INFERNAL_GROUND", "BLOOD_SACRIFICE", "FROZEN_SOUL", "VOID_CURSE", "HOLLOW_MOON", "BLACK_FLAME"}
# RunEffects (scenes/battle/RunEffects.gd): the events a trigger can listen to, and the actions it can take.
EFFECT_EVENTS = {"turn_start", "parry"}
EFFECT_ACTIONS = {"loseMaxHpPct", "healMaxHpPct", "gainAp", "cleanse"}
EFFECT_FILTERS = {"on", "side", "perfect"}
EFFECT_BONUS_KEYS = {"atkPct", "defPct", "maxHpPct", "critRate", "critDamage", "parryWindowMs", "breakMult", "lifestealRatio", "goldPct"}
# Blessings (docs/ai_specs/10_redesign.md section 5): small numbers, none heals. The engine still supports lifestealRatio / healMaxHpPct (skills, POISON_MIASMA).
BLESSING_MAX_BONUS = {"atkPct": 0.15, "defPct": 0.15, "maxHpPct": 0.15, "critRate": 0.15, "critDamage": 0.15, "goldPct": 0.15, "breakMult": 0.15, "parryWindowMs": 20}
BLESSING_PER_RARITY = 4
BLESSING_MODES = {"STAGE", "ABYSS", "TRIAL", "TREASURE", "BOUNTY", "BOSSRUSH", "SURVIVAL"}
# expedition.json `crossroads`: key -> (type, min, max). The Campfire and the Bonfire heal a little, the Altar costs a share of current HP.
CROSSROADS_KEYS = {"campfireHealPct": (float, 0.0, 0.15), "bonfireHealPct": (float, 0.0, 0.25), "bonfireAp": (int, 0, 5),
                   "altarHpCostPct": (float, 0.0, 0.5), "merchantGold": (int, 1, 500), "merchantAp": (int, 0, 5)}
VALID_NODE_TYPES = {"BATTLE", "EVENT", "REST"}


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
    exp_doc = load_json(data_dir / "expedition.json", errors)

    skill_ids: Set[str] = set()
    skill_by_id: Dict[str, dict] = {}
    for sk in skills_doc.get("skills", []):
        ctx = f"skills:{sk.get('id', '?')}"
        check_keys(sk, ["id", "name", "type", "apCost", "apGain", "damageMultiplier", "breakDamage"], ctx, errors)
        if int(sk.get("hits", 1)) > 1:   # each blow lands by itself (HitChain)
            at = sk.get("hitMs", [])
            if len(at) != sk["hits"] or any(b <= x for x, b in zip(at, at[1:])):
                errors.append(f"{ctx}: hitMs needs one rising time (ms) for each of its {sk['hits']} hits")
        if "hitShare" in sk and (len(sk["hitShare"]) != sk.get("hits", 1) or any(not isinstance(v, (int, float)) or v <= 0 for v in sk["hitShare"])):
            errors.append(f"{ctx}: hitShare needs one weight above 0 for each hit")
        if "id" in sk:
            skill_ids.add(sk["id"])
            skill_by_id[sk["id"]] = sk
        if "qtePrompts" in sk:
            errors.append(f"[{ctx}] deprecated 'qtePrompts' must be removed")

    hero_ids: Set[str] = set()
    for h in heroes_doc.get("heroes", []):
        ctx = f"heroes:{h.get('id', '?')}"
        check_keys(
            h,
            ["id", "name", "archetype", "rank", "unlockType", "baseStats", "basicAttackId", "counterAttackId", "skillIds"],
            ctx,
            errors,
        )
        if h.get("rank") not in UNIT_RANKS:
            errors.append(f"[{ctx}] rank must be one of B, A, S, got {h.get('rank')!r}")
        if h.get("unlockType") not in ("FREE", "GEMS"):
            errors.append(f"[{ctx}] unlockType must be FREE or GEMS (there is no IAP), got {h.get('unlockType')!r}")
        if h.get("unlockType") == "GEMS" and not (isinstance(h.get("unlockCost"), int) and h["unlockCost"] > 0):
            errors.append(f"[{ctx}] a GEMS hero needs a positive integer unlockCost")
        if "iapProductId" in h:
            errors.append(f"[{ctx}] iapProductId must be removed: there is no IAP")
        if "id" in h:
            hero_ids.add(h["id"])
        bs = h.get("baseStats", {})
        check_keys(
            bs,
            ["maxHp", "attack", "defense", "critRate", "critDamage", "startAp", "maxAp", "parryWindowMs", "dodgeWindowMs"],
            f"{ctx}.baseStats",
            errors,
        )
        if "executionId" in h:
            ex = skill_by_id.get(h["executionId"])
            if ex is not None and not (ex.get("type") == "EXECUTION" and ex.get("execution") is True and int(ex.get("apCost", 0)) == 0):
                errors.append(f"[hero {h.get('id')}] executionId must name an EXECUTION skill with execution: true and apCost 0")
        for ref_key in ("basicAttackId", "counterAttackId", "executionId"):
            ref = h.get(ref_key)
            if ref and ref not in skill_ids:
                errors.append(f"[{ctx}] {ref_key}='{ref}' not found in skills.json")
        for sid in h.get("skillIds", []):
            if sid not in skill_ids:
                errors.append(f"[{ctx}] skillId '{sid}' not found in skills.json")

    if not hero_ids:
        errors.append("[heroes] the game needs at least one hero")
    if sum(1 for h in heroes_doc.get("heroes", []) if h.get("unlockType") == "FREE") != 1:
        errors.append("[heroes] exactly one hero is free at the start (the default hero)")
    for c in heroes_doc.get("comingSoon", []):
        if c.get("rank") not in UNIT_RANKS or not c.get("id") or c.get("id") in hero_ids:
            errors.append(f"[heroes.comingSoon:{c.get('id', '?')}] needs a new id and a rank B, A or S")
    for r in heroes_doc.get("retiredHeroes", []):
        rctx = f"heroes.retiredHeroes:{r.get('id', '?')}"
        if r.get("id") in hero_ids:
            errors.append(f"[{rctx}] a retired hero is still in heroes[]")
        for cur, amount in (r.get("refund") or {}).items():
            if cur not in ("gold", "gems", "upgradeStones", "standardKeys", "goldenKeys", "hellEmber") or not isinstance(amount, int) or amount <= 0:
                errors.append(f"[{rctx}] refund {cur}={amount!r}: a known currency and a positive int")

    for sk in skills_doc.get("skills", []):
        if not isinstance(sk.get("leap", False), bool):
            errors.append(f"[skills:{sk.get('id', '?')}] leap must be true or false")

    enemy_ids: Set[str] = set()
    for e in enemies_doc.get("enemies", []):
        ctx = f"enemies:{e.get('id', '?')}"
        check_keys(e, ["id", "name", "tier", "rank", "baseStats", "attacks"], ctx, errors)
        if e.get("rank") not in UNIT_RANKS:
            errors.append(f"[{ctx}] rank must be one of B, A, S, got {e.get('rank')!r}")
        if "id" in e:
            enemy_ids.add(e["id"])
        check_keys(e.get("baseStats", {}), ["maxHp", "attack", "defense", "maxBreakGauge"], f"{ctx}.baseStats", errors)
        rig_anims = _rig_anims(data_dir, e.get("id", ""))
        if e.get("frenzy") is not None and (not isinstance(e["frenzy"], dict) or not 1.0 <= float(e["frenzy"].get("speed", 0)) <= 2.0):
            errors.append(f"[{ctx}] frenzy needs {{phase, speed}} with speed in 1..2")
        ch = e.get("change")   # the scene of his second form (EnemyMoves)
        if ch is not None and (not isinstance(ch, dict) or not 0 < int(ch.get("ms", 0)) <= 6000 or (rig_anims is not None and ch.get("clip") not in rig_anims)):
            errors.append(f"[{ctx}] change needs {{clip, ms}}: a clip of the enemy's rig.json and at most 6000 ms")
        _check_passives(e.get("passives"), ctx, errors)
        for atk in e.get("attacks", []):
            actx = f"{ctx}.attack:{atk.get('id', '?')}"
            if not isinstance(atk.get("heavy", False), bool):
                errors.append(f"[{actx}] heavy must be true or false")
            special = "opener" in atk or "reactTo" in atk   # EnemyMoves: never rolled, so no weight
            check_keys(atk, ["id", "intentIcon", "phase", "hits"] + ([] if special else ["weight"]), actx, errors)
            for sid in atk.get("reactTo", []):
                if sid not in skill_ids:
                    errors.append(f"[{actx}] reactTo names an unknown skill '{sid}'")
            if atk.get("approach", "walk") not in ("walk", "dash", "path", "march", "none"):
                errors.append(f"[{actx}] approach must be walk, dash, path, march or none")
            if int(atk.get("maxPhase", 99)) < int(atk.get("phase", 1)):
                errors.append(f"[{actx}] maxPhase below phase")
            for hit in atk.get("hits", []):
                clip = hit.get("clip", "")
                if clip and rig_anims is not None and clip not in rig_anims:
                    errors.append(f"[{actx}] hit clip '{clip}' is not in the enemy's rig.json")
            prev_impact = -1
            for idx, hit in enumerate(atk.get("hits", [])):
                hctx = f"{actx}.hit[{idx}]"
                check_keys(hit, ["telegraphCueMs", "impactTimeMs", "damageMultiplier", "canParry", "canDodge"], hctx, errors)
                if hit.get("kind") not in ("at", "roar", "grab", "breath", "below", "field", "silver"):
                    errors.append(f"[{hctx}] kind must say what the blow is: at (it comes at the hero), roar, grab, breath, below, field or silver (spec 01, 'What can be parried')")
                elif hit.get("canParry") is not (hit["kind"] == "at"):
                    errors.append(f"[{hctx}] a blow of the kind '{hit['kind']}' has canParry {str(hit['kind'] == 'at').lower()}: only what comes at the hero can be parried")
                if hit.get("canDodge") is not True:
                    errors.append(f"[{hctx}] canDodge must be true: every blow can be dodged (only a mode's own rule seals the dodge)")
                if not isinstance(hit.get("rend", False), bool):
                    errors.append(f"[{hctx}] rend must be true or false")
                if hit.get("approach", "walk") not in ("walk", "dash", "path", "march", "none"):
                    errors.append(f"[{hctx}] approach must be walk, dash, path, march or none")
                if "path" in (hit.get("approach"), atk.get("approach")):   # [[s from the impact, px from the hero], ...], in order, running through the blow
                    line = hit.get("path", [])
                    if len(line) < 2 or any(len(p) != 2 for p in line) or [p[0] for p in line] != sorted(p[0] for p in line) or not line[0][0] < 0 <= line[-1][0]:
                        errors.append(f"[{hctx}] 'path' must run in order from before the blow to after it")
                if "march" in (hit.get("approach"), atk.get("approach")):   # [[s from the impact, share of the way], ...], there by the blow
                    way = hit.get("march", [])
                    if not way or [v[0] for v in way] != sorted(v[0] for v in way) or way[-1][0] > 0 or way[-1][1] != 1.0:
                        errors.append(f"[{hctx}] march needs keys in time order that end at 1.0 before the impact")
                cue = hit.get("telegraphCueMs", 0)
                imp = hit.get("impactTimeMs", 0)
                if cue >= imp:
                    errors.append(f"[{hctx}] telegraphCueMs ({cue}) must be < impactTimeMs ({imp})")
                feint = int(hit.get("feintOffsetMs", 0))
                if feint > 0 and (feint < 300 or imp - feint <= cue):
                    errors.append(f"[{hctx}] invalid feintOffsetMs ({feint}) for cue={cue}, impact={imp}")
                if prev_impact >= 0 and imp <= prev_impact:
                    errors.append(f"[{hctx}] impactTimeMs ({imp}) must increase monotonically after {prev_impact}")
                prev_impact = imp

    validate_gear(equip_doc, errors)

    for box in boxes_doc.get("lootboxes", []):
        ctx = f"lootboxes:{box.get('id', '?')}"
        check_keys(box, ["id", "cost", "dropWeights", "pityConfig"], ctx, errors)
        weights = box.get("dropWeights", {})
        for r in weights:
            if r not in GEAR_RANKS:
                errors.append(f"[{ctx}] dropWeights has an unknown rank '{r}'")
        if abs(sum(float(v) for v in weights.values()) - 100.0) > 1e-6:
            errors.append(f"[{ctx}] dropWeights are percents and must add up to 100, got {sum(float(v) for v in weights.values())}")
        pity = box.get("pityConfig", {})
        if pity and (pity.get("guaranteedRank") not in GEAR_RANKS or int(pity.get("maxPulls", 0)) < 1):
            errors.append(f"[{ctx}] pityConfig needs a guaranteedRank (R..SSS) and maxPulls >= 1")

    stage_before = set()   # the owner: two stages in a row share no enemy
    for st in stages_doc.get("stages", []):
        ctx = f"stages:ch{st.get('chapter', '?')}_st{st.get('stage', '?')}"
        check_keys(st, ["chapter", "stage", "waves", "rewards"], ctx, errors)
        mut = st.get("mutator", "NONE")
        if mut not in VALID_MUTATORS:
            errors.append(f"[{ctx}] invalid mutator '{mut}'")
        for w_idx, wave in enumerate(st.get("waves", [])):
            eid = wave if isinstance(wave, str) else wave.get("enemyId")
            if eid and eid not in enemy_ids:
                errors.append(f"[{ctx}.wave[{w_idx}]] enemyId '{eid}' not found in enemies.json")
        nodes = st.get("nodes", [])
        if nodes:
            if not (5 <= len(nodes) <= 7):
                errors.append(f"[{ctx}] expedition nodes length ({len(nodes)}) must be 5..7")
            for n_idx, nd in enumerate(nodes):
                ntype = nd.get("type", "")
                if ntype not in VALID_NODE_TYPES:
                    errors.append(f"[{ctx}.node[{n_idx}]] invalid node type '{ntype}'")
                if ntype == "BATTLE":
                    neid = nd.get("enemyId", "")
                    if neid not in enemy_ids:
                        errors.append(f"[{ctx}.node[{n_idx}]] enemyId '{neid}' not found in enemies.json")
                    if "enemyPool" in nd:
                        errors.append(f"[{ctx}.node[{n_idx}]] enemyPool is gone: who stands where is fixed (tools/sim/stage_foes.py)")
            here = [nd.get("enemyId") for nd in nodes if nd.get("type") == "BATTLE"]
            if len(set(here)) < len(here):
                errors.append(f"[{ctx}] an enemy stands twice in the stage: {here}")
            shared = set(here) & stage_before
            if shared:
                errors.append(f"[{ctx}] met in the stage before too: {sorted(shared)}")
            stage_before = set(here)

    for bl in exp_doc.get("blessings", []):
        bctx = f"expedition.blessing:{bl.get('id', '?')}"
        check_keys(bl, ["id", "name", "rarity", "desc", "bonuses"], bctx, errors)
        if bl.get("rarity") not in VALID_RARITIES:
            errors.append(f"[{bctx}] invalid rarity '{bl.get('rarity')}'")
        validate_effect(bl, bctx, errors)
        validate_blessing(bl, bctx, errors)
    validate_blessing_set(exp_doc.get("blessings", []), errors)
    validate_crossroads(exp_doc, errors)
    mut_ids = set()
    for mu in exp_doc.get("mutators", []):
        mctx = f"expedition.mutator:{mu.get('id', '?')}"
        check_keys(mu, ["id", "name", "desc", "bonuses", "triggers"], mctx, errors)
        mut_ids.add(mu.get("id"))
        validate_effect(mu, mctx, errors)
        validate_rules(mu, mctx, errors)
    for mid in sorted(VALID_MUTATORS - {"NONE"} - mut_ids):
        errors.append(f"[expedition.mutators] mutator '{mid}' has no entry")
    for ct in exp_doc.get("contracts", []):
        cctx = f"expedition.contract:{ct.get('id', '?')}"
        check_keys(ct, ["id", "name", "desc"], cctx, errors)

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

    validate_skill_tree(data_dir, hero_ids, skill_ids, errors)
    validate_audio(data_dir, hero_ids, skill_ids, errors)
    validate_karma(heroes_doc, skills_doc, errors)
    validate_mechanics(data_dir, errors)
    validate_balance(data_dir, errors)
    stage_keys = {f"{s.get('chapter')}:{s.get('stage')}" for s in json.loads((data_dir / "stages.json").read_text(encoding="utf-8")).get("stages", [])}
    taken = {str(b.get("name", "")) for b in json.loads((data_dir / "expedition.json").read_text(encoding="utf-8")).get("blessings", [])}
    taken |= {str(e.get("name", "")) for e in json.loads((data_dir / "equipment.json").read_text(encoding="utf-8")).get("equipmentTemplates", [])}
    validate_relics(data_dir, stage_keys, taken, errors)
    validate_shop(data_dir, boxes_doc, errors)
    relic_roles = set((json.loads((data_dir / "relics.json").read_text(encoding="utf-8")).get("drops") or {}).keys())
    validate_modes(data_dir.parent, data_dir, enemy_ids, stage_keys, mut_ids, relic_roles, errors)
    validate_economy(data_dir, errors)
    return errors


MECH_MILESTONE_KEYS = {"at", "nextHitDamagePct", "gainAp", "breakDamage", "wrap"}
STATUS_TYPES = {"BLEED", "BURN", "POISON"}


def validate_mechanics(data_dir: Path, errors: List[str]) -> None:
    """data/mechanics.json: Execution thresholds per enemy role, the Perfect Chain milestones, status interactions (CombatMech.gd)."""
    path = data_dir / "mechanics.json"
    if not path.exists():
        errors.append("[mechanics] data/mechanics.json is missing")
        return
    doc = load_json(path, errors)
    ex = doc.get("execution", {})
    th = ex.get("killThresholdByRole", {})
    for role in ("NORMAL", "ELITE", "BOSS"):
        v = th.get(role)
        if not isinstance(v, (int, float)) or not 0.0 <= v <= 0.5:
            errors.append(f"[mechanics] execution.killThresholdByRole.{role} must be 0..0.5")
    if not isinstance(ex.get("killBonusGoldPct", 0), (int, float)) or not 0.0 <= ex.get("killBonusGoldPct", 0) <= 1.0:
        errors.append("[mechanics] execution.killBonusGoldPct must be 0..1")
    last = 0
    for i, m in enumerate(doc.get("perfectChain", {}).get("milestones", [])):
        mctx = f"[mechanics] perfectChain.milestones[{i}]"
        for k in m:
            if k not in MECH_MILESTONE_KEYS:
                errors.append(f"{mctx} unknown key '{k}'")
        at = m.get("at")
        if not isinstance(at, int) or at <= last:
            errors.append(f"{mctx} 'at' must be an int above the previous milestone")
        else:
            last = at
        if len([k for k in m if k not in ("at", "wrap")]) == 0:
            errors.append(f"{mctx} gives nothing")
    sg = doc.get("stagger", {})
    gm = sg.get("gaugeMultByRank", {})
    for rank in ("B", "A", "S", "SS"):
        if not isinstance(gm.get(rank), (int, float)) or not 1.0 <= gm.get(rank, 0) <= 12.0:
            errors.append(f"[mechanics] stagger.gaugeMultByRank.{rank} must be a number 1..12 (the enemy Break gauge is its data times this)")
    if not isinstance(sg.get("decayPct"), (int, float)) or not 0.0 <= sg.get("decayPct", -1) <= 0.5:
        errors.append("[mechanics] stagger.decayPct must be 0..0.5")
    if not isinstance(sg.get("immuneTurns"), int) or not 0 <= sg.get("immuneTurns", -1) <= 4:
        errors.append("[mechanics] stagger.immuneTurns must be an int 0..4")
    for i, r in enumerate(doc.get("statusInteractions", [])):
        rctx = f"[mechanics] statusInteractions[{i}]"
        if r.get("on") not in STATUS_TYPES or r.get("with") not in STATUS_TYPES or r.get("on") == r.get("with"):
            errors.append(f"{rctx} 'on' and 'with' must be two different status types")
        if not isinstance(r.get("damagePerBurn"), int) or r["damagePerBurn"] <= 0:
            errors.append(f"{rctx} damagePerBurn must be a positive int")


def validate_balance(data_dir: Path, errors: List[str]) -> None:
    """data/balance.json (the owner's combat targets and the reference gear) and the hpScale / atkScale / statScale of every campaign battle node."""
    path = data_dir / "balance.json"
    if not path.exists():
        errors.append("[balance] data/balance.json is missing")
        return
    bal = load_json(path, errors)
    levels = bal.get("gearLevels", [])
    stages = load_json(data_dir / "stages.json", errors).get("stages", [])
    if len(levels) != len(stages) or any(not isinstance(v, int) or v < 0 or v > 100 for v in levels) or any(b < a for a, b in zip(levels, levels[1:])):
        errors.append("[balance] gearLevels needs one int 0..100 per campaign stage, never going down")
    for role in ("NORMAL", "ELITE", "FINAL", "BOSS"):
        aim = bal.get("aims", {}).get(role, {})
        if not isinstance(aim.get("actions"), (int, float)) or not isinstance(aim.get("hits"), (int, float)):
            errors.append(f"[balance] aims.{role} needs actions and hits")
    for st in stages:
        ctx = f"stages:ch{st.get('chapter')}_st{st.get('stage')}"
        for i, n in enumerate(st.get("nodes", [])):
            if n.get("type") != "BATTLE":
                continue
            hp, atk, sc = n.get("hpScale"), n.get("atkScale"), n.get("statScale")
            if not all(isinstance(v, (int, float)) and v > 0 for v in (hp, atk, sc)):
                errors.append(f"[{ctx}] node {i}: hpScale, atkScale and statScale must all be positive numbers")
            elif abs(sc - (hp * atk) ** 0.5) > 0.02 * max(1.0, sc):
                errors.append(f"[{ctx}] node {i}: statScale {sc} must be the geometric mean of hpScale and atkScale ({(hp * atk) ** 0.5:.2f})")
            to = n.get("becomes")   # an enemy who comes out of this one (SecondLife)
            if to is not None and not (str(to.get("enemyId", "")).startswith("enemy_") and all(isinstance(to.get(k), (int, float)) and to[k] > 0 for k in ("hpScale", "atkScale")) and 0 <= to.get("heal", 0) <= 1):
                errors.append(f"[{ctx}] node {i}: becomes needs an enemyId, hpScale and atkScale above 0, heal 0 to 1")


def validate_blessing(bl, ctx, errors):
    """One Blessing: no lifesteal, no heal trigger, every bonus small, `modes` (where its effect pays) known."""
    for k, v in (bl.get("bonuses") or {}).items():
        if k == "lifestealRatio":
            errors.append(f"[{ctx}] a Blessing never lifesteals (bonus 'lifestealRatio')")
        elif k in BLESSING_MAX_BONUS and not (isinstance(v, (int, float)) and 0 < v <= BLESSING_MAX_BONUS[k]):
            errors.append(f"[{ctx}] bonus {k} must be 0..{BLESSING_MAX_BONUS[k]} (small), got {v}")
    for i, tr in enumerate(bl.get("triggers", [])):
        for bad in ("healMaxHpPct", "loseMaxHpPct"):
            if bad in tr:
                errors.append(f"[{ctx}.trigger[{i}]] a Blessing never heals or drains HP (action '{bad}')")
    modes = bl.get("modes")
    if modes is not None and (not isinstance(modes, list) or not modes or any(m not in BLESSING_MODES for m in modes)):
        errors.append(f"[{ctx}] modes must list known modes {sorted(BLESSING_MODES)}")


def validate_blessing_set(blessings, errors):
    """The set: unique ids and names, exactly BLESSING_PER_RARITY of each rarity."""
    ids = [b.get("id") for b in blessings]
    for dup in sorted({i for i in ids if ids.count(i) > 1}, key=str):
        errors.append(f"[expedition.blessings] duplicate id '{dup}'")
    for rar in sorted(VALID_RARITIES):
        n = sum(1 for b in blessings if b.get("rarity") == rar)
        if n != BLESSING_PER_RARITY:
            errors.append(f"[expedition.blessings] needs exactly {BLESSING_PER_RARITY} {rar} Blessings, has {n}")


def validate_crossroads(exp_doc, errors):
    """expedition.json `crossroads` (the Ashen Crossroads, the pre-boss sanctuary): its keys, small ranges, and the event's labels say the same numbers."""
    cx = exp_doc.get("crossroads")
    if not isinstance(cx, dict):
        errors.append("[expedition.crossroads] block is missing")
        return
    for k, (typ, lo, hi) in CROSSROADS_KEYS.items():
        v = cx.get(k)
        if k not in cx or isinstance(v, bool) or not isinstance(v, (int, float) if typ is float else int) or not lo <= v <= hi:
            errors.append(f"[expedition.crossroads] {k} must be {typ.__name__} in {lo}..{hi}, got {v!r}")
    for k in cx:
        if k != "note" and k not in CROSSROADS_KEYS:
            errors.append(f"[expedition.crossroads] unknown key '{k}'")
    if any(k not in cx for k in CROSSROADS_KEYS):
        return
    labels = {}
    for ev in exp_doc.get("events", []):
        if ev.get("id") == "ev_crossroads":
            labels = {c.get("id"): str(c.get("label", "")) for c in ev.get("choices", [])}
    pct = lambda x: f"{round(x * 100)}%"
    wants = {"CAMPFIRE": [f"+{pct(cx['campfireHealPct'])}"], "CAMPFIRE_AD": [f"+{pct(cx['bonfireHealPct'])}", f"+{cx['bonfireAp']} AP"],
             "CURSED_ALTAR": [f"-{pct(cx['altarHpCostPct'])}"], "MERCHANT": [f"{cx['merchantGold']} Gold", f"+{cx['merchantAp']} AP"]}
    for cid, parts in wants.items():
        for part in parts:
            if part not in re.sub(r"\+\s+", "+", labels.get(cid, "")):   # "Blessing + 2 AP" reads as "+2 AP"
                errors.append(f"[expedition.events.ev_crossroads] choice {cid} label must show '{part}' (the crossroads numbers)")


def validate_effect(eff, ctx, errors):
    """A run effect (blessing, mutator): known stat bonus keys and well-formed triggers."""
    for k in (eff.get("bonuses") or {}):
        if k not in EFFECT_BONUS_KEYS:
            errors.append(f"[{ctx}] unknown bonus '{k}'")
    tm = eff.get("timing") or {}
    for k, v in tm.items():
        if k == "cueLeadMult" and not (isinstance(v, (int, float)) and 0.2 <= v <= 1.0):
            errors.append(f"[{ctx}] timing.cueLeadMult must be 0.2..1.0")
        elif k == "hideCueType" and not isinstance(v, bool):
            errors.append(f"[{ctx}] timing.hideCueType must be true or false")
        elif k not in ("cueLeadMult", "hideCueType"):
            errors.append(f"[{ctx}] unknown timing key '{k}'")
    for i, tr in enumerate(eff.get("triggers", [])):
        tctx = f"{ctx}.trigger[{i}]"
        if tr.get("on") not in EFFECT_EVENTS:
            errors.append(f"[{tctx}] unknown event '{tr.get('on')}'")
        acts = [k for k in tr if k not in EFFECT_FILTERS]
        if not acts:
            errors.append(f"[{tctx}] trigger does nothing")
        for k in acts:
            if k not in EFFECT_ACTIONS:
                errors.append(f"[{tctx}] unknown action '{k}'")
        if "side" in tr and tr["side"] not in ("player", "enemy"):
            errors.append(f"[{tctx}] side must be player or enemy")


KARMA_STANCES = {"ASH", "INFERNO", "PURGATORY", "REALM"}
KARMA_KEYS = {"stanceTo", "engrave", "perStackMult", "lostHpMult", "stackMult", "mark", "absorb", "healPctPerAbsorb", "blast", "shield", "brittle", "body", "realm", "apGainIn", "bonus"}
KARMA_BONUS_KEYS = {"when", "mult", "engrave", "costTo", "apGain", "refundAp", "ignoreDef", "ignoreShield", "forceCrit", "extraAction", "cleanse", "shield", "autoMark", "brittle"}
KARMA_WHEN_KEYS = {"stance", "karmaMin", "karmaZero", "hpBelowPct", "hasDebuff", "counterLast", "killed", "any"}


def _check_when(when: Dict[str, Any], ctx: str, errors: List[str]) -> None:
    for key, val in when.items():
        if key not in KARMA_WHEN_KEYS:
            errors.append(f"[{ctx}] unknown condition '{key}'")
        if key == "stance":
            for st in val if isinstance(val, list) else [val]:
                if st not in KARMA_STANCES:
                    errors.append(f"[{ctx}] unknown stance '{st}'")
        if key == "any":
            for sub in val:
                _check_when(sub, ctx, errors)


def validate_gear(equip_doc: Dict[str, Any], errors: List[str]) -> None:
    """16 kinds (4 a slot), each in the 5 ranks with one name; mergesInto is the same kind one rank up (SSS has none)."""
    signatures: Dict[str, Any] = {}
    items = {e.get("id"): e for e in equip_doc.get("equipmentTemplates", [])}
    kinds: Dict[str, Any] = {}
    for eq in equip_doc.get("equipmentTemplates", []):
        ctx = f"equipment:{eq.get('id', '?')}"
        check_keys(eq, ["id", "kind", "name", "slot", "rank", "baseStats", "statGrowthPerLevel", "passives"], ctx, errors)
        if eq.get("slot") not in VALID_SLOTS:
            errors.append(f"[{ctx}] invalid slot '{eq.get('slot')}'")
        if eq.get("rank") not in GEAR_RANKS:
            errors.append(f"[{ctx}] invalid rank '{eq.get('rank')}'")
            continue
        if eq.get("id") != f"eq_{eq.get('kind')}_{eq['rank'].lower()}":
            errors.append(f"[{ctx}] the id must be eq_<kind>_<rank>")
        sig = eq.get("signature")   # the passive of its own a kind has from rank S up (GearPassives.gd)
        if (sig is not None) != (eq["rank"] in ("S", "SS", "SSS")):
            errors.append(f"[{ctx}] signature: every item of rank S and up has one, no other does")
        elif sig is not None:
            if sig.get("id") not in GEAR_SIGNATURES or not sig.get("name") or "{v}" not in str(sig.get("desc", "")):
                errors.append(f"[{ctx}] signature needs a known id, a name and a desc with {{v}}")
            if not isinstance(sig.get("value"), (int, float)) or not (0 < sig["value"] <= 0.6 or sig["value"] in range(1, 11)):
                errors.append(f"[{ctx}] signature.value={sig.get('value')!r}: a share up to 0.6 or a whole number 1..10")
            if signatures.setdefault(sig.get("id"), eq.get("kind")) != eq.get("kind"):
                errors.append(f"[{ctx}] signature {sig.get('id')} belongs to {signatures[sig.get('id')]}")
        same = kinds.setdefault(eq.get("kind"), {"slot": eq.get("slot"), "name": eq.get("name"), "ranks": []})
        if same["slot"] != eq.get("slot") or same["name"] != eq.get("name"):
            errors.append(f"[{ctx}] every rank of a kind has the same slot and name")
        same["ranks"].append(eq["rank"])
        want = GEAR_RANKS.index(eq["rank"]) + 1
        nxt = f"eq_{eq.get('kind')}_{GEAR_RANKS[want].lower()}" if want < len(GEAR_RANKS) else ""
        if eq.get("mergesInto", "") != nxt or (nxt and nxt not in items):
            errors.append(f"[{ctx}] mergesInto must be {nxt!r}, got {eq.get('mergesInto')!r}")
    for kind, k in kinds.items():
        if sorted(k["ranks"]) != sorted(GEAR_RANKS):
            errors.append(f"[equipment] {kind} needs each of the five ranks once, has {k['ranks']}")
    for slot in VALID_SLOTS:
        n = sum(1 for k in kinds.values() if k["slot"] == slot)
        if n != 4:
            errors.append(f"[equipment] {slot} has {n} kinds, not 4")


def validate_karma(heroes_doc: Dict[str, Any], skills_doc: Dict[str, Any], errors: List[str]) -> None:
    """Heroes with `mechanic: karma` need a mechanicConfig with known stances; every skill `karma` block uses known keys, stances and conditions."""
    for hero in heroes_doc.get("heroes", []):
        if hero.get("mechanic") == "karma":
            cfg = hero.get("mechanicConfig", {})
            for key in ("maxStacks", "burnPctAtk", "markDealt", "brittleTaken", "stances"):
                if key not in cfg:
                    errors.append(f"[hero:{hero.get('id')}] mechanicConfig missing '{key}'")
            for st in cfg.get("stances", {}):
                if st not in KARMA_STANCES:
                    errors.append(f"[hero:{hero.get('id')}] unknown stance '{st}' in mechanicConfig")
    for sk in skills_doc.get("skills", []):
        block = sk.get("karma")
        if block is None:
            continue
        ctx = f"skills:{sk.get('id')}.karma"
        for key in block:
            if key not in KARMA_KEYS:
                errors.append(f"[{ctx}] unknown key '{key}'")
        if block.get("stanceTo", "ASH") not in KARMA_STANCES:
            errors.append(f"[{ctx}] unknown stanceTo '{block.get('stanceTo')}'")
        for st in block.get("apGainIn", {}):
            if st not in KARMA_STANCES:
                errors.append(f"[{ctx}] unknown stance '{st}' in apGainIn")
        for i, bonus in enumerate(block.get("bonus", [])):
            bctx = f"{ctx}.bonus[{i}]"
            for key in bonus:
                if key not in KARMA_BONUS_KEYS:
                    errors.append(f"[{bctx}] unknown key '{key}'")
            if "when" not in bonus:
                errors.append(f"[{bctx}] missing 'when'")
            _check_when(bonus.get("when", {}), bctx, errors)


AUDIO_SKILL_EVENTS = {"start", "impact", "impactCrit"}
AUDIO_SCENES = {"enemy_auremont": {"reveal", "reveal_shell"}}   # timelines of a scene, no clip of the rig (KingReveal)
AUDIO_ENEMY_EVENTS = {"staggered", "bleed", "rust", "rustHeal", "carapaceOn", "carapaceHit",   # EnemySfx
                      "miasma", "daze", "bleedBurst", "armorBreak", "blind", "buffTorn",   # Veyrath
                      "souleyeBind", "souleyeBreak", "souleyeDrain", "souleyeHealBlock", "souleyeWeaken",
                      "frenzyShield", "frenzyAbsorb", "frenzyBreak", "frenzyRend", "graveBuffs", "nightfallDrain", "nightfallFear",
                      "roarRing", "waveBreak", "waveBreakBig", "arrowBurst", "arrowStone", "arrowThrough", "arrowDrawn", "sunBurst", "bloodCut", "bloodTorn", "bloodGreat", "bloodChop", "bloodSpat", "graveLaid", "graveTamped", "wellScooped", "wellDrunk", "ropeHooked", "ropeLashed", "windStruck", "wellUp", "fleshCloven", "fleshRipped", "bloodPierced", "bloodImpaled", "knifeThrough", "knifeFallen", "knifeSevered", "bloodThrough", "stoneBreak", "stoneSplit", "stonePast", "tributeDrain", "goldOn", "goldCoat", "goldThrough", "goldShell"}   # Vaelor
AUDIO_HERO_EVENTS = {"counter", "enter", "parry", "perfectParry", "dodge", "hurt",
                     "stanceAsh", "stanceInferno", "stancePurgatory", "stanceRealm", "karmaBurn", "shieldBlock", "shieldBreak", "bodyReflect"}


def _rig_anims(data_dir: Path, unit_id: str):
    """The clip names of a unit's rig (assets/sprites/units/<id>/rig/rig.json), or None when it has no rig."""
    rig = data_dir.parent / "assets" / "sprites" / "units" / unit_id / "rig" / "rig.json"
    if not rig.exists():
        return None
    return set(json.loads(rig.read_text(encoding="utf-8")).get("anims", {}).keys())



# EnemyPassives (scenes/battle/EnemyPassives.gd): the two passives and their number ranges
PASSIVE_RANGES = {
    "serratedRust": {"bleedAtk": (0.01, 1.0), "bleedTurns": (1, 6), "burstAt": (2, 6), "burstAtk": (0.0, 3.0), "rustTurns": (1, 6), "healMult": (0.0, 1.0)},
    "spinedCarapace": {"reduction": (0.0, 0.95)},
    "deathMiasma": {"perStack": (0.0, 0.5), "max": (1, 10), "turns": (1, 9)},   # Veyrath's Tử Khí
}


def _check_passives(passives: Any, ctx: str, errors: List[str]) -> None:
    if passives is None:
        return
    if not isinstance(passives, dict):
        errors.append(f"[{ctx}] passives must be an object")
        return
    for name, cfg in passives.items():
        ranges = PASSIVE_RANGES.get(name)
        if ranges is None or not isinstance(cfg, dict):
            errors.append(f"[{ctx}] unknown passive '{name}' (known: {', '.join(PASSIVE_RANGES)})")
            continue
        for key, (lo, hi) in ranges.items():
            val = cfg.get(key)
            if not isinstance(val, (int, float)) or isinstance(val, bool) or not lo <= val <= hi:
                errors.append(f"[{ctx}] passives.{name}.{key}={val!r}: a number in {lo}..{hi}")
        for key in cfg:
            if key not in ranges:
                errors.append(f"[{ctx}] passives.{name}: unknown key '{key}'")


def validate_audio(data_dir: Path, hero_ids: Set[str], skill_ids: Set[str], errors: List[str]) -> None:
    """data/audio.json: every sound file exists, every key an event points at is a declared sound or a built-in SFX, ids exist, events are known."""
    path = data_dir / "audio.json"
    if not path.exists():
        return
    doc = load_json(path, errors)
    root = data_dir.parent
    sounds = doc.get("sounds", {})
    builtin = {p.stem for p in (root / "assets" / "audio" / "sfx").glob("*.wav")}
    for key, snd in sounds.items():
        ctx = f"audio.sound:{key}"
        file = str(snd.get("file", ""))
        if not file.startswith("res://") or not (root / file[len("res://"):]).exists():
            errors.append(f"[{ctx}] file '{file}' does not exist")
        if float(snd.get("delayMs", 0)) < 0 or not 0.0 <= float(snd.get("pitchVariance", 0)) <= 0.5:
            errors.append(f"[{ctx}] delayMs must be >= 0 and pitchVariance within 0..0.5")

    def check_keys(value: Any, ctx: str) -> None:
        for key in value if isinstance(value, list) else [value]:
            if str(key).startswith("hush:"):   # not a sound: the music falls silent for that many ms (AudioManager.play_key)
                if not str(key)[5:].isdigit() or not 0 < int(str(key)[5:]) <= 8000: errors.append(f"[{ctx}] '{key}': hush:<ms>, 1 to 8000")
            elif key != "none" and key not in sounds and key not in builtin:
                errors.append(f"[{ctx}] unknown sound key '{key}' (declare it in `sounds` or use a built-in SFX / \"none\")")

    def check_value(value: Any, ctx: str) -> None:
        if not isinstance(value, dict):
            check_keys(value, ctx)
            return
        layers = value.get("layers")   # several sounds on one timeline: {"layers": [{"key": k | [k...], "delayMs": n, "volumeDb": db}]}
        if not isinstance(layers, list) or not layers:
            errors.append(f"[{ctx}] a layered value needs a non-empty `layers` list")
            return
        for i, layer in enumerate(layers):
            lctx = f"{ctx}.layers[{i}]"
            if not isinstance(layer, dict) or "key" not in layer:
                errors.append(f"[{lctx}] a layer is an object with a `key`")
                continue
            check_keys(layer["key"], lctx)
            if float(layer.get("delayMs", 0)) < 0 or not -40.0 <= float(layer.get("volumeDb", 0)) <= 12.0:
                errors.append(f"[{lctx}] delayMs must be >= 0 and volumeDb within -40..12")
            if layer.get("form", "own") not in ("own", "dark"): errors.append(f"[{lctx}] form is own or dark (Valeria)")

    music = doc.get("music", {})   # the background music (MusicPlayer)
    for key in ("theme", "battle"):
        if key not in music.get("tracks", {}):
            errors.append(f"[audio.music] no track '{key}'")
    for key, trk in music.get("tracks", {}).items():
        file = str(trk.get("file", ""))
        if not file.startswith("res://") or not file.endswith(".ogg") or not (root / file[len("res://"):]).exists():
            errors.append(f"[audio.music:{key}] file '{file}' is not an existing .ogg")
        if float(trk.get("loopStartSec", 0)) < 0 or not -40.0 <= float(trk.get("volumeDb", 0)) <= 0.0:
            errors.append(f"[audio.music:{key}] loopStartSec must be >= 0 and volumeDb within -40..0")
    for key in ("fadeInSec", "fadeOutSec", "duckSec"):
        if not 0.0 <= float(music.get(key, 0)) <= 5.0:
            errors.append(f"[audio.music] {key} must be within 0..5 s")
    if not -40.0 <= float(music.get("resultDuckDb", 0)) <= 0.0:
        errors.append("[audio.music] resultDuckDb must be within -40..0 dB")

    master = doc.get("master", {})   # the Master bus limiter
    for key in master:
        if key not in ("_doc", "limiterCeilingDb", "limiterReleaseSec"):
            errors.append(f"[audio.master] unknown key '{key}' (limiterCeilingDb, limiterReleaseSec)")
    if not -6.0 <= float(master.get("limiterCeilingDb", -1.0)) <= 0.0 or not 0.0 < float(master.get("limiterReleaseSec", 0.1)) <= 1.0:
        errors.append("[audio.master] limiterCeilingDb must be within -6..0 dB and limiterReleaseSec within 0..1 s")
    for event, value in doc.get("defaults", {}).items():
        if event not in AUDIO_SKILL_EVENTS | AUDIO_HERO_EVENTS:
            errors.append(f"[audio.defaults] unknown event '{event}'")
        check_value(value, f"audio.defaults.{event}")
    for hid, hero in doc.get("heroes", {}).items():
        hctx = f"audio.heroes.{hid}"
        if hid not in hero_ids:
            errors.append(f"[{hctx}] unknown hero id")
        for event, value in hero.items():
            if event == "skills":
                continue
            if event not in AUDIO_HERO_EVENTS | AUDIO_SKILL_EVENTS:
                errors.append(f"[{hctx}] unknown event '{event}'")
            check_value(value, f"{hctx}.{event}")
        for sid, ev in hero.get("skills", {}).items():
            sctx = f"{hctx}.skills.{sid}"
            if sid not in skill_ids:
                errors.append(f"[{sctx}] unknown skill id")
            for event, value in ev.items():
                if event not in AUDIO_SKILL_EVENTS:
                    errors.append(f"[{sctx}] unknown skill event '{event}' (skill events: start, impact, impactCrit)")
                check_value(value, f"{sctx}.{event}")
    enemy_ids = {e.get("id") for e in load_json(data_dir / "enemies.json", errors).get("enemies", [])}
    for eid, enemy in doc.get("enemies", {}).items():   # an enemy's own sounds: its rig clips (delays in clip time) and battle events
        ectx = f"audio.enemies.{eid}"
        if eid not in enemy_ids:
            errors.append(f"[{ectx}] unknown enemy id")
        rig = root / "assets" / "sprites" / "units" / str(eid) / "rig" / "rig.json"
        anims = set(json.loads(rig.read_text(encoding="utf-8")).get("anims", {})) if rig.exists() else set()
        for group in enemy:
            if group == "silences":   # the game's shared sounds this enemy does without (EnemySfx.silences)
                if not set(enemy[group]) <= {"hurt"}: errors.append(f"[{ectx}] silences: only 'hurt' can be silenced")
                continue
            if group not in ("clips", "events"):
                errors.append(f"[{ectx}] unknown group '{group}' (clips, events)")
        for clip, value in enemy.get("clips", {}).items():
            if clip not in anims and clip not in AUDIO_SCENES.get(eid, set()):
                errors.append(f"[{ectx}.clips] '{clip}' is not a clip of the enemy's rig")
            check_value(value, f"{ectx}.clips.{clip}")
        for event, value in enemy.get("events", {}).items():
            if event not in AUDIO_ENEMY_EVENTS:
                errors.append(f"[{ectx}.events] unknown event '{event}' ({', '.join(sorted(AUDIO_ENEMY_EVENTS))})")
            check_value(value, f"{ectx}.events.{event}")


def validate_skill_tree(data_dir: Path, hero_ids: Set[str], skill_ids: Set[str], errors: List[str]) -> None:
    doc = load_json(data_dir / "skill_tree.json", errors)
    for hid, tree in doc.get("trees", {}).items():
        ctx = f"skill_tree:{hid}"
        if hid not in hero_ids:
            errors.append(f"[{ctx}] unknown hero id")
        branches = {b.get("id") for b in tree.get("branches", [])}
        node_ids: Set[str] = set()
        used_skills: Set[str] = set()
        positions: Set[tuple] = set()
        nodes = tree.get("nodes", [])
        max_loadout = int(tree.get("maxLoadout", 6))
        if len(nodes) < max_loadout:
            errors.append(f"[{ctx}] fewer nodes ({len(nodes)}) than maxLoadout ({max_loadout})")
        for n in nodes:
            nctx = f"{ctx}:{n.get('id', '?')}"
            check_keys(n, ["id", "skillId", "branch", "tier", "requires", "cost", "pos"], nctx, errors)
            if n.get("id") in node_ids:
                errors.append(f"[{nctx}] duplicate node id")
            node_ids.add(n.get("id"))
            if n.get("skillId") not in skill_ids:
                errors.append(f"[{nctx}] unknown skillId '{n.get('skillId')}'")
            if n.get("skillId") in used_skills:
                errors.append(f"[{nctx}] skill used by more than one node")
            used_skills.add(n.get("skillId"))
            if n.get("branch") not in branches:
                errors.append(f"[{nctx}] unknown branch '{n.get('branch')}'")
            pos = tuple(n.get("pos", []))
            if pos in positions:
                errors.append(f"[{nctx}] grid position {pos} already used")
            positions.add(pos)
            cost = n.get("cost", {})
            if int(cost.get("hellEmber", 0)) < 0 or int(cost.get("gold", 0)) < 0:
                errors.append(f"[{nctx}] negative cost")
        tiers = {n.get("id"): int(n.get("tier", 1)) for n in nodes}
        for n in nodes:
            for req in n.get("requires", []):
                if req not in node_ids:
                    errors.append(f"[{ctx}:{n.get('id')}] unknown requirement '{req}'")
                elif tiers[req] >= int(n.get("tier", 1)):
                    errors.append(f"[{ctx}:{n.get('id')}] requirement '{req}' must be a lower tier (cycle risk)")
        if not any(not n.get("requires") for n in nodes):
            errors.append(f"[{ctx}] needs at least one root node (no requirements)")
    drops = doc.get("emberDrops", {})
    for key in ("stageClear", "bossClear", "eliteNode"):
        if int(drops.get(key, 0)) <= 0:
            errors.append(f"[skill_tree] emberDrops.{key} must be > 0")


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
