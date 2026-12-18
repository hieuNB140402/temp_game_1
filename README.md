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

## Chạy thẳng trên điện thoại Android

Cần: Android SDK (`platform-tools`, `build-tools`; mặc định `~/Android/Sdk`), JDK 17+, export template Godot 4.7.2 (Android) trong `~/.local/share/godot/export_templates/4.7.2.stable/`, và debug keystore `~/.local/share/godot/keystores/debug.keystore` (mật khẩu mặc định `android`). Trên điện thoại: bật **Tùy chọn nhà phát triển → Gỡ lỗi USB**, cắm cáp và chấp nhận hộp thoại trên máy.

- **Từ terminal:** `tools/android/deploy.sh` xuất APK debug bằng preset **Android Debug** (template dựng sẵn, không cần Gradle), cài bằng `adb install -r` rồi mở game. `--log` theo dõi log của game, `--no-build` chỉ cài lại APK cũ. Nhiều máy cùng cắm thì chọn bằng `SERIAL=<id>`. Nếu **Editor Settings → Export → Android → Java SDK Path** còn trống, script tự điền JDK đang cài (Godot đòi mục này cả khi không dùng Gradle).
- **Từ editor:** khi máy đã cắm, nút **Android** (One-click Deploy, góc trên bên phải) chạy preset **Android Debug** và nối debugger của editor với game trên máy.

## Export Android bản phát hành (tùy chọn)

Preset **Android** dùng Gradle (để sau này gắn plugin AdMob / Billing). Thư mục `android/` (~1.4 GB template Gradle build) và file `.aab`/`.apk` trong `build/` không được đưa lên GitHub. Nếu muốn export bằng preset này:
1. Mở project trong Godot Editor.
2. Vào **Project → Install Android Build Template...**
3. Nhập keystore phát hành ở **Project → Export... → Android → Keystore** (mật khẩu lưu trong `.godot/export_credentials.cfg`, không vào git).
4. Vào **Project → Export... → Android**.

## Kiểm tra dữ liệu & cấu trúc

- `tests/` — headless Godot tests (`godot --headless --path . -s tests/test_karma.gd`, `fuzz_karma.gd`, `test_audio.gd`, `test_battle_hud.gd`, `test_mechanics.gd`, `test_run.gd`, `test_layout.gd`); `tests/autoplay/` — a bot that plays the real game (Home, every popup and tab, expeditions, timed / missed defence taps, pause, victory / defeat / revive) and reports engine errors, broken invariants and stuck states: `godot --headless --fixed-fps 60 --path . -s tests/autoplay/autoplay.gd -- <seed> <game seconds>`; on a phone `tools/android/autoplay.sh` (separate test app); `tools/sim/karma_sim.gd` balance simulation
- `autoload/` — `EventBus`, `DataManager`, `SaveManager`, `InventoryManager`, `RetentionSystem`, `MonetizationManager`, `AudioManager` (+ `SfxBank`: per-hero / per-skill sound lookup from `data/audio.json`), `ExpeditionManager`, `SkillTreeManager`
- `scenes/home/` — `MainHome`, Hero & Gear (with Upgrade Relief Ad), Shop & Lootbox, Daily Login, Quests, AFK Chest, Greed Dungeon Mode
- `scenes/battle/` — `BattleFSM`, `TimingController`, `CombatFormula`, `UnitActor`, `BattleHUD` (+ `HudLayout`, `HudFx`, `PauseMenu`: symmetric HUD, bar / AP motion, pause dialog), `BattleJuiceController`, `ExpeditionOverlay`
- `data/` — JSON data-driven configs (`heroes.json`, `skills.json`, `skill_tree.json`, `enemies.json`, `equipment.json`, `lootboxes.json`, `quests.json`, `stages.json`, `expedition.json`, `mechanics.json`)
- `assets/` — Dark Fantasy Pixel Art sprites, backgrounds, shaders & local `.wav` BGM/SFX

## Credits

- Fonts (SIL Open Font License 1.1, files and licences in `assets/fonts/`): [Be Vietnam Pro](https://github.com/google/fonts/tree/main/ofl/bevietnampro) (body text), [Grenze Gotisch](https://github.com/google/fonts/tree/main/ofl/grenzegotisch) (titles), [VT323](https://github.com/google/fonts/tree/main/ofl/vt323) (numbers).
- Skill effects of the Hellfire Samurai are rendered from [pixelfx](https://github.com/patch-gg/pixelfx) by Patch (MIT; it adapts Sprite Fusion's pixel art VFX by Hugo Duprez and Hollow Crown by rehan-remade, also MIT). The exported frames and their `CREDITS.txt` are in `assets/sprites/vfx/karma/`; to render them again clone pixelfx and run `python tools/fx/render_karma_fx.py render <checkout>` (see `docs/ai_specs/04_ai_asset_and_juice.md`).
