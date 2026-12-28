# 11 — Combat balance (redesign phase 2): targets, reference gear, enemy scales, Break

The owner's targets of `10_redesign.md` section 5, turned into numbers by a sim of the real battle code. Everything here is **TEMPORARY until the economy phase**:
the reference gear says what the enemy numbers were set for, not how fast a player gets it. Data: `data/balance.json` (targets, aims, reference gear),
`data/stages.json` (`hpScale`, `atkScale`, `statScale` on every battle node), `data/mechanics.json` (`stagger`), `data/heroes.json` (`breakDamageBonus`).
Tools: `tools/sim/combat_sim.gd`, `tools/sim/apply_combat_solution.py`. Tests: `tests/test_balance.gd`, `tests/test_mechanics.gd`, `tests/test_mode_pay.gd`.

## 0. The newcomer ramp (2026-12-23, replaces the numbers of stages 1-1 to 2-5 below)

The owner found the first enemies far too thick. The cause: section 3's bot fights with a four-skill loadout at every stage, while a new hero owns only three free
skills. Measured with those three, the gear a player really has, and a casual sigma of 130, stage 1-1 took 10 / 17 / 22 actions (normal / elite / finale) and
Veyrath at 1-10 took 50.

- **Chapter 1** is fitted for that newcomer: `BUILD=starter`, `GEAR` from `tools/sim/newcomer_gear.py` (R level 0, 1, 1, 1, 2, 4, 5, 6, 7, 8), sigma 130. The shield layers fall
  too (elite 1, finale 1 then 2 from 1-6, Veyrath 3): with 2 or 3 layers the layers, not the HP, decided the length. The owner then asked for easier still: HP x0.75 at 1-1 to 1-5, x0.85 and x0.93 at 1-6 and 1-7,
  so a normal there takes 4 to 5 actions, below section 1's 5 to 7 on purpose.
- **Chapter 2** rises evenly to chapter 3, which is unchanged. A player who never grinds feels it at 2-4 and 2-5 (Veyrath 33 actions).
- `gearLevels` is now 0, 1, 1, 1, 2, 4, 5, 6, 7, 8, 10, 12, 15, 18, 20, then as before; `atkScale` is solved for it (8 / 7 / 6 attacks to kill).
- Result at sigma 130: normals 4 to 7 actions, elites 6 to 11, finales 9 to 13, Veyrath at 1-10 23. At sigma 90 about a quarter shorter. The bots won every measured fight with Aldric.
- **Side effects:** the modes that read these stages are easier low down (Trial +2 to 3 floors for the test bots, Treasure tier 1 much easier). Break is rare for a newcomer in chapter 1: the fights are short.

- **Since 2026-12-28 the other heroes start with their whole first branch** (Task 20.204), no enemy number changed. `BUILD=starter stage_run_sim.gd`, 1-6 to 3-1: about 20% fewer actions, wins about as before (Althea at 130 ms a little lower without Gilded Aegis).
- **Since 2026-12-25 Aldric starts with Tempo Ram, Hilt and Point and Mountain-Breaking Quake** (Task 20.120), and no enemy number was changed. Same bot, 48 fights a node: normals 3 to 6 actions in chapter 1,
  finales 8 to 11, Veyrath at 1-10 23 > 19. Without the shield of Raise the Bulwark he loses more HP: Veyrath at 1-10 is won 90% of the time (was 100%), with 39% HP left; at 2-5 85%. Buying Raise the Bulwark (30 Hell Ember, 660 Gold) gives the shield back.

Rebuild: `python3 tools/sim/early_ramp.py` (writes both data files). Measure: `BUILD=starter GEAR=0,1,1,1,2,4,5,6,7,8 ... combat_sim.gd -- measure 48 130 aldric 1:1`; `PLUS=<skill ids>` adds unlocked skills.
Do not run `apply_combat_solution.py` over the campaign without `early_ramp.py` after it: it would bring the old numbers back.

**Since 2026-12-26 (PLAN Task 20.163) the numbers below hold.** The fits above fought single nodes without the stage's rule; `tools/sim/stage_run_sim.gd` plays a whole stage: HP carried from node to node, the
miasma of chapter 2, the fog of chapter 3, a random Blessing, the campfires, the gear a player of 60 minutes a day really has. With the old numbers a casual hand (sigma 130) won 2-1 20% of the time and 2-5 never, 3-1 right after it 31%.
- Enemies of 1-1 to 2-5 hit 15 to 42% softer; from 1-4 on they have 5 to 32% less HP; layers unchanged. The miasma took 3% of Max HP a turn (was 5%), since Task 20.189 2%.
- Runs won, before > after: sigma 90: 2-1 90 > 100%, 2-5 63 > 99%; sigma 130: 1-8 63 > 100%, 2-1 20 > 85%, 2-3 12 > 71%, 2-5 0 > 39%; sigma 180: 1-5 27 > 79%, 1-10 3 > 72%, chapter 2 0 to 15%.
- `test_balance` lets the enemies of chapters 1 and 2 need up to 2.4 times the attacks of the target: they are softer on purpose.
- Side effects at sigma 90 (6 to 20 runs each): Treasure tier 2 17 > 75%, Hard Bounty at 1-10 45 > 90%, Abyss floor 8 > 9.
- Two near immortal things: the Crimson Chalice heals once a turn, not once a Bleed (Valeria at 5-5, sigma 100: 100 > 83%, 37% without it); the Shield of Raise the Bulwark lasts until the next turn, not two (Aldric at 3-5: sigma 95 100 > 97%, sigma 130 100 > 5%).
- **Task 20.189 (2026-12-27), after the contact rule (20.167) and first-win pay (20.181):** enemies of 1-1 to 1-5 hit 28% softer (atkScale x 0.72; HP and layers as before; `SOFT` in `stage_foes.py`), their finales keep the old numbers
  as `guard` for the modes. The miasma takes 2% of Max HP a turn and any Parry gives 2% back (a Perfect 5% in all, as before): at 3% it alone was the wall for a slow hand, whose fights last twice as long. Aldric, gear of a player of 60 minutes a day, runs won before > after
  (s = sloppy): 1-1 180s 37 > 80%, 1-2 180s 60 > 77%, 1-3 130s 60 > 90%, 180s 3 > 40%, 1-4 180s 20 > 73%, 1-5 130s 43 > 87%, 180s 7 > 17%; 2-1 130s 3 > 25%, 2-3 130 83 > 100%, 2-5 130 37 > 100%. A sloppy hand still stops at 2-5 until he has better gear.
- The fog of chapter 3 was not changed: how much it spoils a real player's timing is not known.
`early_ramp.py` writes the numbers of 2026-12-23 and stops unless it is given `--old`.

| Stage | Normal hpScale / atkScale / layers | Elite | Finale |
|---|---|---|---|
| 1-1 | 1.42 / 1.29 / 0 | 0.56 / 1.21 / 1 | 0.83 / 1.21 / 1 |
| 1-2 | 2.1 / 1.45 / 0 | 1.05 / 1.35 / 1 | 1.5 / 1.35 / 1 |
| 1-3 | 2.55 / 1.42 / 0 | 1.27 / 1.32 / 1 | 1.65 / 1.32 / 1 |
| 1-4 | 2.71 / 1.42 / 0 | 1.28 / 1.32 / 1 | 1.71 / 1.32 / 1 |
| 1-5 | 2.74 / 1.41 / 0 | 1.27 / 1.31 / 1 | 1.73 / 1.31 / 1 |
| 1-6 | 3.19 / 1.42 / 0 | 1.66 / 1.32 / 1 | 1.78 / 1.32 / 2 |
| 1-7 | 3.8 / 1.45 / 0 | 1.83 / 1.35 / 1 | 2 / 1.35 / 2 |
| 1-8 | 4.28 / 1.47 / 0 | 1.97 / 1.35 / 1 | 2.14 / 1.35 / 2 |
| 1-9 | 5.18 / 1.6 / 0 | 2.29 / 1.48 / 1 | 2.59 / 1.48 / 2 |
| 1-10 | 6.4 / 1.6 / 0 | 2.4 / 1.55 / 1 | 6.31 / 1.43 / 3 |
| 2-1 | 8.37 / 2.17 / 0 | 4.14 / 2.01 / 2 | 4.97 / 2.01 / 2 |
| 2-2 | 10.03 / 2.24 / 0 | 5.15 / 2.07 / 2 | 6.26 / 2.07 / 2 |
| 2-3 | 12.44 / 2.33 / 0 | 6.84 / 2.18 / 2 | 8.36 / 2.18 / 2 |
| 2-4 | 14.6 / 2.47 / 0 | 8.37 / 2.3 / 3 | 10.6 / 2.3 / 3 |
| 2-5 | 16.63 / 2.66 / 0 | 10.12 / 2.45 / 3 | 14.96 / 2.29 / 3 |

## 1. The targets (owner, 2026-12-21)

| Enemy rank | Hero actions to win | Attacks that bring a full-HP hero down (undefended) | Staggers per fight |
|---|---|---|---|
| B (normal) | 5 - 7 | 8 | about 0.5 (one fight in two) |
| A (elite, stage finale) | 9 - 12 | 7 | about 1 |
| S (Veyrath) | 18 - 24 | 6 | about 2 (once a phase) |

A hit takes at most 18% of the hero's Max HP; an ordinary hit at most 8%. "Attacks to kill" counts whole enemy attacks (1 to 3 hits each, weighted as the enemy
rolls them, both phases for a two-phase enemy), so a hit is a part of that: 8 attacks of 1.3 hits is about 12% an attack, 9% a hit. Malvok's mean hit comes to 8.7% at 7
attacks (proposed: allow 9% for rank A, `balance.json` `ordinaryHitPctByRank`).

## 2. The reference gear

Enemy strength follows the stage, so the sim needs the hero's strength at each stage. `balance.json` `gearLevels[i]` is the level of a full set of four **R items** (no
passives, so the level alone sets the stats) the hero wears at campaign stage i (1-1 ... 3-5): 0, 2, 3, 5, 6, 8, 9, 11, 12, 14, 16, 17, 19, 20, 22, 23, 25, 26, 28, 30.
With the temporary gear stats that is, for Aldric, ATK 48 > 274, HP 520 > 1,442, DEF 30 > 94 from 1-1 to 3-5; any other mix of ranks and levels with the same ATK, HP
and DEF does as well. **The economy phase must hand out gear at about this pace** (or move the ladder): if it does not, the stages are too hard or too easy by the
amount the gear is short or long. The ladder is linear in gear level on purpose; its end (a set worth R level 30) is the owner's to move.

## 3. How the numbers were found

`godot --headless --path . -s tools/sim/combat_sim.gd -- <measure|solve|refine> <fights> <sigma> <aldric|samurai> [stages|all] [out json] [gauge "B=..,A=..,S=.."] [hp override]`
(env `SIMSEED`): the real `BattleFSM` without a scene; a bot picks skills and answers every enemy hit with a tap offset by N(0, sigma) ms from the middle of its window (`TimingController.AIM_MS`: 80 ms before the impact for a parry, 120 for a dodge, since Task 20.167; it was the impact itself) (Dodge for
hits that cannot be parried; the FSM's own timing decides; env `DODGE=all`: a player who dodges everything). **sigma 90 is the reference player** (about 9 hits in 10 parried), 60 an expert, 130 a casual player.
Aldric's bot fights with Armor-Rending Edge, Hilt and Point, Song Trảm Đổ Sập and Vong Binh Thiết Trảm, spending AP as it comes; the samurai's with the 6-skill
build of `karma_sim.gd`; both take EXECUTE when it is offered. "Actions" are the hero's decisions in a fight won (EXECUTE counts; the counterattack after a fully
parried enemy turn does not, and it is a large part of the damage).
- **atkScale** is analytic: the enemy's attack table against the hero's stats of that stage gives the share of Max HP one undefended attack takes; the scale makes it
  1 / (attacks to kill).
- **hpScale** is found by the sim, per stage and role (normal, mid elite, stage finale, Veyrath) from `aims` (6 / 9.5 / 11.5 / 21 actions), a secant iteration, then the
  fit was nudged where an independent seed missed (a mid elite's HP moves its fight length only slowly: its shield layers do most of it).
- **statScale** stays as the geometric mean of the two: Bounty, Boss Rush and Survival read the campaign nodes for "as strong as at stage X" and now carry both
  scales through (`BountyRun.target_node`).
- **Break gauge**: a bisection per rank on the multiplier so that staggers per fight match the targets (section 5).
To redo it after a gear or skill change: `solve` (writes a json), then `python3 tools/sim/apply_combat_solution.py <json>`, then `measure` with another `SIMSEED`.

## 4. Results (Aldric Veyr, sigma 90 unless said)

| Enemy | Actions target | sigma 60 | sigma 90 | sigma 130 | Staggers / fight | target | Attacks to kill | target | Worst hit | Mean hit |
|---|---|---|---|---|---|---|---|---|---|---|
| Normal (B) | 5 - 7 | 5.5 | 6.0 | 7.3 | 0.48 | 0.5 | 7.8 | 8 | 10.1% | 7.7% |
| Mid elite (A) | 9 - 12 | 7.9 | 9.3 | 12.8 | 1.00 | 1.0 | 7.0 | 7 | 12.9% | 7.0% |
| Stage finale (A) | 9 - 12 | 9.6 | 11.8 | 15.4 | 1.11 | 1.0 | 7.0 | 7 | 12.9% | 7.0% |
| Veyrath (S) | 18 - 24 | 17.3 | 21.3 | 27.6 | 2.01 | 2.0 | 6.0 | 6 | 7.6% | 4.9% |

How hard it feels (won / HP left, by how well the player parries; "no defence" never taps):

| Enemy | sigma 60 | sigma 90 | sigma 130 | no defence |
|---|---|---|---|---|
| Normal (B) | 100% / 99% | 100% / 93% | 100% / 78% | 0% / 0% |
| Mid elite (A) | 100% / 99% | 100% / 93% | 98% / 66% | 0% / 0% |
| Stage finale (A) | 100% / 99% | 100% / 91% | 96% / 58% | 0% / 0% |
| Veyrath (S) | 100% / 97% | 100% / 75% | 49% / 12% | 0% / 0% |

The Hellfire Samurai in the same gear against the same enemies:

| Enemy | Actions target | sigma 60 | sigma 90 | sigma 130 | Staggers / fight | Attacks to kill | Worst hit |
|---|---|---|---|---|---|---|---|
| Normal (B) | 5 - 7 | 5.0 | 5.3 | 5.7 | 0.47 | 6.9 | 12.0% |
| Mid elite (A) | 9 - 12 | 7.5 | 7.8 | 8.5 | 1.00 | 6.2 | 15.8% |
| Stage finale (A) | 9 - 12 | 8.9 | 9.5 | 10.1 | 1.14 | 6.2 | 15.8% |
| Veyrath (S) | 18 - 24 | 21.7 | 23.6 | 25.5 | 2.44 | 5.4 | 8.4% |

Althea Cineris (450 HP, 56 ATK, 24 DEF; 2026-12-22, 60 fights on 7 stages, a control loadout / a burst loadout, `combat_sim.gd ... althea`, env `ALTHEA=burst`):

| Enemy | Actions target | sigma 90 | Staggers / fight | Attacks to kill |
|---|---|---|---|---|
| Normal (B) | 5 - 7 | 5.2 / 5.1 | 0.15 - 0.17 (target 0.5: they fall first) | 7.0 |
| Mid elite (A) | 9 - 12 | 10.4 / 10.1 (one tuning step earlier) | about 1 | 6.2 |
| Stage finale (A) | 9 - 12 | 12.5 / 11.6 | about 1 | 6.2 |
| Veyrath (S) | 18 - 24 | 24.3 / 18.9 | 2.23 / 1.99 | 5.4 |

At sigma 130 she wins 66% / 69% of the Veyrath fights (Aldric 43% and the samurai 31% in the same run). Her healing is small on purpose: Crimson Mend 6% (+2% a Moonwick), Sanctum Renewal 10% lifesteal, the ultimate 3%.

Valeria Veyr (440 HP, 56 ATK, 22 DEF; 2026-12-23, 60 fights a node on 3-3 and 3-5, sigma 90; `combat_sim.gd ... valeria`, a Mark spending loadout with Ashen Awakening / the same without it (env `AWAKEN=0`) / a loadout that keeps the Marks on (env `VALERIA=storm`)):

Her Corrupted form since Task 20.65 (2026-12-24: +35% dealt growing to +50% by healing over the edge, +50% taken, HP capped at 50%), Veyrath on 3-5, 60 fights each: the skill used early wins 97% in 15 actions at sigma 90 and 20% at sigma 130; left to change by herself 100% in 21 and 43% (before: 100% in 18 and 65%; 100% in 21.5 and 48%). The skill is a gamble for a player who parries well.

| Enemy | Actions target | sigma 90 | Staggers / fight |
|---|---|---|---|
| Normal (B) | 5 - 7 | 5.0 - 5.2 | 0.28 - 0.62 |
| Mid elite (A) | 9 - 12 | 7.7 - 9.4 (a little quick, accepted by the owner) | 1.0 - 1.2 |
| Stage finale (A) | 9 - 12 | 10.6 - 11.9 | 1.1 - 1.3 |
| Veyrath (S) | 18 - 24 | 18.3 / 21.1 / 19.8 | 2.1 - 2.4 |

At sigma 130 she wins 42 to 68% of the Veyrath fights of 3-5. The form heals by max HP, not by damage: healing by damage made her nearly immortal on the last stages. Measured again on the 16 item gear: the same numbers. Give the sim its sigma in ms (`90`, not `0.09`: that is a perfect player).

Per stage (HP, ATK, and the hero actions measured):

| Stage | Gear L | Normal (Gargoyle) | Mid elite (Malvok) | Finale (Malvok) or Veyrath |
|---|---|---|---|---|
| 1-1 | 0 | 1,178 HP, ATK 64 (6.6) | 1,142 HP, ATK 62 (9.8) | 1,479 HP, ATK 62 (12.9) |
| 1-2 | 2 | 1,670 HP, ATK 86 (5.8) | 1,884 HP, ATK 84 (8.8) | 2,098 HP, ATK 84 (11.1) |
| 1-3 | 3 | 1,798 HP, ATK 90 (5.9) | 1,928 HP, ATK 88 (8.7) | 2,081 HP, ATK 88 (11.6) |
| 1-4 | 5 | 2,150 HP, ATK 100 (5.8) | 2,264 HP, ATK 98 (8.7) | 2,445 HP, ATK 98 (11.7) |
| 1-5 | 6 | 2,312 HP, ATK 107 (6.0) | 2,128 HP, ATK 103 (9.0) | 2,373 HP, ATK 103 (9.4) |
| 1-6 | 8 | 2,675 HP, ATK 117 (5.8) | 3,203 HP, ATK 114 (9.8) | 3,468 HP, ATK 114 (12.9) |
| 1-7 | 9 | 2,900 HP, ATK 122 (5.8) | 3,165 HP, ATK 120 (9.1) | 3,434 HP, ATK 120 (11.6) |
| 1-8 | 11 | 3,200 HP, ATK 133 (6.0) | 3,570 HP, ATK 130 (8.4) | 3,842 HP, ATK 130 (11.8) |
| 1-9 | 12 | 3,475 HP, ATK 141 (6.0) | 4,114 HP, ATK 136 (9.9) | 4,454 HP, ATK 136 (13.6) |
| 1-10 | 14 | 3,850 HP, ATK 150 (5.8) | 3,774 HP, ATK 147 (9.8) | 16,157 HP, ATK 162 (21.6) |
| 2-1 | 16 | 4,275 HP, ATK 167 (6.4) | 3,740 HP, ATK 160 (9.6) | 4,692 HP, ATK 160 (11.3) |
| 2-2 | 17 | 4,375 HP, ATK 171 (6.0) | 4,182 HP, ATK 165 (10.0) | 4,726 HP, ATK 165 (12.5) |
| 2-3 | 19 | 4,825 HP, ATK 183 (6.0) | 4,828 HP, ATK 179 (9.2) | 5,202 HP, ATK 179 (12.3) |
| 2-4 | 20 | 5,075 HP, ATK 192 (6.1) | 5,100 HP, ATK 186 (12.4) | 5,508 HP, ATK 186 (11.3) |
| 2-5 | 22 | 5,375 HP, ATK 207 (6.0) | 4,862 HP, ATK 199 (8.9) | 22,032 HP, ATK 217 (21.2) |
| 3-1 | 23 | 5,675 HP, ATK 213 (6.2) | 5,712 HP, ATK 205 (9.7) | 6,154 HP, ATK 205 (11.9) |
| 3-2 | 25 | 5,925 HP, ATK 226 (6.2) | 5,168 HP, ATK 221 (9.3) | 7,038 HP, ATK 221 (11.5) |
| 3-3 | 26 | 6,050 HP, ATK 230 (5.8) | 5,474 HP, ATK 227 (7.8) | 6,936 HP, ATK 227 (11.4) |
| 3-4 | 28 | 6,425 HP, ATK 247 (5.8) | 5,440 HP, ATK 242 (8.4) | 7,208 HP, ATK 242 (11.7) |
| 3-5 | 30 | 6,625 HP, ATK 265 (5.9) | 6,120 HP, ATK 256 (9.2) | 28,968 HP, ATK 282 (21.1) |

The four B enemies one by one (2026-12-23, `SIMENEMY=<id>`, 40 fights on each of the 20 stages, sigma 90, Aldric / the Samurai): they share a node's scales, so their base stats make the difference.

| Enemy | Actions (5 - 7) | Staggers / fight (0.5) | Attacks to kill (8) | Worst hit |
|---|---|---|---|---|
| Gargoyle | 6.3 / 5.5 | 0.63 / 0.55 | 8.8 / 7.9 | 9.4% / 10.6% |
| Gargoyle Spearman | 6.2 / 5.4 | 0.58 / 0.54 | 8.8 / 7.9 | 9.4% / 10.6% |
| Kobold Mage | 5.5 / 5.0 | 0.28 / 0.31 | 6.3 / 5.6 | 9.9% / 11.1% |
| Skullbeak, first temporary stats (220 / 42 / 10 / 100), replaced | 5.2 / 4.9 | 0.76 / 0.82 | 5.6 / 5.0 | 9.9% / 11.1% |
| Skullbeak, in the game (250 / 36 / 10 / 130, the owner approved it 2026-12-23) | 5.8 / 5.8 | 0.41 / 0.68 | 6.5 / 5.8 | 8.5% / 9.5% |

The Lantern Warlock came later the same day (220 / 35 / 10 / 70, approved 2026-12-23), measured beside the other four in one run (Aldric / the Samurai; the actions of that run are lower for everyone, so compare only inside this table; 60 fights a stage for him, 40 for the others):

| Enemy | Actions | Staggers / fight | Attacks to kill | Worst hit |
|---|---|---|---|---|
| Lantern Warlock | 4.8 / 4.1 | 0.31 / 0.40 | 8.2 / 7.2 | 9.5% / 10.8% |
| Black Tide Caller (230 / 38 / 10 / 80, approved 2026-12-24, 40 fights a stage) | 5.2 / 4.3 | 0.19 / 0.28 | 8.5 / 7.5 | 9.5% / 10.8% |
| Gargoyle | 4.7 / 4.2 | 0.21 / 0.20 | 9.2 / 8.1 | 9.1% / 10.3% |
| Gargoyle Spearman | 4.8 / 4.3 | 0.20 / 0.20 | 9.2 / 8.1 | 9.1% / 10.3% |
| Kobold Mage | 4.1 / 3.9 | 0.08 / 0.11 | 6.5 / 5.8 | 9.5% / 10.8% |
| Skullbeak | 4.4 / 4.5 | 0.12 / 0.26 | 6.8 / 6.0 | 8.2% / 9.3% |

His Break gauge is low (70) because two of his six hits can only be dodged, so there is less to parry.

The Eclipsed Knight (2026-12-24, 250 / 38 / 12 / 90, approved): 60 fights a stage, all six in one run, Aldric / the Samurai. "Casual" is parry sigma 150 ms instead of 90. `SIMSTATS=<hp,attack,defense,gauge>` with `SIMENEMY` tries other base stats.

| Enemy | Actions | Actions, casual | HP left, casual | Staggers / fight | Attacks to kill | Worst hit |
|---|---|---|---|---|---|---|
| Eclipsed Knight | 4.5 / 4.2 | 6.2 / 4.8 | 81% / 85% | 0.39 / 0.38 | 8.5 / 7.5 | 8.6% / 9.8% |
| Gargoyle | 4.8 / 4.3 | 6.1 / 4.7 | 80% / 84% | 0.22 / 0.21 | 9.2 / 8.1 | 9.1% / 10.3% |
| Gargoyle Spearman | 4.7 / 4.3 | 6.1 / 4.7 | 79% / 83% | 0.20 / 0.21 | 9.2 / 8.1 | 9.1% / 10.3% |
| Kobold Mage | 4.1 / 3.9 | 5.3 / 4.3 | 79% / 84% | 0.09 / 0.12 | 6.5 / 5.8 | 9.5% / 10.8% |
| Skullbeak | 4.4 / 4.5 | 6.3 / 5.1 | 72% / 75% | 0.13 / 0.24 | 6.8 / 6.0 | 8.2% / 9.3% |
| Lantern Warlock | 4.8 / 4.1 | 6.5 / 4.7 | 81% / 88% | 0.31 / 0.39 | 8.2 / 7.2 | 9.5% / 10.8% |

## 5. Break

Rules (all in `mechanics.json` `stagger`, code in `CombatMech`, `07_combat_mechanics.md`): the gauge of every enemy is its data times `gaugeMultByRank`; a gauge that
the hero did not feed (no parry in the enemy's turn) loses 20% of what it holds; after a Stagger the gauge takes nothing for 2 enemy turns. Parry 20, perfect parry 32, a counter 52
and the skills' amounts did not change. The literal x2.3 for every rank would stagger a normal enemy in every fight (one stagger a fight against a target of half a fight) and
Veyrath 3 times; rank A fits x2.3 as it is.

| Rank | Gauge now (data) | Proposed | Staggers / fight proposed | Literal x2.3 gauge | Staggers / fight at x2.3 | Target |
|---|---|---|---|---|---|---|
| B | 105 | x5.4 = 567 | 0.48 | x2.3 = 241 | 1.00 | 0.5 |
| A | 140 | x2.4 = 336 | 1.05 | x2.3 = 322 | 1.09 | 1.0 |
| S | 200 | x4.3 = 860 | 2.01 | x2.3 = 460 | 3.03 | 2.0 |

The Hellfire Samurai builds less Break (his basic attack and his skills give less), so `heroes.json` gives him `baseStats.breakDamageBonus` 0.8 (his Break damage x1.8).

## 6. Blessings and the Crossroads

`06_run_effects.md` sections 5 and 6: 12 blessings of about +5% / +8% / +12%, none heals, one pick a fight, a Crossroads with a 10% campfire.

## 7. Known gaps

- **Endless modes**: done in phase 3 (section 8): Trial Tower, Endless Abyss and Treasure Hunt now read the campaign nodes like Bounty, Boss Rush and Survival.
- **The hero's skills** (chapters 1 and 2 are fixed, section 0): the bot has the four-skill loadout above at every stage; the skill trees (and what a player has unlocked) move the real numbers.
- **A casual player** (sigma 130) wins about half of the Veyrath fights (49%): the owner's S targets (hits to kill 6) leave little room.
- **Without any defence** no fight is winnable: the damage comes largely from counters, and an undefended hero is down in 8 attacks while the fight lasts 13 actions.
- **Gear stats** (rank x level) and the chests are TEMPORARY (`10_redesign.md`); the level grows ATK 3 times faster than a rank, so R level 30 equals S level 15.

## 7b. Chapters 4 and 5 (PLAN Task 20.57, approved 2026-12-24)

Who stands at which node below is the state before 2026-12-26; since then section 9 holds. The numbers of the enemies themselves are unchanged.

- `gearLevels` goes on past 3-5: 33, 36, 39, 42, 45, 50, 55, 60, 65, 70. No R item reaches a level over 30: the number stands for the same power in higher ranks (the economy sim gets there by day 12).
- `atkScale` is solved (`refine`, `SOLVEATK=1`, sigma 90, Aldric), `hpScale` smoothed to an even rise by `tools/sim/ch45_ramp.py tools/sim/ch45_solution.json`. The sim plays these stages under their sky; `SKY=foe,hero,burn` tries other strengths.
- Measured (50 fights a node, sigma 90): normals 5.5 to 6.4 actions, elites 8.5 to 9.7, finales 10.8 to 12.3, bosses 21. Sigma 130, boss wins: Aldric 74% (4-5) and 42% (5-5), the Samurai 100% and 34%; 3-5's Veyrath is 42% and 20%.
- **Azkarn ends 4-5** (Task 20.110, approved 2026-12-25; Vaelor stood in for Ysmera before): base 816 / 52 / 24 / Break 200, `hpScale` 44, `atkScale` 9.35, 3 shields, set by hand from fights; `ch45_ramp.py` leaves that node alone. 120 fights at sigma 130, with the easier dodge of Task 20.108: Aldric 86%, the Samurai 67%, Valeria 26%, Althea 93% (before that dodge, 200 fights: 80 / 60 / 21 / 89, the figures the owner approved; sigma 90: 96 to 100%). 20 to 21 actions (Valeria 14, Althea 32); with no defence 5.0 to 5.4 attacks kill. Bounty at 85% of it (approved; 80% had become too easy): sigma 130, 80 days, Aldric 63%, the Samurai 68%; the usual Hard is 61 / 68%. The boss figures for 4-5 above are the old stand-in's.
- **Syzareth ends 5-5** (Task 20.72, approved 2026-12-24): base 816 / 52 / 24 / Break 200, `hpScale` 85, `atkScale` 15, set by hand from fights in both of his states; `ch45_ramp.py` leaves that node alone. His seven moves were replaced the same day (Task 20.75) and the numbers kept, approved again: 200 / 400 fights, sigma 90 / 130 wins: Aldric 100 / 62%, the Samurai 100 / 39%, Valeria 96 / 18%, Althea 100 / 94%; 20 to 25 actions (Valeria 15 to 17, Althea 40 at 130); with no defence 4.9 to 5.2 attacks kill. In Bounty at 75%, sigma 130: Aldric 63%, the Samurai 68%. The boss figures for 5-5 above are the old stand-in's. **Rank SS since 2026-12-25 (Task 20.81), and stronger: `hpScale` 90, `atkScale` 16.5** (the owner chose the first of three levels; the others were 95 / 18 and 100 / 20): 120 / 250 fights, sigma 90 / 130 wins: Aldric 100 / 38%, the Samurai 100 / 22%, Valeria 95 / 12%, Althea 100 / 85%; 21 to 26 actions (Valeria 15 to 17, Althea 43 at 130); with no defence 4.4 to 4.7 attacks kill (target SS 4.7). Bounty stays at 75% of it: sigma 130, Aldric 47%, the Samurai 51%. **Since Task 20.150 (2026-12-25) Syzygy is rolled, 40% of his turns in the second form** (before, once a fight, as the opener), and the change of form is no attack; the owner kept the numbers and took the harder fight: 300 fights at sigma 130, with today's easier dodge, wins before / after: Aldric 50 / 43%, the Samurai 34 / 21%, Valeria 20 / 14%, Althea 93 / 89%. Bounty at 75% (120 fights): Aldric 61 / 43%, the Samurai 67 / 48%, Althea 59 / 38%, Valeria 39 / 39%, about the 47 and 51% approved with rank SS.
- **King Auremont comes out of Syzareth at 5-5** (Task 20.160, approved 2026-12-26, "extremely hard"): base 816 / 52 / 24 / Break 200, `hpScale` 55, `atkScale` 15, 2 shield layers, a full bar of his own; the hero gets 30% of his HP back. Syzareth keeps 90 / 16.5.
  The whole fight, 120 fights, wins at sigma 130 / 90: Aldric 3 / 93%, the Samurai 0 / 60%, Valeria 0 / 53%, Althea 3 / 100%; 37 to 48 actions (Valeria 24). Refused as easier: 35 / 12 (11 / 100, 3 / 88, 4 / 86, 54 / 100) and 45 / 13. Other numbers: `KING=<hpScale,atkScale,shields,heal>` with `combat_sim.gd -- measure 120 130 aldric 5:5`.
- The Black Tide Caller is the first normal fight of 4-1 to 4-5 and the last one of 4-5, on the `hpScale` above and an `atkScale` of his own (7.25 / 7.95 / 8.65 / 9.30 / 9.90, approved 2026-12-24: on the shared scale he took 9.5 attacks to kill, the aim is 8). At sigma 90: 6.7 to 7.1 actions (Aldric), 5.5 to 5.9 (the Samurai), 100% won, worst hit 10.0 / 10.8%. `ch45_ramp.py` writes the shared scale: run `art_src/enemy_cantor/tools_port/ch4_atk.py <project>` after it.
- The Eclipsed Knight (Task 20.58) is the first normal fight of 5-1 to 5-5 and the last one of 5-5, on the scales above: 5.4 to 5.8 actions (Aldric), 5.2 to 5.6 (the Samurai) at sigma 90, 100% won, worst hit 9.0 to 9.5%. An `atkScale` solved for him alone is 11.62 / 12.62 / 14.45 / 15.50 / 16.67, within 6%, so the approved numbers stay.
- The Sunpiercer (Task 20.73, 250 / 38 / 10 / 100, approved 2026-12-24) shares those six fights with the Knight (`enemyPool`), on the same scales. 150 fights on 5-1 and 5-5, sigma 90: Aldric 5.6 to 5.9 actions and 0.6 Staggers, the Samurai 5.5 and 0.7, Althea 5.2 and 0.2 to 0.4, Valeria 5.0 and 0.6; 100% won,
  94 to 95% HP left, worst hit 8.8 to 9.8%, about 8 attacks to kill. At sigma 130 Aldric needs 7.3 actions and keeps 78% (the Knight 7.0 and 81%).
- Bloodmail (Task 20.76, 230 / 38 / 12 / 90, approved 2026-12-24) is the third in those six fights, on the same scales. With 250 HP and Break 100 Aldric needed about 7.2 turns in chapter 5 (goal 6), so the owner took 230 and 90: about 6.5, the Samurai 5.6, dead after some 8 undefended moves.
- The Gravelayer (Task 20.157, 250 / 36 / 12 / 90, approved 2026-12-26) opens 1-1 and shares the normal nodes of chapters 1 to 3 on the same scales. It is meant to be the easiest: Aldric needs 2.9 actions at 1-2 and 6.0 at 3-3 (the six others 2.7 to 3.4 and 5.3 to 6.3), a newcomer dies after 10.4 undefended moves (6.6 to 9.3), and it staggers most (0.88 a fight at 3-3).
- The Pyre Eater (Task 20.158, 250 / 36 / 12 / 120, approved 2026-12-26) shares the normal nodes of chapters 2 and 3 on the same scales. Sigma 130, 2-2 / 3-3: Aldric keeps 77% / 71% of his HP, the Samurai 75% / 71%, as against the Skullbeak (77% / 73%, 77% / 71%); 6.1 / 7.4 actions, 6.2 to 6.4 undefended moves.
- The Welltaster (Task 20.159, 250 / 36 / 12 / 120, approved 2026-12-26) shares the normal nodes of chapters 2 and 3 on the same scales. Sigma 130, 2-2 / 3-3: Aldric keeps 81% / 75% of his HP, the Samurai 78% / 76%, as against the Skullbeak (79% / 72%, 77% / 72%); 6.0 / 7.4 actions, 6.2 to 7.0 undefended moves.
- The Half-Given (Task 20.161, 250 / 38 / 12 / 100, approved 2026-12-26) is the fourth in chapter 5's six shared fights, on the same scales. 150 fights on 5-1 and 5-5, sigma 130: 5.8 to 7.0 actions, 76 to 83% HP left, 7.4 to 8.3 attacks to kill an undefended hero; the three others 5.9 to 8.4, 77 to 86% and 7.4 to 8.4.
  Over the 20 stages of chapters 1 to 3 (40 fights each, the moves of today): 5.2 / 4.4 turns, 8.5 / 7.5 undefended moves, the worst hit 9.5 / 10.8% of HP (Aldric / Samurai).
- The modes do not read these stages; their reference stages end at 3-5.

## 8. Modes (redesign phase 3)

Trial Tower, Endless Abyss and Treasure Hunt used their own scalars (`trial.statScale`, `abyss.scale` formula, `treasure.tiers[].statScale`), made for the old enemies, and were far
easier than the campaign. They now follow the campaign like Bounty, Boss Rush and Survival: **a mode enemy is the campaign node of its role (and its enemy) at a reference stage, times a
mode multiplier.** The nodes carry `hpScale` and `atkScale` (the battle reads both); `statScale` is their geometric mean, for display (`scale_of`). The lookup is one static class,
`scenes/modes/ModeScale.gd` (`node_at(role, enemy, ref)` for a fixed reference stage, `best_node(enemy, stage)` for the strongest the enemy has been up to the player's stage, which is
what `BountyRun.target_node` returns), and no number lives in code: the references and multipliers are in `data/modes.json`. Shield layers stay each mode's own (`shields`).

**Role to node** on the reference stage: NORMAL is the stage's first normal battle node, ELITE its elite node, BOSS its last battle node (the finale: a stronger Malvok or Vaelor, Veyrath on
1-10, 2-5 and 3-5). A boss whose enemy the stage's finale does not field (Veyrath on a stage that ends with Malvok) stands as the nearest stage **at or before** the reference whose finale
fields him; with none (a reference before 1-10) it falls back to the stage's own finale.

| Mode | Reference | Multiplier (data) |
|---|---|---|
| Trial Tower | `trial.refStages`, one stage a floor: 1-10, 2-1, 2-2, 2-3, 2-4, 2-5, 3-1, 3-2, 3-3, 3-5 | `trial.scaleMult` 0.9 (a number for every floor, or a list one a floor) |
| Endless Abyss | `abyss.scale`: floor 1 is stage place `refStart` 9 (1-10), floor `floorsToEnd` 41 is `refEnd` 19 (3-5), in between `refStart + floor((n - 1) x (refEnd - refStart) / (floorsToEnd - 1))`; past floor 41 the 3-5 node grows `1 + beyondPerFloor` 0.03 a floor up to `beyondCap` 2.2 (floor 82) | `scale.scaleMult` 0.85, `roleMult` ELITE 1.12 (NORMAL, BOSS 1.0) |
| Treasure Hunt | `treasure.tiers[].refStage` (default: the stage that opens the tier): 1-5, 1-10, 2-5 | `tiers[].scaleMult` by role: NORMAL 0.85, ELITE 1.0, BOSS 1.0 |

Floors with Veyrath: Abyss boss floors 10 and 20 stand as 1-10's Veyrath (the reference 2-2 and 2-4 end with Malvok), floors 30 and 40 as 2-5's, floor 50 and on as 3-5's times the growth;
Trial floor 10 is 3-5's; Treasure tier 2 and 3 bosses are 1-10's and 2-5's Veyrath, tier 1's boss is Malvok or Vaelor as 1-5's finale. The campaign numbers are the lead's to tune
(`stages.json`): the modes follow them. The reference gear is the campaign's (`balance.json` `gearLevels`: R level 8 at 1-10, 20 at 2-5, 30 at 3-5); a player a month in wears about 3.5 times
that, which is why the Abyss grows past 3-5 and why the other two are challenges rather than walls.

Resulting numbers (`hpScale` / `atkScale`, statScale in brackets; the enemy of a floor is drawn by the week, the numbers do not depend on it, except Veyrath on the Boss floors; the campaign node is the one multiplied):

| Trial floor | Role | Reference | Campaign node | Floor (x0.9) |
|---|---|---|---|---|
| 1 | NORMAL | 1-10 | 15.4 / 3.75 (7.60) | 13.86 / 3.38 (6.84) |
| 2 | NORMAL | 2-1 | 17.1 / 4.17 (8.44) | 15.39 / 3.75 (7.60) |
| 3 | NORMAL | 2-2 | 17.5 / 4.28 (8.65) | 15.75 / 3.85 (7.79) |
| 4 | NORMAL | 2-3 | 19.3 / 4.58 (9.40) | 17.37 / 4.12 (8.46) |
| 5 | ELITE | 2-4 | 15.0 / 4.22 (7.96) | 13.50 / 3.80 (7.16) |
| 6 | NORMAL | 2-5 | 21.5 / 5.17 (10.54) | 19.35 / 4.65 (9.49) |
| 7 | NORMAL | 3-1 | 22.7 / 5.32 (10.99) | 20.43 / 4.79 (9.89) |
| 8 | NORMAL | 3-2 | 23.7 / 5.64 (11.56) | 21.33 / 5.08 (10.40) |
| 9 | NORMAL | 3-3 | 24.2 / 5.76 (11.81) | 21.78 / 5.18 (10.63) |
| 10 | BOSS (Veyrath) | 3-5 | 35.5 / 5.43 (13.88) | 31.95 / 4.89 (12.49) |

| Abyss floor | Role | Reference node | Campaign node | Multiplier | Floor |
|---|---|---|---|---|---|
| 1 | NORMAL | 1-10 normal | 15.4 / 3.75 (7.60) | 0.85 | 13.09 / 3.19 (6.46) |
| 5 | ELITE | 2-1 elite | 11.0 / 3.63 (6.32) | 0.85 x 1.12 | 10.47 / 3.46 (6.02) |
| 10 | BOSS (Veyrath) | 1-10 finale (ref 2-2) | 19.8 / 3.12 (7.86) | 0.85 | 16.83 / 2.65 (6.68) |
| 20 | BOSS (Veyrath) | 1-10 finale (ref 2-4) | 19.8 / 3.12 (7.86) | 0.85 | 16.83 / 2.65 (6.68) |
| 30 | BOSS (Veyrath) | 2-5 finale (ref 3-2) | 27.0 / 4.18 (10.62) | 0.85 | 22.95 / 3.55 (9.03) |
| 41 | NORMAL | 3-5 normal | 26.5 / 6.62 (13.24) | 0.85 | 22.53 / 5.63 (11.25) |
| 60 | BOSS (Veyrath) | 3-5 finale | 35.5 / 5.43 (13.88) | 0.85 x 1.57 | 47.37 / 7.25 (18.52) |
| 80 | BOSS (Veyrath) | 3-5 finale | 35.5 / 5.43 (13.88) | 0.85 x 2.17 | 65.48 / 10.02 (25.60) |

(Floors 40 / 50 / 100 for the Veyrath floors: 22.95 / 3.55, 38.32 / 5.86 (x1.27), 66.39 / 10.15 (x2.2, the cap). An Abyss Elite is lighter in scale than a Normal of the same floor because
Malvok's base stats are higher: the campaign says the same, 2-1's elite 11.0 against its normal 17.1.)

| Treasure tier | Reference | NORMAL (x0.85) | ELITE (x1.0) | BOSS (x1.0) |
|---|---|---|---|---|
| 1 Ashen Crypts | 1-5 | 7.86 / 2.27 (4.22) from 9.25 / 2.67 | 6.26 / 2.33 (3.82) | 6.98 / 2.33 (4.03), Malvok or Vaelor |
| 2 Drowned Cathedral | 1-10 | 13.09 / 3.19 (6.46) from 15.4 / 3.75 | 11.10 / 3.35 (6.10) | 19.80 / 3.12 (7.86), Veyrath |
| 3 Hellfire Vaults | 2-5 | 18.27 / 4.39 (8.96) from 21.5 / 5.17 | 14.30 / 4.52 (8.04) | 27.00 / 4.18 (10.62), Veyrath |

Reference campaign nodes (hp / atk, statScale in brackets), the ones the modes read: 1-5 normal 9.25 / 2.67 (4.97), elite 6.26 / 2.33 (3.82), finale 6.98 / 2.33 (4.03); 1-10 normal 15.4 / 3.75
(7.60), elite 11.1 / 3.35 (6.10), finale Veyrath 19.8 / 3.12 (7.86); 2-5 normal 21.5 / 5.17 (10.54), elite 14.3 / 4.52 (8.04), finale Veyrath 27.0 / 4.18 (10.62); 3-5 normal 26.5 / 6.62 (13.24),
elite 18.0 / 5.82 (10.24), finale Veyrath 35.5 / 5.43 (13.88). The campaign's own numbers are in section 4 and `stages.json` (`ModeScale.role_node(stage, role)` reads them).

**Payout.** The modes' Gold, Upgrade Stones and Gems are the mode tables times `economy.json` `modeRewards` (`goldMult`, `stonesMult`, `gemsMult`; a missing key is 1.0). `scenes/modes/ModePay.gd`
(`amount(currency, n)`, `scale(reward)`) applies it where a mode builds the amount it shows and pays, so the number on screen is the number paid: Bounty `_reward` and `all_clear()`, Trial
`reward(f)` (a replay's gold is a share of that, so it follows), Boss Rush `reward` and `first_reward`, Survival `reward` and `first_reward`, Abyss `floor_loot` and the first-clear rewards,
Treasure `roll_loot` (battle, elite, boss, chest, perfect trap; the bag and the end-of-map payout are sums of it and are not scaled again), the Cursed Expedition's mark gems. Keys, Hell Ember,
Relics and gear are untouched; the Curses' `rewardPct` stays on top; a positive amount never rounds below 1; the merchant's prices (Treasure) stay. Test: `tests/test_mode_pay.gd`.

## 9. Who stands where (PLAN Task 20.166, approved 2026-12-26)

The owner: nothing random, no enemy twice in a stage, and stages close to each other must not repeat much. `tools/sim/stage_foes.py` holds the table (`TABLE`) and writes `data/stages.json`; `--check` only checks it, and so do `validate_data.py` and `tests/test_stage_foes.gd`.
- Two stages in a row share no enemy at all. Chapter 1 has eight rank B enemies for 29 places, so many come back after two stages. Bloodmail is met from 1-4 on for that reason (it was chapter 5's).
- **Elites:** 25 ordinary stages field a rank B enemy with the shields of the place. HP = the rank A elite's HP there x `HP_X` (1.6 / 1.4 / 1.6 / 1.7 / 1.6 by chapter), blow = his attack x `ATK_X` (1.05 / 1.25 / 1.2 / 1.25 / 1.22): a rank B enemy staggers and falls sooner. They cost the hero as much HP as Malvok or Vaelor did in chapters 3 to 5, in 15 to 27% fewer actions.
- **Malvok and Vaelor** take turns, 15 stages each: the finale of an ordinary stage, the elite before a boss. At 2-5 and 4-5 the elite Vaelor has x0.6 HP and x0.85 attack (`EASE`), or those stages were clearly harder than before.
- The Black Tide Caller keeps his own `atkScale` in the normal fights of chapter 4 (7.25 ... 9.9); whoever took another of those places has the shared one (6.15 ... 8.41).
- `guard` in an elite node keeps the rank A numbers. `ModeScale` reads them and takes Malvok and Vaelor for each other, so every mode is exactly as hard as before (compared for all enemies at all 30 stages).
- Measured with `stage_run_sim.gd` (Aldric, whole stages, sigma 130, drawn > fixed): 2-1 to 2-5 about 82, 78, 71, 64, 41 > 79 to 89, 90, 78, 71, 37%; the ordinary stages of chapter 3 66 > 62, of chapter 4 63 > 65, of chapter 5 54 > 60%; 3-5 24 > 22, 4-5 about 42 > 39%. Sigma 90 wins 97 to 100%. Not measured: 5-5, the other three heroes.
- `balance.json` `targets.eliteB`: a strong B elite kills an undefended hero in about 5.9 attacks (4.1 to 7.6), a mean hit of 10% of Max HP at most (9.5% now). A single B enemy may differ 30% from the 8 attacks of his rank; the normal fights of a chapter together stay within 12%.
- `early_ramp.py`, `ch45_ramp.py` and `apply_combat_solution.py` write an elite node without knowing `guard`: do not run them over the campaign; change `HP_X` / `ATK_X` instead.

## 10. The parry rule and the difficulty (PLAN Task 20.196, 2026-12-27)
Spec 01, "What can be parried": 43 of 202 hits changed (28 red to gold, 15 gold to red), 156 can be parried (143 before). No number was changed for it. The bots parry whatever is gold:
| Aldric (or as named), wins out of 100 | before | after |
|---|---|---|
| chapter 1, a sloppy beginner (130 ms, three free skills), mean of 10 stages | 63 | 75 |
| chapter 2, the same | 3 | 10 |
| chapter 3, full build, 90 ms | 95 | 94 |
| chapter 4 | 93 | 96 |
| chapter 5 without 5-5 | 54 | 61 |
| 5-5 at 60 ms: Aldric / Samurai / Valeria / Althea | 96 / 77 / 87 / 100 | 98 / 71 / 78 / 98 |
| 4-5 at 90 ms, the same four | 85 / 71 / 66 / 100 | 88 / 58 / 52 / 100 |
| 5-2 at 90 ms | 40 / 65 / 61 / 85 | 60 / 43 / 59 / 81 |

50 runs a stage in the first five rows, 100 in the others: a difference under some 10 points is chance (the Samurai also lost more to the Spearman of 5-2, whose hits did not change). A parry is harder than a
dodge, so a bot that parries everything gold gets hit a little more by the last blows and breaks the enemy sooner. Whoever dodges them is as safe as before.
