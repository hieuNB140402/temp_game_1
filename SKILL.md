# PROJECT SKILL & MASTER RULES: SUNLESS DUEL (GODOT 4 2D)

## 1. Project Identity & Tech Stack
- **Engine:** Godot 4.x (GDScript, strict static typing enabled).
- **Platform:** Android Mobile, **Portrait-Only Adaptive Layout** (base design reference `1080x1920`, `stretch/mode = "canvas_items"`, `stretch/aspect = "expand"`, `window/handheld/orientation = 1`, `default_texture_filter = Nearest` for crisp Pixel Art). Never hardcode fixed screen dimensions in UI or world coordinates; always use Godot `Control` anchors, `SafeArea` insets, and relative viewport ratios (`get_viewport().get_visible_rect().size`).
- **Genre:** 2D Offline Turn-Based Dark Fantasy Pixel Art Roguelite RPG (1v1 Duel Mini-Expeditions of 5–7 Nodes + Greed Dungeon) with deliberate real-time **Perfect Parry, Dodge, Delayed Feints, Mechanic Shields, and Counterattack** (no QTE tapping).
- **Network Mode:** 100% Offline-first. NEVER block gameplay when offline.
- **Asset Pipeline:** Dark Fantasy Pixel Art (6 distinct articulated Key-Pose sprites + Godot Tween/Shader/Particle Juice).

## 2. Mandatory Architecture Rules
1. **Strict Decoupling via EventBus:** Combat logic (`BattleFSM.gd`, `TimingController.gd`) MUST NEVER reference UI nodes directly. Communicate exclusively through `EventBus` autoload signals.
2. **Data-Driven Config:** All stats, skills, enemy attack timings, equipment, lootboxes, and stages MUST live in JSON files under `res://data/`. NEVER hardcode gameplay balance numbers in `.gd` scripts.
3. **File Size & Modularity:** Keep every `.gd` script under 300 lines. One script = one clear responsibility.
4. **GDScript 4 Standards:** Always use static types (`var hp: int = 100`, `func calc_dmg() -> int:`). Use `@export` for scene references, `@onready` for child nodes, and `Tween` for procedural animation.
5. **Monetization Mock Mode:** `MonetizationManager.gd` MUST check `OS.has_feature("mobile")`. When running in Godot Editor/PC, simulate Rewarded Ads (1s delay -> emit `ad_reward_granted`) so all loops are testable without an Android device. There is no IAP and no interstitial ad (owner, 2026-12-21): the game earns only from rewarded ads.
6. **Offline Save Security:** Always persist player data via `FileAccess.open_encrypted_with_pass()` to `user://save_data.dat` with SHA-256 checksum validation, through `SaveFile` (never write over the only good save).
7. **Hand-editing `.tscn` / `.tres` / `.uid` / `project.godot` / `export_presets.cfg`:** follow `.claude/rules/scene-files.md` (format, ids, uids, the user's open editor, re-import and load check).
8. **Screen layout:** read the notch and system bars from the `SafeArea` autoload (never `DisplayServer` directly) and keep a screen's content in its centred column (at most 1080 wide; `SafeFrame`, or `ResponsiveLayout.get_column_margins`); backgrounds and dims stay full bleed. Buttons are at least 96 units on their short side. Run `tests/test_layout.gd` after any UI change.
9. **Language:** every player-visible string is English source text with an entry in each of `data/i18n/vi_*`, `ja_*`, `ko_*`, `de_*.json`; a text the code builds is translated with `Loc.t()` BEFORE the `%` (see `docs/ai_specs/13_language.md`). New strings run `python3 tools/i18n/validate_code.py scenes autoload` and `validate_i18n.py`, and `BLADE_LANG=vi` `tests/test_layout.gd`.

## 3. Directory Structure (STRICT)
- `res://autoload/` -> `DataManager.gd`, `SaveManager.gd`, `RetentionSystem.gd`, `InventoryManager.gd`, `EventBus.gd`, `SafeArea.gd`, `MonetizationManager.gd`, `AudioManager.gd`, `ExpeditionManager.gd`, `SkillTreeManager.gd`
- `res://data/` -> `heroes.json`, `skills.json`, `enemies.json`, `equipment.json`, `lootboxes.json`, `stages.json`, `quests.json`, `expedition.json`, `mechanics.json`
- `res://scenes/home/` -> Main hub, Daily Login, AFK Chest, Shop/Lootbox, Hero/Gear, Modes (Greed Dungeon)
- `res://scenes/battle/` -> `BattleScene.tscn`, `BattleFSM.gd`, `TimingController.gd`, `CombatFormula.gd`, `UnitActor.tscn`, `BattleJuiceController.gd`, `BattleHUD.gd`, `ExpeditionOverlay.gd`, `RunEffects.gd`, `RunCarry.gd`, `RewardSheet.gd`, `LootFly.gd`
- `res://scenes/ui/` -> Reusable UI components (`FloatingText`, `ItemSlot`)
- `res://assets/` -> `sprites/` (Pixel Art PNGs), `shaders/`, `audio/`

## 4. Context Routing (Read Before Coding)
Before modifying or creating any feature, ALWAYS read the corresponding spec file:
- Combat loop, Parry/Dodge, Damage/Break formulas -> `docs/ai_specs/01_combat_fsm_spec.md`
- Home UI, AFK, Daily Login, Lootbox, Equipment, rewarded Ads -> `docs/ai_specs/02_economy_monetization.md`
- JSON schemas, Save Data fields, EventBus signals -> `docs/ai_specs/03_data_and_signals.md`
- Pixel Art character poses, Tweens, Shaders, Hit-stop, Audio cues -> `docs/ai_specs/04_ai_asset_and_juice.md`
- Android release readiness (build, signing, Play policy, performance budgets) -> `docs/release_checklist_android.md`
- Expedition run effects (Blessings, contract, mutators; later Relics, Curses), the hero's state carried between nodes, the reward step after a node -> `docs/ai_specs/06_run_effects.md`
- Stagger and Execution, Perfect Chain, Blind Fog, status interactions (Bloodfire), the single-hero roster and its save migration -> `docs/ai_specs/07_combat_mechanics.md`
- The redesign of 2026-12-21 (ranks B/A/S, gear R to SSS and merge, chests, shop, pacing targets, language, button roles, the phases) -> `docs/ai_specs/10_redesign.md`
- Combat numbers: the targets (hero actions to win, attacks to kill, Break), the reference gear per stage, `hpScale` / `atkScale`, the sim -> `docs/ai_specs/11_combat_balance.md`
- Economy numbers: the 1 month target, income per source, prices, costs, ads, `economy.json`, the sim -> `docs/ai_specs/12_economy.md`
- Language: English source texts, the Vietnamese tables, `Loc`, the Settings choice, the checking tools -> `docs/ai_specs/13_language.md`
- Hero levels: experience, points, reset, gifts, the card at the end of a run -> `docs/ai_specs/14_hero_levels.md`
- The tutorial of a new player, its cutscenes and narrator -> `docs/ai_specs/15_tutorial.md`
- What is still not done (overhaul phases, open questions, performance, stubs) -> `docs/TODO.md`
