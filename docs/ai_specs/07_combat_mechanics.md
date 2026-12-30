# 07 — Combat mechanics: Stagger and Execution, Perfect Chain, Blind Fog, status interactions

Batch 1 of the gameplay expansion (Task 16.1, approved after a demo round on 2026-12-17). Order agreed with the owner: mechanics,
then the enemies (rebuilt with rigs, data move sets, AI, balance), then the modes (Boss Rush, then Relics + Endless Abyss).
The numbers live in `data/mechanics.json`; the rules in `scenes/battle/CombatMech.gd` (`BattleFSM.mech`, rebuilt every fight);
the battle screen's side in `scenes/battle/CombatMechHud.gd` and `HudCues.gd`. Tests: `tests/test_mechanics.gd`.

## 1. Stagger

- A full Break gauge staggers the enemy, once, whether the break came from the hero's action or from a parry in the enemy's combo
  (`CombatMech.stagger`, from `BattleFSM._damage_enemy_break` and `_enter_post_action_check`). It sets `_stunned["enemy"]`, shatters
  every shield layer and emits `enemy_staggered(true)`.
- A break during the enemy's combo cuts the combo: no further hit starts (`_advance_enemy_hit_or_finish`). A counter that was earned still fires.
- The Break has one sound for every enemy (`enemy_break` in `data/audio.json`) and a golden mirror shattering behind it (`enemy_break` in `data/karma_fx.json`).
- The staggered enemy loses its next turn. The stagger lasts through the hero's next turn (`stagger_turn`), with `+30%` damage taken
  (`STUNNED_DAMAGE_MULTIPLIER`), and ends when that turn ends (`on_turn_end`): the gauge empties, `enemy_staggered(false)`.
  An extra action inside the turn (Dấu Ấn) keeps it.
- Screen: the enemy gets a cold tint and small cross glints over its head, a pulsing STAGGERED call above it (never a ring).
- **Break gauge rules (redesign phase 2, `mechanics.json` `stagger`, numbers TEMPORARY, `11_combat_balance.md`):** every enemy's gauge is its data (`maxBreakGauge`)
  times `gaugeMultByRank[rank]` (B, A, S; `CombatMech.gauge_mult`, applied in `CombatFormula.build_enemy_wave`); the amounts that fill it (parry 20, perfect parry 32,
  counters, skills, chain milestones) are unchanged. After each enemy turn in which the hero parried nothing the gauge loses `decayPct` (20%) of what it holds
  (`CombatMech._enemy_turn_ended`; a staggered enemy's gauge is left alone). When a Stagger ends the gauge takes nothing for `immuneTurns` (2) enemy turns
  (`break_immune`; `BattleFSM._damage_enemy_break` returns early; signal `enemy_break_immune_changed`, the HUD dims the bar and shows BREAK PROOF n). A hero may build
  less Break than the others: `heroes.json` baseStats `breakDamageBonus` (the samurai 0.8) is added to his `breakDamageMult`.

## 2. Execution

- On the stagger turn the skill area shows **EXECUTE** (`ExecuteBtn`, at the top, under the header): the hero's `executionId`
  skill, for the Hellfire Samurai `sk_hellfire_execute` **Diêm La Trảm** (`type: EXECUTION`, `execution: true`, 0 AP, x3.2,
  30% armour pierce, clip `skill_execute`: crouch, leap, a cut straight down, `motion: execute`). Once per stagger, no timing
  window; a normal skill can be used instead.
- After its blow (`PlayerActionResolver` -> `finish_execution`) an enemy at or below `killThresholdByRole[role]` of its max HP
  dies outright: `NORMAL 0.35`, `ELITE 0.25`, `BOSS 0.15`. `execution_landed(killed)`.
- A kill by Execution pays `killBonusGoldPct` (0.15) of the stage's gold per kill: a single fight adds it in `victory_loot`
  (split across the waves), an expedition adds it node by node in `ExpeditionManager.record_battle_clear(..., execution_kills)`
  (STAGE: `stage gold x pct x kills / battle nodes`, into `bonus_loot`; ABYSS: the floor's gold x pct x kills, into the stretch).
- Screen: `ExecutionVfx` (a crimson gather, a glint on the blade, the cut drawn whole so it holds through the hit-stop, flares,
  a dark beat, shake, floor cracks, embers; ash on a kill). Banner `EXECUTED · BONUS GOLD`, or `EXECUTION` when the enemy stands.

## 3. Perfect Chain

- `PERFECT_PARRY` / `PERFECT_DODGE` add 1; `PARRY` / `DODGE` keep it; `HIT` or a lock-out (`MISS_WINDOW`) reset it to 0.
  It carries across turns and expedition nodes (`RunCarry` `chain`), like everything on the hero.
- Milestones (`perfectChain.milestones`): at 3 the next hit (the first blow of the next damaging action, `firstHit`) lands `+20%` (once, `boost`), at 6 `+1 AP`, at 9 `+40`
  break damage and the chain wraps to 0. `perfect_chain_changed(count, milestone)`.
- Screen: under the hero's feet, right above the bottom panel and in line with the AP row: `PerfectChainBar`, `PERFECT xN` and nine cut stones on a dark band (the milestones bigger and gold, an unlit one an empty socket, the newest flashes). It is always up, at 0 too, and names the next reward ("At 6: +1 AP"); a tap on it (92 px tall) opens `RunSheet.open_perfect`: how the chain grows, when it falls to 0, the three rewards. The fight is paused while a `RunSheet` is open.
- AP won by a parry or a Perfect Dodge rises over the hero as `+n` and the energy icon (`EnergyGain`, beside PERFECT, or in the middle over his head after a plain parry), the amount he really got; nothing shows at full AP.
- Sim (12 fights per stage, every stage, tap spread 70 / 40 ms): milestone 3 about once a fight, 6 about 0.1-0.6, 9 under 0.25.

## 4. Blind Fog (chapter 3 mutator)

- `data/expedition.json` `mutators[BLIND_FOG].timing`: `cueLeadMult 0.6` (each hit's warning comes 40% later: `telegraphCueMs =
  impact - (impact - cue) x 0.6`, `CombatMech.cue_hits`, cached per attack) and `hideCueType true`. `RunEffects.timing()` folds
  every effect's `timing` (product / or); the validator checks `cueLeadMult` in 0.2..1 and `hideCueType` a bool.
- With `hideCueType` the glow is one pale colour for every hit, the banner only names the move, both buttons
  flash, the enemy closes in at the same pace either way. Only the cue sounds tell them apart (`sfx_cue_parryable` a short high
  ping, `sfx_cue_unblockable` a deep low boom). The windows and the parry / dodge rules are unchanged.
- Screen: a pixel fog (fbm banks, 4 px cells, stepped alpha) drawn into a quarter-size SubViewport at z 20 over the arena,
  thinning out above the skill panel (`assets/shaders/fog.gdshader`).
- The balance bot taps relative to the impact, not the cue, so it cannot measure the fog's difficulty: play-test it.

## 5. Status interactions

- `statusInteractions[]`: `BLOODFIRE` — at the enemy's turn start, if it carries `BLEED` and at least one `BURN` (Nghiệp Hỏa stacks
  count as burns, `karmaStacksCountAsBurn`), it takes `damagePerBurn (4) x burns`. `status_detonated("BLOODFIRE", dmg)`.
- The rule is in the engine only: the Hellfire Samurai has no Bleed source. Owner decision: Bleed comes later with the Relics.

## 6. One hero (history: the roster is now Aldric Veyr and the Hellfire Samurai, `10_redesign.md`)

- Only the Hellfire Samurai is in the game (owner decision 2026-12-17; the other heroes come back rebuilt with rigs, like the enemies).
  The old designs are in git history (commit 2cf0236).
- `heroes.json` `retiredHeroes[]` (`id`, optional `refund`): `autoload/SaveMigration.sync_roster` (on every load) drops a retired
  hero from the roster, unequips its gear (the items stay in the bag), pays its refund once (Eclipse Kunoichi: 1200 Gems,
  `migrations.retiredHeroesRefunded`) and falls back to the Samurai as the selected hero.
- Home hides the hero arrows and the Hero tab its hero list while there is a single hero.

## 7. Signals (EventBus)

`enemy_staggered(on: bool)`, `execution_landed(killed: bool)`, `perfect_chain_changed(count: int, milestone: int)`;
`status_detonated` also carries `BLOODFIRE`.

## What the battle screen tells (2026-12-23)

- **Cues** (`HudCues`): the banner names the enemy's move (`name` of the attack). Gold = parry, red = dodge: the banner's rim, the light on the enemy, and the button to press stays lit while the other dims. Under fog nothing tells them apart. A hazard names itself (THE GROUND BURNS!, FIRE TRAP!, BLADE TRAP!).
- **Statuses**: `StatusBook.hero(fsm)` / `enemy(fsm)` read every status from the FSM as `{kind, good, n, name, desc}`; `StatusStrip` draws them under each HP bar (the banner with the enemy's move sits right under them: `HudLayout.place_banner`) and pops what is new or grown, or a Relic / affix that acts (`StatusStrip.pop`); `StatusSheet` explains them on a tap and closes when the hero's decision ends.
  A row may carry `show` (text drawn beside the icon instead of the corner number, two places wide) and `full` (it can grow no more: gold): the Corrupted form's damage. When its `n` rises in a fight, `ActTag.grown` shows it over the hero.
- **The icons of a skill** (Task 20.239): `skills.json` `icons` = what it brings, `iconsWith` = what makes it stronger or what it spends (each at most four, none twice; kinds of `StatusBook`, plus `energy`, `pierce`, `cleanse`, `extra`, `crit`). Shown by
  `SkillPlate.marks` (cards, EXECUTE), `SkillPlate.bar` (basic attack, not while EXECUTE stands beside it) and `SkillTreeDetail`. The lines of the hold card take theirs from the words of `info` (`SkillFacts.WORDS`). `test_battle_read` holds all of it to the effect fields in the data (`FIELDS`): a new field needs its row there.
- **The hold card** (`SkillDetail`) shows `SkillFacts.estimate`: the same steps as `PlayerActionResolver.resolve` without a critical hit and without side effects.
- **Floating texts left**: damage, heals, PERFECT (gold for a parry, ice for a dodge, 0.85 s; `DefenseWord`; a plain defence has no word), NOT PERFECT (Boss Rush), REGENERATES, EXTRA TURN, what a shield took, STAGGERED.
