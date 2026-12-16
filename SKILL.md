# PROJECT SKILL & MASTER RULES: BLADE PULSE (GODOT 4 2D)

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
5. **Monetization Mock Mode:** `MonetizationManager.gd` MUST check `OS.has_feature("mobile")`. When running in Godot Editor/PC, simulate Rewarded Ads (1s delay -> emit `ad_rewarded`) and IAPs so all loops are testable without an Android device.
6. **Offline Save Security:** Always persist player data via `FileAccess.open_encrypted_with_pass()` to `user://save_data.dat` with SHA-256 checksum validation.

## 3. Directory Structure (STRICT)
- `res://autoload/` -> `DataManager.gd`, `SaveManager.gd`, `RetentionSystem.gd`, `InventoryManager.gd`, `EventBus.gd`, `MonetizationManager.gd`, `AudioManager.gd`, `ExpeditionManager.gd`, `SkillTreeManager.gd`
- `res://data/` -> `heroes.json`, `skills.json`, `enemies.json`, `equipment.json`, `lootboxes.json`, `stages.json`, `quests.json`, `expedition.json`
- `res://scenes/home/` -> Main hub, Daily Login, AFK Chest, Shop/Lootbox, Hero/Gear, Modes (Greed Dungeon)
- `res://scenes/battle/` -> `BattleScene.tscn`, `BattleFSM.gd`, `TimingController.gd`, `CombatFormula.gd`, `UnitActor.tscn`, `BattleJuiceController.gd`, `BattleHUD.gd`, `ExpeditionOverlay.gd`
- `res://scenes/ui/` -> Reusable UI components (`FloatingText`, `ItemSlot`)
- `res://assets/` -> `sprites/` (Pixel Art PNGs), `shaders/`, `audio/`

## 4. Context Routing (Read Before Coding)
Before modifying or creating any feature, ALWAYS read the corresponding spec file:
- Combat loop, Parry/Dodge, Damage/Break formulas -> `docs/ai_specs/01_combat_fsm_spec.md`
- Home UI, AFK, Daily Login, Lootbox, Equipment, Ads/IAP -> `docs/ai_specs/02_economy_monetization.md`
- JSON schemas, Save Data fields, EventBus signals -> `docs/ai_specs/03_data_and_signals.md`
- Pixel Art character poses, Tweens, Shaders, Hit-stop, Audio cues -> `docs/ai_specs/04_ai_asset_and_juice.md`
