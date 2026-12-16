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
