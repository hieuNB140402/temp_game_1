# SPEC 01: MINI-EXPEDITION LOOP, COMBAT FSM, TIMING & 1v1 CHALLENGE MECHANICS

## 1. Roguelite Mini-Expedition Loop (`ExpeditionManager.gd` + `BattleFSM.gd`)
Each stage is a **3–5 minute Mini-Expedition of 5 to 7 Nodes** where **Hero HP and AP persist across nodes** (no free full heal between encounters):
1. **Node 1 (`BATTLE / NORMAL`):** Warm-up fight -> On clear, pick **1 of 3 Blessings** for the current run (**one pick a fight**, always; a Blessing is a small buff of about +5% COMMON / +8% RARE / +12% EPIC and none heals: `06_run_effects.md` §5).
2. **Node 2 (`BATTLE / NORMAL`):** Test the chosen Blessing -> Pick **1 of 3 Blessings** ( skipped in 5-node onboarding stages 1–2).
3. **Node 3 (`EVENT`, the Ashen Crossroads):** Non-combat choice, no healing of note (numbers in `expedition.json` `crossroads`, TEMPORARY until the owner approves):
   - **Campfire:** Free `+10% Max HP` heal, OR Watch Ad (`campfire_overcharge`, Sacred Bonfire) for **`+20% Max HP and +3 AP`** (no full heal).
   - **Cursed Altar:** Sacrifice `20% current HP` (min 1 HP) to gain a random **`EPIC` Blessing**.
   - **Wandering Merchant:** Spend `80 Gold` for a **`RARE`** (or better) Blessing and `+2 AP`.
4. **Node 4 (`BATTLE / ELITE`):** Preceded by optional **Blood Contract** (Push-Your-Luck). Tougher enemy with Mechanic Shield / Feints -> Drops a Rare/Epic Blessing pick (one pick; the `REROLL [AD]` stays, once per popup; the Contract's guaranteed EPIC makes all three cards EPIC) + bonus Upgrade Stones.
5. **Node 5 (`BATTLE / NORMAL` in 7-node Boss stages, omitted in 6-node stages):** Vanguard guard fight.
6. **Pre-Boss Rest (`REST`):** Final Campfire / Blessing upgrade before the Boss (the Crossroads' Campfire `+10% Max HP` free or the Bonfire `+20% Max HP + 3 AP` via Ad, plus the `Whetstone Meditation` RARE Blessing).
7. **Final Node (`BATTLE / BOSS` — 2 Phases):** Preceded by optional **Blood Contract**. Full test of Parry/Dodge mastery and assembled Blessing build.

## 2. Finite State Machine (`BattleFSM.gd`)
All transitions go through `change_state(next_state: State)`. Combat pacing is **deliberate and readable** (no QTE tapping during player attacks).
- `BATTLE_INIT`: Aggregate Hero base + Equipped Gear + the run's effects (`RunEffects`: Blessings, contract, mutator; `06_run_effects.md`). Restore the hero's carried state (`RunCarry`: HP, AP, statuses, buffs, stance, shield...) from `ExpeditionManager` (or `maxHp`/`startAp` on Node 1). Apply stage `mutator` and node `role`/`statScale`/`Blood Contract` modifiers. Initialize enemy `shield_layers` if configured.
- `TURN_START`:
  - Tick status effects (`BLEED`, `BURN`).
  - Run effects fire `turn_start` (data, `RunEffects`): **`POISON_MIASMA`** drains `5% Max HP` on the Player's turn start (never below `1` HP). Not on the turn right after a revive.
  - A staggered enemy loses its turn; the stagger lasts through the hero's next turn (EXECUTE offered) and ends when that turn ends: gauge back to `0` (`CombatMech`, `07_combat_mechanics.md`). A stunned hero loses its turn as before.
  - Enemy affixes (Survival Arena, `EnemyAffixes` on `fsm.affixes`, empty elsewhere): on an enemy turn that is not lost to a stagger, `affixes.on_enemy_turn` runs before its moves (Regenerating heals once below half HP; a new attack may hex again). Its hits are scaled by `affixes.atk_mult` (Furious) and the first that lands in an attack hexes (Bleed, -1 AP); `affixes.guard` cuts the hero's skill damage until `CombatMech.stagger` calls `affixes.on_break` (Guarded); `affixes.tempo` speeds its attacks through `RunRules.tempo` (Swift). `09_modes.md` 9.
  - Player turn -> `PLAYER_DECISION`. Enemy turn -> `ENEMY_TELEGRAPH` (under `BLIND_FOG` each cue comes 40% later and does not show the hit's kind: `07_combat_mechanics.md` 4).
- `PLAYER_DECISION` -> `PLAYER_ACTION`: Execute Basic Attack (`0 AP`, `+1 AP`) or Skill (`2..5 AP`), applying Damage (reduced by Mechanic Shield if active), Break Damage, Lifesteal, Status Effects, and Status Detonations.
- `ENEMY_TELEGRAPH` -> `ENEMY_HIT_RESOLVE`:
  - Emit `enemy_telegraph_cue` at `telegraphCueMs`.
  - **Delayed Feint (`feintOffsetMs > 0`):** Emit `enemy_feint_cue` at `impactTimeMs - feintOffsetMs` (subtle fake shoulder twitch/glint before the real strike frame) to bait premature taps into the `250ms` lockout.
  - Open active clash window at `enemy_strike_frame_started` and evaluate taps via `TimingController.gd`.
  - **Mixed Combo Counter Rule:** `all_hits_parried` starts `true`. For parryable yellow hits (`canParry == true`), `PARRY` / `PERFECT_PARRY` keeps `all_hits_parried = true` while `DODGE` or `HIT` sets it `false`. For unblockable red hits (`canParry == false`), a clean **`DODGE` or `PERFECT_DODGE` preserves `all_hits_parried`**! Completing the entire combo with `all_hits_parried == true` triggers `PLAYER_COUNTERATTACK`.
- `PLAYER_COUNTERATTACK`: Automatic high-damage riposte + strips **1 Mechanic Shield layer**.
- `POST_ACTION_CHECK`:
  - Guard Break (`enemy_break >= enemy_max_break`) staggers the enemy (`+30%` damage taken, it loses its turn, the hero gets EXECUTE on the next turn) and shatters **all remaining Mechanic Shield layers**. A break by a parry mid-combo cuts the combo. Perfect Chain and Execution: `07_combat_mechanics.md`.
  - On Enemy HP `<= 0`: advance to next wave/expedition node (showing Blessing / Event / the Abyss milestone overlay) or `BATTLE_VICTORY` on final node.
  - On Player HP `<= 0`: offer `REVIVE_PROMPT` (`expedition_second_wind`: restores **`60% Max HP`**, clears debuffs, preserves all Blessings; `1` per run), else `BATTLE_DEFEAT` (in the Endless Abyss, the fall screen offers the `abyss_insurance` Ad to keep the loot since the last milestone, which is lost otherwise).

## 3. Timing Rules (`TimingController.gd`)
Let `delta_ms = abs(tap_time_ms - impact_time_ms)`.
- **One clock (2026-12-23):** `BattleFSM._process` carries the rest of each millisecond over, and the hold's overshoot goes into the hits, so hits are judged on the same clock as the clips and projectiles at any screen rate (rounding each frame ran 2% fast at 60 Hz, 4% slow at 120 Hz). Flight times are in seconds and never depend on the distance, which is the same on every screen (562 px, `ResponsiveLayout`).
- **A slip costs one hit (2026-12-23):** a first missed press recovers until `NEXT_LEAD_MS = 100` before the window of the hit AFTER the missed one opens (600 ms at most), and that missed hit is given away. A second press while recovering takes the full 600 ms. A press within `AFTER_MS = 180` of a good defence that meets nothing is a double tap: ignored. Mashing every 80 to 250 ms still defends 0% (`test_defense_rhythm`).
- **Where they stand (2026-12-23):** `UnitActor.place_home` puts both on the layout's spots at every new node; the parry recoil (`ClashFx`), which comes a beat late, sends the enemy home itself when his turn is over and is dropped when he already closes in for the next hit. `tests/test_stand_home.gd` (`--fixed-fps 60`, `STAND=<enemy id,...>` to split it) plays every attack of every enemy on three screen shapes.
- **Recovery (anti-spam, 2026-12-23):** a dodge or a parry is a whole move, like in Clair Obscur: Expedition 33. A press outside the window plays the move and starts **`RECOVERY_MS = 600`** (`TimingController`), in which nothing can be defended; a press while recovering starts it again, so mashing never defends. DODGE and PARRY react to the touch (`ACTION_MODE_BUTTON_PRESS`) and show the recovery as a dark face the light climbs back over (`DefenseGuard`).
- **Breather (2026-12-23):** after the enemy's turn (and as a fight begins) the "YOUR TURN" plate (`TurnPlate`, 1 s) glides over the skill area; the skills show, and can be pressed, only after it. No plate before an extra action. It is HUD only: the FSM is already in `PLAYER_DECISION`, so sims do not see it.
- **`PERFECT_PARRY` (`canParry == true`, `delta_ms <= 60ms`):**
  - `0` damage taken, **`+2 AP`**, `1.5x` Parry Break damage, strips **`1` Mechanic Shield layer**, and under **`POISON_MIASMA`** cleanses poison & heals **`5% Max HP`** (the mutator's `parry` trigger with `perfect: true`; parry Blessings heal / give AP through `parry` triggers too).
- **`PARRY` (`canParry == true`, `60ms < delta_ms <= hero.parryWindowMs + bonus`):**
  - `0` damage taken, **`+1 AP`**, standard Parry Break damage.
- **`DODGE` / `PERFECT_DODGE` (`canDodge == true`, `delta_ms <= hero.dodgeWindowMs`):**
  - `0` damage taken; `PERFECT_DODGE` (`<= 85ms`) grants **`+1 AP`**. Preserves `all_hits_parried` on `canParry == false` hits.
- **Unblockable Attacks (`canParry == false`):** Red outline (`#FF2A3B`); pressing Parry always fails and triggers lockout.

## 4. Core Combat & Mechanic Shield Formulas (`CombatFormula.gd`)
- **Defense Mitigation:** `mitigation = 100.0 / (100.0 + target_def * (1.0 - ignore_def_ratio))`
- **Mechanic Shield Mitigation:** While `enemy_shield_layers > 0`, incoming direct player attack damage is multiplied by `(1.0 - shieldDamageReduction)` (default `0.20`, i.e. **`80%` damage reduction**). Broken layers stay off until Phase 2 or wave end.
- **Final Damage:** `dmg = max(1, round(attacker_atk * skill_mult * mitigation * crit_mult * stunned_mult * shield_mult * blessing_dmg_mult))`

## 5. Data-Driven Skill Mechanics (`SkillEffects.gd`) & Skill Tree
Optional fields on a `skills.json` entry (all resolved by `SkillEffects`, never hardcoded in `BattleFSM`):
- `selfOnly` (no enemy damage; stance/buff skill), `anim` (pose to hold), `hpCostPct` (pay % of current HP on cast, never below 1 HP).
- `selfBuff {atkPct, parryWindowMs, reflectBurn, turns}`: stat buff counted down at each player turn start; `reflectBurn` applies a status to the enemy on every successful Parry while active.
- `scaleByLostHp` (adds `scale * lostHpRatio` to the damage multiplier), `executeThreshold` + `executeBonus` (bonus multiplier vs enemies at or below that HP ratio), `hits` (N-hit skill: multiplies damage and repeats `statusEffects` per hit), `selfStatus` (statuses applied to the player on cast).
- Equipped skills come from `SkillTreeManager.get_loadout(heroId)` (max `maxLoadout`) for heroes that have a tree; other heroes use `heroes.json` `skillIds`.
- **Skill levels (`SkillLevels.gd`, 2026-12-22):** `BattleFSM.submit_player_action` and `SkillDeck` read a skill through `SkillLevels.of(hero, skill)`, a copy grown to the hero's level: k = 1 + `effectPerLevel` x (level - 1), level 5 = x1.32. It grows the main effect only:
  the damage (with the Samurai's `mult` bonuses, `lostHpMult`, `stackMult`), else the heal, Ward or Shield; for the Samurai's own kinds the blast per Karma Fire, the Mark's bonus and Undying Flame Body's counter-blast (`blastK`, `markK`, `bodyK` in `KarmaCombat`), and Purgatory Guard's wider Parry (its fire shield is whole layers).
  Raise the Bulwark grows its Shield and its damage. AP, Break, turns and stacks never change; the basic attack, the counter and the ultimate have no level. `textNumbers` lists the numbers in a skill's own text that follow its level. Test: `tests/test_skill_levels.gd`.

### Self-only skills with a clip
A `selfOnly` skill that declares `windupAnim` / `windupMs` plays that clip in place (no dash). The PLAYER_ACTION timeline is extended by `windupMs - 600` ms (never below 0); skills with a clip that dash and strike are extended by the full `windupMs`.

### Parry and counter beat
A successful parry emits `defense_resolved`; `ClashFx` (a node in BattleScene) turns it into the beat (reference: Sekiro deflects): freeze frame, a dense burst of streak sparks, a soft glowing shock ring and a white-gold core at the contact, embers, vibration, camera shake and zoom punch, a short screen flash, slow-motion tail (all real-time, `Engine.time_scale` restored; the streaks keep flying through the freeze). `ClashVfx.gd` holds the procedural pieces. When every hit of the attack was parried the FSM enters PLAYER_COUNTERATTACK immediately but its timeline is shifted by `COUNTER_LEAD_MS` and `BattleHUD` delays the counter dash by the same amount (`ThemeHelper.play_counter_dash`), so the parry pose and beat are visible first. The counter impact (`player_action_impact` while the counter is active) gets its own freeze (0.22 s), shake, zoom, a brief flash, a burst thrown down and forward, a soft ground ellipse, dust and cracks, and the enemy is squashed by the blow; heroes without a rig `counter` clip keep the old diagonal slash. A hero with the rig clip performs it as: parry deflect -> katana held over the head (parry clip end = telegraph pose) -> coil -> one overhead chop with a smear along the blade's own path (`ClashVfx.sweep`). The FSM no longer emits `hit_stop_requested` / `camera_shake_requested` for parries and counters.

Parry timing detail: the hero's parry raise plays at full speed for `UnitActor.CLASH_LEAD_SEC` (0.085 s) before `ClashFx` starts the beat, so the frozen frame shows the blades crossed (sparks are placed on the katana, `RigView.blade_world(0.4)`). The enemy keeps its strike pose through the freeze and `ClashFx` calls its `play_clash_recoil()` when the freeze ends (BattleHUD no longer does).

### Hero mechanics
A hero may carry a mechanic that hooks into this FSM without growing it (`BattleFSM.karma`, `PlayerActionResolver`). The Hellfire Samurai's "Vô Vỏ Chi Kiếm" (stances, Nghiệp Hỏa, 12 skills, dynamic AP cost via `skill_cost`, an extra action that skips one enemy turn) is specified in `05_karma_stances.md`.
Aldric Veyr's "Bức Tường Nhật Thực" (`mechanic: "bastion"`, `BastionCombat` on `CombatMech.hero`; NL is the game's AP, max 9) puts Armor Break (+20% taken), Bleed (the shared BLEED status, 8% ATK a stack, max 5), Weak (-25% dealt) on the enemy and a Shield, Atk Up and a Counter on him, from each skill's `"bastion"` block (the keys are listed in `BastionCombat.gd`); his ultimate Phán Quyết Thành Lũy is the `executionId` (Bastion Verdict; every attack of his is motion `march` since 2026-12-22: his body follows the steps of the clip along the skill's `march` road, no gliding and no afterimage). Design: `art_src/hero_aldric/design_turns.md`.
Althea Cineris (`mechanic: "warden"`, `WardenCombat` on `CombatMech.hero`, chips and calls in `WardenHud`) fights from her place and never dashes. She gathers Moonwick (max 5; each held one makes her skills a little stronger, some skills spend them), puts Hexburn (up to 3, burns on the enemy's turn), Moonmark (set off by Rift Execution or Sovereign Crescent), Enfeeble (-15% dealt) and Fracture (+15% taken) on the enemy, and a Ward, Iron Veil (-15% taken), Astral Might (+20% attack) and a Spellmirror (answers 2 hits) on herself. The numbers are the hero's `mechanicConfig` in `heroes.json` and each skill's `"warden"` block. Her ultimate Sanctum of the Waning Moon is the `executionId`; `landedFx: "none"` on it means the skill draws its own ending. Design: `art_src/hero_althea/source/design.md`.

### Battle screen: pause, skip turn, no timing UI
- **Pause:** a button between the two cards (and Esc / the Android back request) opens a dialog and sets `get_tree().paused = true` (the FSM is delta-driven, so the whole fight freezes, mid enemy strike included). The dialog has RESUME, MUSIC and EFFECTS sliders (0..100, applied live, stored in `SaveManager.data.settings.musicVolume / sfxVolume`, saved when the dialog closes) and EXIT TO HOME, which asks first and then runs the same flow as the defeat screen's HOME (`BattleHUD._on_home_pressed`: the run ends, no rewards for this battle). `AudioManager` runs with `PROCESS_MODE_ALWAYS` so the music goes on and the sliders can be heard. The button hides while a modal (revive / victory / defeat) is up.
- **Skip turn:** `BattleFSM.skip_turn()` (only in `PLAYER_DECISION`): no action, no AP, emits `player_turn_skipped`, a pending Dấu Ấn bonus action is given up (`karma.extra_ready = false`), then `_enter_post_action_check()`. The HUD shows it as a SKIP TURN `[0 AP]` row at the end of the skill list, as wide as the skills.
- **No timing UI:** the strike meter and the enemy intent tag (`COMBO_2 (2x)`) are gone. DODGE / PARRY, the cues, the sweet-spot windows and Perfect Parry are unchanged. The FSM still emits `enemy_intent_updated`; nothing in the HUD listens to it.
- **Symmetry:** `HudLayout.apply` (called from `ResponsiveLayout`) lays the hero card and the enemy card out as equal mirrors about the vertical centre line with the pause button between them; the banner and the bottom panel are centred; the HUD keeps at most 1080 units of width on a wide viewport; left / right safe-area insets are ignored (portrait game). `tests/test_battle_hud.gd` checks eight viewports and three inset sets.
