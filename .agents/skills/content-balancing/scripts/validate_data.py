#!/usr/bin/env python3
"""Schema & cross-reference validator for Blade Pulse res://data/*.json files."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Set

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_relics import validate_relics  # noqa: E402
from validate_modes import validate_modes, validate_rules  # noqa: E402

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
VALID_MUTATORS = {"NONE", "POISON_MIASMA", "BLIND_FOG", "INFERNAL_GROUND", "BLOOD_SACRIFICE", "FROZEN_SOUL", "VOID_CURSE"}
# RunEffects (scenes/battle/RunEffects.gd): the events a trigger can listen to, and the actions it can take.
EFFECT_EVENTS = {"turn_start", "parry"}
EFFECT_ACTIONS = {"loseMaxHpPct", "healMaxHpPct", "gainAp", "cleanse"}
EFFECT_FILTERS = {"on", "side", "perfect"}
EFFECT_BONUS_KEYS = {"atkPct", "defPct", "maxHpPct", "critRate", "critDamage", "parryWindowMs", "breakMult", "lifestealRatio"}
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
        check_keys(e, ["id", "name", "tier", "baseStats", "attacks"], ctx, errors)
        if "id" in e:
            enemy_ids.add(e["id"])
        check_keys(e.get("baseStats", {}), ["maxHp", "attack", "defense", "maxBreakGauge"], f"{ctx}.baseStats", errors)
        rig_anims = _rig_anims(data_dir, e.get("id", ""))
        if e.get("frenzy") is not None and (not isinstance(e["frenzy"], dict) or not 1.0 <= float(e["frenzy"].get("speed", 0)) <= 2.0):
            errors.append(f"[{ctx}] frenzy needs {{phase, speed}} with speed in 1..2")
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
            if atk.get("approach", "walk") not in ("walk", "dash", "none"):
                errors.append(f"[{actx}] approach must be walk, dash or none")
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
                if not isinstance(hit.get("rend", False), bool):
                    errors.append(f"[{hctx}] rend must be true or false")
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
                    pool = nd.get("enemyPool")   # EnemyPool.gd: drawn at the start of the expedition; enemyId stays the default
                    if pool is not None and (not isinstance(pool, list) or len(pool) < 2 or neid not in pool or any(e not in enemy_ids for e in pool)):
                        errors.append(f"[{ctx}.node[{n_idx}]] enemyPool must list 2+ enemies of enemies.json, its enemyId among them")

    for bl in exp_doc.get("blessings", []):
        bctx = f"expedition.blessing:{bl.get('id', '?')}"
        check_keys(bl, ["id", "name", "rarity", "desc", "bonuses"], bctx, errors)
        if bl.get("rarity") not in VALID_RARITIES:
            errors.append(f"[{bctx}] invalid rarity '{bl.get('rarity')}'")
        validate_effect(bl, bctx, errors)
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
    stage_keys = {f"{s.get('chapter')}:{s.get('stage')}" for s in json.loads((data_dir / "stages.json").read_text(encoding="utf-8")).get("stages", [])}
    taken = {str(b.get("name", "")) for b in json.loads((data_dir / "expedition.json").read_text(encoding="utf-8")).get("blessings", [])}
    taken |= {str(e.get("name", "")) for e in json.loads((data_dir / "equipment.json").read_text(encoding="utf-8")).get("equipmentTemplates", [])}
    validate_relics(data_dir, stage_keys, taken, errors)
    relic_roles = set((json.loads((data_dir / "relics.json").read_text(encoding="utf-8")).get("drops") or {}).keys())
    validate_modes(data_dir.parent, data_dir, enemy_ids, stage_keys, mut_ids, relic_roles, errors)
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
    for i, r in enumerate(doc.get("statusInteractions", [])):
        rctx = f"[mechanics] statusInteractions[{i}]"
        if r.get("on") not in STATUS_TYPES or r.get("with") not in STATUS_TYPES or r.get("on") == r.get("with"):
            errors.append(f"{rctx} 'on' and 'with' must be two different status types")
        if not isinstance(r.get("damagePerBurn"), int) or r["damagePerBurn"] <= 0:
            errors.append(f"{rctx} damagePerBurn must be a positive int")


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
AUDIO_ENEMY_EVENTS = {"staggered", "bleed", "rust", "rustHeal", "carapaceOn", "carapaceHit",   # EnemySfx
                      "miasma", "daze", "bleedBurst", "armorBreak", "blind", "buffTorn",   # Veyrath
                      "souleyeBind", "souleyeBreak", "souleyeDrain", "souleyeHealBlock", "souleyeWeaken",
                      "frenzyShield", "frenzyAbsorb", "frenzyBreak", "frenzyRend", "graveBuffs", "nightfallDrain", "nightfallFear",
                      "roarRing"}   # Vaelor
AUDIO_HERO_EVENTS = {"counter", "parry", "perfectParry", "dodge", "hurt",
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
            if key != "none" and key not in sounds and key not in builtin:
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
            if group not in ("clips", "events"):
                errors.append(f"[{ectx}] unknown group '{group}' (clips, events)")
        for clip, value in enemy.get("clips", {}).items():
            if clip not in anims:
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
