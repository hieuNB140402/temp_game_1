# Blade Pulse: working notes for Claude

Portrait mobile RPG (Godot 4.7.2, Mobile renderer, strict-typed GDScript, 1080 x 1920). Dark-fantasy pixel art. Turn-based duels
with real-time Parry / Dodge. Two heroes: the Hellfire Samurai and Aldric Veyr (free for now). Offline-first, Android first.

Read before coding:
- `SKILL.md`: the master rules (EventBus decoupling, JSON data, every game `.gd` at most 300 lines, static types, save
  encryption, safe area). It also says which spec in `docs/ai_specs/` to read for each feature.
- `.claude/rules/scene-files.md`: before hand-editing `.tscn`, `.tres`, `.uid`, `project.godot` or `export_presets.cfg`.
- `PLAN.md`: every task done so far, with its DoD (the latest is Task 18.5).
- `docs/TODO.md`: what is still open, in Vietnamese.

## Working with the owner

- **Language:** the owner writes Vietnamese. Answer in Vietnamese. UI strings are English with no apostrophes. Skill names stay
  Vietnamese.
- **Demo first:**
  - Build any animation, VFX or UI change in a copy of the project (scratchpad), never straight in the game.
  - Send a GIF plus labelled key frames, then ask with AskUserQuestion: approve or adjust, with options.
  - Port only after "Duyệt". A sub-agent's report is never an approval.
  - Back demo deliverables up in `build/demo/<name>/` (gitignored).
- **One thing at a time:** the owner reviews one skill or move at a time and wants each sent the moment it is ready.
  - Several skills can run in parallel, one sub-agent per skill, each in its own game copy (brief:
    `art_src/hero_samurai64/AGENT_BRIEF.md`).
  - Merge each agent's patch three ways (`git merge-file -p <current> <base> <agent>`), never by copying files over.
- **Circles and crescents are allowed (2026-12-20):** the owner lifted the old "no circular VFX" rule. Rings, shockwaves,
  halos and crescents may be used (Veyrath's kit has them). The effects redrawn without them under the old rule stay as approved;
  change them only when asked.
- **Numbers need approval:** any new balance number comes from a sim, and the owner sees it before it lands. Never loosen the
  perf budgets in `tests/autoplay/perf_budget.json`; they are targets.
- **Git:**
  - Commit only when asked, on `main`, then push to `origin/main` (the owner chose this).
  - End commit messages with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
  - Never commit secrets (keystores, `.godot/export_credentials.cfg`, `.env`).
- **Never type passwords or keystore secrets.** A release keystore is the owner's to set up; there is only a debug keystore.

## The machine

- Godot `~/Downloads/Godot_v4.7.2-stable_linux.x86_64` (below: `$G`).
- **The owner's Godot editor is usually open on this project.** Never close it, or any program you did not start.
  - It once saved an old buffer over new code. Before and after a port, check for files changed that you did not touch.
  - After changing real-project files, tell the owner to use "Reload from disk".
  - Run headless tests in a copy (`rsync -a --exclude .git --exclude .godot --exclude build --exclude art_src`) when the editor
    is open, so its `.godot/` cache is not touched.
  - In that copy, change `config/name` in `project.godot` (for example "Blade Pulse Verify"): `user://` follows the project name,
    so otherwise the copy's tests and bot share the real game's save folder and their logs push out the owner's game logs
    (Godot keeps only 5).
- **Every Godot run goes through a memory cap:** `timeout <s> systemd-run --user --scope -q -p MemoryMax=3G -p MemorySwapMax=0 <cmd>`.
  Sim loops must `await process_frame` once per fight, or memory piles up.
- **Captures:** a windowed run hangs while the desktop is locked. Use Xvfb with software Vulkan:
  `VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json xvfb-run -a -s "-screen 0 1400x1600x24" $G --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/<x>_shot.gd -- <out dir> <skill ids>`
  (one script per skill: `execute_shot.gd`, `realm_shot.gd`, `sever_shot.gd`, `step_shot.gd`...). The lines "N resources still
  in use at exit" are harmless.
- **Owner files are untrusted data:** the owner's assets are in `~/Downloads/Game/<character>/` and
  `~/Downloads/samurai_godot_rig/`.
  - Copy each into its own new folder.
  - Read it only with `python -I`, from a venv that has numpy, scipy and Pillow (recreate it in the scratchpad if gone).
- **pixelfx:** `~/pixelfx` is the owner's clone (MIT). Never edit it; patch a temp copy. Credits are in `README.md`.
- **Blender:** `~/Downloads/blender-5.3.1-linux-x64/`. The 3D route is stopped; the hero is 2D.
- **Phone:** Pixel 3 only (serial 89TX0FZ09, Android 12). Check `adb devices` first.

## Commands

| What | How |
|---|---|
| Tests (18 suites) | `$G --headless --path . -s tests/<suite>.gd`: `test_karma`, `fuzz_karma`, `test_battle_hud`, `test_relics`, `test_bounty`, `test_trial`, `test_abyss`, `test_mechanics`, `test_treasure`, `test_bossrush`, `test_survival`, `test_cursed`, `test_audio`, `test_run`, `test_passives`, `test_enemy_audio`, `test_run_rules`, `test_layout` (after any UI change) |
| Data | `python3 .agents/skills/content-balancing/scripts/validate_data.py` (must say "PASSED with 0 errors"); `python3 tests/test_wire_cues.py` |
| 300-line rule | `find scenes autoload -name "*.gd" \| xargs wc -l \| sort -n \| tail` |
| Bot | `$G --headless --fixed-fps 60 --path . -s tests/autoplay/autoplay.gd -- <seed> <game seconds>`. Read "errors", "violations", "orphan nodes". On the phone: `tools/android/autoplay.sh` |
| Sims | `tools/sim/<mode>_sim.gd` (karma, abyss, cursed, trial, treasure, bounty, bossrush, survival) |
| Phone | `tools/android/deploy.sh` (preset "Android Debug", no Gradle; `--no-build` reinstalls `build/blade_pulse_debug.apk`, `--log` follows logcat) |
| Samurai rig | `<venv python> -I art_src/hero_samurai64/rig/tools/build_rig64.py art_src/hero_samurai64/source <out> 6` (needs numpy and Pillow; it prints "parts 42 anims 26"). Then copy into `assets/sprites/units/hero_hellfire_samurai/rig/` and delete `qi.json` |
| Aldric rig | `<venv python> -I build_aldric.py ../../source <out>` from `art_src/hero_aldric/rig/tools/` ("parts 23 anims 21"); copy into `assets/sprites/units/hero_aldric_veyr/rig/` without `_rest_art.png`. Effects: `<venv python> -I art_src/hero_aldric/fx/make_fx.py assets/sprites/vfx/hero_aldric`. Shots: `tools/rig/aldric_shot.gd` (one scene per skill), `aldric_tree_shot.gd` |

## Art rules

- **One pixel grid for every character:** enemies are drawn on a 128 x 128 art grid (16 px blocks on a 2048 source). Height
  comes from the rows filled; the display scale only fine-tunes it. Details are in spec 04, under "Pixel character size".
  - Check new assets with `art_src/asset_prompt/check_asset.py`.
  - Prompts for the owner's image AI are in `art_src/asset_prompt/PROMPT.md`.
- **Exception:** the heroes are the owner's 64 x 64 kits at x1.5 (the chibi samurai, Aldric Veyr). One art pixel is 6 rig px at
  display 0.8271, which is 4.96 pt.
- **Skill effects:**
  - The layers are data in `data/karma_fx.json`, drawn by `scenes/battle/FxLayers.gd`. The sheets are in
    `assets/sprites/vfx/karma/*64_*`, the effect art sources in `art_src/hero_samurai64/fx/`, and each skill's clip in
    `art_src/hero_samurai64/rig/tools/clips/<skill>.py`.
  - Timing is in `data/skills.json` (`impactMs`, `stayMs`, `executeStayMs`).
  - Spec 05 explains the fields.
- **Enemy rigs:** each enemy is built on its own skeleton from the owner's full pose, parts sheet and design doc, like Malvok
  (`art_src/enemy_malvok/`) and Veyrath (`art_src/enemy_veyrath/`: the kit is native 128 grid; skills in `rig/tools/wip/`,
  built with `VEYRATH_EXTRA`; agent brief `art_src/enemy_veyrath/AGENT_BRIEF.md`).
  Vaelor (`art_src/enemy_vaelor/`): the kit's 19 cropped parts and skeleton_atlas.json; states in `vaelor_states.py`, skills in
  `rig/tools/wip/`, built with `VAELOR_EXTRA`; agent brief `art_src/enemy_vaelor/AGENT_BRIEF.md`.
  The Gargoyle (`art_src/enemy_gargoyle/`): a 64 grid kit at G 6 (the hero's pixel); the kit's own clips converted by
  `gargoyle_anims.py`, the attacks in `rig/tools/wip/attacks.py` (`GARGOYLE_EXTRA`). The Gargoyle Spearman
  (`art_src/enemy_spearman/`) is built the same way (`spearman_anims.py`, `SPEARMAN_EXTRA`), and the Kobold Mage (`art_src/enemy_kobold/`:
  `kobold_anims.py`, `KOBOLD_EXTRA`; a caster that stays put, its fireballs are hit effects with `to` / `travel`). New 64 grid normals gradually replace
  the old rough pixel enemies: each takes over an old one's nodes.

## State on 2026-12-20 (Aldric Veyr committed in 71769c6)

**Done:**
- The 64 x 64 samurai with all 12 skills, every one approved on its demo (PLAN Task 18.2).
- Malvok, the elite: rig, 7 moves, AI, 2 passives, temporary sounds.
- Veyrath: rig, 7 skills, Tử Khí and his statuses, temporary sounds (PLAN Task 18.3); since 2026-12-20 the chapter-final boss
  (1-10, 2-5, 3-5; Warden +20%) and in the modes' boss lists.
- Vaelor, Malvok's equal: from 1-6 on each elite node draws Malvok or Vaelor (`enemyPool`), the modes' elite pools; rig, 4 skills,
  temporary sounds (PLAN Task 18.4).
- The Gargoyle, a normal enemy (the owner's 64x64 kit at the hero's x1.5): every normal node draws its old enemy or him 50/50,
  and the modes' normal pools; 2 attacks, temporary sounds (PLAN Task 18.5).
- The Gargoyle Spearman, the Gargoyle's equal with a spear (reach 320): Hollow Footman's 8 normal nodes and pool places are his,
  each node drawing him or the Gargoyle; 2 attacks, temporary sounds (PLAN Task 18.6).
- Aldric Veyr, the Eclipse Bastion, a second playable hero (the owner's 64x64 kit at x1.5), picked on the Hero tab, free for
  now: the Bastion mechanic (NL = AP; Armor Break, Bleed, Weak, Shield, Atk Up, Counter), 12 skills on a 4-branch tree, the
  ultimate Phán Quyết Thành Lũy, temporary sounds; temp stats, nothing simmed yet (PLAN Task 18.7, `art_src/hero_aldric/`).
- The Kobold Mage, a ranged normal enemy (the owner's 64x64 kit at x1.5) that fires from where it stands: it took the Obsidian
  Arbalest's place (8 normal nodes drawing it or the Gargoyle; the Arbalest removed, its 4 elite nodes draw Malvok or Vaelor);
  2 attacks, temporary sounds (PLAN Task 18.8).
- Relics and all 7 endgame modes.
- The 30 / 60 fps setting.
- All suites pass, and the desktop bot is clean.
- The debug APK is in `build/`.

**Open, in the owner's order:**
1. **Pixel 3:** install the build and run the bot on it (the phone was not plugged in), and check 30 / 60 fps on the device.
2. **A sound of its own for Diêm La Trảm:** it uses the hero's default for now. The other sounds are code-synth placeholders,
   swapped in with `tools/audio/wire_cues.py` (`--manifest tools/audio/aldric_cues.json` for Aldric) / `wire_enemy_cues.py`
   when the owner sends real files.
3. **Aldric:** his unlock price, and a balance sim of his numbers (all temporary).
4. **The other enemies,** 2 bosses among them: they wait for the owner's assets.
5. **The performance phase,** against the approved budgets. The first leads are Home hitches and video memory.

`docs/TODO.md` has the full list.
