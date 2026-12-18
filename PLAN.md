# EXECUTION PLAN: BLADE PULSE (GODOT 4 2D MVP)

## AGENT EXECUTION PROTOCOL (MANDATORY)
1. **Sequential Execution:** Execute tasks strictly in order (Phase 0 -> Phase 6). Do NOT skip phases or combine multiple tasks into one giant commit.
2. **Spec-First:** Before writing code for any task, read `SKILL.md` and the exact spec file listed in `Ref`.
3. **Strict Scope:** Only create or modify files listed in the active task. Keep every `.gd` script under 300 lines with strict static typing.
4. **Verify Before Check-off:** A task is only complete (`[x]`) when its **DoD (Definition of Done)** passes with zero Godot parser/runtime errors.
5. **Placeholder-First:** In Phases 0–4, use Godot `ColorRect` / `Polygon2D` / placeholder shapes and debug print/audio stubs so all gameplay loops work end-to-end before swapping in final AI assets in Phase 6.

---

## PHASE 0: PROJECT FOUNDATION & DATA LAYER
*Goal: Set up Godot 4 portrait project, directory layout, EventBus, and static JSON configs.*

- [x] **Task 0.1: Project Settings & Directory Scaffold**
  - **Ref:** `SKILL.md`
  - **Files:** `project.godot`, folder tree (`autoload/`, `data/`, `scenes/home/`, `scenes/battle/`, `scenes/ui/`, `assets/sprites/`, `assets/shaders/`, `assets/audio/`)
  - **Action:** Configure Portrait-only adaptive viewport (`1080x1920` design reference, `orientation=1`, stretch mode `canvas_items`, aspect `expand`). Create all required directories.
  - **DoD:** Project opens cleanly in Godot 4 across tall (9:20) and wide (3:4) portrait aspect ratios without letterboxing or clipped UI.

- [x] **Task 0.2: EventBus Autoload**
  - **Ref:** `docs/ai_specs/03_data_and_signals.md`
  - **Files:** `res://autoload/EventBus.gd`
  - **Action:** Implement all combat, timing, feedback, economy, and monetization signals exactly matching the spec contract. Register `EventBus` as Autoload.
  - **DoD:** `EventBus` loads globally with zero warnings.

- [x] **Task 0.3: Static JSON Data & DataManager**
  - **Ref:** `docs/ai_specs/03_data_and_signals.md`
  - **Files:** `res://data/heroes.json`, `skills.json`, `enemies.json`, `equipment.json`, `lootboxes.json`, `stages.json`, `res://autoload/DataManager.gd`
  - **Action:** Populate initial MVP sample data (1 free Hero + 2 locked Heroes, skills without QTE, 2 normal enemies + 1 Boss with Phase 2, 8 starter gear items, Standard & Golden chests, Chapter 1 stages 1–10). Build `DataManager.gd` to parse and index all JSONs by `id`. Register as Autoload.
  - **DoD:** `DataManager` parses all 6 JSONs on startup and returns valid dictionaries via `get_hero(id)`, `get_skill(id)`, `get_enemy(id)`, `get_equipment(id)`, `get_lootbox(id)`, `get_stage(ch, st)`.

---

## PHASE 1: OFFLINE SAVE, ANTI-CHEAT & ECONOMY LOGIC
*Goal: Implement encrypted persistence, anti-time-cheat, AFK, Daily Login, Gear Upgrade/Merge, and Lootbox Pity.*

- [x] **Task 1.1: Encrypted SaveManager & Anti-Time-Cheat**
  - **Ref:** `docs/ai_specs/02_economy_monetization.md`, `docs/ai_specs/03_data_and_signals.md`
  - **Files:** `res://autoload/SaveManager.gd`
  - **Action:** Implement default save creation, AES-encrypted read/write (`FileAccess.open_encrypted_with_pass`) to `user://save_data.dat`, SHA-256 checksum verification, and `maxTimestampEverSeen` rollback detection. Register as Autoload.
  - **DoD:** Save/load round-trip preserves all keys; modifying system clock backwards returns `0` AFK elapsed time and blocks Daily Login advance.

- [x] **Task 1.2: Retention Systems (AFK Rewards, Daily Login, Ad Milestones)**
  - **Ref:** `docs/ai_specs/02_economy_monetization.md`
  - **Files:** `res://autoload/SaveManager.gd` (or helper `res://autoload/RetentionSystem.gd`)
  - **Action:** Implement AFK output scaling by `highestChapter`/`highestStage` (capped at 43200s + Fast Forward 2h x3/day), 7-day repeating Daily Login claim, and daily/weekly Ad Milestone tracking.
  - **DoD:** Unit test script confirms AFK cap at 12h, Daily Login cycles day 7 -> day 1, and `EventBus.currencies_updated` emits on every claim.

- [x] **Task 1.3: Equipment Upgrade/Merge & Lootbox Pity Logic**
  - **Ref:** `docs/ai_specs/02_economy_monetization.md`, `docs/ai_specs/03_data_and_signals.md`
  - **Files:** `res://autoload/InventoryManager.gd` (or module inside `SaveManager`)
  - **Action:** Implement equip/unequip across 4 slots (`WEAPON`, `ARMOR`, `RING`, `TALISMAN`), level-up stat scaling, 3-to-1 Merge (`COMMON -> RARE -> EPIC`), and Lootbox rolling with Golden Chest hard pity at 10 pulls.
  - **DoD:** Opening 10 Golden Chests guarantees at least 1 `EPIC` and resets `pityCounters["box_golden"]` to `0`; merging 3 identical items produces 1 higher-rarity item with a new `instanceId`.

---

## PHASE 2: COMBAT ENGINE (LOGIC-ONLY CORE)
*Goal: Build the deliberate Turn-Based + Real-Time Parry/Dodge combat engine decoupled from UI (no QTE).*

- [x] **Task 2.1: Combat Formulas & Stat Aggregator**
  - **Ref:** `docs/ai_specs/01_combat_fsm_spec.md`
  - **Files:** `res://scenes/battle/CombatFormula.gd`
  - **Action:** Implement final hero stat calculation (Base + Equipped Gear + Passives like `PARRY_WINDOW_BONUS_MS`), Defense mitigation, Crit multipliers, Stunned `+30%` damage bonus, and Break Gauge accumulation.
  - **DoD:** Pure static functions return accurate deterministic values when tested with fixed crit inputs.

- [x] **Task 2.2: Real-Time Timing Controller (Parry, Dodge, Anti-Spam)**
  - **Ref:** `docs/ai_specs/01_combat_fsm_spec.md`
  - **Files:** `res://scenes/battle/TimingController.gd`
  - **Action:** Implement millisecond-accurate timing evaluation for `PARRY` (deliberate ±120ms + gear bonus), `DODGE` (deliberate ±200ms, Perfect Dodge ≤85ms), Unblockable red attacks (`canParry == false`), and `280ms` Input Lockout on missed/early taps.
  - **DoD:** Simulating taps at `impactTimeMs ± 80ms` triggers `PARRY`; spamming taps early triggers 280ms lockout and fails the hit; pressing Parry on `canParry == false` always fails.

- [x] **Task 2.3: Battle Finite State Machine (`BattleFSM.gd`)**
  - **Ref:** `docs/ai_specs/01_combat_fsm_spec.md`, `docs/ai_specs/03_data_and_signals.md`
  - **Files:** `res://scenes/battle/BattleFSM.gd`
  - **Action:** Implement all 10 states (`BATTLE_INIT` through `BATTLE_DEFEAT`), multi-hit enemy combos, automatic `PLAYER_COUNTERATTACK` when `all_hits_parried == true`, multi-wave stage transitions, Boss Phase 2 switch at `phase2ThresholdHpRatio`, and `REVIVE_PROMPT` hook.
  - **DoD:** A full 2-wave + Boss battle runs from `BATTLE_INIT` to `BATTLE_VICTORY` / `BATTLE_DEFEAT` emitting all required `EventBus` signals with zero direct UI node references.

---

## PHASE 3: BATTLE SCENE, VISUALS & GAME FEEL (JUICE)
*Goal: Make the 1v1 combat playable, readable, and satisfying on any portrait mobile screen ratio.*

- [x] **Task 3.1: Key-Pose Actor & Procedural Animation Controller**
  - **Ref:** `docs/ai_specs/04_ai_asset_and_juice.md`
  - **Files:** `res://scenes/battle/UnitActor.gd`, `res://scenes/battle/UnitActor.tscn`
  - **Action:** Build reusable 2D Pixel Art actor (`TEXTURE_FILTER_NEAREST`) supporting 6 distinct static poses (`idle`, `telegraph`, `strike`, `parry_dodge`, `hurt`, `defeated`), idle breathing Tween, deliberate attack dash Tween (`0.20s` out / `0.28s` back), and recoil feedback.
  - **DoD:** Hero and Enemy visibly dash, swap poses, and return cleanly on attack/defense events.

- [x] **Task 3.2: Shaders, Particles, Hit-Stop & Camera Shake**
  - **Ref:** `docs/ai_specs/04_ai_asset_and_juice.md`
  - **Files:** `res://assets/shaders/hit_flash.gdshader`, `res://assets/shaders/telegraph_glow.gdshader`, `res://scenes/battle/BattleJuiceController.gd`
  - **Action:** Write white hit-flash shader, white/gold vs red telegraph outline shader, `GPUParticles2D` parry sparks, `Engine.time_scale = 0.05` hit-stop (`0.06s` real-time timer), and `Camera2D` shake listener connected to `EventBus`.
  - **DoD:** Perfect Parry triggers gold sparks + hit-stop + camera shake; unblockable attacks glow bright red.

- [x] **Task 3.3: Battle Scene & Portrait Combat HUD**
  - **Ref:** `docs/ai_specs/01_combat_fsm_spec.md`, `docs/ai_specs/03_data_and_signals.md`
  - **Files:** `res://scenes/battle/BattleScene.tscn`, `res://scenes/battle/BattleHUD.gd`, `res://scenes/ui/FloatingText.tscn`
  - **Action:** Assemble responsive arena (top 55% screen via anchors/viewport ratio) and thumb-friendly controls (bottom 45%): HP/Break/AP bars, Enemy Intent icon, Skill buttons (Player turn), large `DODGE` (left) & `PARRY` (right) buttons (Enemy turn), Floating damage/PARRY/DODGE text, and Victory/Defeat/Revive modals (no QTE), respecting device safe-area insets.
  - **DoD:** Complete playable combat loop in Godot Editor using mouse/touch; UI toggles smoothly between Player Decision and Enemy Defense states.

---

## PHASE 4: HOME HUB & META-PROGRESSION SCREENS
*Goal: Build the central Portrait Home screen and all 5 Bottom Navigation tabs.*

- [x] **Task 4.1: Home Hub & 5-Tab Navigation Shell**
  - **Ref:** `docs/ai_specs/02_economy_monetization.md`
  - **Files:** `res://scenes/home/MainHome.tscn`, `res://scenes/home/MainHome.gd`
  - **Action:** Build Top Bar (Gold, Gems, Keys, Settings), Left Column (Daily Login with red dot, Quests, Free Ads), Right Column (IAP Packs, AFK Chest), Center Stage (Active Hero preview, Chapter/Stage selector, `PLAY` button), and 5-tab Bottom Nav (`Shop`, `Hero & Gear`, `Home`, `Modes`, `Talents`).
  - **DoD:** Clicking `PLAY` launches `BattleScene.tscn` with selected Hero & Stage; returning from battle updates currencies and stage progress.

- [x] **Task 4.2: Retention Popups (Daily Login, AFK Chest, Quests, Free Ads)**
  - **Ref:** `docs/ai_specs/02_economy_monetization.md`
  - **Files:** `res://scenes/home/DailyLoginPopup.tscn`, `AFKChestPopup.tscn`, `QuestsPopup.tscn`, `AdRewardsPopup.tscn`
  - **Action:** Wire all popups to `SaveManager` and `MonetizationManager` (including x2 Daily Login Ad, AFK Fast Forward Ad, and weekly Ad Milestone bar).
  - **DoD:** All rewards credit accurately, persist after game restart, and respect daily limits.

- [x] **Task 4.3: Hero & Gear Screen + Shop & Lootbox Screen**
  - **Ref:** `docs/ai_specs/02_economy_monetization.md`
  - **Files:** `res://scenes/home/HeroGearTab.tscn`, `res://scenes/home/ShopLootboxTab.tscn`, `res://scenes/ui/ItemSlot.tscn`
  - **Action:** Implement Hero switching/unlocking (plus Free Trial Ad button), 4-slot Equipment view with Upgrade & 3-to-1 Merge UI, and Lootbox opening screen showing Golden Chest pity counter (`X / 10`).
  - **DoD:** Equipping/upgrading/merging gear immediately reflects in Hero stats inside `BattleScene`.

---

## PHASE 5: MONETIZATION & OFFLINE GUARDRAILS
*Goal: Wire Hybrid-Casual Ads & IAP with Editor Mock Mode and strict offline safety.*

- [x] **Task 5.1: MonetizationManager (Mock Mode + Android Plugin Interface)**
  - **Ref:** `SKILL.md`, `docs/ai_specs/02_economy_monetization.md`
  - **Files:** `res://autoload/MonetizationManager.gd`
  - **Action:** Implement wrapper for Rewarded Ads, Interstitial Ads, and IAP (`no_ads`, `vip_skip_ads`, `starter_pack_v1`, `hero_unlock_*`, `chapter_pass_ch1`, `restore_purchases()`). On PC/Editor (`!OS.has_feature("mobile")`), auto-simulate 1s Rewarded Ad and instant IAP success. Enforce `hasVipSkipAds` bypass and Interstitial guardrails (blocked stages 1–5, blocked after Boss defeat, 180s cooldown).
  - **DoD:** All Ad placements (Revive, x2 Loot, AFK Fast Forward, Daily x2, Free Trial, Ad Chest) and IAP packs work end-to-end in Mock Mode; offline toggle cleanly disables Ad buttons without blocking gameplay.

---

## PHASE 6: CONTENT EXPANSION, AI ASSET SWAP & ANDROID RELEASE
*Goal: Complete MVP content, integrate 100% AI assets, and prepare Android AAB build.*

- [x] **Task 6.1: Full MVP Content Population**
  - **Ref:** `docs/ai_specs/03_data_and_signals.md`
  - **Files:** `res://data/*.json`
  - **Action:** Expand JSONs to full MVP scope: 3 distinct Heroes (Ronin, Kunoichi, Vanguard), Chapter 1 (10 Stages, 5 normal enemies, Stage 5 & Stage 10 2-phase Bosses), 16 Equipment templates across 3 rarities, and Daily Quests.
  - **DoD:** All 10 stages and 3 heroes load without missing IDs or JSON errors.

- [x] **Task 6.2: Swap AI Sprites, BGM & Timing SFX**
  - **Ref:** `docs/ai_specs/04_ai_asset_and_juice.md`
  - **Files:** `res://assets/sprites/`, `res://assets/audio/`, `res://autoload/AudioManager.gd`
  - **Action:** Replace placeholder shapes with 6-pose transparent Dark Fantasy Pixel Art PNGs per unit (with crisp distinct `idle`, `telegraph`, `strike`, `parry_dodge`, `hurt`, `defeated` silhouettes). Hook up the 5 mandatory timing SFX (`sfx_cue_parryable`, `sfx_cue_unblockable`, `sfx_parry_clang`, `sfx_dodge_whoosh`, `sfx_guard_break`) and looping BGM.
  - **DoD:** Parry/Dodge audio cues align precisely with `telegraphCueMs` and `impactTimeMs`.

- [x] **Task 6.3: Android Export, AdMob/Billing Plugins & Offline QA**
  - **Ref:** `SKILL.md`, `docs/ai_specs/02_economy_monetization.md`
  - **Files:** `export_presets.cfg`, Android Build Template
  - **Action:** Connect Poing Studios AdMob & Godot Google Play Billing plugins to `MonetizationManager.gd`, test Airplane Mode launch/combat/save, test clock-rollback anti-cheat, and export signed `.aab`.
  - **DoD:** Signed `.aab` installs on Android, runs smoothly at 60 FPS offline, and passes all monetization test IDs when online.

---

## PHASE 7: ROGUELITE MINI-EXPEDITION, 1v1 CHALLENGE MECHANICS & PUSH-YOUR-LUCK
*Goal: Transform single-battle stages into 5–7 node roguelite mini-expeditions with persistent HP/AP, Sekiro-inspired 1v1 enemy mechanics, Greed Dungeon, and 5 natural Rewarded Ad placements.*

- [x] **Task 7.1: Expedition Data, Stage Mutators & Enemy Challenge Configs**
  - **Ref:** `docs/ai_specs/01_combat_fsm_spec.md`, `docs/ai_specs/03_data_and_signals.md`
  - **Files:** `res://data/expedition.json`, `res://data/stages.json`, `res://data/enemies.json`, `res://autoload/DataManager.gd`
  - **Action:** Define Blessings (`COMMON`/`RARE`/`EPIC`), Random Events (`CAMPFIRE`, `CURSED_ALTAR`, `MERCHANT`), and Blood Contracts in `expedition.json`. Upgrade stages across Chapters 1–3 with 5–7 expedition `nodes[]` and `mutator` (`NONE`, `POISON_MIASMA`, `BLIND_FOG`). Upgrade enemies with Mixed Combos, Delayed Feints (`feintOffsetMs`), and 3-layer Mechanic Shields (`shieldLayers`, `shieldDamageReduction`).
  - **DoD:** `validate_data.py` passes with 0 errors and `DataManager` indexes all expedition definitions.

- [x] **Task 7.2: 1v1 Challenge Combat Upgrades & `ExpeditionManager`**
  - **Ref:** `docs/ai_specs/01_combat_fsm_spec.md`, `docs/ai_specs/02_economy_monetization.md`
  - **Files:** `res://autoload/ExpeditionManager.gd`, `res://scenes/battle/TimingController.gd`, `res://scenes/battle/BattleFSM.gd`, `res://scenes/battle/CombatFormula.gd`, `res://autoload/EventBus.gd`
  - **Action:** Set `INPUT_LOCKOUT_MS = 250`, add `PERFECT_PARRY` (`<= 60ms`, `+2 AP`, strips 1 Mechanic Shield layer & cleanses/heals 5% HP under `POISON_MIASMA`), preserve `all_hits_parried` when dodging unblockable (`canParry == false`) hits in Mixed Combos, emit Delayed Feint cues (`feintOffsetMs`), and track multi-node HP/AP, Blessings, Blood Contracts, and Greed Dungeon loot pot in `ExpeditionManager.gd`.
  - **DoD:** All scripts remain `< 300` lines with strict static typing; headless tests verify Mixed Combo Counterattack, Feint lockout, Shield break, Mutators, and persistent Expedition state.

- [x] **Task 7.3: Expedition Overlay UI, Greed Dungeon & 5 Natural Ad Placements**
  - **Ref:** `docs/ai_specs/02_economy_monetization.md`
  - **Files:** `res://scenes/battle/ExpeditionOverlay.gd`, `res://scenes/battle/BattleHUD.gd`, `res://scenes/battle/BattleJuiceController.gd`, `res://scenes/home/MainHome.gd`, `res://scenes/home/HeroGearTab.gd`, `res://autoload/SaveManager.gd`
  - **Action:** Build node progress bar, Blessing picker (`blessing_reroll` & Elite `blessing_take_two` Ads), Campfire/Altar/Merchant modal (`campfire_overcharge` Ad: `100% HP + 5 AP`), optional Blood Contract modal, Second Wind `60% HP` revive (`expedition_second_wind`), Boss `x2` + bonus chest roll (`boss_double_loot`), Greed Dungeon Retreat/Continue/Insurance Ad (`greed_insurance`), and `HeroGearTab` Upgrade Relief Pack Ad (`upgrade_relief_pack`, max 3/day).
  - **DoD:** Full 5–7 node Expedition and Greed Dungeon loops run end-to-end in Godot 4.7+ with zero parser/runtime errors.

---

## PHASE 8: HERO SKILL TREES (HELLFIRE SAMURAI FIRST)
*Goal: Farm-to-unlock skill tree per hero with a 6-skill loadout, starting with Hellfire Samurai.*

- [x] **Task 8.1: Skill Tree Data, Hell Ember & Unlock Logic**
  - **Files:** `data/skill_tree.json`, `data/skills.json`, `autoload/SkillTreeManager.gd`, `autoload/DataManager.gd`, `autoload/SaveManager.gd`, `scenes/battle/CombatFormula.gd`, `autoload/ExpeditionManager.gd`
  - **Action:** 8 Samurai skills across Hellfire / Grudge / Blade Way branches, unlocked with Hell Ember + Gold, 6-skill loadout, Ember drops from stage clears, Bosses and Elite nodes.
  - **DoD:** `validate_data.py` passes; headless tests confirm requirement chains, spending, loadout cap and drops.

- [x] **Task 8.2: Skill Mechanics & Skill Tree UI**
  - **Files:** `scenes/battle/SkillEffects.gd`, `scenes/battle/BattleFSM.gd`, `scenes/battle/BattleHUD.gd`, `scenes/battle/BattleThemeHelper.gd`, `scenes/home/SkillTreePopup.gd`, `scenes/home/HeroGearTab.gd`
  - **Action:** HP-cost/buff/lost-HP/execute/multi-hit/self-burn mechanics, `SKILL TREE` popup from Hero & Gear, battle HUD fits 6 skills.
  - **DoD:** Headless FSM test and in-engine screenshots verified.

- [x] **Task 8.3: Skill Balance Pass & Per-Skill VFX**
  - **Files:** `data/skills.json`, `data/skill_tree.json`, `scenes/battle/SkillVfx.gd`, `scenes/battle/VfxKit.gd`, `scenes/battle/BattleJuiceController.gd`, `scenes/battle/BattleFSM.gd`
  - **Action:** Rebalance multipliers, buffs and unlock costs (see Spec 02), add a distinct procedural VFX for each of the 7 new/updated Samurai skills.
  - **DoD:** Headless tests pass (51 checks), in-engine frame captures confirm every VFX renders.

- [x] **Task 8.4: Skill Windup Animation (Cinder Brand pilot, code-drawn)**
  - **Files:** `art_src/hero_hellfire_samurai/skill_brand/build_frames.py`, `assets/sprites/units/hero_hellfire_samurai/skill_brand-atlas.png` + `.tres`, `data/skills.json`, `scenes/battle/SkillEffects.gd`, `BattleFSM.gd`, `BattleHUD.gd`, `BattleThemeHelper.gd`, `SkillVfx.gd`
  - **Action:** 12-frame ignite-the-katana clip played before the dash (`windupAnim` / `windupMs`), synced sparks; remaining 6 skills reuse the same pipeline.
  - **DoD:** Headless timing test (impact delayed by the windup, basic attack unchanged) and in-engine frame sequence verified.

- [x] **Task 9.1: Home Screen UI Rebuild (pixel icons)**
  - **Files:** `assets/sprites/ui/*`, `scenes/ui/UiKit.gd`, `HomeIconButton.gd`, `CurrencyChip.gd`, `scenes/home/HomeTopBar.gd`, `HomeStageView.gd`, `HomeBottomNav.gd`, `MainHome.tscn`, `MainHome.gd`
  - **Action:** New top bar chips, icon side columns, runed hero podium, name plate + Skills shortcut, stage banner with Boss/Poison/Fog tags, PLAY button and icon bottom nav, all with pixel-art-mcp icons and frames.
  - **DoD:** Headless interaction test (20 checks) passes; frame captures at 9:16, 9:20 and 3:4 reviewed; other tabs unaffected.

- [x] **Task 9.2: Hub Tabs & Popups UI Rebuild**
  - **Files:** `scenes/ui/UiKit.gd` (theme), `InfoCard.gd`, `TabHeader.gd`, `ItemSlot.gd`, `scenes/home/HeroShowcase.gd`, `HeroGearTab.gd`, `ShopLootboxTab.gd`, `ModesTab.gd`, `TalentsTab.gd`, popups, `MainHome.tscn/gd`, `assets/sprites/ui/home_icons.png`
  - **Action:** Pixel theme for all tabs/popups, 11 more pixel-art-mcp icons, rebuilt Shop / Hero & Gear / Modes / Talents and the Daily, Quests, Ads and AFK popups.
  - **DoD:** Headless interaction test (28 checks) passes; frame captures of every tab and popup reviewed.

- [x] **Task 9.3: Pilot - 3D to pixel pipeline (Dead Cells style), not integrated**
  - **Files:** `tools/pixel3d/*`, `art_src/hero_hellfire_samurai/skill_brand_3d/*`
  - **Result:** technique works in Godot (rig + IK + key-pose interpolation + low-res render + palette/outline post); the procedural block samurai is not good enough to replace the 2D art. Decision pending: invest in a real 3D model, use 3D only for weapon/FX, or keep the 2D pipeline.

- [x] **Task 9.4: 3D weapons & FX on 2D bodies (hybrid), Cinder Brand**
  - **Files:** `tools/pixel3d/WeaponRig.gd`, `render_weapon.gd`, `blade_heat.gdshader`, `art_src/hero_hellfire_samurai/skill_brand_hybrid/*`, `assets/sprites/units/hero_hellfire_samurai/skill_brand-atlas.png`
  - **Action:** 3D katana/flames/sparks/trail layer mapped 1:1 onto the sprite canvas and composited over 2D bodies; replaces the hand-coded blade and fire in the windup clip.
  - **DoD:** Frame-by-frame comparison with the previous clip, in-game capture of the full skill sequence.

- [x] **Task 9.5: Grudge Slash windup (hybrid, blood ramp)**
  - **Files:** `art_src/hero_hellfire_samurai/skill_grudge_hybrid/*`, `tools/pixel3d/WeaponRig.gd` (ramps, rage aura), `skill_grudge-atlas.png` + `.tres`, `data/skills.json`, `scenes/battle/SkillVfx.gd`
  - **Action:** 12-frame kneel-and-rise clip with a crimson 3D blade, aura and arc; windup timing 1067 ms.
  - **DoD:** In-game capture of the full skill; impact delayed until the windup ends (checked: no damage at 1000 ms, damage after).

- [x] **Task 9.6: Blood Oath clip (self-buff, drip + seal)**
  - **Files:** `art_src/hero_hellfire_samurai/skill_oath_hybrid/*`, `tools/pixel3d/WeaponRig.gd` (drip, ring), `render_weapon.gd`, `skill_oath-atlas.png` + `.tres`, `data/skills.json`, `SkillEffects.timeline_extra_ms`, `BattleThemeHelper.play_self_cast`
  - **Action:** 12-frame oath ritual (raise, blood drip, seal, blazing crimson blade); self-only skills now play their clip instead of a held pose, and the HP-cost hurt tween no longer cuts it.
  - **DoD:** Regression script 67/67 (clip present, 12 frames, ticks match windupMs, buff and HP cost applied, clip still playing at 700 ms, action ends in ~1.46 s); in-game capture reviewed.

- [x] **Task 9.7: Burning Ward clip (flame cage, two-pass layering)**
  - **Files:** `art_src/hero_hellfire_samurai/skill_ward_hybrid/*`, `tools/pixel3d/WardRig.gd`, `render_weapon.gd` (back/front passes), `skill_ward-atlas.png` + `.tres`, `data/skills.json`, `SkillVfx.gd`, `UnitActor.return_to_home(reset_pose)`
  - **Action:** 12-frame guard ritual with a voxel flame cage around the hero (back half behind the body, front half over it); self-cast clips are no longer cut by a pending return-home or hurt tween.
  - **DoD:** Regression script 89/89 (all clips 12 frames and matching windupMs; clip still playing at 700 ms even when the hero is mid-return); in-game capture reviewed.

- [x] **Task 10.1: Cut-out rig for Hellfire Samurai (60 fps base animations)**
  - **Files:** `art_src/hero_hellfire_samurai/rig/*`, `assets/sprites/units/hero_hellfire_samurai/rig/*`, `scenes/battle/CutoutRig.gd`, `RigView.gd`, `UnitAssets.gd`, `UnitActor.gd`, `tools/rig/preview_rig.gd`
  - **Action:** body split into 7 parts and animated by keyframes at the display rate for idle, telegraph, strike, parry/dodge and hurt; skill clips and `defeated` still use the SpriteFrames until they are re-authored on the rig.
  - **DoD:** Regression script 104/104 (rig attached, animations present, keyframe values at sample times, rig/SpriteFrames hand-over, shared material, afterimage snapshot); in-game captures reviewed; the rig image changes on every rendered frame (100/s here) versus 3.7 updates/s for the old idle.
  - **Next:** port `defeated` and the four skill clips to the rig (blade heat/flames as engine-side FX), then repeat for other heroes.

- [x] **Task 10.2: Skill clips on the rig (Brand, Grudge, Oath, Ward) + engine-side FX**
  - **Files:** `scenes/battle/RigFx.gd`, `CutoutRig.gd` (fx tracks, blend), `assets/shaders/rig_blade.gdshader`, `art_src/hero_hellfire_samurai/rig/rig_skills.py`, `tools/rig/preview_play.gd`, `SkillVfx.windup_fx` (procedural rings removed)
  - **Action:** the four windup clips are keyframed on the rig and the katana heat, flames, sparks, aura, blood drip, seal, flame cage and trail run as engine FX bound to the rig; no baked frames, 60 fps.
  - **DoD:** Regression script 118/118 (clips present, durations equal `windupMs`, fx state at sampled times, rig/SpriteFrames hand-over, idle has no blade shader); in-game captures of all four skills reviewed.
  - **Next:** `defeated` and `skill_eruption` on the rig; keep the crimson blade through telegraph/strike while a crimson skill's buff is active.

- [x] **Task 10.3: Eruption and defeated on the rig**
  - **Files:** `art_src/hero_hellfire_samurai/rig/rig_skills.py` (`skill_eruption`, `defeated`), `scenes/battle/RigFx.gd` (trail width, flame boost)
  - **Action:** Hellfire Eruption is a huge overhead slash with a fat flame trail and deep lunge (the hit lands at t=0 of the clip, like `strike`); defeated recoils, sinks onto one knee with the katana on the ground and the blade cools to steel. Every Hellfire Samurai animation is now rig-driven; the SpriteFrames are fallback only.
  - **DoD:** Regression script 125/125 (both clips on the rig, durations, trail width, blade hot at the start and cold at the end of `defeated`, kneeling pose); in-game captures of both reviewed.
  - **Next:** same treatment for the other heroes and enemies (needs a part cut per sprite); keep the crimson blade through telegraph/strike while a crimson skill's buff is active.

- [x] **Task 10.4: Rig quality pass (joints, IK poses, buff look)**
  - **Files:** `art_src/hero_hellfire_samurai/rig/{build_rig,rig_pose,rig_skills,rig_anims}.py`, `scenes/battle/{CutoutRig,RigFx,BuffLook,UnitActor}.gd`, `BattleScene.tscn`, `data/skills.json` (`buffLook`)
  - **Action:** 7 -> 15 parts (elbows, knees, feet, shoulder plates on the torso); every combat and skill clip re-authored as IK poses (feet stay planted, knees and elbows bend); the blade keeps its crimson / ember look while Blood Oath or Burning Ward is active and through the telegraph and strike of Grudge Slash.
  - **DoD:** Regression script 133/133; the new rig reproduces the original rest cell (441 differing px of 262144); in-game captures of lunge, crouch, kneel, Oath and Ward buffs reviewed.
  - **Next:** the same cut + IK pipeline for the other heroes and enemies.

- [x] **Task 10.5: Fix BattleJuiceController node_paths**
  - **Files:** `scenes/battle/BattleScene.tscn`
  - **Action:** `BattleJuiceController` assigned `camera`, `hero_actor` and `enemy_actor` as bare `NodePath(...)` without `node_paths=PackedStringArray(...)` in the node header, so all three stayed null: no hit-flash / rim / telegraph-outline materials, no camera shake, juice positions fell back to the arena metrics. The header now lists them.
  - **DoD:** Regression script 140/140 (juice wired, materials on hero rig and enemy, outline toggles, camera shake moves the camera); a flow run of 3 rounds, a win, a loss and a second hero (Ronin) printed no script errors; captures show the enemy telegraph outline and the strike flash.

- [x] **Task 11.1: Parry and counter feel (reference: Ghost of Tsushima perfect parry)**
  - **Files:** `scenes/battle/ClashFx.gd` (new, wired in `BattleScene.tscn` with `node_paths`), `BattleFSM.gd` (`COUNTER_LEAD_MS`), `BattleHUD.gd`, `BattleThemeHelper.play_counter_dash`, `BattleJuiceController.gd`, `UnitActor.gd`, `RigFx.gd` / `CutoutRig.gd`, rig clips `parry` and `counter` in `rig_skills.py`, `telegraph_glow.gdshader` (rim tint 0.2)
  - **Action:** a parry now has a real beat: freeze frame (time scale 0.02 for 0.15 s perfect / 0.09 s plain), the clash point bursts (cyan ring, spark spokes, screen flash, units flash white and vibrate), camera shake and a zoom punch toward the clash, then a slow-motion tail. The FSM delays the counter by `COUNTER_LEAD_MS` (300 ms) so the beat is seen (before, the counter fired in the same frame and replaced the parry pose). The counter is one decisive slash (rig `counter` clip, wide flame trail, deep lunge) with its own freeze (0.20 s), shake 36, zoom 1.13, flash, a lens-shaped slash streak across the enemy, a shove on the enemy and a slow-mo tail. Other heroes keep their parry/strike poses.
  - **DoD:** a scripted two-hit perfect parry and an early (plain) parry: time scale dips to 0.02, camera zoom 1.09 / 1.13, flash fires, hero plays parry then counter, the counter lands 0.7-0.83 s after the last tap, time scale and camera are restored; Ronin (no rig) runs the same flow; regression 140/140; flow run (3 rounds, win, loss) without script errors.

- [x] **Task 11.2: Parry consistency (katana, contact and motion)**
  - **Files:** `art_src/hero_hellfire_samurai/rig/rig_skills.py` (`parry`), `rig_pose.anim(blend=)`, `CutoutRig.play` (per-clip `blend`, `blade_point`), `RigView.blade_world`, `ClashFx.gd`, `UnitActor.gd` (`CLASH_LEAD_SEC`), `BattleHUD.gd`
  - **Bug:** the freeze frame started at the tap, when the parry clip had run 0.01 s, so the katana still stood at its rest angle (-38 deg) while the sparks and ring fired at a fixed point; the raise only happened later, in slow motion. The enemy also switched to its hurt pose 50 ms before the freeze.
  - **Fix:** the clip hard-cuts in (blend 0); the motion is a fast raise high to the enemy's side (t=0.045), then one hard stroke down and outward that crosses the enemy's weapon at its own height (contact t=0.085, where the frame freezes), then a carry-through in slow motion that shoves the weapon aside. ClashFx waits `CLASH_LEAD_SEC` (0.085 s, real time) before the beat, puts the sparks / ring / spokes on the katana (`blade_world(0.4)`), only the enemy whitens, and the enemy keeps its strike pose through the freeze and is thrown back after it. The hero steps 26 px into the clash.
  - **Follow-up fix (blade snapped off the hand):** the blade was a child of the forearm, pivoting alone about the wrist, while the fist kept the forearm's angle; any swing beyond ~40 deg from the rest angle (the parry at 0.085-0.34 s: +8 to +34 deg against -38.5) pulled the blade root 15-20 px off the fist. A new `hand_front` part (fist + hilt) now carries the katana rigidly (`blade` is its child, same wrist pivot); the hand overlaps the forearm and the blade reaches into the hand so no seam shows. Applies to every clip. Rig is 16 parts; `rig_pose` `bw`/`blade` set the hand rotation; idle's blade sway moved to `hand_front`.
  - **DoD:** at the frozen frame the clip is at 0.09 s, the katana is at +11 deg (stroke end), the contact sits on the katana (0.01 px) and the enemy is still in its strike pose; parry test 15/15 (Ronin 10/10), regression 143/143, flow run clean.

- [x] **Task 11.3: Parry like Sekiro, overhead counter chop (demo approved first)**
  - **Files:** `art_src/hero_hellfire_samurai/rig/rig_skills.py` (`parry`, `counter`), `rig_pose.py` (`UNREACHABLE` leg-reach warnings), `build_rig.py`, `tools/rig/sample_sweep.gd` (new), `scenes/battle/ClashVfx.gd` (new), `ClashFx.gd`, `UnitActor.gd` (`adopt_action_tween`), `BattleThemeHelper.gd` (`_rig_counter`, `COUNTER_CHOP_SEC`, `COUNTER_REACH`), `BattleHUD.gd`, `RigView.rig_world`
  - **Reference:** TikTok @okami804 (Sekiro "Perfect Parry"): upright block, dense white-gold spark burst, soft orange shock ring, streaks and embers, enemy staggers. Demo (GIF + key frames) in `art_src/hero_hellfire_samurai/rig/demo/` was built in a project copy and approved before porting.
  - **Parry:** the katana scoops up into an upright block at chest height (freeze frame = contact), carries on and ends held over the head, burning. ClashFx: streak sparks that keep flying through the hit-stop, glowing core, soft halo ring (+ thin cyan ring on a perfect parry), embers, shorter flash, lingering sparks as the enemy's weapon is knocked aside.
  - **Counter:** hold, coil (arched back), then one overhead chop through ~200 deg in ~70 ms with a lunge; smear along the blade's own baked path; impact: 0.22 s freeze, burst thrown down/forward, soft ground ellipse, dust, cracks, enemy squashed; zoom centred between the two fighters. The old counter looked fake because only the blade rotated; the body (legs, hips, spine, root lunge) now takes part. Legs: rear leg straight with heel up, front knee bent ~75 deg (the old pose asked a foot to reach 31 px past its leg, so it floated).
  - **DoD:** parry test 21/21 (upright block at contact, katana over the head after the deflect, sparks/halo present, smear present, counter freeze, enemy squash, front knee > 35 deg / back leg < 20 deg), Ronin (no rig) 10/10, regression 145/145, flow run clean, validator 0 errors; no counter pose out of leg reach.

- [x] **Task 12.1: Per-hero / per-skill sounds; samurai basic attack sound**
  - **Files:** `data/audio.json` (new), `autoload/SfxBank.gd` (new), `AudioManager.gd` (`play_key`, `_preload_custom`, volume / pitch), `DataManager.gd` (`get_audio_map`, `get_skill_id_by_name`), `tools/audio/to_wav.sh` (new), `assets/audio/sfx/heroes/hero_hellfire_samurai/basic_attack.wav`, `art_src/audio_src/hero_hellfire_samurai/basic_attack.m4a` (source), `validate_data.py`
  - **Action:** every hero / skill event (`start`, `impact`, `impactCrit`; hero `counter`, `parry`, `perfectParry`, `dodge`, `hurt`) resolves skill -> hero -> default through data, `"none"` silences. The supplied `normar_attach.m4a` (Godot cannot import m4a) was converted to WAV (44.1 kHz stereo 16-bit, 0.88 s) and set as the Hellfire Samurai basic attack (`sk_hellfire_basic`): it starts with the action, the generic hit on impact is silenced, a crit still adds the heavy hit.
  - **DoD:** audio test 26/26 (resolution order, silence, lists, samurai basic sound at the start with no generic hit on impact, crit adds the heavy hit, other heroes and skills unchanged, mute, delay, volume); in a real battle the sound is at 0.328 s when the impact fires at 0.330 s (its loudest part is at 0.353 s); validator passes and rejects a bad file / key / id / event.

- [x] **Task 12.2: No circular effects**
  - **Files:** `VfxKit.gd` (`ring` / `circle` removed; `flare`, `tongues` added), `ClashVfx.gd` (`glow` / `halo` / `ring` removed), `ClashFx.gd`, `SkillVfx.gd`, `BattleJuiceController.gd` (`_spawn_shock_ring` removed, `_break_fx`), `RigFx.gd` (`_Seal`, `_wall`), `BuffLook.gd`
  - **Action:** every ring, halo, dome, ground ellipse and round bloom in combat VFX is gone (parry, counter, guard / shield break, status burst, heal, Cinder Brand, Grudge, Blood Oath, Soul Sever, Ashen Chains, Burning Ward, Naraka Gate, rig seal / cage); replacements and the rule are in spec 04. Flares run in real time so they do not linger through the freeze.
  - **DoD:** parry test 22/22 including "no closed ring / radial blob appears" (Ronin 10/10), regression 145/145, flow run clean, audio 26/26; in-game captures of all 8 skill VFX, parry, counter, Blood Oath and Burning Ward show no round shapes.

- [x] **Task 13.1: Hellfire Samurai redesign "Vô Vỏ Chi Kiếm" (phases 1-3: logic, UI, balance; VFX/animations are phase 4)**
  - **Files:** `docs/ai_specs/05_karma_stances.md` (full spec), `scenes/battle/KarmaCombat.gd`, `PlayerActionResolver.gd` (moved out of `BattleFSM.gd`, now 270 lines), `KarmaHud.gd`, `BattleHUD.gd` / `BattleThemeHelper.gd` (dynamic AP cost and skill info), `autoload/SkillTreeManager.gd` (migration), `DataManager.gd`, `EventBus.karma_changed`, `data/heroes.json` / `skills.json` / `skill_tree.json`, `tests/`, `tools/sim/karma_sim.gd`, `validate_data.py`
  - **Action:** three stances, Nghiệp Hỏa stacks, fire shield, Dấu Ấn, Vỡ Giáp, the A Tu La realm and 12 skills (loadout 6) replace the BURN kit; 4 start AP; single-target conversion of the area effects; old tree progress reset with a refund; HUD shows the stance, buffs, stack pips and AP costs that change with the situation.
  - **DoD:** `tests/test_karma.gd` 88/88 (every rule and both sample builds), `tests/fuzz_karma.gd` 300 random turns clean, `tests/test_audio.gd` 26/26, parry test 22/22, validator 0 errors (and rejects bad karma data); simulation: Build 1 ~30-40% faster than Ronin on bosses, Build 2 safest; in-scene run (Dấu Ấn -> extra action -> Xích Hỏa = 6 stacks, Hỏa Ngục) and HUD / tree screenshots checked.
  - **Known:** old regression checks for the 8 removed skills (windup / Oath / Ward clips, `buffLook`) no longer apply; the old rig clips, `SkillVfx` and baked atlases stay unused until phase 4.

- [x] **Task 13.2: Vô Vỏ Chi Kiếm effects, pilot of 4 skills (Xích Hỏa Liên Trảm, Địa Ngục Xung Kích, Thế Thủ Luyện Ngục, U Minh Bộ) + stance / Nghiệp Hỏa visuals**
  - **Files:** `scenes/battle/KarmaVfx.gd` (per-skill VFX + `burst` / `scar` / `cracks` helpers), `SkillMotion.gd` (`pierce` dash, `shadow_step` vanish / reappear), `KarmaAura.gd` (blade colour per stance, stance-change flare, flames on the enemy by stack, Dấu Ấn / Vỡ Giáp glyphs, burn flare), `CutoutRig.gd` (`z` overrides), `RigFx.gd` (stance ramps / looks, mirror-safe flame direction), `art_src/hero_hellfire_samurai/rig/rig_skills.py` + `rig_pose.py` (clips `skill_chain` / `skill_rush` / `skill_guard` / `skill_step`, `flip`, `on_blade`), `KarmaCombat.gd` (`burn()` + `EventBus.karma_burn`, `last_blast`), `SkillVfx.gd` / `BattleHUD.gd` routing, `data/skills.json` (`anim`, `motion`, `windupAnim`, `windupMs`, `vfxId`).
  - **Action:** each skill has its own rig clip and an effect that means what the skill does (scars carved by the three cuts, armour cracking under the pierce, the cold fire stroked along the katana by the free hand, Nghiệp Hỏa pouring out of the wound); the blade changes colour with the stance and nothing round or standing in front of the hero is drawn (the shield is the cold blade + the HUD badge). Demo-first: five demo rounds, approved by the user.
  - **DoD:** `tests/test_karma.gd` 98/98 (burn signal, `last_blast`, the four clips exist and match `windupMs`, mirrored katana + free hand over the blade), fuzz 300 turns clean, audio 26/26, validator 0 errors, in-game captures of the four skills match the demos, no `.gd` file at 300 lines.
  - **Known:** the other 8 skills still use the plain strike / `parry_dodge` pose; the free hand can reach only ~1/3 of the blade from the front (hence the katana is turned back in Thế Thủ); sounds for the 12 skills need user-supplied files (`data/audio.json`); the pixel-VFX layer is still parked.

- [x] **Task 13.3: effects of the second half of the kit, all 8 skills (Thiên Hỏa Phần Thành, Nghịch Lân Phản Trảm, Bất Diệt Hỏa Thân, Khai Mở: A Tu La Giới, Huyết Hỏa Đao Khí, Hỏa Ngục Dấu Ấn, Tàn Tro Hấp Thụ, Đoạn Hồn Trảm) with pixelfx**
  - **Files:** `scenes/battle/KarmaVfxEx.gd` / `KarmaVfxB.gd` (procedural effects of all 8 skills of the second half, started from the action start by `SkillMotion.play` / `BattleThemeHelper.play_self_cast`), `FxFlip.gd` (plays pixelfx frames: pivot, flip, rotation, travel, loop, behind), `FxLayers.gd` + `data/karma_fx.json` (which pixelfx effect plays where and when, and which procedural parts it replaces), `tools/fx/render_karma_fx.py` + `karma_fx_map.json` (exports pixelfx effects, recoloured, cropped and repacked, into `assets/sprites/vfx/karma/<name>/`), `SkillMotion.gd` (`stay`, `lunge`), `KarmaAura.gd` (the body fire while Bất Diệt Hỏa Thân lasts, the reflect burst), `KarmaCombat.gd` + `EventBus.karma_reflect`, `rig_skills.py` (8 new clips: wave, pyre, absorb, riposte, body, mark, sever, realm), `data/skills.json` (all eight skills point at their clips and effects).
  - **Action:** five-pillar eruption under the enemy (pixelfx `flame-pillar`), a rising ember cut with a burst on his face (`uppercut`), a column of fire behind the hero for the buff (`flame-pillar`, the sustained part looped) and a violet rift along the floor with a violet pillar through the enemy (`quake` + `flame-pillar`), a crimson crescent flying at the enemy ending in an X cut (`sword-slash` + `double-slash`) a signal flare that hangs as a star over the marked enemy (`flare`), a gold energy orb charging in front of his chest while the threads of fire run into it (`spell-charge`, rings removed) and a white-blue cleave through the enemy ending in a flash and dust on the floor (`heavy-cleave`, shock ring removed). The pixelfx effects were chosen without rings (project rule); where one had a ring or a stand-in body the export patches a small copy of the checkout (the user's clone is never touched).
  - **DoD:** `tests/test_karma.gd` 118/118 (clips, effects, layers, drops, the reflect signal), fuzz clean, audio 26/26, validator 0 errors, in-game captures of all eight skills match the approved demos, no `.gd` at 300 lines; GPU memory of the shipped frames about 20 MB (the pillar 7 MB, the rest under 3 MB each).
  - **Known:** Đoạn Hồn Trảm's clip runs 0.92 s, about 70 ms past its 850 ms action (the test allows it; the tail blends into idle); pixelfx art is drawn at 2.5-5 screen px per art px, finer than the characters; credit pixelfx (Patch, MIT) in the game credits (`CREDITS.txt` sits next to every effect's frames).

- [x] **Task 13.4: per-skill sounds for the Hellfire Samurai: the sound system (layers, the new events), the cue list and placeholder sounds synthesised by code**
  - **Files:** `autoload/SfxBank.gd` (`layers`), `autoload/AudioManager.gd` (`play_key` with `extra_delay` / `extra_db`, `play_event`, `_on_karma_changed`, `karma_burn` / `karma_reflect`), `scenes/battle/KarmaCombat.gd` (`notify(is_reset)` flags a new enemy), `.agents/skills/content-balancing/scripts/validate_data.py` (layered values, the new hero events), `tools/audio/samurai_cues.json` (48 cues), `tools/audio/wire_cues.py` (`wire`, `sheet`, `status`, `preview`), `tools/audio/synth_cues.py` (the placeholder sounds, numpy), `docs/audio_cues_hellfire_samurai.md` (generated list for the user), `assets/audio/sfx/heroes/hero_hellfire_samurai/<cue id>.wav` (48 placeholders), `art_src/audio_src/hero_hellfire_samurai/preview_all_skills.wav` (every skill's timeline in turn, to listen outside the game), `tests/test_audio.gd`, `tests/test_wire_cues.py`.
  - **Action:** a skill event may be a timeline of sounds (`{"layers": [{key, delayMs, volumeDb}]}`); a stance change, the shield eating a hit or going out, the Nghiệp Hỏa burn and the Bất Diệt Hỏa Thân reflect are hero events; `synth_cues.py` makes one wav per cue (whooshes from swept noise, fire from crackle and roaring noise, impacts from a pitch-dropping sine plus a noise thump, metal / ice from inharmonic partials, chimes, a growl, whispers; levels follow the game's SFX: peak -1.5 dB, rms -15 dB) and `wire_cues.py wire <folder>` converts them and wires `data/audio.json`; the user's own files named by cue id replace any of them the same way.
  - **DoD:** `tests/test_audio.gd` 42/42 (layers, delays, per-layer volume, stance / shield / burn / reflect events, a new fight is silent, the 48 placeholder sounds load, the pyre timeline), `tests/test_wire_cues.py` 11/11, `test_karma` 118/118, fuzz clean, validator 0 errors, no `.gd` at 300 lines.
  - **Known:** the placeholders were checked by numbers and spectrograms only (length, peak, rms, onset, tail), not by ear: they need a listen and real recordings will sound better; the delays in the manifest come from the effect timings (impact 340 ms; self-only skills later) and may need a few tens of ms of tuning by ear; hit-stop slows the effects but not the sounds; the generic hit sound still plays over a skill's own sound.

- [x] **Task 14.1: battle screen rework: pause dialog, skip turn, symmetric HUD for every aspect ratio, bar / AP motion, no timing UI**
  - **Files:** `scenes/battle/PauseMenu.gd` (button, dialog with MUSIC / EFFECTS sliders, EXIT TO HOME with a confirm), `HudLayout.gd` (mirrored cards about the centre line, 1080-unit content width), `HudFx.gd` (damage trail, heal glow + shine, count-up numbers, card flash / shake, AP orb pop / spend), `BattleHUD.gd` (296 lines), `BattleThemeHelper.gd` (`add_skip_button`), `BattleScene.tscn` (StrikeMeter and IntentRow removed), `ResponsiveLayout.gd`, `BattleFSM.skip_turn`, `EventBus.player_turn_skipped`, `AudioManager` (`process_mode` ALWAYS, `music_volume` / `sfx_volume`, `save_volumes`), `SaveManager` (`settings`).
  - **Action:** a pause button between the cards freezes the fight and opens the dialog; EXIT TO HOME asks first and then behaves as Give Up; SKIP TURN ends the list of skills (0 AP, no AP gained, a bonus action from Dấu Ấn is given up); the strike meter and the `COMBO_2` intent tag are removed while DODGE / PARRY, cues and sweet spots stay; hero and enemy cards are equal mirrors with the pause button between them.
  - **DoD:** `tests/test_battle_hud.gd` 255/255 (eight viewports x three inset sets, no strike meter / intent tag, skip turn, pause, volumes saved and clamped, loss trail, heal, AP orbs back at rest), `test_karma` 118/118, `test_audio` 42/42, fuzz 300 turns clean, `test_wire_cues.py` 11/11, validator 0 errors, no `.gd` over 300 lines; in-game captures (Xvfb + lavapipe) of the idle, pause, confirm, enemy turn, HP and AP motion match the approved demo.
  - **Known:** the `BLIND_FOG` stage mutator only ever hid the intent tag, so it now has no in-battle effect (its `FOG` tag on the stage card remains); captured by software rendering (the desktop session was locked), not played by hand; the volume sliders exist only in the battle pause dialog, not on Home; `BattleHUD.gd` is at 296 lines.

- [x] **Task 6.4: build and run directly on a USB-connected Android device**
  - **Files:** `export_presets.cfg` (new runnable preset **Android Debug**: prebuilt template, no Gradle, `min_sdk` / `target_sdk` left empty as the prebuilt template requires; both presets exclude the `skills/` and `data/skills/` agent-skill symlinks), `tools/android/deploy.sh` (export debug APK, `adb install --no-incremental -r`, launch, `--log`, `--no-build`, `SERIAL`), `README.md`.
  - **Machine setup (outside the repo):** Godot 4.7.2 Android export templates in `~/.local/share/godot/export_templates/4.7.2.stable/` (only the Android files, from the official release, SHA512 checked), debug keystore `~/.local/share/godot/keystores/debug.keystore` (standard `androiddebugkey` / `android`), editor setting `export/android/java_sdk_path` = JDK 21.
  - **DoD:** the debug APK (66 MB) exports, installs and launches on a Pixel 3 (Android 12, arm64): Godot 4.7.2, Vulkan Forward Mobile on Adreno 630, Home screen shown, no script errors in logcat.
  - **Known:** only the Home screen was looked at on the device, not a battle; the release preset (Gradle) still needs the Android build template and a release keystore entered by the user; an editor that was open before this setup still holds the old presets in memory, so restart it before using One-click Deploy.

- [x] **Task 15.1: UI kit, phase 1 of the UI/UX overhaul (pixel gothic, approved after three demo rounds)**
  - **Files:** `scenes/ui/UiTokens.gd`, `PixelBox.gd`, `PixelKinds.gd`, `PixelTex.gd`, `UiTheme.gd`, `UiMotion.gd`, `UiLive.gd`, `UiKit.gd` (frame_box / build_theme / style_label now route to the kit, `slider_row`), `autoload/UiRouter.gd` (new autoload), `scenes/home/HomeModals.gd`; restyled `MainHome`, `HomeStageView`, `CurrencyChip`, `TabHeader`, `InfoCard`, Shop, Hero, Talents, Daily / Quests / AFK / Ads popups, `SkillTreePopup`, battle end dialogs, HUD cards and bottom frame, turn banner (plaque), skill buttons, DODGE / PARRY, `PauseMenu`, `ExpeditionModalBuilder`; fonts in `assets/fonts/`; two new pixel-art-mcp icons (music, sound) in the icon atlas; VIBRATE permission in the Android preset.
  - **Action:** one theme and one frame language for every screen, press feedback and click on every button, dialog / tab / scene motion, idle life on PLAY and rewards, Settings gets Music / Effects sliders and hides the QA toggle (only with the `qa` feature), readable item stats and friendlier messages instead of raw dictionaries and error codes.
  - **DoD:** no parse / script errors; `test_karma` 118/118, `test_audio` 42/42, `test_battle_hud` 255/255 (it now reloads the volumes after resetting its save), fuzz 300 turns clean, `test_wire_cues.py` 11/11, validator 0 errors; captures of Home, the four tabs, every popup, the skill tree and the battle screens.
  - **Known:** layout is unchanged (phase 2 handles safe area, max content width, scroll and the fixed card heights); the HUD now uses the kit's font, so its text sizes should be checked on a phone; `BattleHUD.gd` 296 and `UnitActor.gd` 299 lines.

- [x] **Task 15.2: autoplay bot and the bugs it found**
  - **Files:** `tests/autoplay/` (`autoplay.gd` desktop runner, `Bot.gd` policies, `Checks.gd` invariants / stuck detection, `ErrLog.gd` engine-error logger with backtraces, `Report.gd`, `AutoplayRunner.gd` on-device runner, an autoload that frees itself unless the build has the `autoplay` feature), export preset **Android Autoplay** (package `com.bladepulse.darkrpg.autoplay`), `tools/android/autoplay.sh`.
  - **Action:** the bot presses the real buttons: Home tabs, every popup, gear, shop, skill tree, then PLAY / modes with a random hero, stage and loadout; in battle it casts (skip included, sometimes hoarding AP for the dearest skill), taps DODGE / PARRY around each impact with a per-fight timing spread (and wrong, missing or feint-bitten taps), pauses, and answers every expedition and end-of-fight dialog. Checks: no engine / script error, HP / AP / stacks in range, no dead enemy attacking, the HUD settled on the FSM's values, no state stuck for 25 s, time scale 1 on Home.
  - **Bugs fixed:** `ClashFx` time beat left `Engine.time_scale` slow when the battle was left mid-beat (the whole game then ran in slow motion); SceneTree timers (`VfxKit.later`, counter dash, wind-up, COUNTER! text) called into freed nodes after leaving a battle (now Timers owned by the host); `HudFx.set_bar` let a running heal tween carry the HP bar back to an old target (bar 1-60 HP off the real value); `KarmaAura` asked itself for a screen shake on the Bất Diệt Hỏa Thân reflect (script error; `VfxKit.shake` / `hit_stop` now find the juice controller); the pause button stayed up and usable over expedition dialogs; `UiRouter` hooked a re-parented button twice (seen on the phone); coroutines in `ClashFx` / `UnitActor` touching the tree after it was gone; `RigView.snapshot` without a renderer.
  - **DoD:** 26 headless runs (seeds 1-8, 11-14, 21-25, 41, 51-52; 300-1500 game s each, about 7 h of play in total) and 2 rendered runs (Xvfb + lavapipe) with 0 errors and 0 broken invariants at the end; coverage: all 5 heroes, all 12 samurai skills and every other hero skill, counters, victory / CONTINUE / x2 loot, defeat / retry / home / revive, Greed floors 2-5, every event, contracts, reroll, take-two; regression suites unchanged (118 / 42 / 255, fuzz clean, 11, validator 0).
  - **Device:** 15 min of real play on the Pixel 3 (Android 12, Vulkan on Adreno 630) through the separate test app: 0 errors, 0 broken invariants, no crash, only GPU-driver warnings in logcat; the test app was uninstalled afterwards.
  - **Known:** the bot judges errors and invariants, not looks or feel.

- [x] **Task 15.3: camera stayed shifted after a parry on 18:9 phones**
  - **Cause:** `ClashFx` kept the camera's "home" from its `_ready`, which runs before the responsive layout centres the camera on the real viewport (1080x2160 on the Pixel 3 puts it at y 1080, the scene file at y 960). Every parry / counter zoom punch then eased the camera back to the stale y 960, and the battlefield stayed 120 units off; on 16:9 screens both values agree, so desktop captures never showed it.
  - **Fix:** `ResponsiveLayout` stores the camera's home in its meta; `ClashFx._zoom_punch` reads it at the moment of the punch and kills a previous punch tween so a counter right after a parry does not fight it.
  - **DoD:** `test_battle_hud` 257/257 (new: back at a 1080-high home after two overlapping punches, time scale 1; the check fails on the old ClashFx); reproduced and fixed at 1080x1920, 1080x2160, 1080x2340 and 1920x1920; the autoplay bot now flags a camera that does not settle at its layout home (`camera_not_home`), 6 runs clean at non-16:9 viewports.

- [x] **Task 15.4: battle cards and skill deck redesign (approved after two demo rounds)**
  - **Files:** `scenes/battle/HudStyle.gd` (cards: name headings, tall bevelled HP bars with the number on the bar and tick marks, heart / skull / shield icons, AP crystals), `HudLive.gd` (framed portraits cut from each unit's idle art with a BOSS / ELITE badge, HP colour by ratio and a heartbeat under a third, a glint over the lit crystals and a glow at full AP), `SkillDeck.gd` (two-column grid of compact skill buttons: kind icon, name, AP chip; SKIP TURN as its own button with a turning hourglass in the header; hold 0.35 s on real time to inspect), `SkillDetail.gd` + `SkillInfo.gd` (the detail card: cost, damage / hits, break, pierce, drain, statuses, mechanic tags, the skill tree text), `scenes/ui/PixelBarBox.gd` (bar trough, bevelled fill, gem), `HudFx.gd` (tick marks), `KarmaHud.gd` (readable stance / Nghiệp Hỏa line with full Vietnamese, flame pips), `HudLayout.CARD_H` 252; `BattleThemeHelper` loses the old skill-button builders; hourglass icon (pixel-art-mcp) in the atlas.
  - **Action:** skills no longer spell out their effects on the button; a tap casts, a hold shows the card and its release casts nothing; a skill the AP cannot pay stays readable (dimmed, red cost, a tap only pulses the chip).
  - **DoD:** `test_battle_hud` 269/269 (new: grid, SKIP TURN outside the grid, name + chip only, hold opens the card and the release casts nothing, unaffordable dimmed and inert, portraits, gem style, HP tone red when low and jade again); `test_karma` 118, `test_audio` 42, fuzz clean, `test_wire_cues` 11, validator 0; autoplay bot updated (decision box, cost meta, hold-and-release checks) 13 runs clean at 16:9 and 18:9 after one bug it found was fixed: the hold timer ran on game time, so a hold during a slow-motion beat ended as a cast.
  - **Device:** 15 min of autoplay on the Pixel 3 (18:9): 0 errors, 0 broken invariants, 11 hold-and-release, 6 skips, 31 victories; the app ended only by its own quit (Android then reaped the empty process). `tools/android/autoplay.sh` now needs 3 failed checks in a row before it decides the app is gone (one earlier run was cut short by a single failed `pidof` over adb) and saves Android's exit info. Memory seen: about 520 MB PSS, worth a look in the performance phase.
- [x] **Task 15.5: project rules, Android release checklist and device performance budgets (ideas from Donchitos/Claude-Code-Game-Studios, MIT; written for this project)**
  - **Files:** `.claude/rules/scene-files.md` (hand-editing `.tscn` / `.tres` / `.uid` / `project.godot` / `export_presets.cfg`: format, ids, uids, the user's open editor, re-import and load check; linked from `SKILL.md` rule 7), `docs/release_checklist_android.md` (every item with a status from the real project: build and signing, quality, content, billing and ads, Play policy, performance, after launch), `tests/autoplay/PerfProbe.gd` + `tests/autoplay/perf_budget.json` (frame time every frame, worst frames with the action before them, draw calls, video memory, Godot static memory, nodes; Android budgets, `proposed` until the owner approves; warn or block), `tools/android/autoplay.sh` (PSS / RSS every 30 s from `/proc/<pid>/smaps_rollup` through `run-as`, judged against `pss_mb_max`).
  - **Rule:** a metric with no budget, or one a run cannot measure (headless draws nothing; desktop numbers are not the phone's), is NOT ASSESSED, never a pass.
  - **First device measurement (Pixel 3, 15 min, seed 91576, 0 errors):** frame p50 16.5 / p95 26.0 ms; scene changes up to 1.4 s; 302 hitches >= 100 ms outside scene changes, 225 of them right after a Home tap and 57 after a Home popup, 1 after a skill (opening SHOP the first time froze 3.1 s); draw calls p95 715, peak 847; video memory peak 401 MB (299 MB in a run that viewed fewer heroes); PSS peak 459 MB, no leak. 5 of 8 budgets are OVER: input for the performance phase. The owner approved the proposed budgets on 2026-12-17 as targets for that phase (`status: approved`).
- [x] **Task 15.6: responsive layout and safe area, phase 2 of the UI/UX overhaul (approved after one demo round)**
  - **Files:** `autoload/SafeArea.gd` (new autoload after EventBus: the safe area relative to the window, phones only, re-read on resize, resume and focus; `content_rect()` / `margins()` give the centred column, at most 1080 wide; `simulate()` and `BP_SAFE_SIM` for tests), `scenes/ui/SafeFrame.gd` (a Container that lays its children out in that column), `ResponsiveLayout` (`get_safe_insets` reads SafeArea; `get_column_margins`, `on_safe_area_changed`; `center_modal(fit)` sizes victory / defeat / revive cards to their content), `MainHome` (top bar, nav, HomeView and the tabs in the column), `SkillTreePopup` (in a SafeFrame: clear of the notch, centred), `HudLayout` (column clear of a side cutout; places the expedition strip between the cards and the banner and moves the banner when it shows; the stone frame under the deck is full bleed), `export_presets.cfg` (`screen/edge_to_edge=true` in all three presets).
  - **Touch targets:** every button at least 96 units on its short side (pause, SKIP TURN, settings, hero arrows, popup Close, Hero tab actions, skill tree, pause menu, blessing and contract choices).
  - **DoD:** new `tests/test_layout.gd` + `tests/layout/LayoutCheck.gd`: Home, the 4 tabs, 2 modals, 4 popups, the skill tree, battle (decision, defence, pause, blessing, victory, defeat) at 1:1, 4:3, 16:9, 19.5:9, 20:9, 21:9, with a simulated notch (132 / 66) and without, each in a SubViewport: nothing interactive outside the safe column, buttons >= 96, labels and buttons inside their card, single-line text not cut, no buttons over each other, the strip clear of the cards and banner; it first checks that it catches a planted bad button. 216 states, 0 failures. `test_battle_hud` 269, `test_karma` 118, `test_audio` 42, fuzz clean, validator 0, desktop autoplay clean.
  - **Device:** installed on the Pixel 3 (18:9, no cutout: insets 0, Home and battle as before); 15 min of autoplay (seed 94171): 0 errors, 0 broken invariants, 0 orphan nodes, 9 hold-and-release, 15 skills cast. A notched phone and Android 15+ are still untested.
- [x] **Task 15.7: state and flow between expedition nodes, phase 3 of the UI/UX overhaul (approved after one demo round)**
  - **Owner decisions (2026-12-17):** one quick reward step after every won node; everything on the hero carries from node to node; a node change counts as the hero's next turn; the elite's +4 Upgrade Stones go into the bag (paid at the end, lost on a defeat) like its Hell Ember. Spec: `docs/ai_specs/06_run_effects.md`.
  - **Files:** `scenes/battle/RunEffects.gd` (new: Blessings, contract and mutator as one data list; `mods()` folds the stat bonuses, `fire(event)` runs triggers: `turn_start`, `parry`; actions `loseMaxHpPct`, `healMaxHpPct`, `gainAp`, `cleanse`; the place Relics, Curses and new mutators plug in), `scenes/battle/RunCarry.gd` (new: capture / restore HP, AP, the hero's statuses and buffs with their turns, stun, stance, fire shield, A Tu La and Bất Diệt turns), `scenes/battle/RewardSheet.gd` (new: 3 Blessing cards slide up over a light dim; tap pops and goes on; reroll / take-two ads; no tap during an ad), `scenes/battle/LootFly.gd` (new: the kill's coins / stones fly into the bag on the strip), `ExpeditionOverlay` (no dialog after a won node; banner NODE CLEARED; the next enemy walks in; a late ad reward is dropped; `run_line` for the victory card), `ExpeditionModalBuilder` (strip with Blessings held and the bag; the old blessing list removed), `ExpeditionManager` (`hero_carry`, `battles_cleared`, `run_effects()`, `carry_for_next_node()`, `bag_totals()`; elite stones into `bonus_loot`), `BattleFSM` (`start_expedition_node(hero, stage, node, fx, carry, used_revive)`, `run_fx`; the Poison Miasma code is now data), `PlayerActionResolver` (parry fires `parry`), `KarmaCombat.reset_for_enemy` (clears only what is on the enemy), `CombatFormula` (`parryBonusAp` / `parryHealPct` stats removed), `DataManager.get_mutator`, `data/expedition.json` (parry Blessings as triggers; `mutators[]`), `validate_data.py` (bonus keys, triggers, mutator entries), `HudLayout.STRIP_H` 56.
  - **DoD:** new `tests/test_run.gd` 40/40 (effects, triggers through the real parry path, carry across nodes, the bag, the reward step in the real battle scene, ads during the cards, the final summary). `test_karma` 118 (a new enemy keeps the stance now), `test_battle_hud` 269, `test_audio` 42, `test_layout` 216 states 0 failures (with the card sheet), fuzz clean, validator 0, desktop autoplay seeds 41, 42, 43, 51, 52 (300 s each): 0 errors, 0 violations; the bot picks cards, rerolls and takes two.
  - **Device:** installed on the Pixel 3 (`deploy.sh`, data kept); 15 min of autoplay (seed 98507): 0 errors, 0 broken invariants, 0 orphan nodes, 28 Blessing cards picked through the new sheet. Frame p50 16.5 / p95 22.9 ms; the slowest frames are still Home taps (PLAY, HERO, TALENTS), none in the reward step. PSS peak 477 MB at 4 min, then about 340 MB (earlier run 459 MB): over the 450 MB budget, for the performance phase.
- [x] **Task 16.1: combat mechanics, batch 1 of the gameplay expansion, and a single-hero roster (approved after one demo round)**
  - **Owner decisions (2026-12-17):** order mechanics, then enemies, then modes; only the Hellfire Samurai stays (the other heroes and the 7 enemies to be rebuilt with rigs; old heroes in commit 2cf0236); EXECUTE as a button on the stagger turn; the Perfect Chain resets only on a hit or a lock-out; Bloodfire waits for a Bleed source from the Relics; the proposed numbers and the fog level approved after the bot sims. Spec: `docs/ai_specs/07_combat_mechanics.md`.
  - **Files:** `data/mechanics.json` (new), `scenes/battle/CombatMech.gd` (new: stagger, Execution, kill threshold and gold, Perfect Chain, fog cue times, status interactions), `CombatMechHud.gd` (new: EXECUTE button, STAGGERED call and tint, chain pips, EXECUTED banner, pixel fog), `HudCues.gd` (new: the strike cues out of BattleHUD, fog-neutral), `ExecutionVfx.gd` (new), `assets/shaders/fog.gdshader` (new), `BattleFSM` (mech hooks, a stagger cuts the combo and lasts through the hero's next turn), `PlayerActionResolver` (chain boost, finish_execution), `RunEffects.timing()`, `RunCarry` (chain), `ExpeditionManager.record_battle_clear(..., execution_kills)`, `SkillMotion` (`execute`), `UnitActor.set_telegraph_glow(..., fog)`, `BattleJuiceController`, rig clip `skill_execute` (`rig_skills.py`, `rig.json`), `data/skills.json` (`sk_hellfire_execute` Diêm La Trảm), `data/heroes.json` (only the samurai, `executionId`, `retiredHeroes`), `data/expedition.json` (BLIND_FOG `timing`), `autoload/SaveMigration.gd` (new), `SaveManager` / `DataManager` / `HeroGearTab` / `HomeStageView` / `MainHome` / `TalentsTab` (single hero), `audio.json` / `skills.json` (other heroes' entries removed), the other heroes' sprite folders deleted, `validate_data.py` (executionId, timing, mechanics.json), `tests/autoplay/Bot.gd` / `BotBattle.gd` (heroes from the data, EXECUTE pressed), `tools/sim/karma_sim.gd` (bots take EXECUTE; mechanics counts).
  - **Sim (12 fights per stage, all 20 stages, tap spread 70 / 40 ms, before -> after):** win rate 100% -> 100% everywhere; boss fights 7.0 -> 6.5 turns (basic policy, 70 ms), other cells within about 10%; 0.6-1.5 Executions per fight, 63-90% of them kills; chain milestone 3 about once a fight, 9 under 0.25. The bot taps against the impact, not the cue, so it does not measure the fog.
  - **DoD:** new `tests/test_mechanics.gd` 58/58 (migration and refund once, stagger from the hero's turn and from mid-combo, EXECUTE once, thresholds per role, gold, chain keep / milestones / wrap / resets / carry, fog cue times, Bloodfire); `test_run` 40, `test_karma` 118, `test_audio` 42, `test_battle_hud` 269, `test_layout` 216 states 0 failures, fuzz 300 turns clean, `test_wire_cues` 11, validator 0; desktop autoplay seeds 3, 11, 27 (demo copy) and 5, 19 (real project), 600 s each: 0 errors, 0 violations, EXECUTE pressed.
  - **Device:** 15 min of autoplay on the Pixel 3 (seed 2268, separate test app, uninstalled after): 0 errors, 0 broken invariants, 0 orphan nodes, EXECUTE pressed 6 times. Frame p50 16.6 / p95 24.5 ms, draw calls p95 671, video memory peak 345 MB, PSS peak 431 MB (was 459-490 MB with five heroes): still over 4 budgets, for the performance phase. Then installed with `deploy.sh` (data kept): the owner's save loads on the samurai, Home has no hero arrows, no script errors in logcat.
  - **Known:** no pixelfx in the Execution (both candidates had round shapes); `UnitActor.gd` 299 lines; the fog's difficulty is untested by a person.
- [ ] **Task 16.2: enemies on their own skeletons, starting with Malvok the Rustbone Warden (pilot approved after five demo rounds)**
  - **Owner decisions (2026-12-17):** each enemy gets its own rig from the owner's assets (a full pose, a parts sheet, a design doc); the old enemies stay until theirs arrive. Malvok replaces Iron Flagellant at every ELITE node (11 nodes; Flagellant stays at normal nodes), about 1.25x the samurai's height on a 4 px grid, name card "MALVOK" + "Rustbone Warden". Move mapping, the two passives and temporary code-synth sounds approved (see `art_src/enemy_malvok/rig/README.md`); a pilot of 3 clips first.
  - **Done (pilot):** `art_src/enemy_malvok/` (the owner's full.png, the rig tools and their inputs, README), `assets/sprites/units/enemy_malvok/rig/` (24 parts, portrait, `rig.json`: idle, `atk_cleave` = Trọng Trảm, hurt, defeated), `scenes/battle/EnemyRigFx.gd` (new: the slash streak, debris, ground crack and light, eye flare, the ash burn), `assets/shaders/rig_dissolve.gdshader` (new), `CutoutRig` (held clips, speed, fx params), `UnitActor` (`play_clip`, rig-only units, `reach`, a held blow lands before the return, the burn replaces the fade; the placeholder visuals moved to the new `UnitPlaceholder.gd`), `BattleHUD` / `HudStyle` / `HudLive` (an attack's `clip`, the enemy title, the rig portrait), `ClashFx` (the squash keeps the rig's scale), `data/enemies.json` (`enemy_malvok`, one dodge-only attack), `data/stages.json`; tools `tools/rig/preview_seek.gd`, `tools/rig/malvok_shot.gd`.
  - **Demo rounds:** the idle now IS full.png (cut on its art grid, IoU 1.0000); Trọng Trảm heavier (crouch, cleaver over the head, hold, dip, diagonal blow, the body sinks, pull free; hit-stop, bigger shake, more debris, a longer crack); the front thigh, the back thigh and the knee pad no longer show the floor when the arms rise (hidden parts filled per limb, backing behind moving parts, the knee pad moved off the tail); the death no longer sinks under the floor.
  - **DoD so far:** `test_battle_hud` 269, `test_run` 40, `test_mechanics` 58, `test_karma` 118, `test_audio` 42, `test_layout` 216 states 0 failures, fuzz 300 turns clean, `test_wire_cues` 11, validator 0; desktop autoplay (seed 7, 1500 game s) 0 errors, 0 broken invariants, 0 orphan nodes; a battle capture in the real project matches the demo (Trọng Trảm lands, a perfect dodge, the death). Installed on the Pixel 3 with `deploy.sh` (data kept), no errors in logcat.
  - **Done (the other moves, approved 2026-12-18 after one demo round):** 11 more clips in `art_src/enemy_malvok/rig/tools/malvok_moves.py` (Cào Nhanh; Liên Kích in 3 clips: the rake, the low drag and uppercut, the spin and tail lash; Lao Đâm and its feint; Húc Sừng then Dậm; Quất Đuôi; Tiếng Hú; the Frenzy chain's Trọng Trảm), a `spin` pose key (he turns his back for the lash) and a between-key floor check in `malvok_anims.py`; rig.json `fx_points`, `smears`, `bursts`.
    - Owner decisions: Quất Đuôi interrupts right after the U Minh Bộ stab as an extra dodge-only hit (the hero stays behind him, hops over the tail, then steps home; Malvok's own turn still follows); Tiếng Hú opens Frenzy (the first turn under 50% HP) as a dodge-only shockwave at 0.5x that pushes the hero back; parry or dodge per hit as proposed (Claw, Ripper's rake and uppercut, Dash, Horn parry; Ripper's tail, Stomp, Tail Whip, Roar, Cleave dodge only). Numbers as proposed in the demo: weights phase 1 Cleave 22 / Claw 20 / Ripper 22 / Dash 14 / Feint 10 / Horn 12, phase 2 the two dashes give way to Dash then Cleave 24; Frenzy hits come 20% sooner (speed 1.25).
    - Code: `EnemyMoves.gd` (new: pending attack, Frenzy shaping, the opener, the reaction to a hero skill, `maxPhase`), `EnemyMoveDirector.gd` (new: each hit's clip timed to its impact, walk / dash / none approach with a per-attack `reach`, the feint jerk, pushes, the hero kept behind for the reaction, the Frenzy colours, the roar's `waveMs`), `EnemyWave.gd` (new: the roar's straight wind streaks and floor dust in the battle world), `EnemyFxKit.gd` + `EnemyRigBursts.gd` (new: the enemy FX split out of `EnemyRigFx.gd`, data-driven from rig.json), `UnitGhost.gd` (new: afterimages out of `UnitActor`), `RigView` (`hit_time`, `point_world`), `SkillMotion` (U Minh Bộ can leave the hero behind), `BattleFSM` / `BattleHUD` / `HudCues` / `PlayerActionResolver` / `CombatFormula` / `EventBus` (`enemy_reaction`, `enemy_phase_changed`), `data/enemies.json`, the validator (clips exist in the rig, `reactTo`, `approach`, `maxPhase`, `frenzy`); capture `tools/rig/malvok_moves_shot.gd`.
    - DoD: all suites as above with 0 failures, fuzz clean, wire cues 11, validator 0; desktop autoplay seeds 11 and 29 (2400 game s) 0 errors, 0 broken invariants, 0 orphan nodes; the 8 forced battle scenes in the real project play as in the demo; no body part shows through in any frame of the 11 clips (the gaps left are open in full.png too); installed on the Pixel 3, no errors in logcat.
  - **Done (the two passives, approved 2026-12-18 after one demo round, numbers set A):** `data/enemies.json` enemy `passives` (`serratedRust`: `bleedAtk` 0.14, `bleedTurns` 3, `burstAt` 3, `burstAtk` 0.6, `rustTurns` 2, `healMult` 0.5; `spinedCarapace`: `reduction` 0.3), hit `rend` (his cleaver hits: Cleave, Ripper's uppercut, both Dashes, the Frenzy chain's two hits), attack `heavy` (Cleave, Dash, Dash feint, Dash then Cleave, Horn), skill `leap` (Diêm La Trảm, Khai Mở: A Tu La Giới).
    - Rules: a rend hit that gets through (not parried, dodged or blocked by the fire shield) leaves a Bleed stack on the hero (a status `{"type": "BLEED", "src": "rust"}`, 0.14 x his attack each turn for 3 ticks); the third stack bursts (0.6 x his attack, past defence) and leaves Rust (any heal on the hero x0.5 through the hero's next 2 turns; a second burst renews it). Bleed and Rust are ordinary hero statuses: they carry across nodes and a cleanse clears them. After a heavy attack he stays braced through the hero's next turn (not when the attack left him staggered, so an EXECUTE won off a parried heavy move meets no carapace): a leap skill deals 30% less; EXECUTE still kills under its threshold.
    - Code: `EnemyPassives.gd` (new, one per wave like `EnemyMoves`; hooks in `BattleFSM` (a landed hit, turn end, `_heal_player`) and `PlayerActionResolver` (`guard` after the Perfect Chain boost)), `EventBus.enemy_passive(kind, value)`, `PassiveHud.gd` (new: BLEED and its blood drops plus RUST n under the hero's feet, where damage numbers never cover them; drips while stacks run, a spurt per stack, a spray and a cross flare at the burst, rust flakes and a rust tint while Rust lasts; "HEAL HALVED"; the "SPINED CARAPACE / LEAP SKILLS -30%" call over him and "RESISTED -30%"), `EnemyRigGlow.gd` (new: the glowing spines and their embers inside the rig, rig.json `glow` and the `spine0..2` fx points), the validator (passive keys and ranges, `rend` / `heavy` / `leap`), `tools/sim/karma_sim.gd` (`malvok` mode: fights every Malvok node, and a passives override to compare numbers), capture `tools/rig/malvok_passives_shot.gd`, `tests/test_passives.gd` (38).
    - Sims (3 bots x 20 fights at each of the 11 Malvok nodes from full HP; win rate without / with set A): skilled 100 / 100%, average 99.2 / 98.8%, weak 93.2 / 87.9% (HP left 64 / 60%). Skilled players almost never take a stack; weak ones take about 1.2 a fight and see the burst in about 6% of fights. The bots rarely use a leap right after a heavy move (1-2% of fights).
    - DoD: `test_passives` 38 and every suite above with 0 failures, fuzz clean, wire cues 11, validator 0; desktop autoplay seeds 11 and 29 (2400 game s) 0 errors, 0 broken invariants, 0 orphan nodes; both capture scenes in the real project play as in the demo; installed on the Pixel 3, no errors in logcat.
  - **Done (temporary sounds, 2026-12-18, code-synth as approved, to be replaced by real files):** 29 sounds in `assets/audio/sfx/enemies/enemy_malvok/` (made by `tools/audio/synth_malvok.py` from `tools/audio/malvok_cues.json`; levels -12 to -17 dB RMS, peak -1.5 dB, like the game's other SFX), timed on his clips: Trọng Trảm lift, wind-up, slam and pull free; Cào Nhanh snarl and rake; Liên Kích rake, drag and rip, tail; Lao Đâm crouch, rush, thrust and the feint's stamp; Húc Sừng snort and gore; Dậm quake; Quất Đuôi swish and crack; Tiếng Hú howl and wave; hurt, the death (groan, knee, ash), the stagger groan; the passives: a Bleed stack, the Rust burst, a halved heal, the spines lighting up, a leap that glances off.
    - Data: `data/audio.json` `enemies.<enemy id>` with `clips` (a rig clip's layers, `delayMs` from the clip's start, played at its speed so Frenzy brings them forward) and `events` (`staggered`, `bleed`, `rust`, `rustHeal`, `carapaceOn`, `carapaceHit`). Swap in a real file with `python3 tools/audio/wire_enemy_cues.py wire <folder>` (one `<cue id>.wav|mp3|m4a|ogg` per cue); `sheet` writes `docs/audio_cues_malvok.md` (what each sound is, when, how long), `status` lists what is still synthetic, `preview <dir>` mixes each clip.
    - Code: `autoload/EnemySfx.gd` (new, a child of AudioManager: a rig clip's layers on timers that pause with the game; the death drops the layers still pending, a new battle or a defeat drops them all; a clip restarted within 0.35 s is not doubled), `EventBus.enemy_clip_started` (emitted by `UnitActor` for the enemy's rig clips and poses), `SfxBank.enemy_layers`, the validator (enemy ids, clips that exist in the enemy's rig, event names), `tests/test_enemy_audio.gd` (29), `tests/test_wire_cues.py` (19, with the enemy wiring).
    - Mix: in-game recordings showed his impact sounds landing on the parry clang and the hurt sound and adding clipping, so the cue levels in `malvok_cues.json` (`volumeDb`) were lowered: the blows' impacts -6 to -9 dB, the death -5 dB, the rest -1 to -7 dB. With them the 8 move scenes clip about as much as without them (5,444 vs 4,912 clipped samples in 51 s) and the death no longer clips (95 vs 558). The game's mix already clipped at the hero's hits and the parry (nothing limited the Master bus).
    - Master limiter (owner's request, 2026-12-18): `AudioManager._setup_master` puts one `AudioEffectHardLimiter` on the Master bus at start, set from `data/audio.json` `master` (`limiterCeilingDb` -1, `limiterReleaseSec` 0.1; the validator checks the keys and ranges). Recordings of the same scenes: 0 clipped samples (was 5,444 / 122 / 2,765 in the moves, the death and the passives), peak -1.00 dB; the median loudness is unchanged, only the loudest 5% come down 0.5-2.4 dB. `test_audio` 44 (one limiter, set from the data, not added twice).
    - Bug found by the bot and fixed: a parry under Bất Diệt Hỏa Thân whose reflected fire killed the enemy left his combo running (the next blow came from a dead enemy, or the counter fired at the corpse). `BattleFSM._advance_enemy_hit_or_finish` now ends the attack when either side is down (`test_mechanics` 62, two new checks). `test_run` no longer fails when the random card is Crypt Ward (+12% Max HP adds 12% to the carried HP; the check now expects it).
    - DoD: `test_enemy_audio` 29, `test_audio` 44, `test_passives` 38, `test_battle_hud` 269, `test_run` 40, `test_mechanics` 62, `test_karma` 118, `test_layout` and fuzz clean, wire cues 19, validator 0; desktop autoplay seeds 11, 29 and 47 (2400 game s) 0 errors, 0 broken invariants, 0 orphan nodes; in-game recordings with sound (`--write-movie`) of the 8 move scenes, Trọng Trảm and the death, the two passives; installed on the Pixel 3 with `deploy.sh` (data kept), no errors in logcat.
  - **To do:** the owner's real sound files for Malvok when ready; then the other 6 enemies as their assets arrive.

