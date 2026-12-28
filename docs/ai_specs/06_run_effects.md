# 06 — Run effects, the hero's carried state and the reward step

Phase 3 of the UI/UX overhaul (Task 15.7). Owner decisions of 2026-12-17: one quick reward step after every won node; everything
on the hero carries from node to node; a node change counts as a turn; elite loot goes into the bag.

## 1. Run effects (`scenes/battle/RunEffects.gd`)

Everything that changes a fight from outside the hero is one list of effects. Today the sources are the expedition's Blessings
(`BLESSING`), the Blood Contract (`CONTRACT`) and the stage mutator (`MUTATOR`). Relics, Curses and new mutators plug in by adding
an entry with their own `source`; BattleFSM and PlayerActionResolver only call `run_fx.fire(...)`.

- Built by `RunEffects.build(blessings, contract, mutator_id)`. `ExpeditionManager.run_effects()` builds the run's list;
  `BattleFSM.start_battle` builds one with the stage mutator only. `ExpeditionManager.compute_blessing_modifiers()` is now `run_effects().mods()`.
- **`bonuses`**: stat changes, summed by `mods()` and applied by `CombatFormula.apply_blessing_modifiers`. Keys: `atkPct`, `defPct`,
  `maxHpPct`, `critRate`, `critDamage`, `parryWindowMs` (int), `breakMult`, `lifestealRatio` (engine only: no Blessing uses it), `goldPct`
  (Gilded Hand: not a combat stat, see §5). The contract adds `parryWindowMs = -parryPenaltyMs`.
- **`enemyAtkMult`**: multiplied over all effects (`enemy_atk_mult()`), with the node's `statScale`.
- **`triggers`**: `[{"on": <event>, <filters>, <actions>}]`. Matching triggers are summed and applied once (two heals show as one number).
  - Events: `turn_start` (info `player: bool`; filter `side: "player" | "enemy"`), `parry` (info `perfect: bool`; filter `perfect: true`).
  - Actions: `loseMaxHpPct` (never below 1 HP; on the turn start only, through `StageToll`, spec 01), `healMaxHpPct`, `gainAp`, `cleanse` (the hero's statuses).
  - FSM call sites: `_enter_turn_start` fires `turn_start` (not on the turn right after a revive), `PlayerActionResolver.on_parry` fires `parry`.
- Data (`data/expedition.json`): the parry Blessings use triggers (`bl_surging_spirit` on a perfect parry, `bl_spirit_surge` on every parry; no Blessing heals any more, the `healMaxHpPct` action stays for `POISON_MIASMA`);
  `mutators[]` holds `POISON_MIASMA` (turn-start drain 2%, any parry heals 2%, a perfect parry 5% and it cleanses) and `BLIND_FOG` (`timing`: `cueLeadMult 0.6`, `hideCueType true`; `RunEffects.timing()` folds every effect's `timing`, see `07_combat_mechanics.md` 4).
  `DataManager.get_mutator(id)`. The old stat keys `parryBonusAp` / `parryHealPct` are gone.
- `validate_data.py` checks bonus keys, trigger events, filters and actions, and that every stage mutator has an entry.
- To add an event: fire it from the FSM / resolver at the right moment, add it to `RunEffects.EVENTS` and `EFFECT_EVENTS` in the validator.
  To add an action: sum and apply it in `fire` / `_apply`, add it to `EFFECT_ACTIONS`.

### The skies of chapters 4 and 5 (PLAN Task 20.57)

A mutator with a `sky` block gets a `SkyRule` (`scenes/battle/SkyRule.gd`, held by `RunEffects.sky`); it starts anew with every fight and is drawn by `SkyHud`.
- **`HOLLOW_MOON`** (chapter 4, `kind` "moon"): the phase steps at each hero turn: wane, wane, dark (enemy hits x1.25), bright (hero hits x1.25, in `RunRules.shape_skill`, so the skill card's estimate has it).
- **`BLACK_FLAME`** (chapter 5, `kind` "fire"): each enemy turn leaves one flame, 3 at most; each burns 1% of Max HP at the start of the hero's turn and stops at 1 HP. One Perfect puts them all out and that
  turn leaves none; a staggered enemy leaves none.
- The numbers also stand in the mutator's `desc` and its Vietnamese (`vi_data_c.json`): change them together. Art: `art_src/sky/sky_art.py`. Captures: `tools/rig/sky_shot.gd`, `sky_ui_shot.gd`. Tests: `tests/test_sky.gd`.

## 2. The hero's carried state (`scenes/battle/RunCarry.gd`)

- `RunCarry.capture(fsm)` at a node win: HP, AP, the hero's statuses (burn, bleed... with `duration`), self buffs (with `turns`,
  `atkDelta`, `parryDelta`), a stun, and for a karma hero the stance, fire shield (`shield`, `shield_turns`), `realm_turns`, `body_turns`.
- `ExpeditionManager.record_battle_clear(hp, ap, carry)` keeps it in `hero_carry` (HP / AP stay in `persistent_hp` / `persistent_ap`,
  which campfire, altar and merchant change). `carry_for_next_node()` merges them; `_reset_common_run_state` (new run, retry) drops it.
- `BattleFSM.start_expedition_node(hero, stage, node, fx: RunEffects, carry, used_revive)` → `_init_combat` builds fresh stats from
  gear + `fx.mods()`, spawns the enemy, then `RunCarry.restore` puts the state back (a buff's stat change is re-applied once) before the first turn.
- **A node change is the hero's next turn:** the first turn of the new node ticks as any turn does (a bleed bites, buffs and the shield
  count down by one; a shield with 1 turn left ends). Nobody gains or loses a turn by changing node.
- What sits on the enemy (Nghiệp Hỏa stacks, Dấu Ấn, Vỡ Giáp, enemy statuses) dies with that enemy. `KarmaCombat.reset_for_enemy`
  only clears that side now, so the stance and shield also stay across the waves of a single battle.

## 3. The reward step (`ExpeditionOverlay`, `LootFly`, `RewardSheet`)

- A won node shows no victory dialog. `handle_battle_victory` records the clear, sets the banner to NODE CLEARED, and:
  - **Loot** (`LootFly.play`): coins / stones / gems burst from the enemy and fly into the bag icon on the expedition strip; the bag
    jolts and its numbers tick per landing; a `+N GOLD +N STONES (+N HELL EMBER)` text rises. Square pixel icons only.
  - **Cards** (`RewardSheet`, 0.35 s later): 3 Blessing cards come up over the bottom panel, where the skills lie (`PickCard`, Task 20.95; the field stays in view). A tap pops the card
    and the next node starts at once (the next enemy comes in as soon as the last one's death clip has ended, Task 20.213). One pick a fight (there is no TAKE 2); REROLL [AD]
    stays, once per popup; while an ad plays the cards take no tap, and a reward that comes back after the run moved on is dropped.
  - ABYSS: the loot flies, then the next floor; every 5 floors the milestone choice (Blessing, rest, Curse, retreat) (`09_modes.md`).
  - The last STAGE node goes straight to the end screen (`EndScreen`, Task 20.97), the run's one summary: the loot, gear and Relics as tiles, and the road of the run when there is room; many tiles shrink to the height that is left (Task 20.132). A won campaign stage offers NEXT STAGE (banks the loot, then the Loading screen of the next one) over RETURN HOME; a run under Curses and 5-5 have CONTINUE only. The first win of a stage moves Home's selected stage to the one it opened (`CombatFormula.commit_victory_to_save`, `RunEnd.next_stage`).
- **The bag** (`ExpeditionManager.bag_totals`): the stage reward shared over its battle nodes (the cleared share) plus `bonus_loot`;
  in the Abyss, its banked loot plus the stretch since the last milestone. What is paid at the end does not change: the full stage reward + `bonus_loot`, all of it lost on a defeat.
  The elite's +4 Upgrade Stones now go into `bonus_loot` (with its Hell Ember) instead of straight into the save.
- The strip (`ExpeditionModalBuilder.build_shell`, 56 tall, drawn above the dim): `NODE i/n [ROLE] • [MUTATOR] • [PACT]`, then
  Blessings held, the bag, gold, stones (and gems in the Abyss, where a big `FLOOR N` and `MILESTONE AT M` replace the node text).

## 4. Tests

`tests/test_run.gd` (71 checks): effect bonuses and tags, the 12 Blessings (small, none heals), the mutator and Blessing triggers through the
real parry path, the carry across nodes (one tick, the buff applied once, the enemy side cleared, a new run drops everything), the bag share
and elite loot, Gilded Hand's gold, the four Crossroads numbers, and the reward step in the real battle scene (no dialog, loot flies, 3 cards,
one pick starts the next node with the HP carried as it was even for Stoneheart, an elite pick has no TAKE 2, no pick during the reroll ad,
a late reward ignored, the final summary). `tests/test_layout.gd` checks the sheet at every aspect ratio.
The autoplay bot plays the cards like any dialog (the dim is a blocker; the cards are Buttons).

## 5. The 12 Blessings (redesign Phase 2, `10_redesign.md` §5; numbers TEMPORARY until the owner approves)

One pick a fight, small numbers (about +5% COMMON / +8% RARE / +12% EPIC), nothing heals: no lifesteal, no heal trigger, and a Max HP
Blessing gives the bar room, not HP (the carried HP stays as it is; `ExpeditionOverlay._on_pick_blessing` no longer adds any).
Removed: Blood Chalice, Sanctified Guard, Vampiric Covenant, Aegis of Cinders (the engine keeps `lifestealRatio` and `healMaxHpPct` for skills and `POISON_MIASMA`).

| id | name | rarity | effect (data) |
|---|---|---|---|
| `bl_iron_resolve` | Ashen Edge | COMMON | +5% Attack: `atkPct 0.05` |
| `bl_grave_ward` | Crypt Ward | COMMON | +6% Defense: `defPct 0.06` |
| `bl_keen_reflex` | Watcher's Eye | COMMON | +8 ms Parry window: `parryWindowMs 8` |
| `bl_shatter_blow` | Ironbreaker | COMMON | +8% Break damage: `breakMult 0.08` |
| `bl_assassin_eye` | Executioner's Mark | RARE | +4% Crit Rate, +10% Crit Damage |
| `bl_surging_spirit` | Pulse Conduit | RARE | a PERFECT Parry grants +1 AP (trigger `parry`, `perfect`, `gainAp 1`) |
| `bl_gilded_hand` | Gilded Hand | RARE | +8% Gold from each battle won after the pick: `goldPct 0.08` |
| `bl_stone_heart` | Stoneheart | RARE | +8% Max HP, no heal: `maxHpPct 0.08` |
| `bl_eclipse_sovereign` | Sovereign's Wrath | EPIC | +12% Attack: `atkPct 0.12` |
| `bl_chronos_edge` | Stillwater Stance | EPIC | +14 ms Parry window, +12% Break damage |
| `bl_spirit_surge` | Spirit Surge | EPIC | every Parry grants +1 AP and +6 ms Parry window |
| `bl_bulwark_oath` | Bulwark Oath | EPIC | +12% Defense, +6% Max HP |

- **`goldPct`** is folded by `RunEffects.mods()` like the other bonuses but is no combat stat: `ExpeditionManager.record_battle_clear` adds
  (stage gold / battle nodes) x `goldPct` to `bonus_loot["gold"]` for each battle won while the Blessing is held (STAGE mode only, so a Cursed
  run pays it too, times the Curses' extra). A Blessing may carry `modes` (the modes where it pays): `roll_blessing_choices` skips it elsewhere,
  so Gilded Hand is never offered in the Abyss, Boss Rush, Survival or Treasure Hunt (their gold is a pot of their own).
- **One pick per fight:** the elite `blessing_take_two` ad, `can_take2`, `_picks_remaining` and `elite_take_two_used` are gone. REROLL [AD]
  stays (once per popup), the elite pick is RARE at least, a Blood Contract's `guaranteedEpicBlessing` makes the one pick EPIC at least, and the
  Abyss / Boss Rush / Survival picks are unchanged. `RewardSheet.open(title, choices, can_reroll, online, fresh, ...)` lost `can_take2`.
- `validate_data.py`: exactly 4 Blessings per rarity, unique ids, no `lifestealRatio` bonus, no `healMaxHpPct` / `loseMaxHpPct` trigger, each bonus
  small (`atkPct`, `defPct`, `maxHpPct`, `critRate`, `critDamage`, `goldPct`, `breakMult` at most 0.15; `parryWindowMs` at most 20), `modes` known.

## 6. The Ashen Crossroads and the pre-boss sanctuary (TEMPORARY numbers, `expedition.json` `crossroads`)

Shown since Task 20.95 as cards in the battle's bottom panel (`PickBook.roads` / `contracts` -> `RewardSheet.deal`), each with an `act` a tap runs; AP and Gold stand beside the title.

A refused Blood Contract may be mocked (Task 20.221, `ContractTaunt`, `taunts`): from `afterRefusals` in a row on, with `chance`, never twice running nor with the last line. The count (`contractRefusals`: `n`, `last`, `quiet`) lies in the save and a signed contract wipes it. JUST FIGHT, X, a tap outside and Back begin the fight; LOOK AGAIN deals the contracts again.

No healing of note. `ExpeditionManager.apply_campfire / apply_cursed_altar / apply_merchant` read the block (`DataManager.get_expedition_crossroads()`);
`ExpeditionOverlay._show_event_modal` builds the button texts from it; the `ev_crossroads` choice labels repeat the numbers and the validator checks they match.

| Choice | Effect | Data keys |
|---|---|---|
| Campfire Rest (free) | +10% Max HP | `campfireHealPct 0.10` |
| Sacred Bonfire [AD] (`campfire_overcharge`) | +20% Max HP and +3 AP (was a full heal and +5 AP) | `bonfireHealPct 0.20`, `bonfireAp 3` |
| Cursed Altar | -20% of current HP (never below 1) for one EPIC Blessing | `altarHpCostPct 0.20` |
| Wandering Merchant | 80 Gold for a RARE (or better) Blessing and +2 AP | `merchantGold 80`, `merchantAp 2` |

The pre-boss sanctuary (a rest-only modal) offers the same Campfire and Bonfire, and its `Whetstone Meditation` RARE Blessing stays. The
mode milestone rests (Abyss, Boss Rush, Survival `healPct`) are mode rules (`09_modes.md`) and are not part of this.
