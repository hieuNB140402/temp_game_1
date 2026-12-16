# SPEC 03: DATA SCHEMAS & EVENTBUS CONTRACT

## 1. JSON File Contracts (`res://data/`)
Preserve exact field names when generating or parsing JSON:
- **`heroes.json`**: `heroes[]` -> `id`, `name`, `archetype`, `unlockType`, `unlockCost`, `iapProductId`, `baseStats` (`maxHp`, `attack`, `defense`, `critRate`, `critDamage`, `startAp`, `maxAp`, `parryWindowMs`, `dodgeWindowMs`), `gimmick`, `basicAttackId`, `counterAttackId`, `skillIds[]`.
- **`skills.json`**: `skills[]` -> `id`, `name`, `type` (`BASIC`|`SKILL`|`COUNTER`), `apCost`, `apGain`, `damageMultiplier`, `breakDamage`, `ignoreDefRatio`, `statusEffects[]`, optional `lifestealRatio`, `detonateStatus`, `detonateMult`, `anim`, `vfxId`.
- **`enemies.json`**: `enemies[]` -> `id`, `name`, `tier`, `baseStats` (`maxHp`, `attack`, `defense`, `maxBreakGauge`), `phase2ThresholdHpRatio`, optional `shieldLayers`, `shieldDamageReduction`, `attacks[]` (`id`, `intentIcon`, `phase`, `weight`, `hits[]` -> `telegraphCueMs`, `impactTimeMs`, `damageMultiplier`, `canParry`, `canDodge`, `statusEffect`, optional `feintOffsetMs`).
- **`equipment.json`**: `equipmentTemplates[]` -> `id`, `name`, `slot`, `baseRarity`, `baseStats`, `statGrowthPerLevel`, `passivesByRarity`.
- **`lootboxes.json`**: `lootboxes[]` -> `id`, `cost`, `fallbackCost`, `dailyAdFreeLimit`, `adCooldownSeconds`, `dropWeights`, `pityConfig`.
- **`stages.json`**: `stages[]` -> `chapter`, `stage`, `name`, `isBoss`, `recommendedPower`, optional `mutator` (`NONE`|`POISON_MIASMA`|`BLIND_FOG`), `waves[]` (legacy fallback), optional `nodes[]` (`type`: `BATTLE`|`EVENT`|`REST`, `role`: `NORMAL`|`ELITE`|`BOSS`, `enemyId`, `statScale`, `shieldLayers`), `rewards`.
- **`expedition.json`**:
  - `blessings[]` -> `id`, `name`, `rarity` (`COMMON`|`RARE`|`EPIC`), `desc`, `bonuses` (`atkPct`, `defPct`, `maxHpPct`, `critRate`, `critDamage`, `parryWindowMs`, `breakMult`, `lifestealRatio`, `parryBonusAp`, `parryHealPct`).
  - `events[]` -> `id`, `name`, `desc`, `choices[]`.
  - `contracts[]` -> `id`, `name`, `desc`, `enemyAtkMult`, `parryPenaltyMs`, `goldMult`, `stoneMult`, `bonusKeys`, `guaranteedEpicBlessing`.
- **`save_data.json`**: Root keys: `schemaVersion`, `antiCheat`, `currencies`, `progression`, `roster`, `inventory[]`, `pityCounters`, `afkRewards`, `dailyLogin`, `adMilestones`, `monetization`.

## 2. EventBus Autoload Signals (`res://autoload/EventBus.gd`)
```gdscript
# Combat State & Stats
signal battle_state_changed(new_state: int)
signal unit_hp_changed(is_player: bool, current_hp: int, max_hp: int)
signal unit_healed(is_player: bool, heal_amount: int)
signal enemy_break_changed(current_break: int, max_break: int)
signal enemy_shield_changed(current_layers: int, max_layers: int)
signal player_ap_changed(current_ap: int, max_ap: int)
signal enemy_intent_updated(intent_icon: String, hit_count: int)

# Combat Timing & Feedback
signal player_action_started(skill_name: String, is_counter: bool)
signal player_action_impact(skill_name: String, damage_dealt: int, is_crit: bool)
signal skill_vfx_requested(vfx_id: String, from_player: bool)
signal status_detonated(status_type: String, burst_damage: int)
signal enemy_telegraph_cue(can_parry: bool, time_to_impact_ms: int)
signal enemy_feint_cue(time_to_impact_ms: int)
signal enemy_strike_frame_started(can_parry: bool, active_window_ms: int)
signal defense_resolved(result: String, damage_taken: int) # "PERFECT_PARRY" | "PARRY" | "PERFECT_DODGE" | "DODGE" | "HIT"
signal counterattack_triggered()
signal hit_stop_requested(duration_sec: float, time_scale: float)
signal camera_shake_requested(intensity: float, duration_sec: float)

# Expedition, Economy & Monetization
signal expedition_node_changed(node_index: int, total_nodes: int, node_type: String)
signal currencies_updated(currencies: Dictionary)
signal ad_reward_granted(placement_id: String)
signal ad_failed_or_closed(placement_id: String)
signal iap_purchase_succeeded(product_id: String)
```

## Skill Tree Data (`data/skill_tree.json`) & Save Fields
- `trees.<heroId>`: `maxLoadout`, `branches[{id,name,color}]`, `nodes[{id,skillId,branch,tier,requires[],cost{hellEmber,gold},pos[col,row],desc}]`. A node with no requirements and zero cost is a starter (auto-unlocked). `emberDrops {stageClear, bossClear, eliteNode}` defines Hell Ember farming.
- Save: `currencies.hellEmber` and `skillTree.<heroId> = {unlocked: [nodeId], loadout?: [skillId]}` (`loadout` absent until the player edits it; then the first unlocked skills up to `maxLoadout` are used).
- Hell Ember drops: stage clear / Boss clear (via `CombatFormula.compute_victory_rewards`, doubled by `x2` loot) and Elite expedition nodes (`ExpeditionManager.bonus_loot.hellEmber`).
