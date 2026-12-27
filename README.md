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

- `tests/` — headless Godot tests (`godot --headless --path . -s tests/test_karma.gd`, `fuzz_karma.gd`, `test_audio.gd`, `test_battle_hud.gd`, `test_mechanics.gd`, `test_run.gd`, `test_layout.gd`, `test_relics.gd`, `test_abyss.gd`, `test_cursed.gd`, `test_trial.gd`, `test_treasure.gd`, `test_bounty.gd`, `test_bossrush.gd`, `test_survival.gd`, `test_run_rules.gd`); `tests/autoplay/` — a bot that plays the real game (Home, every popup and tab, expeditions, timed / missed defence taps, pause, victory / defeat / revive) and reports engine errors, broken invariants and stuck states: `godot --headless --fixed-fps 60 --path . -s tests/autoplay/autoplay.gd -- <seed> <game seconds>`; on a phone `tools/android/autoplay.sh` (separate test app); `tools/sim/karma_sim.gd` balance simulation, `tools/sim/abyss_sim.gd` Endless Abyss depth simulation, `tools/sim/cursed_sim.gd` Cursed Expedition simulation, `tools/sim/trial_sim.gd` Trial Tower simulation, `tools/sim/treasure_sim.gd` Treasure Hunt simulation, `tools/sim/bounty_sim.gd` Bounty Hunt simulation, `tools/sim/bossrush_sim.gd` Boss Rush simulation
- `autoload/` — `EventBus`, `DataManager`, `SaveManager`, `InventoryManager`, `RetentionSystem`, `MonetizationManager`, `AudioManager` (+ `SfxBank`: per-hero / per-skill sound lookup from `data/audio.json`), `FrameRate` (not an autoload: the 30 / 60 fps cap from the save's `settings.fps`, default 30), `ExpeditionManager`, `SkillTreeManager`
- `scenes/home/` — `MainHome`, Hero & Gear (with Upgrade Relief Ad), Shop & Lootbox, Daily Login, Quests, AFK Chest, Modes tab (Treasure Hunt, Endless Abyss, Trial Tower, Bounty Hunt, Boss Rush, Survival Arena), the Cursed Expedition button and sheet (`CursedButton`, `CursedPicker`), the Trial Tower sheet and floor card (`TrialSheet`, `TrialFloorCard`), the Treasure Hunt vault sheet (`TreasureSheet`), the Bounty Hunt board (`BountySheet`, `BountyCard`), the Boss Rush board (`BossRushSheet`, `BossRushCard`); `scenes/modes/` — the endgame modes (`ModeCatalog`, `GameClock` (the game's day and week), `AbyssRun`, `AbyssOverlay`, `CursedRun`, `CursedOverlay`, `TrialRun`, `TrialOverlay`, `TreasureRun`, `TreasureMapGen`, `TreasureMap`, `TreasureOverlay`, `TreasureEvents`, `TrapFx`, `BountyRun`, `BountyWatch`, `BountyOverlay`, `BossRushRun`, `BossRushOverlay`, `SurvivalRun`, `SurvivalOverlay`)
- `scenes/battle/` — `BattleFSM`, `TimingController`, `CombatFormula`, `UnitActor`, `BattleHUD` (+ `HudLayout`, `HudFx`, `PauseMenu`: symmetric HUD, bar / AP motion, pause dialog), `BattleJuiceController`, `ExpeditionOverlay`, `EnemyAffixes` + `AffixHud` + `AffixFx` (Survival Arena's enemy affixes)
- `data/` — JSON data-driven configs (`heroes.json`, `skills.json`, `skill_tree.json`, `enemies.json`, `equipment.json`, `lootboxes.json`, `quests.json`, `stages.json`, `expedition.json`, `mechanics.json`, `relics.json`, `modes.json`)
- `assets/` — Dark Fantasy Pixel Art sprites, backgrounds, shaders & local `.wav` BGM/SFX

## Credits

- Althea Cineris's sounds are mixed from recordings on [Freesound](https://freesound.org) released under CC0 1.0 (list: `art_src/hero_althea/sound/README.md`), her skills since 2026-12-26 from sound effects of [Mixkit](https://mixkit.co) under the Mixkit Sound Effects Free License (list: `art_src/hero_althea/sound/mixkit/README.md`).
- Aldric Veyr's skills since 2026-12-26 are mixed from sound effects of [Mixkit](https://mixkit.co) under the Mixkit Sound Effects Free License (list: `art_src/hero_aldric/sound/mixkit/README.md`; the files themselves are not in this repository) and one CC0 recording from Freesound.
- Valeria Veyr's scream as she changes is mixed from two recordings on [Freesound](https://freesound.org) released under CC0 1.0 (list: `art_src/hero_valeria/sound/README.md`).
- The parry and dodge warnings and the parries of Althea and Valeria are mixed from recordings on [Freesound](https://freesound.org) released under CC0 1.0 (list: `art_src/parry_sounds/README.md`).
- Aldric Veyr's sounds are mixed from recordings on [Freesound](https://freesound.org) released under CC0 1.0 (list: `art_src/hero_aldric/sound/README.md`).
- The enemies' sounds are mixed from recordings on [Freesound](https://freesound.org) released under CC0 1.0 (lists: `art_src/enemy_sounds/README.md`, `art_src/enemy_syzareth/sound/README.md` for the boss Syzareth, `art_src/enemy_azkarn/sound/README.md` for the boss Azkarn, and `art_src/enemy_bloodmail/sound/README.md` for Bloodmail).
- The sounds of King Auremont are mixed from recordings on Freesound released under CC0 1.0 (list: `art_src/enemy_auremont/sound/README.md`).
- Fonts (SIL Open Font License 1.1, files and licences in `assets/fonts/`): [Be Vietnam Pro](https://github.com/google/fonts/tree/main/ofl/bevietnampro) (body text), [Grenze Gotisch](https://github.com/google/fonts/tree/main/ofl/grenzegotisch) (titles), [VT323](https://github.com/google/fonts/tree/main/ofl/vt323) (numbers), [Noto Sans CJK and Noto Serif CJK](https://github.com/notofonts/noto-cjk) (Japanese and Korean letters, cut down to those the game uses).
- The narrator of the cutscenes is a synthetic voice made with [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0) through [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) (MIT); see `tools/audio/narrate.py`. The voices that call the ultimates are made with it too (`tools/audio/synth_callouts.py`).
- Skill effects of the Hellfire Samurai are rendered from [pixelfx](https://github.com/patch-gg/pixelfx) by Patch (MIT; it adapts Sprite Fusion's pixel art VFX by Hugo Duprez and Hollow Crown by rehan-remade, also MIT). The exported frames and their `CREDITS.txt` are in `assets/sprites/vfx/karma/`; to render them again clone pixelfx and run `python tools/fx/render_karma_fx.py render <checkout>` (see `docs/ai_specs/04_ai_asset_and_juice.md`).
