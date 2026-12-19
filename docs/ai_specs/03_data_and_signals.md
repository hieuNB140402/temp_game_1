# SPEC 03: DATA SCHEMAS & EVENTBUS CONTRACT

## 1. JSON File Contracts (`res://data/`)
Preserve exact field names when generating or parsing JSON:
- **`heroes.json`**: `heroes[]` -> `id`, `name`, `archetype`, `unlockType`, `unlockCost`, `iapProductId`, `baseStats` (`maxHp`, `attack`, `defense`, `critRate`, `critDamage`, `startAp`, `maxAp`, `parryWindowMs`, `dodgeWindowMs`), `gimmick`, `basicAttackId`, `counterAttackId`, optional `executionId` (an `EXECUTION` skill with `execution: true`, 0 AP), `skillIds[]`; top-level `retiredHeroes[]` (`id`, optional `refund`) for `SaveMigration`.
- **`mechanics.json`**: `execution` (`killThresholdByRole`, `killBonusGoldPct`), `perfectChain.milestones[]` (`at`, `nextHitDamagePct` | `gainAp` | `breakDamage`, `wrap`), `statusInteractions[]` (`id`, `on`, `with`, `karmaStacksCountAsBurn`, `damagePerBurn`). See `07_combat_mechanics.md`.
- **`relics.json`**: `maxLevel`, `slots[]` (`unlock` stage | abyssFloor), `upgradeCost[rarity][]` (`upgradeStones`, `gold`), `duplicateEmber[rarity]`, `drops[ELITE|BOSS|CHAPTER_BOSS]` (`chance`, `weights`), `firstRelic`, `relics[]` (`id`, `name`, `rarity`, `icon`, `tint`, `desc` with `{key}` / `{key%}`, `effect`: hooks and `bonuses`, each value a number or a list of one per level). Save `relics` (`owned`, `equipped`); signals `relic_triggered(relic_id, text, on_enemy)`, `relics_changed`. See `08_relics.md`.
- **`modes.json`**: `unlocks[mode]` (`stage`, `label`), `curses[]` (`id` cu_*, `name`, `desc`, `kind`, `icon`, `rewardPct`, rule keys or `mutator`), `cursed` (`maxCurses`, `fullMark`, `fullMarkGemsMult`), `trial` (`floors`, `lossesPerWeek`, `adRetriesPerWeek`, `replayGoldPct`, `slots`, `roles`, `pools`, `statScale[]`, `shields`, `rules[]` (`curse` | `mutator` | inline `id` tr_*, `tier`, `excludes`, `icon`), `rewards` (`gold[]`, `upgradeStones[]`, `gems`, `goldenKeys`, `relicRoll`)), `treasure` (`mapsPerDay`, `adMapsPerDay`, `fallKeepPct`, `rows[]` (START | BOSS, or `n` [min, max] and `weights` by node type), `maxSameInRow`, `linkReach`, `extraLinkChance`, `tiers[]` (`id`, `name`, `stage`, `label`, `loot`, `trapLeadMult`, `relicChance`, `statScale` and `shields` by role, `pools` by role, `gear[]`), `loot` by kind (BATTLE, ELITE, BOSS, CHEST, TRAP_PERFECT: `gold`, `upgradeStones`, `gems`, `standardKeys` as [min, max], `gemsChance`, `keyChance`, `gearChance`, `relicMult`), `chest` (`cursedChance`, `cursedMult`), `traps` (`count`, `maxHpPct`, `firstCueMs`, `gapMs`, `kinds` {fire, blade: `leadMs`}), `merchant[]` (`id`, `name`, `desc`, `icon`, `price`, one of `healPct` / `rarity` / `standardKeys` / `relic`, `minTier`), `altar` (`bloodPct`, `blessingRarity`)), `bounty` (`targets[]`, `tiers[]` (`id`, `name`, `statScale`, `conditions`, `rewardMult`, `gems`, `color`), `traits[]` (`id`, `epithet`, `curse` or inline `name` / `desc` / `icon` / `shieldBonus`, `tint`), `conditions[]` (`id`, `name`, `desc` with %d, `icon`, `n` by tier, or `rule` (a Trial rule id); `tiers`, `excludes`), `allClear` (`goldenKeys`, `gems`)), `bossrush` (`bosses[]`, `finale` (`enemyId`, `title`, `shieldBonus`, `tint`, `enemy` overrides: `baseStats`, `phase2ThresholdHpRatio`, `frenzy`), `maxBosses`, `statScale`, `pick` (`blessingRarity`, `healPct`, `spoilsPct`), `variants[]` (`id`, `name`, `icon`, `color`, `desc`, `statScale`, `enemyTempo`, `perfectOnly`, `curses`, `rewardMult`, `gems`, `firstClear` (`relic` or `goldenKeys`), `needs`)), `survival` (`main`, `bosses[]`, `bossEvery`, `statScale`, `growth` (`perWave`, `cap`, 0 = none), `rules` (`from`, `every`), `affixCount[]` (`from`, `count`), `affixes[]` (`id` REGEN | GUARD | FURY | HEX | SWIFT, `name`, `desc`, `icon`, `color` and its numbers: `below`, `healPct`, `cut`, `atkMult`, `apDrain`, `bleedAtk`, `bleedTurns`, `tempo`), `between` (`healPct`, `pickEvery`, `maxBlessings`, `pick`), `milestones[]` (`wave`, `rewardMult`, `gems`, `goldenKeys`, `first`)), `abyss` (`milestoneEvery`, `eliteEvery`, `bossEvery`, `pools`, `scale`, `shields`, `ladder[]`, `surge`, `pool`, `rewards`, `milestone`, `firstClear[]`). Save `abyss` (`bestFloor`, `claimed`, `runs`). Mutators may carry the run-rule keys (`hazard`, `variants`, `enemyTempo`, ...). See `09_modes.md`. Save: `cursed` {`marks` {"ch:st": best Curse count}, `last` [ids]} (Cursed Expedition); `trial` {`week`, `cleared`, `claimed`, `losses`, `ads`, `earned`, `best`} (Trial Tower, this week); `treasure` {`day`, `used`, `ads`, `maps`, `cleared`, `run`} (Treasure Hunt: today's maps and the map in progress); `bounty` {`day`, `claimed`, `bonus`, `earned`, `total`} (Bounty Hunt: today's claims); `bossrush` {`week`, `claimed`, `first`, `flawless`, `best`, `clears`} (Boss Rush: this week's claims, first clears, records); `survival` {`week`, `claimed`, `first`, `best`, `runs`} (Survival Arena: this week's milestones, first-ever milestones, the best wave). A Survival wave node carries `affixes` (the affix dicts of `modes.json` `survival.affixes`; `EnemyAffixes`, `fsm.affixes`). A battle node may carry `name` and `title` (the HUD's name and epithet) and `enemy` (overrides of the enemy's data: base stats, phase threshold, Frenzy), applied to a copy of the enemy's data (`RunRules.dress`). An enemy may carry `trap: true` (the trap gauntlet: it acts first and has no turn for the hero) and a hit `maxHpPct` (damage as a share of Max HP), `hazard: true` and `trap` (fire | blade). The game's day: `SaveManager.get_day_key` = `GameClock.day_key` (device time, never going back; the latest key in `antiCheat.maxDayKey`).
- **`skills.json`**: `skills[]` -> `id`, `name`, `type` (`BASIC`|`SKILL`|`COUNTER`), `apCost`, `apGain`, `damageMultiplier`, `breakDamage`, `ignoreDefRatio`, `statusEffects[]`, optional `lifestealRatio`, `detonateStatus`, `detonateMult`, `anim`, `vfxId`, `hits`, `selfOnly`, `noDamage`, `info` and a hero-mechanic `karma` block (see `05_karma_stances.md`). `heroes.json` may declare `mechanic` + `mechanicConfig`. Signals: `karma_changed(state: Dictionary)` (state includes `last_blast`), `karma_burn(stacks: int, damage: int)`, `karma_reflect(damage: int)` (a parry under Bất Diệt Hỏa Thân). `data/karma_fx.json`: `layers` (skill `vfxId` -> pixelfx effects with anchor, time, size) and `drop` (procedural parts a skill's layers replace), see `FxLayers.gd`. Skill fields for effects: `motion` (`pierce` | `shadow_step`), `windupAnim` / `windupMs` (self-only skills: the clip is the whole action).
- **`enemies.json`**: `enemies[]` -> `id`, `name`, `tier`, `baseStats` (`maxHp`, `attack`, `defense`, `maxBreakGauge`), `phase2ThresholdHpRatio`, optional `shieldLayers`, `shieldDamageReduction`, `attacks[]` (`id`, `intentIcon`, `phase`, `weight`, `hits[]` -> `telegraphCueMs`, `impactTimeMs`, `damageMultiplier`, `canParry`, `canDodge`, `statusEffect`, optional `feintOffsetMs`).
- **`equipment.json`**: `equipmentTemplates[]` -> `id`, `name`, `slot`, `baseRarity`, `baseStats`, `statGrowthPerLevel`, `passivesByRarity`.
- **`lootboxes.json`**: `lootboxes[]` -> `id`, `cost`, `fallbackCost`, `dailyAdFreeLimit`, `adCooldownSeconds`, `dropWeights`, `pityConfig`.
- **`stages.json`**: `stages[]` -> `chapter`, `stage`, `name`, `isBoss`, `recommendedPower`, optional `mutator` (`NONE`|`POISON_MIASMA`|`BLIND_FOG`), `waves[]` (legacy fallback), optional `nodes[]` (`type`: `BATTLE`|`EVENT`|`REST`, `role`: `NORMAL`|`ELITE`|`BOSS`, `enemyId`, `statScale`, `shieldLayers`), `rewards`.
- **`expedition.json`**:
  - `blessings[]` -> `id`, `name`, `rarity` (`COMMON`|`RARE`|`EPIC`), `desc`, `bonuses` (`atkPct`, `defPct`, `maxHpPct`, `critRate`, `critDamage`, `parryWindowMs`, `breakMult`, `lifestealRatio`), optional `triggers[]` (`on`: `turn_start`|`parry`, filters `side` / `perfect`, actions `loseMaxHpPct`, `healMaxHpPct`, `gainAp`, `cleanse`; see `06_run_effects.md`).
  - `mutators[]` -> `id` (every stage `mutator` but `NONE`), `name`, `desc`, `bonuses`, `triggers[]` (same format as a Blessing's).
  - `events[]` -> `id`, `name`, `desc`, `choices[]`.
  - `contracts[]` -> `id`, `name`, `desc`, `enemyAtkMult`, `parryPenaltyMs`, `goldMult`, `stoneMult`, `bonusKeys`, `guaranteedEpicBlessing`.
- **`save_data.json`**: Root keys: `schemaVersion`, `antiCheat`, `currencies`, `progression`, `roster`, `inventory[]`, `pityCounters`, `afkRewards`, `dailyLogin`, `adMilestones`, `monetization`, `relics` (owned, equipped), `abyss` (Endless records), `cursed` (Cursed Expedition marks, last pick), `trial` (Trial Tower: this week's record and the best week), `treasure` (Treasure Hunt: today's maps, the map in progress), `bounty` (Bounty Hunt: today's claims), `bossrush` (Boss Rush: this week's claims, first clears, records), `survival` (Survival Arena: this week's milestones, first-ever milestones, the best wave), `settings` (`musicVolume`, `sfxVolume`, 0..1, written by the pause dialog and the Home Settings dialog; `fps`, the frame-rate cap, 30 or 60, default 30, picked in the Home Settings dialog and applied by `FrameRate` (`autoload/FrameRate.gd`) as `Engine.max_fps` once the save is loaded; headless runs are never capped, and the on-device autoplay bot locks 60 fps; all merged into old saves by `_merge_defaults`, so an old save runs at 30 fps).

## 2. EventBus Autoload Signals (`res://autoload/EventBus.gd`)
```gdscript
# Combat State & Stats
signal battle_state_changed(new_state: int)
signal unit_hp_changed(is_player: bool, current_hp: int, max_hp: int)
signal unit_healed(is_player: bool, heal_amount: int)
signal enemy_break_changed(current_break: int, max_break: int)
signal enemy_shield_changed(current_layers: int, max_layers: int)
signal player_ap_changed(current_ap: int, max_ap: int)
signal enemy_intent_updated(intent_icon: String, hit_count: int)   # still emitted; the HUD no longer shows an intent tag
signal player_turn_skipped()   # SKIP TURN: no action, no AP

# Combat Timing & Feedback
signal player_action_started(skill_name: String, is_counter: bool)
signal player_action_impact(skill_name: String, damage_dealt: int, is_crit: bool)
signal skill_vfx_requested(vfx_id: String, from_player: bool)
signal status_detonated(status_type: String, burst_damage: int)   # also BLOODFIRE (CombatMech)
signal enemy_staggered(on: bool)
signal enemy_passive(kind: String, value: int)   # EnemyPassives: bleed (stacks), rust (burst), rust_heal, carapace (1 on, 0 off), carapace_hit (% cut)
signal enemy_affix(kind: String, value: int)   # Survival Arena (EnemyAffixes): REGEN (HP healed), GUARD (cut %), GUARD_BROKEN, HEX (AP drained)
signal execution_landed(killed: bool)
signal perfect_chain_changed(count: int, milestone: int)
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
