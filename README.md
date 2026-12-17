# Blade Pulse — Dark Fantasy Pixel Art RPG (Godot 4)

Portrait `1080×1920` Dark Fantasy Pixel Art Roguelite Mini-Expedition + Real-Time Parry/Dodge RPG built with **Godot 4.7+**.

## Cách chạy sau khi clone

1. Clone repository:
   ```bash
   git clone https://github.com/hieuNB140402/temp_game_1.git
   ```
2. Mở **Godot Engine 4.7+** (Mobile renderer), chọn **Import** → trỏ tới `project.godot`.
   - Lần đầu mở, Godot sẽ tự động import asset (`.png`, `.wav`) và tạo lại cache `.godot/` (đã được loại khỏi Git).
3. Nhấn **F5 (Run Project)** để chạy game từ `scenes/home/MainHome.tscn`.

> **Nếu chạy qua dòng lệnh (CLI) ngay sau khi clone:** hãy chạy bước import/khởi tạo `class_name` một lần trước khi run:
> ```bash
> godot --path . --editor --headless --quit
> godot --path .
> ```

## Export Android (tùy chọn)

Thư mục `android/` (~1.4 GB template Gradle build) và file `.aab`/`.apk` trong `build/` không được đưa lên GitHub. Nếu muốn export Android từ source:
1. Mở project trong Godot Editor.
2. Vào **Project → Install Android Build Template...**
3. Vào **Project → Export... → Android** (cấu hình sẵn trong `export_presets.cfg`).

## Kiểm tra dữ liệu & cấu trúc

- `tests/` — headless Godot tests (`godot --headless --path . -s tests/test_karma.gd`, `fuzz_karma.gd`, `test_audio.gd`, `test_battle_hud.gd`); `tools/sim/karma_sim.gd` balance simulation
- `autoload/` — `EventBus`, `DataManager`, `SaveManager`, `InventoryManager`, `RetentionSystem`, `MonetizationManager`, `AudioManager` (+ `SfxBank`: per-hero / per-skill sound lookup from `data/audio.json`), `ExpeditionManager`, `SkillTreeManager`
- `scenes/home/` — `MainHome`, Hero & Gear (with Upgrade Relief Ad), Shop & Lootbox, Daily Login, Quests, AFK Chest, Greed Dungeon Mode
- `scenes/battle/` — `BattleFSM`, `TimingController`, `CombatFormula`, `UnitActor`, `BattleHUD` (+ `HudLayout`, `HudFx`, `PauseMenu`: symmetric HUD, bar / AP motion, pause dialog), `BattleJuiceController`, `ExpeditionOverlay`
- `data/` — JSON data-driven configs (`heroes.json`, `skills.json`, `skill_tree.json`, `enemies.json`, `equipment.json`, `lootboxes.json`, `quests.json`, `stages.json`, `expedition.json`)
- `assets/` — Dark Fantasy Pixel Art sprites, backgrounds, shaders & local `.wav` BGM/SFX

## Credits

- Skill effects of the Hellfire Samurai are rendered from [pixelfx](https://github.com/patch-gg/pixelfx) by Patch (MIT; it adapts Sprite Fusion's pixel art VFX by Hugo Duprez and Hollow Crown by rehan-remade, also MIT). The exported frames and their `CREDITS.txt` are in `assets/sprites/vfx/karma/`; to render them again clone pixelfx and run `python tools/fx/render_karma_fx.py render <checkout>` (see `docs/ai_specs/04_ai_asset_and_juice.md`).
