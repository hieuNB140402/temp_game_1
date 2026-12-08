# SPEC 03: DATA SCHEMAS & EVENTBUS CONTRACT

## 1. JSON File Contracts (`res://data/`)
AI MUST preserve these exact field names when generating or parsing JSON:
- **`heroes.json`**: `heroes[]` -> `id`, `name`, `archetype`, `unlockType`, `unlockCost`, `iapProductId`, `baseStats` (`maxHp`, `attack`, `defense`, `critRate`, `critDamage`, `startAp`, `maxAp`, `parryWindowMs`, `dodgeWindowMs`), `gimmick`, `basicAttackId`, `counterAttackId`, `skillIds[]`.
- **`skills.json`**: `skills[]` -> `id`, `name`, `type` (`BASIC`|`SKILL`|`COUNTER`), `apCost`, `apGain`, `damageMultiplier`, `breakDamage`, `ignoreDefRatio`, `statusEffects[]`. (No QTE prompts.)
- **`enemies.json`**: `enemies[]` -> `id`, `name`, `tier`, `baseStats` (`maxHp`, `attack`, `defense`, `maxBreakGauge`), `phase2ThresholdHpRatio`, `attacks[]` (`id`, `intentIcon`, `phase`, `weight`, `hits[]` -> `telegraphCueMs`, `impactTimeMs`, `damageMultiplier`, `canParry`, `canDodge`, `statusEffect`).
- **`equipment.json`**: `equipmentTemplates[]` -> `id`, `name`, `slot`, `baseRarity`, `baseStats`, `statGrowthPerLevel`, `passivesByRarity`.
- **`lootboxes.json`**: `lootboxes[]` -> `id`, `cost`, `fallbackCost`, `dailyAdFreeLimit`, `adCooldownSeconds`, `dropWeights`, `pityConfig` (`guaranteedRarity`, `maxPulls`).
- **`stages.json`**: `stages[]` -> `chapter`, `stage`, `name`, `isBoss`, `recommendedPower`, `waves[]`, `rewards`.
- **`save_data.json`**: Root keys MUST be: `schemaVersion`, `antiCheat`, `currencies`, `progression`, `roster`, `inventory[]` (uses unique `instanceId` + `templateId`), `pityCounters`, `afkRewards`, `dailyLogin`, `adMilestones`, `monetization`.

## 2. EventBus Autoload Signals (`res://autoload/EventBus.gd`)
All cross-module communication MUST use these signals:

```gdscript
# Combat State & Stats
signal battle_state_changed(new_state: int)
signal unit_hp_changed(is_player: bool, current_hp: int, max_hp: int)
signal enemy_break_changed(current_break: int, max_break: int)
signal player_ap_changed(current_ap: int, max_ap: int)
signal enemy_intent_updated(intent_icon: String, hit_count: int)

# Combat Timing & Feedback (Drives VFX, SFX, Floating Text)
signal player_action_started(skill_name: String, is_counter: bool)
signal player_action_impact(skill_name: String, damage_dealt: int, is_crit: bool)
signal enemy_telegraph_cue(can_parry: bool, time_to_impact_ms: int)
signal enemy_strike_frame_started(can_parry: bool, active_window_ms: int)
signal defense_resolved(result: String, damage_taken: int) # "PARRY" | "PERFECT_DODGE" | "DODGE" | "HIT"
signal counterattack_triggered()
signal hit_stop_requested(duration_sec: float, time_scale: float)
signal camera_shake_requested(intensity: float, duration_sec: float)

# Economy & Monetization
signal currencies_updated(currencies: Dictionary)
signal ad_reward_granted(placement_id: String)
signal ad_failed_or_closed(placement_id: String)
signal iap_purchase_succeeded(product_id: String)
```
