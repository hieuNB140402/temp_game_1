# 09 — Endgame modes

Task 17.2 onward: the seven modes the owner asked for on 2026-12-18, built in this order (each a demo first):
Endless Abyss (17.2, builds the shared base) → Cursed Expedition (17.3) → Trial Tower (17.4) → Treasure Hunt (17.5) →
Bounty Hunt (17.6) → Boss Rush (17.7) → Survival Arena (17.8). All are free; there are no tickets.
Data: `data/modes.json`. Code: `scenes/modes/` (`ModeCatalog`, `ModeScale`, `ModePay`, `GameClock`, `AbyssRun`, `AbyssOverlay`, `CursedRun`,
`CursedOverlay`, `TrialRun`, `TrialOverlay`, `TreasureRun`, `TreasureMapGen`, `TreasureMap`, `TreasureOverlay`, `TreasureEvents`,
`TrapFx`, `BountyRun`, `BountyWatch`, `BountyOverlay`, `BossRushRun`, `BossRushOverlay`, `SurvivalRun`, `SurvivalOverlay`),
`scenes/home/CursedButton.gd`,
`scenes/home/ScenePage.gd`, `scenes/home/SceneNote.gd`, `scenes/home/CursedPicker.gd`, `scenes/home/TrialSheet.gd`, `scenes/home/TreasureSheet.gd`,
`scenes/home/BountySheet.gd`, `scenes/home/BossRushSheet.gd`,
`scenes/battle/RunRules.gd`, `scenes/battle/HazardFx.gd`, `scenes/battle/EnemyAffixes.gd`, `scenes/battle/AffixHud.gd`,
`scenes/battle/AffixFx.gd`.
Tests: `tests/test_abyss.gd`, `tests/test_cursed.gd`, `tests/test_trial.gd`, `tests/test_treasure.gd`, `tests/test_bounty.gd`,
`tests/test_bossrush.gd`, `tests/test_survival.gd`, `tests/test_run_rules.gd`. Data checks:
`.agents/skills/content-balancing/scripts/validate_modes.py` (with `validate_treasure.py`, `validate_bounty.py`,
`validate_bossrush.py` and `validate_survival.py`). Simulation: `tools/sim/abyss_sim.gd`,
`tools/sim/cursed_sim.gd`, `tools/sim/trial_sim.gd`, `tools/sim/treasure_sim.gd`, `tools/sim/bounty_sim.gd`,
`tools/sim/bossrush_sim.gd`, `tools/sim/survival_sim.gd`. Review captures: `tools/modes/abyss_shot.gd`, `tools/modes/cursed_shot.gd`, `tools/modes/trial_shot.gd`,
`tools/modes/treasure_shot.gd`, `tools/modes/bounty_shot.gd`, `tools/modes/bossrush_shot.gd`, `tools/modes/survival_shot.gd`.

**Payout multiplier (phase 3).** The Gold, Upgrade Stones and Gems every mode pays are the tables of `modes.json` (and the stage's rewards for Bounty, Boss Rush and Survival) times
`data/economy.json` `modeRewards` {`goldMult`, `stonesMult`, `gemsMult`}, applied by `scenes/modes/ModePay.gd` where a mode builds the amount it shows and pays (the number on screen is the number
paid; a missing key is 1.0). Keys, Hell Ember, Relics and gear are untouched. See `11_combat_balance.md` section 8.

**The pages before a mode starts (PLAN Task 20.102):** `ScenePage` is the shell of five full pages, each a scene of its own: BACK and title, a line of marks, a backdrop and a free `page` that each lays out in `_lay(size)` whenever the size changes; nothing scrolls. The scenery is `assets/sprites/ui/mode_scenes.png` with `scene_wall`, `scene_crypt` and `scene_floor`, painted by `art_src/ui_modes/scenes.py` (`ScenePage.CELLS` holds the places). What needs more words is told by `tell()` in a `SceneNote`; the phone's Back closes that first. Captures: `tools/rig/prep_shot.gd` (TALL=1 for a long phone).

**The MODES screen (PLAN Task 20.94):** a scrolling page of posters in three groups, TODAY, THIS WEEK and NO LIMIT, the time left on the line of the group. A `ModeTile` is one button: the still poster (`ModePoster`; `art_src/ui_modes/posters.py` paints the sheet), the name, and `set_marks`: the mode's emblem and a number.
`can_start` false (shut, or nothing left) means a tap only opens `ModeInfoDialog` with the rules, and the +1 MAP offer if there is one. `call_out` lights its red dot (`RedDot`). Tiles keep their proportions and follow the width (`set_zoom`). A new mode needs a cell in `ModePoster.CELLS`, a line in `ModesTab.MODES` and a place in a group.

## 1. Shared base

- **Unlocks** (`unlocks[mode]`: `stage` "chapter:stage" in `progression.clearedStages`, `label` for the locked card's button):
  Bounty and Treasure after 1-5; Endless, Cursed and Trial after 1-10; Boss Rush after 2-5; Survival after 3-5.
  `ModeCatalog.is_open(mode)`, `lock_label(mode)`. A locked card shows a lock icon and its label ("CLEAR 1-10").
- **Curses** (`curses[]`, shared by the Abyss and Cursed Expedition): `id` (starts with `cu_`, the overlay routes picks by it),
  `name`, `desc`, `kind` FOE | SELF, `icon` (a `UiKit.ICON_NAMES` name), `rewardPct` (extra loot, 0.05..0.5), and either rule
  keys (§2) or `mutator` (an `expedition.json` mutator folded in by `ModeCatalog.resolved`). `ModeCatalog.card(c)` turns one into a
  RewardSheet card (rarity "CURSE", `big` "+N%" of loot, its rule in red under it).
  Approved values (bot sims): Wrath of the Deep (ATK x1.2, +20%), Iron Hide (HP x1.25, +15%), Hastened Dead (tempo x1.12, +25%),
  Void Whispers (Void Curse, +25%), Burning Floor (Infernal Ground, +25%), Brittle Guard (parry window -25 ms, +25%),
  Withered Flesh (-15% Max HP, +15%), No Respite (healing x0.5, +15%), Frozen Soul (Frozen Soul, +20%).
- **Rules** reach the fight as `RunEffects` entries (`RunEffects.build(blessings, contract, mutator, extra)`, `extra` = the
  mode's rules and Curses with `source` ABYSS / CURSE). Multipliers multiply (`product`), the rest add up (`total`, `total_in`,
  `first`).

### Screens the modes share (Task 20.39)

- **The rules, to read again:** the scroll at the right end of the Perfect bar (`RulesButton`, the same face as the "?" beside it, 96 to touch; Task 20.201) opens `RunSheet.open_rules` (X in the corner): the mode's aim, then `RunBook.sections`
  (a bounty's conditions, a wave's affixes, the rules, Curses, mutator and pact, the Blessings held). It shows only where something rules the fight (`RunBook.key`); Blessings alone do not bring it, and without it the "?" moves to the right end. Its red dot (0.6 of the game's) blinks until it is pressed, and again when the rules change.
  In the Abyss and in Survival the sheet also tells the next milestone and the record. A new mode needs its aim and title in `RunBook`.
- A dialog's title goes through `ThemeHelper.fit_title(ov._title_lbl, text, ExpeditionOverlay.TITLE_W)`, never `.text`: a long one would push the card off the screen.
- `AbyssOverlay.toast` shows one call at a time, and an opening dialog clears it. `RewardSheet` gives two cards half the row each.
- A fight that stops on its own (a broken bounty) calls `TurnPlate.stop()`: no plate and no skills until the next `BATTLE_INIT`.
- Cursed Rush: the call only names its Curses; their icons sit under the hero's HP bar (`StatusBook.hero`).


**The last boss as a guest (Task 20.243, 2026-12-30, data `guest`).** Once the player has cleared `after` (5-5), Syzareth joins the bosses of the modes listed, in both of his forms and never followed by the king, who belongs to the campaign node (`becomes`).
`ModeCatalog.guest(mode)` says whether he is there, `bosses(mode, pool)` adds him at the end of a mode's list, `guest_scales` puts his own `hp` and `atk` on the numbers the mode gives him.

| Mode | Where he stands | HP, attack |
|---|---|---|
| Boss Rush | the finale of every run, for Veyrath | x0.75, x0.75 |
| Trial Tower | floor 10, every second week, never with Parry Only (`without`) | x1.6, x2.2 |
| Endless Abyss | floors 20, 40, 60... | x1.3, x1.1 |
| Survival Arena | waves 10, 20... | x0.6, x0.6 |
| Treasure Hunt | the keeper of tier 3 (`tiers`), about every second map | x3, x4 |

The Bounty has him by its own list (`late`). Numbers: `tools/sim/guest_sim.gd`; test: `tests/test_guest_boss.gd`.

## 2. Run rules (`RunRules.gd`)

| Key | Range | Effect |
|---|---|---|
| `enemyAtkMult` | 1..2 | enemy damage (through `RunEffects.enemy_atk_mult`) |
| `enemyHpMult` | 1..2 | enemy max HP at spawn |
| `enemyTempo` | 1..1.5 | the enemy's attacks play faster (cue and impact times / tempo), stacked with Frenzy in `EnemyMoves.shaped` |
| `healMult` | 0..1 | every heal on the hero (`RunRules.heal`) |
| `skillHpCostPct`, `skillDmgPct` | 0..0.2, 0..1 | a skill that costs AP also costs that share of Max HP (never below 1 HP) and hits that much harder |
| `apGainDelta`, `parryApDelta`, `perfectParryApDelta` | -2..2 | AP from skills (only when they give some, never below 0), parries, Perfect Parries |
| `variants.feintChance`, `variants.echoChance` | 0..0.6 each (summed, capped at 0.6) | attack variants, below |
| `hazard` | `everyTurns` 1..9, `gapMs`, `leadMs`, `damageMultiplier` | a ground eruption after the enemy's last hit every N enemy turns |
| `skillsLocked` | 0..1 | No Skills (Trial Tower): skills that cost AP are sealed (`RunRules.skill_locked`); the basic attack and EXECUTE stay. The FSM refuses them, the deck greys them |
| `defenseOnly` | `DODGE` / `PARRY` | Dodge Only / Parry Only (Trial Tower): the other defence is sealed (`RunRules.defense_allowed`). The FSM refuses its tap; its button is disabled, dimmed and marked SEALED, and the strike cue never flashes it. Under Parry Only a hit that cannot be parried must be taken |
| `perfectOnly` | 0..1 | Perfect (Boss Rush): a plain parry or dodge counts as a HIT (`RunRules.strict`, the tap's result becomes IMPERFECT); only a Perfect is safe. HUD: `NOT PERFECT!` |

`RunRules.dress(enemy, node)` gives a node's enemy its `name`, `title` and `enemy` overrides (base stats, phase threshold, Frenzy) on
a copy, so the data stays untouched (Bounty's names, Boss Rush's Rustbone Warlord).

`RunRules.vary(fsm, attack, turn)` reshapes each attack the enemy starts (not its opener):
- **Feint**: one hit without a feint gets `feintOffsetMs` 550: the fake comes when the hit was due, the real one 550 ms later
  (later hits shift with it). HUD: `FEINT! HOLD...`.
- **Echo**: the last hit comes once more, 380 ms after it, with a 760 ms lead, at 70% damage (`echo: true`). HUD: `ECHO! AGAIN!`
  and a violet cross-flare on the enemy (`HazardFx.echo_mark`).
- **Eruption** (`hazard`, turn % `everyTurns` == 0): a dodge-only hit appended after the last one (`hazard: true`). The enemy does
  not swing and steps home; the floor splits, lava heats up in the cracks, then black spikes and three fires burst out (Task 20.42: `HazardFx`
  hands it to `TrapFx` kind "ground", sheets `ground_*` from `art_src/traps/ground.py`; capture `tools/modes/ground_shot.gd`). Banner `THE GROUND BURNS: PREPARE DODGE`, then
  `DODGE NOW!` and `ERUPTION! DODGE!`. The enemy gets no telegraph glow or hit flash for it (`BattleJuiceController._hazard`).
- **The Treasure traps** (`TrapFx`, Task 20.41): pixel sheets in `assets/sprites/vfx/traps/`, drawn by `art_src/traps/traps.py` (then `pack.py`). Blade: a slot opens, a blade on chains comes down, is drawn up, falls. Fire: a grate glows, a pillar bursts out
  (`fire_back` behind the hero, `fire_front` before him). A warning is 42 frames stretched to the trap's lead. They stand 74 pt before the hero's own place, so a blow touches him and a dodge clears it. Capture: `tools/modes/trap_fx_shot.gd`.

New `expedition.json` mutators built on these keys: INFERNAL_GROUND (eruption every 3rd enemy turn, 0.9x), BLOOD_SACRIFICE
(4% Max HP per AP skill, +30% damage), FROZEN_SOUL (skills and parries -1 AP, Perfect Parry +1), VOID_CURSE (feint 0.3,
echo 0.3).

## 3. Endless Abyss (17.2)

Opens after 1-10; free, unlimited runs; each run starts at floor 1. The Modes tab card shows `BEST: FLOOR N` (`abyss.bestFloor`,
the deepest floor cleared) and `DESCEND`. Greed Dungeon was merged in (its Retreat is a milestone choice) and its card removed.

- **Floors** (`AbyssRun`, `abyss` block): one fight per floor, hero state carried (as in expeditions). Every 5th floor is ELITE
  (pool: Malvok, Vaelor), every 10th a BOSS (Veyrath), the others NORMAL (`pools.NORMAL`,
  the thirteen B enemies: Gargoyle, Gargoyle Spearman, Kobold Mage, since 2026-12-23 the Skullbeak and the Lantern Warlock, since 2026-12-24 the Eclipsed Knight, the Black Tide Caller, the Sunpiercer and Bloodmail, since 2026-12-26 the Gravelayer, the Pyre Eater, the Welltaster and the Half-Given); never the same enemy twice in a row. Stats:
  the enemy's strength follows the campaign (phase 3, `ModeScale`, `11_combat_balance.md` section 8): floor n is the role's node of the stage at place `min(refEnd, refStart + floor((n - 1) x (refEnd - refStart) / (floorsToEnd - 1)))`
  of stages.json (floor 1 = 1-10, floor 41 = 3-5) times `scale.scaleMult` 0.85, ELITE x1.12 (`scale.roleMult`); past floor 41 the 3-5 node grows `beyondPerFloor` 0.03 a floor up to `beyondCap` 2.2;
  the node carries `hpScale` and `atkScale`; Mechanic Shields by floor and role (`shields`). New rigged enemies join the pools by data.
- **Ladder** (the difficulty grows by rules, not by stats): floor 6 Restless Dead (tempo 1.06), 11 a mutator from the pool,
  16 Whispers Below (feints 0.25), 21 pool, 26 Echoing Halls (echoes 0.25, tempo 1.05), 31 pool, 36 Hunger of the Deep (ATK 1.1,
  tempo 1.05), 41 pool, 46 Lightless Depths (ATK 1.1, feints and echoes 0.15). Pool: Poison Miasma, Blind Fog, Infernal Ground,
  Frozen Soul, Void Curse, Blood Sacrifice (never one already in force). From floor 51 Abyssal Surge (+4% tempo) joins every 5
  floors. A floor that brings a rule shows `THE ABYSS DEEPENS: <NAME>` with its description.
- **Loot per floor**: gold 70 + 8 x floor, stones 3 + 0.25 x floor, x role (NORMAL 1, ELITE 1.6, BOSS 2.5) x (1 + Curses' %);
  gems ELITE 5 / BOSS 15; Hell Ember ELITE 1 / BOSS 3 (2 until Task 20.181); ELITE and BOSS floors roll the Relic drop table of that role. Execution kills
  add `killBonusGoldPct`. Loot goes into the run's stretch; it flies into the bag on the strip.
- **Milestones** (every 5 floors): the stretch is banked (kept even after a fall), then one choice:
  BLESSING (1 of 3, COMMON or better from floor 5, RARE from 15, EPIC from 30), REST (heal 50% Max HP, clear ailments),
  TAKE A CURSE (2 offers, the same ones if the player goes BACK and returns; up to 5 Curses), RETREAT (leave with everything).
  The four stand on an `EventBoard` (Task 20.103): three tiles to pick from, one button for the picked one, RETREAT under it; the banked loot over them.
  A hero holds at most 4 Blessings in the Abyss: a 5th pushes out the oldest (`AbyssRun.trim_blessings`).
- **First clears** (paid at once, once per save): floor 5 60 gems; 10 120 + a Relic; 15 120 + a Golden Key; 20 180 + Relic;
  25 180 + Relic; 30 240 + Relic; 40 300 + Relic; 50 400 + Relic. Called out as `FIRST TIME: FLOOR N`.
- **A fall**: Second Wind (`expedition_second_wind`, once per run) is offered first. Then `FALLEN ON FLOOR N`: the banked loot is
  kept; the stretch since the last milestone is lost unless `KEEP IT ALL [WATCH AD]` (`abyss_insurance`). The summary shows the
  best floor and what is taken home.
- **Records** (save `abyss`): `bestFloor`, `claimed` (first clears), `runs`. Relic slots 2 and 3 open at best floor 10 and 25.
- **Screen**: the strip shows a big `FLOOR N` (it kicks on a new floor), `MILESTONE AT M` (or `MILESTONE HERE`) and the Curses'
  `+N%`; the enemy card shows `Floor N`.

### Approved numbers (bot sims, `abyss_sim.gd`, 40 runs per policy, cap 100)

Floors cleared, median (basic / build 1 / build 2), no Curse: strong player (sigma 70 ms) 24 / 39 / 66; average (120) 13 / 14 / 24;
weak (160) 8 / 9 / 14. Falls come mostly on Boss floors. One Curse at floor 5 is about break-even on total loot; a Curse at every
milestone ends runs early (1/5 to 1/2 of the loot); raising the Curse % (x1.6 tried) changed almost nothing, so the values stay.
Without the 4-Blessing cap and the Surge, strong builds passed floor 100 in over half the runs.

## 4. Cursed Expedition (17.3)

- **Where:** Home, on a stage already cleared, once the mode is open (after 1-10): a square violet **CURSED** button stands beside PLAY, under the
  stage banner (2026-12-25, Task 20.83); PLAY gives it room and fills the card when it is not there. A tap opens the sheet. PLAY itself stays a plain run, one tap.
- **The page** (`CursedPicker`, a `ScenePage`): the Curses of the library (§1) as stone tablets on a crypt wall (icon, name, `+N%`). A tap
  wakes one, it burns violet, or lets it sleep; at most `cursed.maxCurses` (3), the others go dark at 3. Under them what the last one touched
  does, a skull per Curse taken, the total and START (`PICK A CURSE`, disabled, with none). It opens with the last pick (save `cursed.last`). START: `ExpeditionManager.start_stage_expedition(ch,
  st, ids)`, which keeps the Curses only if `CursedRun.available(ch, st)`.
- **The run** is the stage's own expedition with the Curses as `RunEffects` (`source` CURSE). The first node calls
  `CURSED EXPEDITION  +N% LOOT` with the Curse names; the strip ends with `[CURSED xN +N%]`.
- **Cost and pay since Task 20.181:** a Torch, and the small pay of a stage won before (`StagePay`: a tenth of its Gold), times the Curses.
- **Loot:** the Curses' sum multiplies gold, Upgrade Stones and Hell Ember: the stage reward, the run's bonus loot and the bag
  (`bonus_loot.cursePct`; `CombatFormula.compute_victory_rewards`, `ExpeditionManager.bag_totals`). Gems, keys, gear and
  Relic drops are not multiplied. x2 loot (ad) doubles after the Curses. A defeat loses it all, as in any stage.
- **Marks** (save `cursed.marks["ch:st"]`): the best Curse count a stage was cleared with, shown as 1-3 skulls and
  `CURSED xN` on the Home banner. The first clear with `cursed.fullMark` (3) Curses pays the stage's `firstClearGems` x
  `fullMarkGemsMult` (1.0) once more (`bonus_loot.markGems`; 30-160 a stage, 1,400 over the 20 stages). The end screen shows all of it inside
  the loot tiles (Task 20.97); it has no line of its own for the Curses.

### Approved numbers (bot sims, `cursed_sim.gd`, 20 runs a stage, 3 bot builds, 2026-12-18)

Whole stage runs (state carried, a random Blessing after each won battle, the free campfire, no Second Wind). Loot against a
plain run, losses counted: a strong player (sigma 70) wins 98-100% with 3 Curses and takes x1.6 in every chapter; an average
player (120) wins 97-99% in chapter 1 (x1.6) but 52-92% in chapters 2-3 (x0.9 to x1.5 by build); a weak player (160) loses
loot with 3 Curses in chapters 2-3 (x0.25 to x0.75). The Curse values stay those of the Abyss; the mark gems equal the
stage's first-clear gems (approved by the owner).

## 5. Trial Tower (17.4)

- **Where:** a TRIAL TOWER card in the Modes tab (open after 1-10; the card shows the next floor, the tries left and the time to
  the next tower). A tap opens the tower (`TrialSheet`, a `ScenePage`): the 10 floors as its tiers, the first at the foot, each with its
  rules' icons and its foe, a black shape until it is reached. The next floor stands out as a balcony: rule names, first-clear reward, FIGHT
  (with no tries left `+1` for an ad). A cleared one has REPLAY, the rest a lock. A tap on a tier tells its rules and reward in full (`SceneNote`).
- **The week** (`TrialRun`, `trial` block): a new tower every Monday 00:00 device time (`week_index` counts weeks from a Monday;
  the UTC offset comes from the system). The tower is drawn from the week's number (`hash("trial_tower:<week>")`), so it is the
  same all week. Rules come from the library (`rules[]`: a Curse by `curse`, a mutator by `mutator` (id `tr_<mutator>`), or an
  inline rule with an `id` starting `tr_`), each with a `tier` 1-3 and optional `excludes`. `slots` gives each floor's tiers
  (floors 1-3 tier 1, 4-7 tier 2, 8 tiers 3+1, 9-10 tiers 3+2): no rule twice in a week and no excluded pair on one floor (the
  pick backtracks). Inline rules: Glass Cannon (`maxHpPct` -0.5, `atkPct` +0.5), No Skills, Dodge Only, Parry Only.
- **Floors:** one battle each, full HP, the hero's gear and Relics, no Blessings, no Second Wind. Floor 5 is an ELITE (Malvok or Vaelor),
  floor 10 a BOSS (the two bosses take turns by week), the rest normal enemies from `pools.NORMAL` (shuffled, none twice in a
  row). Enemy stats (phase 3): the campaign node of the floor's role at `refStages[floor - 1]` (1-10, 2-1 ... 3-5; Veyrath on floor 10) times `scaleMult` 0.9,
  with `hpScale` and `atkScale` (`ModeScale`, `11_combat_balance.md` section 8); shields from `shields` by role.
- **Tries:** a fight takes a try when it starts and gives it back on a win, so a loss (or leaving) costs one. `lossesPerWeek` 5;
  with none left a rewarded ad (`trial_retry`) gives one more, at most `adRetriesPerWeek` 10 a week. A cleared floor may be
  replayed (a loss there still costs a try).
- **Rewards** (paid at once): the first clear of each floor each week pays `rewards` (gold and stones by floor, gems at 5 and 10,
  a Golden Key and a Relic roll (`RelicVault.roll_drop("BOSS", forced)`) at 10); a replay pays `replayGoldPct` of the floor's
  gold. The strip's bag shows the week's earnings.
- **Screen:** the strip's big `FLOOR N` and `TRIAL: <rules>`; a call `TRIAL FLOOR N` with each rule at the start. A win: the
  reward flies in, then `TRIAL FLOOR N CLEARED` (or `TOWER CONQUERED!`) with the reward, the tries left, `NEXT: FLOOR N+1` (it
  starts in place) and RETURN HOME. A loss: `FALLEN ON TRIAL FLOOR N` with RETRY, or `+1 TRY [WATCH AD]` when none is left.
- **Save** `trial`: `week`, `cleared`, `claimed` (first clears paid this week), `losses`, `ads`, `earned`, `best` (the best week,
  kept across weeks). A new week starts the rest over.

### Approved numbers (bot sims, `trial_sim.gd`, 20 weeks, 3 bot builds, 2026-12-18)

Enemy stat scale per floor (level E, chosen by the owner, until 2026-12-21): 2.1, 2.35, 2.6, 2.85, Elite 2.6, 3.1, 3.35, 3.6, 3.85, Boss 2.3
(the campaign topped out at 2.46; a single fight at full HP needs more than an expedition node). Since phase 3 the floors follow the campaign nodes instead (see Enemy stats above); the sim numbers below were made for the old scale. Weeks in which the whole tower
falls: strong (sigma 70) 95-100% on the 5 free tries; average (120) 55-100% free, 100% with ads (about 1 ad a week for a
basic-attack player); weak (160) 15-75% free, 70-90% with ads (up to 6 ads a week). Floors 1-4 are a warm-up; floor 9 (two
rules) and the boss are the walls. The hardest rules for the bots: No Skills, Parry Only, Dodge Only, Void Curse. Rewards
(kept as proposed): floors 1-9 gold 300-780 (+60) and stones 12-36 (+3), floor 5 +40 gems, floor 10 1,000 gold, 50 stones,
100 gems, a Golden Key and a Relic: 5,860 gold, 266 stones, 140 gems, 1 key and 1 Relic for a whole tower (one clear of 1-10
pays 750 gold and 35 stones). A replay pays 20% of the floor's gold.

## 6. Treasure Hunt (17.5)

- **The day** (`GameClock`, shared by the whole game since 17.5): a new day at 00:00 device time. `SaveManager.get_day_key`
  (Daily Login, quests, ad limits, Treasure maps) goes through `GameClock.day_key`, which never goes back: the save keeps the
  latest key seen (`antiCheat.maxDayKey`), so moving the clock or the time zone back gives no extra day. The Trial week uses
  the same clock (`GameClock.week_index`, Monday 00:00). Before 17.5 the day turned at 00:00 UTC (07:00 in Vietnam): on the day
  of the switch a player may claim one Daily Login early.
- **Where:** a TREASURE HUNT card first in the Modes tab (open after 1-5). Its button: HUNT (a map left today), CONTINUE (a map
  in progress, `MAP IN PROGRESS • ROW r/8`), `+1 MAP [AD]` (none left and the ad not used), or `NEW MAP IN 5H 12M`. HUNT opens the
  vaults (`TreasureSheet`, a `ScenePage`): three gates in a crypt wall, the hero before the picked one, under it its name, the stage its foes match
  and its loot; a locked gate shows its lock label (CLEAR 1-10, CLEAR 2-5). START HUNT starts the picked tier (the highest open one is picked first).
- **Maps a day** (`treasure` block): `mapsPerDay` 1 free; with none left and no map in progress, a rewarded ad (`treasure_map`)
  gives `adMapsPerDay` 1 more. A map counts when it starts. A map left half-way (RETURN HOME (MAP KEPT), or closing the game) is
  kept in the save and goes on at CONTINUE, even on a later day.
- **Tiers** (`tiers[]`): 1 Ashen Crypts (after 1-5, loot x1.0), 2 Drowned Cathedral (after 1-10, x1.6), 3 Hellfire Vaults (after
  2-5, x2.3). Each has enemy pools by role, a `refStage` (the campaign stage its foes are as strong as: 1-5, 1-10, 2-5), a `scaleMult` and `shields` by role, its gear list, a `relicChance` (0, 4%, 8%) and a
  `trapLeadMult` (traps warn a little later at higher tiers).
- **The map** (`TreasureMapGen`, seeded per map): 9 rows from `rows[]`, the entrance at the bottom and the boss at the top. Rows
  1-7 hold 2-3 nodes drawn by weight (row 1 battles only; at most `maxSameInRow` 2 of one type, at most one merchant a row).
  Each node links to its nearest node in the next row, every node gets a way in, and extra links (`extraLinkChance`, within
  `linkReach`) never cross another trail, so every node can be reached and leads to the boss. The hero picks one of the 2-3
  nodes ahead; the trails, nodes and their contents are seen from the start.
- **Map screen** (`TreasureMap`, over the battle scene below the expedition strip): a plan of the crypt seen from above in the stone
  frame, the vault's name on the ribbon. Each node is a room of broken walls, joined by causeways of slabs over the vault's own ground:
  ash with embers (Ashen Crypts), drowned flagstones (Drowned Cathedral), cracked crust over fire (Hellfire Vaults). Five lights: the
  hero's room golden, the rooms he can pick lit with torches and a pulsing edge, walked ones warm with a check and a torch on the way,
  those left behind dark, those ahead cold grey. The active hero's portrait stands at the left of his room and walks the causeway when
  a room is picked. All pieces are one sheet, `assets/sprites/ui/crypt_map.png` (`art_src/traps/crypt.py` prints `TreasureMapArt.PIECE`);
  only the glow, torches and portrait redraw each frame, the ash and the lava 4 times a second; the drowned floor stands still (`TreasureMapArt.STILL`). `tools/modes/treasure_map_shot.gd` takes stills. The rooms shrink on short screens so the rows never touch. Title: the vault's name;
  under it `TIER n • ROW r/8 [• CURSED xN +X% LOOT]`. The strip shows `ROW r/8` and `TREASURE: <VAULT>` with the bag.
- **Nodes:** BATTLE / ELITE / BOSS are fights from the tier's pools (the same node always holds the same foe). TRAPS is a
  gauntlet of 3-5 traps (`traps`), fire bursting from the floor or a blade sweeping along it, each dodge only, `maxHpPct` 12% of
  Max HP when it lands; the hero has no turn, there is no foe on screen, and the node is won when the last trap is past (traps
  can kill). Dodging every trap perfectly pays `loot.TRAP_PERFECT` gold. CHEST: loot into the bag; one in four
  (`chest.cursedChance`) is chained: BREAK THE CHAINS takes one of its Curse (until the map ends) for `cursedMult` x2 loot, or
  LEAVE IT SEALED. MERCHANT: wares bought with the bag's gold, each once (`merchant[]`: Healing Draught +40% Max HP, Votive
  Candle a RARE Blessing, Iron Key +1 Standard Key, and at tier 3 a Sealed Reliquary, a Relic); prices scale with the tier's
  loot and with the modes' gold multiplier (`ModePay.price`, in fives: the bag's gold is scaled, so a ware stays as dear against it; the price shown is the price paid). ALTAR: OFFER BLOOD (25% of current HP for a RARE Blessing), TAKE THE CURSE (+X% loot), or WALK ON. All three are
  an `EventBoard` (Task 20.103): the thing stands in the fight where the foe stood, tiles and a plate say what is won and what it costs. Battles give no
  Blessing pick here; Blessings come from the merchant and the altar.
- **Loot** (`loot[kind]`, rolled per node from the map's seed): gold and stones (gems, keys and gear by chance), times the
  tier's loot and the Curses' extra (keys only by a cursed chest's mult). Gold, stones, gems and keys go into the bag; gear and
  Relics are the player's at once (GEAR FOUND). The boss's chest always holds gear and a key, with three times the tier's
  Relic chance.
- **The end:** the boss beaten pays the whole bag (VAULT CLEARED, with the vault, the loot and the finds). A fall pays
  `fallKeepPct` 50% of it (FALLEN), after Second Wind (once a map, an ad) is declined. The hero's HP, AP, statuses, Blessings
  and Curses are carried node to node and kept with the map.
- **Save** `treasure`: `day`, `used` (maps started today), `ads`, `maps` and `cleared` (all time), `run` (the map in progress:
  tier, seed, rows, position, visited, pending node, bag, Curses, Blessings, the hero's state, finds).

### Approved numbers (bot sims, `treasure_sim.gd`, 30 maps per tier, 3 bot builds, 2026-12-18)

Paid per map by a strong player (sigma 70): tier 1 about 1,220 gold, 59 stones, 42 gems, 1.6 keys, 1.2 gear; tier 2 1,860
gold, 94 stones, 65 gems, 1.7 keys, 1.4 gear, 0.36 Relics; tier 3 2,800 gold, 133 stones, 95 gems, 1.7 keys, 1.2 gear, 0.31
Relics. A replay of the tier's stage pays 420 / 750 / 1,000 gold, so a map (5-6 fights) is worth about 2.5-3 replays. Maps
cleared without Second Wind (basic / build 1 / build 2): strong about 100% at every tier; average (120) tier 1 97-100%, tier 2
77-100%, tier 3 40 / 57 / 87%; weak (170) tier 1 63 / 93 / 100%, tier 2 30 / 70 / 83%, tier 3 7 / 27 / 53%. Most falls come at
the boss. A trap node costs a strong player 0-1% HP, an average one 2-8%, a weak one 8-15%. Kept as proposed by the owner
(rewards and difficulty).

## 7. Bounty Hunt (17.6)

- **Where:** a BOUNTY HUNT card in the Modes tab (open after 1-5; it replaced the Daily Boss card). The card shows
  `n/3 CLAIMED TODAY • NEW BOUNTIES IN 5H 12M`; a tap opens the board (`BountySheet`, a `ScenePage`): the day's three wanted papers on a wall, Easy, Medium and Hard, always
  in one view. A paper holds the target's portrait tinted by its trait, its full name (`Malvok the Wrathful`), the trait, the conditions in
  words, the reward and FIGHT; a claimed one is dark under a check. A scrap of paper beside them shows a skull or a check per bounty and the
  all-three bonus. A tap on a paper tells all of it in full (`SceneNote`).
- **The day** (`GameClock`): the board is drawn from the day key (`hash("bounty:<day>")`), so it is the same all day; it changes
  at 00:00 device time. Targets (`targets`: Malvok, Vaelor, Veyrath; a new rigged boss joins the list) are
  shuffled so none comes twice in a day. Each bounty takes one trait (`traits[]`, shuffled): the Swift (Hastened Dead), the
  Wrathful (Wrath of the Deep), the Unyielding (Iron Hide), of Echoes (Void Whispers), the Cinderborn (Burning Floor), each a
  Curse's rule, or the Warded (`shieldBonus` 2 more shield layers). The trait gives the target an epithet and a `tint`.
- **The late targets** (`late`, a list; approved 2026-12-24 and, for Azkarn, 2026-12-25). One roll a day from the day key, each owns its own `chance` of it, so never two on a day. Azkarn: a quarter of the days, after 4-5, at 85% of his strength there, the same `without` (spec 11, 7b, has his figures). Syzareth takes the Hard target's place on about a third of the days (`chance`, drawn from the day key), for a player who has cleared 5-5 (`after`). He has 75% of his 5-5 strength (`statScale`)
  Syzareth's share of the days is 50% since Task 20.243 (it was 34%).
  and never gets Dodge Only, Parry Only, Swift Hunt or Untouched (`without`: some of his blows have one answer, and the fight is long). The other targets and the rewards do not change. `tools/sim/bounty_late_sim.gd`, geared, 80 days: at sigma 130
  Aldric wins 58% and claims 36%, the Samurai 69 / 39% (the usual Hard: 70 / 23% and 77 / 30%); at sigma 90 100% and 54 to 58%.
- **Conditions** (`conditions[]`, each with `tiers` it may appear in and optional `excludes`): Swift Hunt (win within N of your
  turns), Untouched (take at most N hits), Flawless Form (N Perfect parries or dodges before the kill), Headsman (the killing blow
  must be EXECUTE; Medium and Hard), and the Trial's sealed rules (No Skills, Dodge Only, Parry Only on Medium and Hard; Glass
  Cannon on all). `n` is per tier. Easy and Medium have one condition, Hard two (`tiers[].conditions`), never an excluded pair and
  at most one sealed rule.
  A condition may carry `short`, the poster's line when `desc` is too long for it (Flawless Form: "Land %d Perfect parries or
  dodges."; the layout test found the full text clipped on 2026-12-19); the held card and the call keep `desc`.
- **The fight:** one duel at full HP with the hero's gear and Relics, no Blessings, no Second Wind (`ExpeditionManager.start_bounty`,
  mode BOUNTY). The target is as strong as it has been as an Elite or a Boss up to the highest stage cleared
  (`BountyRun.target_node`; a target not met yet takes its first appearance), times the tier's `statScale`. The HUD shows the
  target's own name with the epithet in the title slot beside it (it trims itself on a narrow card), and the trait's tint.
- **Counting** (`BountyWatch`, from EventBus `battle_state_changed` and `defense_resolved`): a turn counts when the hero's turn
  begins (an extra action is not one); a HIT counts as a hit (a parry, a dodge or a Perfect does not; an eruption that lands
  does); PERFECT_PARRY and PERFECT_DODGE count as Perfects. The strip shows the counts (`TURN 3/8 • HITS 1/3 • PERFECT 2/3 •
  FINISH: EXECUTE`), flashes when one moves and turns red at a limit; the turn's banner reads LAST TURN! or INCOMING: NO HITS LEFT.
- **Failing:** a turn past the limit (when it would begin) or a hit past the limit breaks the bounty at once: the fight stops
  where it is (`auto_process` off), the banner reads BOUNTY FAILED, then `BOUNTY FAILED` with the reason, RETRY (the same bounty,
  from the start) and RETURN HOME. A kill that misses Headsman or Flawless Form fails the same way. A fall is FALLEN with RETRY.
  Tries are free and unlimited.
- **Rewards** (`BountyRun.on_clear`, paid at once, each bounty once a day): the highest cleared stage's gold and stones times the
  tier's `rewardMult` (gold rounded to 10), each adds its `hellEmber` (2 / 3 / 4, Task 20.181), Hard adds `gems`. The third claim of the day adds `allClear`. A win shows BOUNTY
  CLAIMED with the reward (and `ALL THREE TODAY: ...`), `Bounties today: n/3`, NEXT (the next open bounty, started in place) and
  RETURN HOME. The strip's bag shows the day's earnings.
- **Save** `bounty`: `day`, `claimed` (indices paid today), `bonus` (all-three paid), `earned` (today's gold, stones, gems),
  `total` (bounties claimed, all time). A new day starts the rest over.

### Approved numbers (bot sims, `bounty_sim.gd`, 60 days at 1-5, 1-10, 2-5, 2-10 and 3-5, 3 bot builds, 2026-12-18)

Set B, chosen by the owner: tier `statScale` Easy 0.8, Medium 0.9, Hard 1.0; N by tier (Easy / Medium / Hard): turns 10 / 8 / 8,
hits 6 / 4 / 3, Perfects 2 / 3 / 3. Bounties claimed per try (the bots do not play to the conditions, so a real player does
better): strong (sigma 70) Easy 88-100%, Medium 75-90%, Hard 60-77%; average (120) Easy 68-93%, Medium 65-88%, Hard 25-67%;
weak (160) Easy 58-93%, Medium 37-92%, Hard 12-58% (the lowest for a basic-attack player in chapters 2-3). The hardest
conditions for the bots: Headsman (40-58%) and Parry Only. The first set (0.9 / 1.0 / 1.1, Hard 7 turns and 4 Perfects) gave Hard
17-58% for an average player and 5-50% for a weak one. Rewards (kept as proposed): at 1-10 Easy 750 gold and 35 stones (one replay
of the stage), Medium 1,130 and 53 (x1.5), Hard 1,500, 70 and 25 gems (x2); all three add 40 gems and a Golden Key. A whole day:
3,380 gold, 158 stones, 65 gems and a Golden Key (a Golden Chest costs 150 gems without one), about 215 gems' worth a day, the
game's largest gem source (the owner accepted it).

## 8. Boss Rush (17.7)

- **Where:** a BOSS RUSH card at the end of the Modes tab (open after 2-5; the tab scrolls). It shows
  `n/4 CLAIMED THIS WEEK • NEW WEEK IN 2D 5H`; a tap opens the board (`BossRushSheet`, a `ScenePage`): the bosses stand over four war banners, BOSS RUSH, BRUTAL RUSH,
  PERFECT RUSH and CURSED RUSH, each with its colour, a check when claimed and the fewest hits taken. A tap takes a banner: under it stand its rule,
  the week's reward with the first clear's extra (or CLAIMED THIS WEEK) and CHALLENGE. The three variants are locked (CLEAR BOSS RUSH FIRST) until
  the first Normal clear. The three dots tell the bosses in order with their strength and shields.
- **The run** (`ExpeditionManager.start_bossrush`, mode BOSSRUSH): the bosses back to back (`bosses`: Malvok, Vaelor since the redesign of
  2026-12-21), then the finale (`finale`): Veyrath (role BOSS, its BOSS badge, no stat or Frenzy override; the roster is Malvok, Vaelor, Veyrath). New rigged bosses go before the finale, up to
  `maxBosses` 5. Each is as strong as it has been as an Elite or Boss up to the highest stage cleared (`BountyRun.target_node`),
  times `statScale` and the variant's. HP, statuses and Blessings carry between bosses. Each boss is announced
  (`BOSS 2/3: VAELOR`, `FINALE: VEYRATH, ABYSSAL REAPER`) with the variant's rules.
- **After each boss** (but the last) a pick of one of three cards: a RARE Blessing, REST (heal `healPct` 35% of Max HP and clear
  debuffs; `+N HP` floats by the hero) or SPOILS (`spoilsPct` +50% of that boss's share of gold, flown into the bag; disabled once
  the week's reward is claimed). No reroll.
- **Variants** (`variants[]`): Normal; Brutal (`statScale` 1.25, `enemyTempo` 1.15); Perfect (`perfectOnly`); Cursed (`curses` 3
  random Curses of the nine, drawn anew each run, shown on the strip as `CURSED x3`). The strip counts hits (`BOSS RUSH • 2 HITS`).
- **Rewards** (`BossRushRun.finish`): free and unlimited. Each variant pays once a week (the Monday week of `GameClock`, as the
  Trial): the highest cleared stage's gold and stones times `rewardMult`, plus `gems`; the pot fills boss by boss and is paid on
  the clear. The first clear of a variant adds `firstClear` (a Relic, or a Golden Key). Replays in the week are for the record
  (fewest hits; FLAWLESS for no hit). A fall pays nothing: Second Wind once a run, then `FALLEN AT BOSS n/3` with TRY AGAIN and
  RETURN HOME. A clear shows `BOSS RUSH CLEARED[ • FLAWLESS]`, the hits and NEW RECORD, the week's reward and the first clear, then
  AGAIN and RETURN HOME.
- **Save** `bossrush`: `week`, `claimed` (variants paid this week), `first` (variants ever cleared), `flawless`, `best` (fewest
  hits per variant), `clears`. A new week clears `claimed`.

### Approved numbers (bot sims, `bossrush_sim.gd`, 30 runs per policy at 2-5, 3-3 and 3-5, 3 bot builds, 2026-12-18)

Set B, chosen by the owner: `statScale` 0.9, Brutal 1.25 and tempo 1.15. Clear rate with one Second Wind taken (the bots always
take it; basic / build 1 / build 2): strong (sigma 70) Normal 100%, Brutal 83-100%, Perfect 57-100%, Cursed 87-100%; average (120)
Normal 70-100%, Brutal 13-90%, Perfect 0-60%, Cursed 27-100%; weak (160) Normal 23-100%, Brutal 0-53%, Perfect 0-27%, Cursed
3-87%. Without a Second Wind (`revive=0`): strong Normal 90-100%, Brutal 60-100%, Perfect 7-90%, Cursed 80-100%; average Normal
33-100%, Brutal 0-77%, Perfect 0-27%, Cursed 3-87%; weak Normal 0-87%, Brutal 0-23%, Perfect 0-7%, Cursed 0-40%. (The owner chose
set B on the first figures, which were shown as "without a Second Wind" by mistake; the second set was run after the port, and the owner kept set B after seeing it.) Most
falls come at boss 2 (Cathedral Warden: 825 falls against 354 at the finale and 64 at boss 1). Set A (1.0, Brutal 1.3, with a
Second Wind) gave an average player Brutal 3-83% and Perfect 0-27%. Rewards (kept as proposed): at 2-5 Normal 2,000 gold, 96
stones, 40 gems a week; Brutal, Perfect and Cursed 3,000, 144 and 80 each; all four in a week 11,000 gold, 528 stones and 280
gems. First clears: Normal and Perfect a Relic, Brutal and Cursed a Golden Key.

## 9. Survival Arena (17.8)

- **Where:** a SURVIVAL ARENA card at the end of the Modes tab (open after 3-5). It shows `n/4 MILESTONES THIS WEEK • NEW WEEK IN
  1D 23H` and the best wave; ENTER starts a run at once (no board).
- **The waves** (`SurvivalRun.node()`, mode SURVIVAL): one enemy a wave. Malvok or Vaelor as an Elite (`mains`, drawn per wave from the run's seed); every `bossEvery` 5th wave a
  boss (`bosses`: Veyrath; new rigged bosses join the list). Strength: the highest stage cleared
  (`BountyRun.target_node`, as Bounty Hunt and Boss Rush) times `statScale`, times `1 + growth.perWave` per wave past the first
  (`cap` 0: no ceiling). From wave `rules.from` 11 a rule of the Abyss's ladder joins every `rules.every` 5 waves (source SURVIVAL).
  HP, statuses and Blessings carry between waves; after each wave `between.healPct` 20% of Max HP comes back.
  The owner first saw the enemy with three support enemies (healer, shieldbearer, zealot, hexer, hound), then with two in a row;
  both were turned down (2026-12-19): one enemy, its supports' roles become its own affixes.
- **Affixes** (`affixes[]`, `EnemyAffixes`, one instance a wave on `fsm.affixes`): `affixCount` steps, 1 from wave 1, 2 from wave 5,
  3 from wave 10, drawn at random without repeats (the same for a wave of a run: an RNG seeded by the run's `seed_base` and the
  wave). Regenerating (`REGEN`: once a wave, at the start of its turn below `below` 50% HP, heals `healPct` 30% of Max HP; not
  while staggered), Guarded (`GUARD`: the hero's skills deal `cut` 60% less until the enemy's first Break; it cuts
  `damageMultiplier`, never the Break damage), Furious (`FURY`: its hits x`atkMult` 1.4), Hexing (`HEX`: the first hit of each
  attack that lands makes the hero Bleed, `bleedAtk` 12% of its ATK for `bleedTurns` 2, and drains `apDrain` 1 AP), Swift
  (`SWIFT`: its attacks `tempo` x1.2 faster, multiplied into `RunRules.tempo`). Each has `name`, `desc` (it names its percent),
  `icon` and `color`. FSM hooks: `_spawn_wave` builds it from the node's `affixes`; `affixes.on_enemy_turn` runs before the enemy's
  moves; `resolve_enemy_hit` multiplies `enemy_atk_scale` by `affixes.atk_mult`, then `on_hit_landed`; `PlayerActionResolver`
  wraps the skill with `affixes.guard`; `CombatMech.stagger` calls `affixes.on_break`. Signal `EventBus.enemy_affix(kind, value)`:
  REGEN (HP healed), GUARD (the cut in %), GUARD_BROKEN, HEX (AP drained).
- **On screen** (`AffixHud`, attached by BattleHUD; `AffixFx` in the battle world): the affixes' icons on the second line of the
  enemy's card, dimmed once spent (Regenerating) or broken (Guarded); holding the card opens a card with each affix's name and text
  (`SkillDeck.HOLD_SEC`), release closes it. Around the enemy, pixel
  sheets on the hero's pixel (`assets/sprites/vfx/auras/`, drawn by `art_src/traps/auras.py`, then `pack.py`), a back and a front
  layer each: thorned vines at its feet (Regenerating; they shoot up as it heals and stand withered once spent), four cut crystals
  that circle it (Guarded; a wall of them stops a weakened skill, all four break with the Guard), one mane of fire on its back and
  shoulders (Furious), a demon face, a drop of blood and the energy icon running out, circling slowly over its head, one round in 8 s
  (Hexing; on a hit the face bites the hero, blood falls and blue energy is torn away towards the enemy), lightning and wind off its
  back (Swift). Never a copy of the enemy's own picture. `tools/modes/aura_shot.gd` films them (`GUARD+HEX@enemy_vaelor`).
  Floats: `REGENERATES +N HP`, `GUARDED -60%` low on its body (under the damage number), `HEXED -1 AP` over the hero; the Break's
  own `GUARD BREAK!` says that a Guard is broken.
  Each wave's call names its affixes (`WAVE 7` / `HEXING • SWIFT`; wave 1 adds "Hold its card to read what its affixes do.").
- **Between waves:** `WAVE n CLEARED`, the HP back, the next enemy walks in. Every `pickEvery` 5 waves, one of three (as Boss
  Rush): a RARE Blessing, REST (`healPct` 35% of Max HP, debuffs cleared) or SPOILS (`spoilsPct` 50% of that milestone's gold,
  paid at once; disabled once the week's reward was claimed). At most `maxBlessings` 4 Blessings, the oldest fades (as the Abyss).
- **Rewards** (`SurvivalRun`): free and unlimited, paid at once and kept on a fall. Weekly milestones (the Monday week of
  `GameClock`): the first time waves 5, 10, 15, 20 are cleared in a week, the stage's gold and stones times `rewardMult` plus `gems`
  (wave 20 adds a Golden Key). First-ever milestones add `first` (wave 5 +50 gems, 10 a Relic, 15 +100 gems, 20 a Golden Key).
  At 3-5: wave 5 1,250 gold, 58 stones, 20 gems; 10 1,880, 87, 40; 15 2,500, 116, 60; 20 3,130, 145, 80 and a Golden Key; all
  four 8,760 gold, 406 stones, 200 gems and a key a week. The strip: `WAVE 7 • MILESTONE AT 10 • BEST 12` and the hits.
- **A fall:** Second Wind once a run, then `FALLEN AT WAVE n` (waves cleared, best, NEW RECORD, what stays paid, the next
  milestone), AGAIN: SURVIVAL ARENA and RETURN HOME.
- **Save** `survival`: `week`, `claimed` (milestones paid this week), `first` (milestones ever reached), `best` (the best wave
  cleared), `runs`. A new week clears `claimed`.

### Approved numbers (bot sims, `survival_sim.gd`, 30 runs per policy, max wave 40, 3 bot builds, 2026-12-19)

Set S, chosen by the owner: `statScale` 0.55, `growth.perWave` 0.05, no cap; the affixes as above. Median waves cleared (basic /
build 1 / build 2), with one Second Wind (without in brackets): strong (sigma 70) 28/33/39 (18/25/35); average (120) 9/11/19
(7/9/14); weak (180) 5/9/10 (3/5/7). An average player reaches wave 5 in 97-100% of runs, wave 10 in 23-93% by build, wave 20 in
0-40%; a strong player wave 20 in 67-100%. Swift and Furious end the most runs, Guarded the fewest. Set T (0.60) gave strong
23/29/39 (12/19/35), average 8/11/16 (6/9/10), weak 4/8/9 (2/6/6). The target the owner approved for the squad version (set G,
with a Second Wind) was strong 30/36/40, average 7/13/29, weak 3/5/9. Rewards as proposed (above).

## 10. Tests and tools

- `tests/test_abyss.gd` (63 checks): data, floors and roles, the ladder and pool, the surge, the Blessing cap, loot and banking,
  records and first clears, Curses (offers, cap, the same offers on return), the expedition run, the Modes card.
- `tests/test_cursed.gd` (49 checks): who may play it, picks (unknown ids, repeats, the cap), the extra loot, marks and their
  gems, the Cursed stage run, rewards and their commit, the strip and victory lines, the Home button and banner, the sheet.
- `tests/test_trial.gd` (66 checks): the Monday week and its countdown, the week's record, a year of towers (tiers, no repeats,
  no clashing pair, roles, enemies, bosses by week), tries and ad tries, first clears and replays, the Relic at the top, the new
  rules in the FSM, the Trial floor run, the strip, the Modes card, the sheet (equal rows, hold for the card, FIGHT, the ad).
- `tests/test_treasure.gd` (59 checks): the local day and its guard, 300 maps (rows, caps, no crossing trails, all reachable),
  today's maps and the ad map, tiers, battle and trap nodes, loot, the bag and the payout (all or half), the trap gauntlet in the
  FSM (enemy first, 12% a trap, traps can kill), the Treasure run and its resume, the chest, merchant and altar, the map screen,
  the Modes card and the vault sheet. `tests/test_layout.gd` also checks the vault sheet and the map at every aspect.
- `tests/test_bounty.gd` (68 checks): the day's board (tiers, targets, traits, conditions, no clashes, the same all day), the
  target's strength by level, rewards and claims (once a day, the all-three bonus), BountyWatch (turns, hits, Perfects, breaks,
  the kill), the bounty run in the FSM (the name and title, the data untouched, a break stops the fight), the card and the board
  (equal posters, hold for the card, FIGHT), a new day. `tests/test_layout.gd` also checks the board at every aspect.
- `tests/test_bossrush.gd` (57 checks): the roster and the finale (name, title, overrides, tint, shields), variants and their
  unlock, the pot and its shares, the week's claim and first clears, records and FLAWLESS, Perfect's rule in the FSM, the Modes card,
  the board (equal rows, hold for the card), a whole run with the picks, a fall. `tests/test_layout.gd` also checks the board.
- `tests/test_survival.gd` (56 checks): the waves (roles, bosses, strength, affix counts, the same affixes for a wave, variety),
  each affix in the FSM (Guarded until the Break, Furious, Swift's tempo, Regenerating once and not while staggered, Hexing's Bleed
  and AP), milestones and first-ever extras, the week, the record, the pick, the Modes card, the scene (icons, the call, the auras,
  the hold card, the next wave, a fall). `tests/test_layout.gd` also checks the field with three affixes at every aspect (the card's
  height, the icons inside it, the hold card in the safe area).
- `tests/test_run_rules.gd` (21 checks): tempo, feints, echoes, the eruption, HP and healing rules, Blood Sacrifice, Frozen Soul.
- `tools/sim/abyss_sim.gd -- <runs> <sigma> [policies] [curses=never|always|once|rest] [cap=60] [fooled=0.3]`: bots descend
  with the real FSM; a faster enemy widens the taps, a feint fools them with probability `fooled`. Fog is not modelled.
- `tools/sim/cursed_sim.gd -- <runs> <sigma> [stages: 1:3,2:5 | all] [policies] [hard]`: whole stage runs with no Curse, then
  1, 2, 3 random Curses (and the hardest three with `hard`); prints the win rate and the loot against a plain run.
- **Sims and memory:** the sims end a frame after each fight (`await process_frame`) so the fight's queued free and deferred
  calls run, as in the game. Without it, fights piled up in memory (a 30,000-fight run reached 9.6 GB and the system killed it).
  To be safe, run long sims under a cap: `systemd-run --user --scope -p MemoryMax=2G <godot ...>` (a sim needs about 150 MB).
- `tools/sim/trial_sim.gd -- <weeks> <sigma> [policies] [fooled=0.3] [scales=0.9,0.9,...]` (multipliers on the campaign nodes, one a floor): bots climb a week's tower (one
  fight a floor, the floor's rules); prints how high they get on the free tries and with every ad, each floor's win rate and the
  rules that beat them most. The bots respect the sealed skills and defences (karma_sim's `_choose` and taps).
- `tools/sim/treasure_sim.gd -- <maps> <sigma> [policies] [tiers=1,2,3] [route=greedy|random] [fooled=0.3]`: bots walk a
  day's map (greedy by HP: chests first, the merchant or the altar when they help, elites only when healthy); fights, traps,
  chests, the merchant and the altar as in the game, no Second Wind; prints maps cleared, where they fell and the pay per map.
- `tools/sim/bounty_sim.gd -- <days> <sigma> [policies] [levels=1:5,1:10,...] [fooled=0.3] [scales=0.8,0.9,1.0]
  [n=turns.HARD.8,...]`: bots fight each day's three bounties at each level (a BountyWatch counts, the conditions judged as in the
  game); prints the win and claim rate per tier, each condition's pass rate and the counts a won fight needs. `scales` and `n`
  try other numbers in memory.
- `tools/sim/bossrush_sim.gd -- <runs> <sigma> [policies] [levels=2:5,3:3,3:5] [variants=NORMAL,...] [scale=0.9] [brutal=1.25]
  [revive=1] [fooled=0.3]`: bots run the rush with the real FSM (rest below half HP, else the Blessing); prints the clear rate,
  where they fell, hits, the FLAWLESS share and Second Winds used. karma_sim's `revive_left` takes a Second Wind.
- `tools/sim/survival_sim.gd -- <runs> <sigma> [policies] [revive=1] [max=40] [scale=0.55] [growth=0.05] [cap=0] [affixes=1]
  [cut=0.6] [fury=1.4] [regen=0.3] [swift=1.2] [hexap=1] [fooled=0.3]`: bots fight wave after wave with the real FSM and the
  affixes (rest below half HP at a pick, else the Blessing); prints waves cleared (p25 / median / p75), the share reaching each
  milestone, enemy actions a wave and the affixes present on the waves lost. The first line holds the settings: read it first.
- `tools/modes/survival_shot.gd -- <out dir> [modes|field|guard|regen|hex|clear|boss|fall]` (Xvfb): the card, wave 1's call and
  the hold card, Guarded and its Break, Swift's echoes, Regenerating and Furious, Hexing, a cleared wave, wave 10's boss with a
  milestone and the pick, a fall.
- `tools/modes/bossrush_shot.gd -- <out dir> [modes|board|pick|finale|perfect|clear|fall]` (Xvfb): the card, the board before and
  after a clear and a held row, a boss's call and the pick, the finale and its Frenzy, NOT PERFECT, a FLAWLESS clear, a fall.
- `tools/modes/bounty_shot.gd -- <out dir> [modes|board|hits|turns|claim]` (Xvfb): the card, the board and a held poster, the
  WANTED call, a bounty failed on hits with RETRY, the last turn and out of time, a claim, NEXT and the all-three bonus.
- `tools/modes/treasure_shot.gd -- <out dir> [modes|sheet|trap|chest|merchant|boss|fall]` (Xvfb): the card shut and open, the
  vault sheet and the map, a trap gauntlet (blade and fire), a cursed chest, the merchant and the altar, the boss and the summary,
  a fall.
- `tools/modes/cursed_shot.gd -- <out dir> [home|sheet|victory]` (Xvfb): Home with CURSED, the sheet, a 3-Curse victory.
- `tools/modes/trial_shot.gd -- <out dir> [modes|sheet|sealed|won|fall|top]` (Xvfb): the card, the sheet and a held row, a
  Dodge Only and a No Skills floor, a win and NEXT, a fall with RETRY and the ad try, the conquered tower.
- `tools/modes/abyss_shot.gd -- <out dir> [scene...]` (Xvfb): frames of the Modes card, a new rule, the eruption, feint and echo,
  a milestone with the Curse cards, a fall.
- The autoplay bot starts a run from a Modes card 25% of the time (`AUTOPLAY_MODES` overrides the share).
