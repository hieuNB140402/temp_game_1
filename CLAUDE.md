# Sunless Duel: working notes for Claude

The game was called Blade Pulse until 2026-12-29 (Task 20.237). Its full name is **Sunless Duel: Parry RPG** since 2026-12-30 (Task 20.241): on the store, under the icon, and in two lines on the splash and in the ending; `config/name` stays "Sunless Duel" (it names the save folder on a computer). Older notes, the package id `com.bladepulse.darkrpg` (it holds the players' saves on a phone: change it only if the owner asks, and before the first release) and the file names in `build/` keep the old name.

Portrait mobile RPG (Godot 4.7.2, Mobile renderer, strict-typed GDScript, 1080 x 1920). Dark-fantasy pixel art. Turn-based duels
with real-time Parry / Dodge. Four heroes: Aldric Veyr (rank B, the free default hero), the Hellfire Samurai (rank A), Althea Cineris and Valeria Veyr (both rank S), the last three bought with Gems. Offline-first, Android first.

Read before coding:
- `SKILL.md`: the master rules (EventBus decoupling, JSON data, every game `.gd` at most 300 lines, static types, save
  encryption, safe area). It also says which spec in `docs/ai_specs/` to read for each feature.
- `.claude/rules/scene-files.md`: before hand-editing `.tscn`, `.tres`, `.uid`, `project.godot` or `export_presets.cfg`.
- `PLAN.md`: every task done so far, with its DoD (the latest is Task 20.244).
- `docs/TODO.md`: what is still open, in Vietnamese.

## Working with the owner

- **Language:** the owner writes Vietnamese. Answer in Vietnamese. The game has five languages (English, Vietnamese, and since Task 20.199 Japanese, Korean, German; `docs/ai_specs/13_language.md`): the source text of every UI string and data text is
  English with no apostrophes (the approved skill names keep theirs), each other language is a table entry in `data/i18n/<vi|ja|ko|de>_*.json` (check with `tools/i18n/validate_lang.py all`; after a change of a ja or ko text run `make_cjk_fonts.py`, spec 13); a text the code builds goes through `Loc.t()` before the `%`. Skill names are English now in the data.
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
  - In that copy, change `config/name` in `project.godot` (for example "Sunless Duel Verify"): `user://` follows the project name,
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
| Tests (107 suites) | `$G --headless --path . -s tests/<suite>.gd`: `test_karma`, `fuzz_karma`, `test_economy`, `test_torches` (`--fixed-fps 60`), `test_sheet_book` (the packed sheet descriptions of the package), `test_daily`, `test_shop`, `test_amounts` (no full number beside a resource), `test_mode_pay`, `test_battle_hud`, `test_hit_chain` (`--fixed-fps 60`), `test_relics`, `test_gear_passives`, `test_bounty`, `test_trial`, `test_abyss`, `test_mechanics`, `test_treasure`, `test_bossrush`, `test_survival`, `test_guest_boss` (`--fixed-fps 60`), `test_cursed`, `test_audio`, `test_music`, `test_run`, `test_passives`, `test_enemy_audio`, `test_run_rules`, `test_home`, `test_hero`, `test_redesign`, `test_balance`, `test_skill_levels`, `test_skill_screen`, `test_defense_rhythm`, `test_parry_rule`, `test_stand_home` (`--fixed-fps 60`; split it with `STAND=<enemy id,...>`), `test_fight_space` (`--fixed-fps 60`; `SPACE=<enemy id,...>`, `HERO=<hero id>`), `test_misses` (`--fixed-fps 60`; `MISS=<enemy id,...>`, `TRIES=<n>`), `test_fight_flow` (`--fixed-fps 60`), `test_air_counter` (`--fixed-fps 60`), `test_scroll`, `test_levels`, `test_battle_read`, `test_sky`, `test_backdrop`, `test_arm_turns` (no joint spins round between two clips; `RIG=<unit id,...>`), `test_late_calls` (a delayed call must go with its node: `VfxKit.later(<that node>, ...)`, never a SceneTree timer holding it), `test_ribbon`, `test_run_rail` (`--fixed-fps 60`), `test_run_ahead` (`--fixed-fps 60`), `test_foe_fall` (`--fixed-fps 60`; `PART=<case,...>`: a death is seen to its end), `test_harvest` (`--fixed-fps 60`), `test_stage_toll` (`--fixed-fps 60`: HP a rule of the place takes), `test_boot` (`--fixed-fps 60`), `test_memory`, `test_layout` (after any UI change; `ASPECT=<16:9, ...>` checks one shape, run the six side by side), `test_fight_answers` (`--fixed-fps 60`), `test_end_room` (`--fixed-fps 60`), `test_entrance` (`--fixed-fps 60`; `HERO=<id>`), `test_hero_unlock` (`--fixed-fps 60`; `HERO=<id>`), `test_enemy_entrance` (`--fixed-fps 60`; `FOE=<enemy id,...>`), `test_playtest` (`--fixed-fps 60`), `test_more_button` (`--fixed-fps 60`: a button on a button), `test_one_tap` (`--fixed-fps 60`; `PART=<HOME\|HERO\|SHOP\|MODES\|ARCHIVE\|PAGES\|RULES>`), `test_rules_guide` (`--fixed-fps 60`), `test_home_trial` (`--fixed-fps 60`), `test_red_dots` (`--fixed-fps 60`; `PART=<SKILLS\|HERO\|REST>`), `test_contract_taunt` (`--fixed-fps 60`), `test_gift_tap` (`--fixed-fps 60`), `test_press_shade` (`--fixed-fps 60`), `test_tutorial` and `test_tutorial_flow` (`--fixed-fps 60`; `PART=<WAY\|SKIP\|MORE>`), `test_ending` (`--fixed-fps 60`), `test_ultimate_cut` (`--fixed-fps 60`), one per enemy or hero (`test_archive`, `test_archive_more` (`--fixed-fps 60`; `DRILL=<enemy id,...>` splits it), `test_aldric`, `test_althea`, `test_valeria`, `test_gargoyle`, `test_kobold`, `test_spearman`, `test_malvok`, `test_vaelor`, `test_frenzy`, `test_grave`, `test_nightfall`, `test_souleye`, `test_skullbeak`, `test_warlock`, `test_cantor`, `test_eclipsed` (`--fixed-fps 60`), `test_syzareth`, `test_auremont`, `test_sunpiercer`, `test_bloodmail`, `test_azkarn`, `test_stage_foes`, `test_gravelayer`, `test_pyre_eater`, `test_welltaster`, `test_half_given` (`--fixed-fps 60`)) |
| Data | `python3 .agents/skills/content-balancing/scripts/validate_data.py` (must say "PASSED with 0 errors"); `python3 tests/test_wire_cues.py`; `python3 tests/test_start_code.py` (code read before the splash, `free()`) |
| 300-line rule | `find scenes autoload -name "*.gd" \| xargs wc -l \| sort -n \| tail` |
| Bot | `$G --headless --fixed-fps 60 --path . -s tests/autoplay/autoplay.gd -- <seed> <game seconds>`. Read "errors", "violations", "orphan nodes". On the phone: `tools/android/autoplay.sh` |
| Sims | `tools/sim/<mode>_sim.gd` (karma, abyss, cursed, trial, treasure, bounty, bossrush, survival); `python3 tools/sim/economy_sim.py --scenario tools/sim/economy_final.json --minutes 90 --ads 0 [--report 1 --table 3]` (the one month economy: the day each part is done; it reads the game's JSON; `apply_economy.py` writes the numbers, `economy_sheet.py` / `economy_numbers.py` draw the sheets); `tools/sim/combat_sim.gd` (the campaign enemy numbers and Break: `-- measure\|solve\|refine <fights> <sigma> <aldric\|samurai> [stages\|all] [out json]`, env `SIMSEED`) |
| Phone | `tools/android/deploy.sh` (preset "Android Debug", no Gradle; `--no-build` reinstalls `build/blade_pulse_debug.apk`, `--log` follows logcat) |
| Samurai rig | `<venv python> -I art_src/hero_samurai64/rig/tools/build_rig64.py art_src/hero_samurai64/source <out> 6` (needs numpy and Pillow; it prints "parts 31 anims 27"). Then copy `rig.json` and `smear*.png` together into `assets/sprites/units/hero_hellfire_samurai/rig/` (without `qi.json`, `march.json`). Shots: `tools/rig/samurai_shot.gd`; 60 fps sheets: `art_src/hero_samurai64/fx/smooth.py` |
| Althea rig | `<venv python> -I art_src/hero_althea/rig/tools/build_althea.py art_src/hero_althea/source <out>` ("parts 48 anims 22", 6 cells off her picture; her moves are pose tables in `althea_moves.py`, gown and legs in `althea_gown.py`, arms in `althea_arms.py`); copy into `assets/sprites/units/hero_althea_cineris/rig/`. Effects: `<venv python> -I art_src/hero_althea/fx/make_fx.py art_src/hero_althea/source/vfx <12 fps dir>`, then `<venv python> -I art_src/hero_althea/fx/smooth.py <12 fps dir> assets/sprites/vfx/hero_althea` (the 60 fps sheets the game uses; needs scipy). Shots: `tools/rig/althea_shot.gd`, `althea_ui_shot.gd` |
| Aldric rig | `<venv python> -I build_aldric.py ../../source <out>` from `art_src/hero_aldric/rig/tools/` ("parts 80 anims 23"; each move is a module, `CLIP_OF` says which); copy `rig.json` and the PNGs into `assets/sprites/units/hero_aldric_veyr/rig/` without `_rest_art.png` (keep `portrait.png`). Effects: `<venv python> -I art_src/hero_aldric/fx/<script>.py assets/sprites/vfx/hero_aldric <names>` (always give the names, then run `art_src/enemy_veyrath/fx/pack.py assets/sprites/vfx/hero_aldric`, or the sheets take 349 MB instead of 51; which script draws what: `design_turns.md`, round 3). Sounds: `synth_aldric.py`, spec 04. Shots: `tools/rig/aldric_shot.gd` (one scene per skill), `aldric_sound.gd` (with sound), `aldric_tree_shot.gd` |

## Art rules

- **One pixel grid for every character:** enemies are drawn on a 128 x 128 art grid (16 px blocks on a 2048 source). Height
  comes from the rows filled; the display scale only fine-tunes it. Details are in spec 04, under "Pixel character size".
  - Check new assets with `art_src/asset_prompt/check_asset.py`.
  - Prompts for the owner's image AI are in `art_src/asset_prompt/PROMPT.md`.
- **Exception:** the heroes are the owner's 64 x 64 kits at x1.5 (the chibi samurai, Aldric Veyr, Valeria Veyr) and Althea's 80 x 80 kit. One art pixel is 6 rig px at
  display 0.8271, which is 4.96 pt; only Althea is shown smaller (display 0.7278, 4.37 pt, Task 20.112): the owner wanted her as tall as the others with every pixel of her kit kept, so scale her, never redraw her.
- **Skill effects:**
  - The layers are data in `data/karma_fx.json`, drawn by `scenes/battle/FxLayers.gd`. The sheets are in
    `assets/sprites/vfx/karma/*64_*`, the effect art sources in `art_src/hero_samurai64/fx/`, and each skill's clip in
    `art_src/hero_samurai64/rig/tools/clips/<skill>.py`.
  - Timing is in `data/skills.json` (`impactMs`, `stayMs`, `executeStayMs`).
  - Spec 05 explains the fields.
- **Enemy rigs:** each enemy is built on its own skeleton from the owner's full pose, parts sheet and design doc, like Malvok
  (`art_src/enemy_malvok/`) and Veyrath (`art_src/enemy_veyrath/`: the kit is native 128 grid; skills in `rig/tools/veyrath_attacks.py`,
  the old `wip/` ones are replaced: build without `VEYRATH_EXTRA`; agent brief `art_src/enemy_veyrath/AGENT_BRIEF.md`).
  Vaelor (`art_src/enemy_vaelor/`): the kit's 19 cropped parts and skeleton_atlas.json; states in `vaelor_states.py`, skills in
  `vaelor_attacks.py` (the old `wip/` ones are replaced: build without `VAELOR_EXTRA`); agent brief `art_src/enemy_vaelor/AGENT_BRIEF.md`.
  The Gargoyle (`art_src/enemy_gargoyle/`): a 64 grid kit at G 6 (the hero's pixel); the kit's own clips converted by
  `gargoyle_anims.py`, the attacks in `rig/tools/wip/attacks.py` (`GARGOYLE_EXTRA`). The Gargoyle Spearman
  (`art_src/enemy_spearman/`) is built the same way (`spearman_anims.py`, `SPEARMAN_EXTRA`), and the Kobold Mage (`art_src/enemy_kobold/`:
  `kobold_anims.py`, `KOBOLD_EXTRA`; a caster that stays put, its fireballs are hit effects with `to` / `travel`). New 64 grid normals gradually replace
  the old rough pixel enemies: each takes over an old one's nodes.

## State on 2026-12-20 (Kobold Mage committed in b50fa00)

**Done:**
- The 64 x 64 samurai with all 12 skills, every one approved on its demo (PLAN Task 18.2).
- Malvok, the elite: rig, 7 moves, AI, 2 passives, temporary sounds.
- Veyrath: rig, 7 skills, Tử Khí and his statuses, temporary sounds (PLAN Task 18.3); since 2026-12-20 the chapter-final boss
  (1-10, 2-5, 3-5; Warden +20%) and in the modes' boss lists.
- Vaelor, Malvok's equal: they take turns, one a stage (Task 20.166), and share the modes' elite pools; rig, 4 skills,
  temporary sounds (PLAN Task 18.4).
- The Gargoyle, a normal enemy (the owner's 64x64 kit at the hero's x1.5): in the campaign's table (Task 20.166)
  and the modes' normal pools; 2 attacks, temporary sounds (PLAN Task 18.5).
- The Gargoyle Spearman, the Gargoyle's equal with a spear (reach 320): Hollow Footman's 8 normal nodes and pool places are his,
  each node drawing him or the Gargoyle; 2 attacks, temporary sounds (PLAN Task 18.6).
- Aldric Veyr, the Eclipse Bastion, a second playable hero (the owner's 64x64 kit at x1.5), picked on the Hero tab, free for
  now: the Bastion mechanic (NL = AP; Armor Break, Bleed, Weak, Shield, Atk Up, Counter), 12 skills on a 4-branch tree, the
  ultimate Phán Quyết Thành Lũy, temporary sounds; temp stats, nothing simmed yet (PLAN Task 18.7, `art_src/hero_aldric/`).
- The Kobold Mage, a ranged normal enemy (the owner's 64x64 kit at x1.5) that fires from where it stands: it took the Obsidian
  Arbalest's place (8 normal nodes drawing it or the Gargoyle; the Arbalest removed, its 4 elite nodes draw Malvok or Vaelor);
  2 attacks, temporary sounds (PLAN Task 18.8).
- The battle screen laid out as the owner's mock-up (PLAN Task 18.9, 2026-12-21): top band with the run chip, bag chips and
  pause; frameless sides with status rows; AP at the top of the bottom panel; chamfered buttons (`ChamferBox`, `HudChrome`).
- The Home screen laid out as the owner's mock-up (PLAN Task 18.10, 2026-12-21): riveted top band (gold and gems with a "+"
  that opens a watch-an-ad dialog, Hell Ember; no keys chip, the Shop shows keys), no logo, code-drawn dais, fires, torches
  and moon (`HomeScenery`), hanging AFK and CURSED tabs, a narrow PLAY, FREE ADS in the Shop tab (`HomeChrome`).
- The Hero tab laid out like Home (PLAN Task 18.11, 2026-12-21): avatar row (a tap makes a hero active; the
  avatars are paintings since Task 20.200), the hero on the dais between 4 gear slots, STATS and SKILLS on the plate, a
  5-column filtered bag as the main area, an item dialog, and separate UPGRADE and MERGE screens (`HeroStage`, `GearBag`, `GearCell`, `ItemDialog`).
- Relics and all 7 endgame modes.
- The 30 / 60 fps setting (default 60 since 2026-12-24).
- All suites pass, and the desktop bot is clean.
- The debug APK is in `build/`.

**The redesign of 2026-12-21 is built (phases 1 foundation, 2 combat balance, 3 economy, 4 buttons and language):** read `docs/ai_specs/10_redesign.md` (and the
memory `project_redesign_2026_12`) before touching ranks, gear, chests, the Shop, enemies, Break, blessings, language or button colours.
It is done in 4 phases (foundation, combat balance, economy, buttons + language), each ending in the owner's "Duyệt". It lifts these
old rules: skill names stay Vietnamese (now English in the data, Vietnamese in the table), and IAP is removed (done in phase 1).
- **Phase 1 (PLAN Task 19.1, 2026-12-21):** ranks (heroes and enemies B / A / S: Aldric B, the only free hero, the samurai A bought with Gems; the
  Gargoyle, Kobold Mage and Spearman B; Malvok and Vaelor A; Veyrath S; `RankStyle` colours, frames and letter badges); the six old enemies
  (Hollow Footman, Plague Acolyte, Crypt Ash-Hound, Iron Flagellant, Choir Inquisitor, Cathedral Warden) are gone, stages and mode pools rebuilt
  (an ordinary stage ends with a stronger Malvok or Vaelor, only 1-10, 2-5, 3-5 end with Veyrath); gear is 20 items, 1 per slot per rank (R, SR,
  S, SS, SSS), the rank belongs to the item (no drop-time rarity), 3 identical items merge into the item's `mergesInto` at level 1; the A and S
  chests with the approved odds and the 50-pull SSS pity; no IAP and no interstitials (rewarded ads only); save schema 2 (an old save is replaced).
  Phase 3 set the prices, costs and rates; the gear stats and passives of the 20 items are the Phase 1 numbers (rank multipliers 1.0 / 1.25 / 1.6 / 2.0 / 2.5), stage drops are R and SR.
  The "state" list below was written before the redesign and still names the removed enemies.
- **Phase 2 (PLAN Task 19.2, `docs/ai_specs/11_combat_balance.md`):** enemy numbers come from a sim (`tools/sim/combat_sim.gd`, `measure` / `solve` / `refine`, then
  `tools/sim/apply_combat_solution.py`) against the reference gear of each stage (`data/balance.json` `gearLevels`: a full R set at level 0 to 30 over the 20 stages; the
  economy phase must hand out gear at about that pace). Every campaign battle node has `hpScale` and `atkScale` (`statScale` is their geometric mean, the modes read it).
  Break: the gauge is its data x `mechanics.json` `stagger.gaugeMultByRank` (B 5.4, A 2.4, S 4.3), -20% after an enemy turn with no parry, 2 enemy turns of immunity after a
  Stagger; the samurai builds less Break (`breakDamageBonus` 0.8). Blessings: 12 of about +5 / +8 / +12%, none heals, one pick a fight, Crossroads campfire 10%. Open: the samurai is squishier and quicker on elites; Malvok's mean hit is 8.7% (cap 8%).
- **Phase 3 (PLAN Task 19.3, `docs/ai_specs/12_economy.md`):** every economy number is data (`data/economy.json`, `autoload/Economy.gd`; `shop.json`, `stages.json`, `skill_tree.json`, `relics.json`,
  `lootboxes.json`, `heroes.json`, `quests.json`) and `tools/sim/economy_sim.py` runs a player of N minutes a day on it. "Everything" (both trees, the Samurai, one SSS set at level 30,
  12 Relics at level 5) is about 46 play hours: 31 days at 90 minutes without ads, 29 with 5 ads a day (the owner approved this on 2026-12-21, but the sim stopped two tree nodes early: it was 37; see the Althea entry).
  Prices: A chest 1,500 Gold, S chest 200 Gems, keys the same with bundles of 5 (-10%) and 10 (-20%), Samurai 2,400 Gems, upgrade `110 x L` Gold. AFK is about a quarter of play income
  (12 h window); the AFK Fast Forward is the Gold ad offer; the modes pay Gold x0.5, Stones x0.1, Gems x0.4 (`economy.json modeRewards`, `ModePay`). The Shop opens on one chest
  with three doors to heroes, keys and free rewards (Task 20.88). Trial, Abyss and Treasure take their enemies from campaign nodes (`ModeScale`). Retune with the sim and show the owner the
  sheet first. Open: the sim player is an optimizer; Temper Blade is a 200 Gold sink with no effect; Pixel 3 not run.
- **Phase 4A, buttons (PLAN Task 19.4a, `10_redesign.md` section 7):** one `ButtonKit` (`scenes/ui/ButtonKit.gd`, `ButtonKitFaces.gd`): 5 roles (primary, reward, secondary, danger, special) x the states normal / hover / pressed /
  locked plus one shared `selected` face; every old kit (`HomeChrome`, `HudChrome`, `ShopStyle`, `UiTheme` types, `make_modal_button`...) draws it; a locked button is clearly dead and dims its content. Every button carries `btn_role`
  (or `btn_accent` / a card mark): the corner X is Danger, WATCH AD is Reward, CLAIM, EQUIP, OPEN, BUY, CONTINUE are Primary, at most one Primary per modal dialog (`tests/test_button_roles*.gd` audit 78 screens). Before / after
  captures of every screen: `tools/rig/buttons_screens_a..f.gd` (`-- <out dir>`).
- **Phase 4B, language (PLAN Task 19.4b, `docs/ai_specs/13_language.md`):** English is the source language and the English text is the key of `data/i18n/vi_*.json` (about 950 entries; `autoload/Loc.gd` installs them in Godot's TranslationServer).
  A plain English literal shown as it is is translated by the engine; a text the code builds needs `Loc.t(template) % args`, `Loc.up`, `Loc.n` (plural), `Loc.tc` (context). Settings has a Language row (English / Tiếng Việt, saved in `settings.language`, reloads Home).
  Skills, the tree, hero lines and 4 relics were Vietnamese: now English (30 approved names, e.g. "Twin Slash", "Yama's Slash") with the old Vietnamese in `vi_data_a.json`; character names stay, everything else is translated; numbers use a dot in Vietnamese (`UiKit.fmt_int`).
  Tools: `tools/i18n/` (`extract_data.py`, `validate_i18n.py`, `scan_code.py`, `validate_code.py`, `LocAudit.gd`), `BLADE_LANG=vi` for tests and the capture scripts (`BLADE_LANG=vi tests/test_layout.gd` must stay at 0 failures). A new string needs its table entry; run `validate_code.py scenes autoload`.

**Althea Cineris (PLAN Task 20.1, 2026-12-22), the rank S hero:** the owner's 80x80 kit; mechanic `warden` (`WardenCombat`, `WardenHud`: Moonwick, Hexburn, Moonmark, Enfeeble, Fracture, Ward, Spellmirror), 12 skills on a 4-branch tree,
  the ultimate on EXECUTE, 3,600 Gems; every hero's tree is 15% cheaper in Hell Ember. "Everything" at 90 minutes a day without ads is 33 days for the first two heroes, 46 for all three (the owner accepts more than a month). Vietnamese in `vi_althea.json`.
  `test_button_roles*` must run with `--fixed-fps 30`.

**Althea's gown (PLAN Task 20.176, 2026-12-26, spec 04):** her figure is the owner's own picture (`art_src/hero_althea/source/gown/`): a long gown, long locks, sparks round the orb, crossed legs on the tip of one toe. This replaces the short skirt and the leg rules of Task 20.5.
  Gown and hair wave by themselves (`RigDrape`, `rig.json` `drape`). The owner's rule: the short skirt in front never sways, the gown waves only from below their seam. Still pictures of her are painted from `althea_gown_80x80.png`. Look at every clip of a rig at once: `tools/rig/clips_shot.gd`.

**Aldric's moves reworked one by one with the owner (PLAN Task 20.3, 2026-12-22):** idle, hurt and parry kept; the other 17 moves have new clips and 60 fps effects, no balance number changed. The owner reviews the heroes
  one state or skill at a time (old | new GIF, ask, go on).
**The Samurai's moves reworked the same way (PLAN Task 20.4, 2026-12-22):** new clips, the old effects' look kept (the owner's rule), damage numbers unchanged.
**Althea's moves reworked the same way (PLAN Task 20.5, 2026-12-22):** 18 new clips, many effects redrawn as the owner chose per item. His rules for her: knees point to the left edge of the screen, legs always close together,
  in the air one leg straight and one drawn up, the flame arm keeps its height and arm or staff is never rotated (whole-pixel slides), chains and threads hang and sway gently.
  Effects of Sovereign Crescent, the ultimate and the basics: `art_src/hero_althea/fx/sovereign.py`, `waning.py`, `wick.py` (each header has its usage).

**Performance, first pass (PLAN Task 20.6, 2026-12-22):** draw calls p95 2049 > 304, video memory 335 > 169 MB, PSS 556 > 435 MB, hitches 11.1 > 2.0 a minute on the Pixel 3. Keep it that way: draw code-drawn shapes through `TriBatch` (one draw call a frame),
  do not rebuild what did not change (cells and rows compare a key first), new effect sheets load through `FxWarm` / `FxFlip` (`_settle` builds them one by one while the battle opens, so a first cast has nothing left to build), never read a `rig.json` outside `RigFile`, and no worker-thread loading when headless. On Android `FrameRate.cap` sets 32 for the 30 setting and 64 for 60 (never exactly 30: it drifts against the screen, Task 20.51). Do not run `dumpsys meminfo` during a phone measurement: it freezes the game for half a second.

**Performance of the play screen (PLAN Task 20.206, 2026-12-28, spec 04):** never leave a full-screen node at alpha 0, hide it (it costs 2.65 ms of GPU a frame on the Pixel 3). A shader that paints art pixels goes through `CellPaint.on(...)`, a picture of a rig through `RigView.snapshot()`, never `get_image()` in a fight.
  Sparks are one `Streaks` node, not a line each. What a fight shows for the first time in its middle (a shader that reads the screen, words at a new size, a large picture) is made ready as it opens: `FxFlip._lens`, `FightLetters.warm`.

**Size and performance, second pass (PLAN Task 20.80, 2026-12-24):** poses come from `RigPose`, a rig in memory holds packed keys (`RigPack`), so read a track's keys with `RigPose.value` or from the JSON file, never from `CutoutRig`'s dictionaries. A joint of size 0 must stay 0.00001 (`NIL`): effects invert it.
  After adding sounds run `python3 -I tools/audio/mono_import.py`; after drawing any effect sheet run `pack.py` (a sheet drawn `additive` keeps its colours with `--rgba <name>`). The export plugin `addons/game_export` packs the rigs and leaves out the pictures in its `LEFT_OUT`: take a name off that list before using such a picture again.
  "Android Debug" and "Android Autoplay" hold arm64 only.
  **The size of the package (PLAN Task 20.209, 2026-12-28, spec 04):** in an exported game no `sheet.json` exists, all are in `sheets.bin`: read them through `SheetBook`, never by path. A picture redrawn under a new name leaves the old one behind: delete it (git keeps it).
  Many sheets are named from a prefix in the code (`_wide`, `_twin`, `spike_*`), so prove that one is unused by a run, not by a search. The owner keeps full quality: no lossy sounds, no engine of our own.

**The start of the game (PLAN Tasks 20.7 and 20.204, 2026-12-28):** every hero starts with one whole branch of his tree (`skill_tree.json`, cost 0), open and equipped: the first one (the Samurai 4 skills, Althea and Valeria 3), for Aldric that of Tempo Ram (Task 20.120). An older save keeps what was free before (`SaveMigration.OLD_STARTERS`).

**The skill screen and skill levels (PLAN Task 20.8, 2026-12-22):** `SkillTreePopup` rebuilt from the owner's mock-up (spec 02); each skill has 5 levels bought with Gold, +8% of its main effect a level (`SkillLevels.gd`, `skill_tree.json` `levels`; specs 01 and 12). Its price is steep since Task 20.212 (2026-12-28, the owner: not too fast, a reason to play on): all four heroes at level 5 about day 80 at 90 minutes a day without ads; measure with `tools/sim/skill_pace.py`.
  A new skill needs its picture (`assets/sprites/ui/skills/`: film it with `tools/rig/skill_art_shot.gd`, cut it with `art_src/ui_skill_tree/calm.py`, Task 20.78: one figure, one clear shape, plain ground, no enemy), and a new status word its colour in `data/skill_terms.json`. `SkillLevels.sim_level` is for sims and tests only.
  Scrolls: use a plain `ScrollContainer` or `StoneScroll.make(child)`; the bar's look comes from `UiTheme`. `UiRouter` makes everything inside a scroll `MOUSE_FILTER_PASS` as it enters the tree (a STOP would swallow the swipe) and sets the 12 px slop; do not set STOP on it later. `test_scroll` swipes every list (`--fixed-fps 60`). Cut text: run `tools/rig/buttons_screens_[a-f].gd` headless with `BLADE_LANG=en` and `vi` and read the CUT lines (the 4 "Lv." ones of merge_screen are normal).

**The battle rework (PLAN Tasks 20.10 and 20.11, 2026-12-23):** a missed PARRY / DODGE costs 600 ms of recovery that another press restarts, and the "YOUR TURN" plate runs 1.2 s before the skills show. No status words float any more (only PERFECT, Task 20.195):
  a new buff or debuff needs a row in `StatusBook` (kind, name, text) and a 64 x 64 icon in `art_src/ui_icons/source64/` (`make_small.py`; mipmaps on in its `.import`); a new enemy attack needs a `name`; a new skill's `info` pieces take their icons from `SkillFacts.WORDS` and it needs its `icons` / `iconsWith` in `skills.json` (every real effect, Task 20.239, spec 07); a new damage modifier must also go into `SkillFacts.estimate` (`test_battle_read` compares it with the real hit).
  Every enemy hit can be dodged (Task 20.108, 2026-12-25), only a mode's own rule seals it, and a dodge takes a press 120 ms earlier than its window (`DODGE_EARLY_MS`): a new attack keeps `canDodge` true and gives each hit its `kind` (Task 20.196; the validator checks) and gold lights both buttons.
  Parry is gold and dodge is red everywhere. Backgrounds (Task 20.63, 2026-12-24): the owner's pictures for chapters 2 to 5, chosen by `BattleBackdrop` (stage `background`, or the mode); a new one goes through `art_src/backgrounds/make_bg.py` and needs its lamps in `LAMPS`. Chapter 1 and the boss fights have none of their own yet.

**The Skullbeak (PLAN Task 20.12, 2026-12-23):** a normal B enemy, a giant skull-headed crow (`art_src/enemy_skullbeak/`, read its `design_turns.md` for the build commands), cut into 18 parts from the owner's one flat picture on the 128 grid; Feather Fan and Skyfall Dive, all parryable.
  Placed 2026-12-23 (in the campaign by the table of Task 20.166); its stats 250 / 36 / 10 / Break 130 come from a sim and are approved (spec 11 section 4). Motion, effects and sounds redone on 2026-12-24 (Task 20.56): both attacks are baked wing beats (`skullbeak_bake.py`: straight wrist on the way down, folded on the way up),
  and the dive's way across is `EnemyMoveDirector` approach "path", written by `fx/wire.py` out of the clip. The owner's taste here: few, small, logical effects (one feather a beat; three long threads of air on the bird's real way), a wing never turned under the body ("broken").

**The enemies' effects and sounds, second round (PLAN Task 20.182, since 2026-12-27):** one enemy at a time, clips and numbers untouched; the Gargoyle is done ("đá mài đá", `art_src/enemy_gargoyle/fx/gritkit.py`), the Spearman (the rusted iron of his gate, `art_src/enemy_spearman/fx/iron.py`) the Kobold Mage (coal, a black sun of it: `art_src/enemy_kobold/fx/coal.py`), the Skullbeak (feathers like nails: `art_src/enemy_skullbeak/fx/nail.py`), the Lantern Warlock (a cold fire made of the dead: `art_src/enemy_warlock/fx/dead.py`; faces gaunt and torn, never round like cartoon ghosts), Malvok (the keys he melted down: `art_src/enemy_malvok/fx/molten.py`) and Vaelor (the pull of the Rift, black tears that drag the paving: `art_src/enemy_vaelor/fx/pull.py`) too: the whole first group.
  The owner's taste: each enemy its own material instead of the usual sword light, thin torn wakes instead of thick smooth crescents, a sound that is literally that material and not shrill. What bursts out of the hero is a row with `"on": "HIT"`. Where one sheet takes over from another, the last frame must run into the first (he saw "giật cục"). A thing thrown at the hero must come from far enough to be seen: some 500 pt and 0.45 s.
  Task 20.183 is the same for the second group; the Eclipsed Knight is done: slender rags of night with one burning lip and a living corona (`art_src/enemy_eclipsed/fx/torn.py`, `umbral.py`), literal sounds (`synth_eclipsed_skills.py`).
  The trail of an enemy who leaps in stands at `hero_home` + his reach, never at `base`, and a freeze comes after 0.06 s, or the wound shows late.

**Music (PLAN Task 20.13, 2026-12-23):** two tracks from the owner, `theme` (Home) and `battle` (every fight, bosses too), data in `data/audio.json` `music`, played by `MusicPlayer` (`AudioManager.play_music(key)`; spec 04).
  A new or changed track goes through `<venv python> -I tools/audio/make_music.py <folder with the mp3s> <out>` (needs numpy, scipy and GStreamer; set `TMPDIR` to a disk folder); copy its `loopStartSec` into the data. The loop is set in code: leave the `.import` files alone. `test_music` checks the joint on the engine's own output.

**The newcomer ramp (PLAN Task 20.14, 2026-12-23):** stages 1-1 to 2-5 are fitted for a real beginner (three free skills, real gear, casual reflexes), not the four-skill bot: HP, attack and shield layers down, chapter 3 unchanged
  (spec 11 section 0; `tools/sim/early_ramp.py`, `newcomer_gear.py`, `BUILD=starter` in `combat_sim.gd`). The stage 1-1 to 2-5 numbers quoted for Phase 2 above are the old ones.

**Chapters 1 and 2 again (PLAN Task 20.163, 2026-12-26, spec 11 section 0):** fitted over whole stages with `tools/sim/stage_run_sim.gd` (HP carried, miasma, fog, real gear); measure any campaign change with it, not node by node.
  `early_ramp.py` would bring older numbers back and stops without `--old`. `test_balance` lets chapters 1 and 2 be softer than the target.

**Played from an empty save (PLAN Task 20.189, 2026-12-27, spec 11 section 0):** 1-1 to 1-5 hit 28% softer (their finales keep the old numbers as `guard`, which the modes read), the miasma takes 2% a turn and any Parry gives 2% back.
  `tests/autoplay/newcomer.gd` plays a new player with real touches (`HAND=<ms>[s]`, `MONKEY`, `KEEP=1` goes on with the same save; usage in the header). What lights HERO and SKILLS on Home is `HeroWaits`: free, at once and useful, never an upgrade that costs Gold.

**The stories (PLAN Task 20.15, 2026-12-23):** each hero has a `story` (title and five parts) in `heroes.json`, Vietnamese in `vi_story.json`, read from the scroll button beside the hero on the Hero tab (`StoryDialog`). The approved texts are in `docs/story/`; the Samurai is Kurokawa Homura in his story only,
  and "Sheathless" means that Homura's own body is the sheath of the fire. Valeria Veyr (Task 20.26) has hers in `vi_valeria.json`.

**The stone interface (PLAN Task 20.17, 2026-12-23):** every frame, button, title ribbon, gear cell and HP bar is a patch of `assets/sprites/ui/stone_kit.png` drawn by `StoneSkin` (spec 04, "The stone kit"), cut from the owner's pieces in `art_src/ui_stone/`.
  A `ChamferBox` or `PixelBox` names its patch in `skin`; the role and rank colours tint the face. A dialog's content needs a margin of 56 or more inside `panel`.
  Every progress bar is a `StoneBar` (Task 20.32): `StoneBar.dress(bar, top, bottom, inset)`. Its frame reaches 4 to 7 px outside the control, so leave that much room around it. After `make_stone.py` always run `make_bar.py`, then `make_ribbon.py`. An `HSlider` is the same bar with the stud of `make_thumb.py` (Task 20.64), by the theme.
  The title ribbon is never drawn taller than its art (Task 20.133, `StoneSkin.ribbon_rect`): whole pixels, only its width grows; `ribbon_s` has short ends for titles beside a button. Captures: `tools/rig/ribbon_shot.gd`.

**The letters (PLAN Task 20.205, 2026-12-28):** titles are Grenze Gotisch, all other text and numbers Grenze (`UiTokens`), made at the game's sizes by `tools/i18n/make_text_fonts.py`; never put the plain `Grenze[wght].ttf` in, it is a sixth smaller and its digits hang.
  Two labels of different sizes in one row: line up their ink (`PerfectChainBar._ink_y`, Task 20.220), a label's box keeps room for the spare fonts and its letters hang low.
  The owner chose it over a manuscript, a book and a pixel font: one family with the gothic titles.

**Fight fixes (PLAN Task 20.18, 2026-12-23):** hits are judged on the clips' clock at any screen rate, one slip costs one hit (a second press while recovering costs the full 600 ms), and the enemy always walks home (spec 01).
  Anything that moves the enemy starts from and returns to `_home_pos`, never from his current `position`.
  The same for the hero (Task 20.49): aim at his `_home_pos`, not at where he is on his way back. `UnitStance` lands a cut leap, rocks a parried enemy inside a combo and lets a wounded attacker only flash; `test_fight_space` checks the distance of every blow.

**The energy icon (PLAN Task 20.19, 2026-12-23):** AP is always shown with `EnergyIcon` (the owner's blue swirl, `assets/sprites/ui/energy/`, spec 04); `SkillText` puts it after every "AP" by itself. Draw no other symbol for AP.

**The owner's icon pack (PLAN Task 20.23, 2026-12-23):** 18 icons of `home_icons.png` come from `art_src/ui_icons/` (`cut_masters.py`, `make_icons.py`; run the second after `art_src/icons_hd/build.py`, which draws the other cells). A picture shown at 100 px or more goes through `UiKit.big_icon`; a new file in `ui/big/` needs mipmaps on in its `.import`.

**Icon buttons (PLAN Task 20.25, 2026-12-23):** an icon over a word is a `HomeIconButton`: the icon in the middle, a small caption (17 to 20 px) on the bottom edge.
  The other interface cells, the 41 statuses, pause, chevron, dot and the app icon are the owner's 70 pictures (Task 20.33): `make_small.py`, run last; its `LIFT` brightens the ones that sink into the stone.
  A pixel picture at a size that is not a whole multiple of its own goes through `UiKit.crisp(rect)` (Task 20.62), never the plain nearest filter: that drops lines of pixels. The capture scripts print such places as SCALE.
  A Relic's icon is its own picture, `UiKit.icon("rl_<id>")` (Task 20.38: `make_relics.py`); a new Relic needs one. An amount of a resource is a `CostChip` (icon and number in a frame), not words.
  Its number is always short, 1.2K or 1.2M (Task 20.193, `UiKit.fmt_short`): cut down for what one has or gets, rounded up for a price (`fmt_short(n, true)`, `CostChip.as_price()`). `fmt_int` is only for what is no resource (HP, damage, experience, records). A K or M in the title font turns gothic: give that label `UiTokens.bold_font()`.
  Try a screen that shows amounts with the widest ones too (88.8M, Task 20.240): `RICH=1 tools/rig/buttons_screens_[a-f].gd`, read CUT and WIDE; never `clip_text` on an amount.
  Hell Ember is a still picture like the others (Task 20.127, the owner): `UiKit.currency_icon` / `currency_tex`, no icon of a resource moves.

**Home without a bottom bar (PLAN Task 20.46, 2026-12-24):** SHOP, HERO, MODES and ARCHIVE open from Home (`HomeStageView.tabs`); each of those screens has BACK beside its title (`TabHeader.with_back`, Task 20.53), and the settings only on Home. The hero is changed on the HERO screen only (CHANGE HERO, `HeroPicker`). Gear and Relics belong to no hero: one worn set, `roster.worn` and `relics.worn` (Task 20.74).
  The most used stands lowest. The owner's taste for these icons: dark fantasy, never neon ("RGB"): the four screens are iron and embers (`forged` in `art_src/ui_icons/make_icons.py`), the others are graded (`GRADE`); Gold, Gems and the "+" keep their colours.

**The torches of Home (PLAN Task 20.66, 2026-12-24):** `HomeTorch`, a flame from a fluid simulation (`art_src/ui_home/make_torch.py`). What stands on `bg_home.png` is drawn in its pixels (4 pt) or twice that, few tones: finer or busier looks pasted on. The Black Eclipse (`make_moon.py`, a patch of that picture painted again: rerun it if `bg_home.png` changes) and the plinth with its candles (`HomeDais`, `make_dais.py`; also on the HERO screen and in the ARCHIVE) are Task 20.69.
  Scenery belongs under every view (Task 20.128): `HomeView` stands before `TopBar` in `MainHome.tscn`, and `HomeScenery.wall_for` lays the background, lower on a wide screen, so that the whole moon shows under the goal bar. Look at Home on a fold, a tablet and a square: `tools/rig/home_moon_shot.gd`.

**Home rebuilt around posters (PLAN Task 20.83, 2026-12-25):** the four screens are wide posters (`HomeTile`, painted by `art_src/ui_modes/home_posters.py`), AFK CHEST and SKILLS wide buttons beside the name (`HomeSlab`), the stage, PLAY and CURSED one card. The TODAY strip is gone: `DayModes` counts what is left of the modes that renew, on the MODES poster. `NextGoalBar` (a waiting quest reward, the next stage that opens something, or the next level) lies between DAILY and QUESTS.
  They store nothing. A new mode that renews needs a line in `DayModes`; a new mode needs its name in `NextGoalBar.MODE_NAMES`; a new quest type goes into `NextGoalBar.done`. The owner is changing the structure of the screens one by one: for each, propose 2 or 3 layouts, build the one he takes, port after "Duyệt".
  For a newcomer (Task 20.203, 2026-12-28, spec 02): `StageRoad` over PLAY (five stages of the chapter; a tap chooses an open one), CLAIM pays a finished quest on the goal bar itself, MODES is dark with a lock ("1-5") until its first mode opens, Torches show only from 1-5 on (`Torches.needed`).
  One gold face at a time (`HomeStageView.set_calls`: quest, then DAILY, then the AFK chest once a quarter full); everything else that waits has its red dot only. Something new that calls goes in there. Home as a newcomer sees it: `tools/rig/home_new_shot.gd`.

**Pixel figure or painting (PLAN Task 20.208, 2026-12-28):** `HeroArt` on Home and the HERO screen, one choice for both (`settings.heroArt`). What stands beside the hero in the pixel look only goes into its `hides`; a new hero needs his rows in `CARDS` and `HEADS` of `art_src/hero_pictures/make.py` and his face in `HeroArt.FACE_X`.
  The HERO screen cuts at its column, so its painting stays inside it (`wide` is Home's). Captures: `tools/rig/hero_art_shot.gd`.

**The HERO screen as a hall (PLAN Task 20.85, 2026-12-25):** `HeroStage` (the hero between his gear and his Relics, STATS and SKILLS), `BagStrip` (the best pieces not worn) and `BagDrawer` (the whole bag, a `GearBag`, filled only while it is out). On a long phone the hall keeps its height (`HeroGearTab.HALL`) and the bag gets more rows: the owner wants the hero always between the two columns.
  A free slot of gear or Relics has a red dot when the player owns something for it (Task 20.129).
  CHANGE HERO opens the list of heroes as a page of its own (Task 20.86): `HeroPicker` with a `HeroCard` each, the owner's paintings since Task 20.207 (`HeroCard.painting`, also on the ARCHIVE's shelf and in `BurningPicture`). A new hero needs his row in `CARDS` of `art_src/hero_pictures/make.py`.
  The UPGRADE screen is a forge (Task 20.87): `UpgradeScreen` with `ForgeStage` (the piece on the dais, what is worn, the next level); `BagStrip` and `BagDrawer` with `with_tools = false` are its pickers, so a change to those two shows on both screens.
  The MERGE screen is an altar (Task 20.89): `MergeScreen` (a tab a group, `show_group(key)`), `MergeAltar` (the three pieces, the result on the plinth) and `MergeRite` (the burning; a tap or `altar.skip()` ends it, and tests must do so before they read the screen again).
  QUICK MERGE (Task 20.118): `MergeAllDialog` over `GearMerge.plan(ranks)`; only pieces not worn and at level 1, what is shown is exactly what comes. A screen opened by code has no size in its first frame: make or resize cells whose side comes from the page once it has one, and capture a screen as it opens, before anything rebuilds it.
  The Relic screen is an altar too (Task 20.91): `RelicPopup` (`_on_pick(id)`, `equip_btn`, `upgrade_btn`), `RelicAltar` (the Relic on the plinth, the three slots) and `RelicCell`. EQUIP fills the slot that is lit; twelve Relics fit without a scroll, a thirteenth needs a new row in `_place`.
  Its dialogs are boards that rise from the foot (`GearBoard`, Task 20.106): `ItemDialog` with `GearDuel` (the worn piece against this one, a row a stat), `StatsDialog` with `PipRail` (a mark a point) and `StoryDialog` (an old paper with a wax seal for each part; it is as long as the hero's longest part, so nothing scrolls).
  UPGRADE of gear is always the hammer and anvil, `UiKit.icon("upgrade")` (the owner refused the bolt there). Captures: `tools/rig/item_shot.gd`.

**The skill screen around one picture (PLAN Task 20.93, 2026-12-25):** `SkillTreePopup` puts together `SkillTreeHead` (the ribbon carries the hero's name, not SKILLS: Task 20.123), `PassiveBar` / `PassiveDialog`, `SkillTreeDetail` (the poster), `SkillActions` (buttons), `SkillCard` (the tree, always `SkillTreePopup.CARD` large), `SkillSlot` (the loadout) and `SkillMarks` (level stones, pennant).
  A long phone shares its spare height in `_share_height`. The owner's rule there: do not just stretch or centre, give a long screen something of its own. A new hero needs a `passive` list in `heroes.json` (kind = a `StatusBook` icon, name, text), its Vietnamese, and a line in `test_skill_screen` that holds its numbers to `mechanicConfig`.

**The battle panel as a hand of cards (PLAN Task 20.92, 2026-12-25):** `SkillDeck` lays out (cards three to a row, the basic attack under them, SKIP TURN beside the AP row), `SkillPlate` draws a skill's button, `DefenseFace` what stands on DODGE and PARRY; EXECUTE (`UltimateFace`, Task 20.125: the hero's ultimate as a picture, gold rim, fire behind) takes two thirds of the basic attack's row, which turns to plain stone meanwhile. A new hero needs `<ultimate id>_w.png` (`art_src/ui_skill_tree/ultimate.py`). Captures: `tools/rig/deck_shot.gd`.

**The choices between two fights (PLAN Task 20.95, 2026-12-25):** `RewardSheet` lies over the battle's bottom panel (`open` for Blessings, Curses and the modes' picks, `deal` for any cards), `PickCard` draws a card, `PickBook` writes it from the data (Crossroads, sanctuary, Blood Contract too).
  A new kind of bonus needs a row in `PickBook.BONUS`, or its card falls back to the sentence; a new event needs its scene in `art_src/ui_modes/pick_posters.py` (`POSTER_N=168`, usage in the header) and its name in `PickCard.SCENES`.
  Who turns the Blood Contract down three times in a row is now and then mocked by a skull (`ContractTaunt`, Task 20.221; lines and chance in `expedition.json` `taunts`): a new line needs its four translations and must fit two rows (`test_contract_taunt`).

**The road of a run and the turn plates (PLAN Task 20.109, 2026-12-25):** `RunRail` (the nodes as a progress bar on the top band, stage runs only) and `NodeStep` (the step to the next node); a new node type or role needs its picture in `RunRail.ICONS`. The red "ENEMY TURN" plate fills the FSM's 0.9 s rest.
  The next enemy comes in only when the last one's death has ended (Task 20.213): whatever takes his place between two fights goes through `ExpeditionOverlay.once_fallen(...)`, never a timer of its own.
  From then until his own entrance begins nothing may show or move him (Task 20.235): `UnitEntrance` alone holds his alpha and place. Film: `tools/rig/next_foe_shot.gd`.
  PARRY is a solar eclipse and DODGE a lunar one, the same for every hero (`act_parry`, `act_dodge`, drawn by `art_src/ui_icons/make_actions.py`): the owner's choice over pictures of the heroes. Captures: `tools/rig/node_gif.gd`.

**The road in every mode, the rules button (PLAN Task 20.201, 2026-12-28, specs 01 and 09):** `ModeRoad.of(em)` gives `RunRail` its plates in every mode but the Bounty (one fight): a new mode needs a branch there, a new node type its picture in `RunRail.ICONS` or `SIGNS`.
  The rules of a fight open from `RulesButton`, the twin of the "?" on the Perfect bar; its small dot blinks until it is pressed. That dot is the one exception to "one size" (the owner asked for it). Captures: `tools/rig/mode_road_shot.gd`, `rules_btn_shot.gd`.

**The end of a run (PLAN Task 20.97, 2026-12-25):** `EndScreen` keeps the fight in view and lays the result over the bottom panel, one spec for every ending (title, facts, `EndLoot` tiles, `EndGrow` shortcuts, buttons made with `EndScreen.btn`); `RunEnd` writes the campaign's, each mode overlay its own through `end_run(spec)`.
  Give nothing on it a `z_index`: it would show through the boards opened over it (Task 20.225); `show_behind_parent` on what lies below does the same.
  What drops is rolled as the screen opens and exactly that is granted (`BattleHUD._drops`): never roll again at CONTINUE. Captures: `tools/rig/end_shot.gd`.
  The loot tiles shrink to the height that is left (Task 20.132): a new row or button there needs a run of `test_end_room`.

**Damage blow by blow (PLAN Task 20.113, 2026-12-25, spec 01 section 5):** `HitChain` lands each of a skill's `hits` by itself; a skill with several needs `hitMs` in `skills.json` (the validator checks), read off its effects with `QUIET=1 tools/rig/hits_shot.gd`. Anything that listens for a blow uses `player_hit_landed`, not `player_action_impact` (once a skill).
  "The next hit" means one blow (put the bonus in the skill's `firstHit`), "the next skill" every blow (`damageMultiplier`); word the text to match, and `SkillFacts.estimate` must know it.
  The numbers stand over the head (`HitNumbers.HEAD`: a new or resized fighter needs his height there, `tools/rig/heads_shot.gd`). The owner's taste: one place, a few pixels of play, the new over the old, no sum; `HitNumbers.hold` freezes the fight for the hero's critical blow only.
  The feet too (Task 20.179): `StandLine.DROP` lets each figure down so that the front feet of both sides are level; a new or redrawn fighter needs his number, read with `tools/rig/feet_shot.gd` (look at a fight: `line_shot.gd`).
  PERFECT over the hero, the words on the two buttons and the energy a defence pays are in the same letters (Task 20.174: `DefenseWord`, `EnergyGain`, `DefenseFace`; `art_src/ui_numbers/make_words.py`): since Task 20.195 a defence says PERFECT or nothing, gold for a parry and ice for a dodge (the owner). Captures: `tools/rig/words_shot.gd`.

**Five faults of the fight (PLAN Task 20.116, 2026-12-25, spec 01):** anything timed with an enemy's attack waits on `FightClock` (`EnemyMoveDirector`) or `VfxKit.later(<node>, s, what, false)`, never a SceneTree timer: it runs on through the pause menu.
  A wrong defence is a slip and never settles a blow before it lands. "YOUR TURN" waits for both fighters to be home. A won stage has NEXT STAGE, and a first win moves Home to the stage it opened. Captures: `tools/rig/five_shot.gd`.

**The pace of a fight (PLAN Task 20.191, 2026-12-27, spec 01):** every enemy attack runs at `EnemyMoves.PACE` (0.9) of the speed its data and clips are written at: the ms in `enemies.json` are not the ms in the fight.
  Code or a test that sets `active_attack` itself passes it through `fsm.moves.shaped(fsm, atk)` (twice does no harm). Change the pace there, never with `Engine.time_scale` (many effects run on real time). Measure a round: `FOE=<id> tools/rig/pace_probe.gd`, film it: `pace_shot.gd`.

**What can be parried (PLAN Task 20.196, 2026-12-27, spec 01 "What can be parried"):** one rule, the owner's: what comes AT the hero (blade, claw, tail, stone, arrow, wave, thrown fire, magic) can be parried;
  a roar, a grab, a pouring breath, what rises from under his feet, what fills the whole field and the silver hand of the two last bosses can only be dodged. Every hit has its `kind` and `canParry` follows from it (validator, `test_parry_rule`):
  a last or heavy blow is never red for that alone. What shuts the hero in must stop at a parry (`"until": "parry"`); film a blow being parried with `tools/rig/parried_shot.gd`.

**What the place takes (PLAN Task 20.214, 2026-12-28, spec 01):** HP lost to a rule of the stage or mode as the hero's turn begins goes through `fsm.toll.owe(...)` (`StageToll`), never straight off `player_hp`: a breath after the enemy's last blow the rule shows itself (`StageTollHud`), then the HP goes.
  A new such rule needs its sheet (`art_src/rules/tolls.py`), its rows in `SHEETS`, `SOUNDS` and `TINTS` and a branch in `_on_shows`; a new hero his mouth's height in `MOUTHS`. The owner wants it clearly apart from the enemy's damage. Captures: `tools/rig/toll_shot.gd`.
  The same for what an enemy left on the hero (Task 20.242): a debuff that takes HP or AP as his turn begins goes through `fsm.toll.debuff(...)`; a new one needs its row in `DEBUFFS`, `SHEETS` and `SOUNDS`, a line in `StageTollHud.left_by` and its sheet (`art_src/rules/debuffs.py`). Film: `LEAVE=BLEED,DAZE,FEAR`.

**What a fight answers (PLAN Task 20.124, 2026-12-25):** what acts by itself says whose it is with an `ActTag` over the hero (picture and name); SKIP TURN always shows its hourglass. A sound that outlives the fight's scene must stop in `AudioManager.leave_fight`:
  play fight sounds through `play_key` / `EnemySfx`, never with a timer of their own. Test a button with a touch at its middle, not `pressed.emit()`: the AP row once covered SKIP TURN (`test_fight_answers` sweeps every button of a fight). The owner had the red thorns of Demon Thorns taken out: do not draw them again. Captures: `tools/rig/answers_shot.gd`.

**The counter from the air (PLAN Task 20.119, 2026-12-25):** the last blow dodged with a leap (`graveDodge`) and the counter earned: all four heroes strike from above (the rig clip `counter_air`, `AirCounter`, layers `counter_air_<hero id>`, spec 04); Althea stays up there and throws, the owner refused her rushing in. The clip starts at the press and its blow falls at 0.56 s, the FSM's own moment. Test: `test_air_counter`.

**A hero comes in (PLAN Task 20.140, 2026-12-25, spec 04):** `UnitEntrance` plays the rig clip `enter` once as a battle opens (not at later nodes); layers `state_<hero id>_enter`, sounds `heroes.<id>.enter`, at most 2.6 s, a tap ends it. Anchor its layers to `hero_ground`, never `point:`, or a tap leaves them behind.
  Althea steps out of a lunar eclipse (`luna_dusk` and four more in `moonlit.py`). Captures: `tools/rig/enter_shot.gd` (`HERO=<id>`), with sound `enter_sound.gd`.
  Aldric walks out of a rank of his fallen (Task 20.141: `aldric_enter.py`, `fx/muster.py`); a screen shake goes into `rig.json` `enter.shakes`, not into the layers. The owner's taste: the sword arm never goes round, the sword stays low.
  The Samurai leaps out of a pit of hell cut open in the floor (Task 20.142: `clips/enter.py`, `fx/ink/enter.py`); `enter.rise` lets a fighter come up out of the ground. The owner wants the landing heavy: stones on end, cracks, fire pressed out.
  Valeria falls into the Pit of Ash and gets up (Task 20.143: `enter` in `valeria_anims.py`, `fx/states.py`); `enter.dim` darkens the field and ends with a tap. The owner wants an entrance to tell the hero's own story, not just a cool walk.

**A hero just bought comes in (PLAN Task 20.153, 2026-12-26, spec 04):** `HeroUnlock.present` after `unlock` (list of heroes and Shop): `HeroUnlockShow`, his picture burns away (`BurningPicture`) and he makes his entrance on `EntranceStage`, a fight's arena without a fight.
  A new hero needs a row in `HeroUnlockShow.PLACE` (background, three fire colours, the sound of the fire) besides his `enter` clip and card. Home names `HeroUnlockShow` by path only. Captures: `tools/rig/unlock_shot.gd` (`HERO=<id>`), with sound `unlock_sound.gd`; test: `test_hero_unlock`.

**An enemy comes in (PLAN Task 20.145, 2026-12-25, spec 04):** the same clip `enter`, at every fight (`UnitEntrance.foe`), so it is short: 1.3 s for rank B, 1.6 A, 2.3 S, 2.6 SS; sounds `enemies.<id>.clips.enter`, layers `state_<id>_enter` anchored to `enemy_ground`. An enemy's own test must wait for it (`UnitEntrance.of(him) == null`) before it takes a turn.
  Something may stand in his place before he begins (`enter.still`, Task 20.146: a statue, a gate, a hatch) and he may climb out of the floor (`enter.pit`). `art_src/enemy_gargoyle/fx/rigpic.py` draws any pose of a 64 grid rig as clean pixels. The owner wants weight: a hand that really holds, a body that sags and is hauled up again, a dive that is steep and stopped dead.
  The Eclipsed Knight, Bloodmail, Malvok and Vaelor too (Task 20.148). The clip must end with every joint near 0 degrees, not near 360: the game blends the numbers, so the arm would spin once round (`test_enemy_entrance` checks). A sword hand that passes close to its shoulder turns the arm round behind it: lead it out in front.
  The Lantern Warlock, the Black Tide Caller and the Sunpiercer have theirs here. The owner's taste: the dead behind the Warlock only guessed at until the lantern flares; ash as a thick, dark, torn whirl, not dots or thin lines. Captures: `HERO=<id> FOE=<id> ONLY_FOE=1 tools/rig/enter_shot.gd`, with sound `enter_sound.gd`.
  Veyrath, Azkarn and Syzareth (Task 20.149) have longer ones, each length approved (`LONGER` in `test_enemy_entrance`). Veyrath lands hard and waits before he roars (Task 20.194, 3.6 s): never let a boss act right after a heavy landing. The owner's taste: a winged boss flies; nothing grows from small to large; a gate is the boss's own eclipse, not a new ring; a roar rings out on every side, uncanny. Check a full-field sheet on a wide screen (900 x 960).

**The splash and Loading screens (PLAN Task 20.114, 2026-12-25, spec 04):** the main scene is `scenes/boot/Splash.tscn`: it reads what the menus share, the sounds and the hero in use; `LoadingScreen` (by `UiRouter.go` to a fight) reads the units and effects of the run.
  New pictures under `ui/` or `items/` are read by themselves; what only one hero or one screen needs and is large must stay out (`Splash._wanted`), since `AssetLoad.kept` is never let go.
  The scripts of `scenes/boot/` name no autoload directly (tests compile them before the autoloads exist). Captures: `tools/rig/boot_shot.gd`, times: `tools/rig/boot_time.gd`.

**Memory and start-up (PLAN Task 20.115, 2026-12-25, spec 04):** a run holds every enemy it still has in store since Task 20.231 (below), letters are dropped between Home and a fight (`UiTokens.forget_letters`), and an autoload must not name a battle class: all of that code would be read before the splash shows.
  Never find a font size by trying one after the other: each tried size keeps a sheet of letters in memory; start from `UiKit.near_px`.
  Task 20.202 (2026-12-28): the names had crept back; `tests/test_start_code.py` now fails when they do. An autoload uses `FightState`, `MechCfg`, `GearStats`, or `load(path)`. Never write a bare `free()`: it does not compile in a release build (`queue_free()`), and only a release build shows it.

**From one fight to the next (PLAN Task 20.231, 2026-12-28, spec 04):** the Loading screen reads every enemy of the run (`RunFoes.ahead`, `FxWarm.run`) and shows each for a moment behind its picture; a new mode needs a branch in `RunFoes`, or its next enemy halts the game.
  Open no files in a burst during a fight (`FxFlip.warm` spreads them), and do not build the hero anew between fights (`UnitStance.stand_again`). Measure with `tools/rig/node_hitch.gd`, alone on the machine. 5-5 is over the memory budget (289 MB of 256).

**Memory given back (PLAN Task 20.154, 2026-12-26, spec 04):** what only an entrance shows goes when it ends, a fighter's sounds are in memory only during his run (`AssetLoad.sounds`; `AudioManager`'s entries hold a `file`, use `load`), and `MenuPics` lets the large pictures of Home's pages go during a fight: a new large picture of such a page goes into its `FILES`.
  Store a background at its own pixels (270 x 480). Measure with `tools/rig/mem_walk.gd` (`-- short|long|boss`, under Xvfb: headless holds no pictures). The owner keeps both forms of Syzareth in memory: do not split them again unasked.

**The tutorial and its cutscenes (PLAN Task 20.155, 2026-12-26, spec 15):** a new save goes language > cutscene > teaching fight > cutscene > Home steps > cutscene > 1-1 (`TutorialFlow`, save key `tutorial`; `Story.tscn`, opened by the splash only). Old saves are marked DONE.
  `HomeGuide` points at nodes of Home, HERO and the skill screen: after moving or renaming a button there run `test_tutorial_flow`. A changed skill or button of a fight: `test_tutorial`.
  No touch or key reaches the teaching fight but what the lesson asks for (`TutorialGuard`, Task 20.217); a step with `tell` only shows something. The Break bar is named beside it, CHOÁNG in Vietnamese ("thanh Choáng", never "thanh Break").
  The first fight that has a rule points at the `RulesButton` once (`RulesGuide`, Task 20.218); a test or capture of a fight with a rule on a save whose tutorial is done meets it unless `RULES` is in `tutorial.seen`.
  The narrator is English for everyone (Kokoro, `tools/audio/narrate.py`). The owner's taste: a gate in detail and of its own story, nothing that simply appears. Films: `tools/rig/cutscene_shot.gd`, `tutorial_shot.gd`, `home_guide_shot.gd`.

**The teaching fight's sound (PLAN Task 20.222, 2026-12-28, spec 15):** whatever halts or slows a fight by `Engine.time_scale` for longer than a hit-stop must do the same to its sounds: `AudioManager.pace` (`SfxPace`). A fight whose hero is not the chosen one sets `AudioManager.fighter`, or it is played with the chosen hero's sounds (none, for his skills).

**The ending of the campaign (PLAN Task 20.164, 2026-12-26, spec 15):** `Ending` plays once over the HUD at the first win of 5-5, after the win is in the save, and again from passage 5-5 of the chronicle; a new hero needs a row in `Ending.PARTS`, a scene `end_*`, its lines and its Vietnamese (`test_ending`).
  The owner's taste: about 30 s, a small soft sun without fire, a fighter gets up with weight, never in one frame (measure the steps between frames). Film with sound: `HERO=<id> tools/rig/ending_sound.gd`.

**The Shop around one chest (PLAN Task 20.88, 2026-12-25):** `ShopShrine` (the chest on the plinth, x1 and x10, keys used first), `ShopStage`, `ShopDoor`; the store's three pages lie behind the doors (`ShopLootboxTab.open_page`).
  Opening a chest is a scene (Task 20.232, 2026-12-28): `ChestShow` (beats), `ChestPrizes`, `ChestBox`, `ChestSparks`, all light in `chest_light.gdshader`; the pieces are in the bag before it begins. Nothing on the page repeats what came (Task 20.234, the owner). A new chest needs its row in `ChestBox.KIND` and its cells from `art_src/ui_shop/make_chest.py`.
  The owner's taste there: splendid, more than elsewhere (thick rays, coins, a wave of light, a great eclipse for SSS). A test that opens a chest closes it: `ChestShow.close()`. Films: `tools/rig/chest_shot.gd`, `chest_sound.gd`.
  The owner's rules for every screen from now on: no word on a button's rim or a card's frame (one line inside a button, a side word above it, card margins of about 40), and as few words as possible (an icon, a number or a rank badge says it).

**The settings and the pause (PLAN Task 20.100, 2026-12-25):** one compact board each (`HomeModals`, `PauseMenu`) from shared rows: `VolumeRow` (a tap on the icon turns the sound off and on), `PickTiles` (30 / 60 FPS), `DropPick` (a list that drops down).
  A new language needs `Loc.LANGS`, `Loc.NAMES` and its table; the list takes it by itself. Look at its letters in the gothic title font first (a missing letter falls back). Captures: `tools/rig/settings_shot.gd`.

**The QUESTS screen as an altar (PLAN Task 20.98, 2026-12-25):** `QuestsPopup` puts together `QuestAltar` (the day's chest on the plinth, the three gifts, CLAIM) and `QuestCard` (a daily task or a milestone). A new daily task's words must fit a narrow card in both languages (`test_daily` checks); a new milestone is titled "Name (what to do)", which the card splits. Captures: `tools/rig/quests_shot.gd`.

**The gear, 16 items in five ranks (PLAN Task 20.24, 2026-12-23):** 4 kinds a slot, one picture each, 80 items (`eq_<kind>_<rank>`; spec 10 section 3). `data/equipment.json` is generated: edit `tools/sim/gear_kinds.json`, run `tools/sim/build_gear.py`, measure with `tools/sim/gear_sim.gd`.
  From rank S up each kind also has a passive of its own (`signature`, Task 20.79: `GearPassives`, `GearHud`; spec 10 section 3): a new one needs its id in the validator, its Vietnamese and a line in `test_gear_passives`.
  Any 3 of one slot and rank merge and the player keeps one of the three kinds. This replaces the "20 items" and "3 identical items" of Phase 1 above. The RING slot reads ACCESSORY on screen.

**The enemies reworked one by one (PLAN Task 20.21, 2026-12-23):** all have new states, attacks and effects (the Skullbeak since Task 20.56) (idles kept, no number changed); how to build and what each file does is in each enemy's `design_turns.md` (Malvok: `rig/README.md`).
  The owner's rules: the weapon arm is drawn under the body and behind the head; an empty hand rises from below in front of the face, over the head, and strikes straight down; never flip, squash or spin the whole picture; no gaps at the joints; a rock or blade touches the hero in the frame the hit is settled, and a dodge clears it.
  New effects use the hero's pixel (4.96 pt), 3 or 4 flat tones, no translucent copies. After changing a clip: run that enemy's `fx/trail.py` again and retime its cues (`tools/audio/<enemy>_cues.json` and `data/audio.json`). After drawing a Veyrath sheet: `fx/pack.py` (spec 04, "Enemy attack clips and effects").

**The Lantern Warlock (PLAN Task 20.22, 2026-12-23):** a normal B enemy who stays put and summons demons (`art_src/enemy_warlock/`, read its `design_turns.md`), cut from the owner's one 64x64 picture; Demon Grasp, Imp Rush, Hellgate.
  The owner's taste for summoned creatures: gaunt, faceted, layered plates and torn hide, sharp nails; never round, smooth or like joined tubes (`fx/sculpt.py`).

**The Eclipsed Knight (PLAN Tasks 20.58 and 20.70, 2026-12-24):** a normal B enemy (`art_src/enemy_eclipsed/`, read its `design_turns.md`), the man on Aldric's left with a dead sun for a head, from the owner's four 128 grid pictures; Vanguard Cut and Pierce, Lightswallow Claw, Eclipse Fall. He opens 5-2 and 5-5 (Task 20.166) and is in the modes' NORMAL pools.
  The owner's taste: he leaps in rather than runs; knees on the stone when kneeling; and a new enemy's blows must not sound like the others' (no shared `blade` / `edge` of `beast_kit.py`).
  His plate is old iron without shine (Task 20.170): `rig/tools/matte.py` holds the level; a new part or picture of him goes through it, and the ARCHIVE portrait and `swallow` are drawn again after a change.
  Force in every motion; the sword arm natural (never behind the neck, elbow never bent backwards); effects black with a thin burning rim (`umbra`), not orange fire. A joint must not differ by a turn between two clips, or it spins: `rig/tools/check_joins.py`.

**The Black Tide Caller (PLAN Tasks 20.59 and 20.68, 2026-12-24):** a normal B caster, once a fellow of Althea, id `enemy_eclipse_cantor` (`art_src/enemy_cantor/`, read its `design_turns.md`), cut from the owner's two 64x64 pictures; Rising Tide, Undertow, Moontide, all black water. He floats over his own pool, glides as he casts, and stands upright even when stunned or dying ("không chịu khuất phục"), never kneels.
  He opens 4-1, 4-3 and 4-5 (Task 20.166), with an `atkScale` of his own in chapter 4, and is in the modes' NORMAL pools. His night is the Hollow Eclipse (Nguyệt Thực Đen), not the Black Eclipse.
  The owner refused his first version (an "Eclipse Cantor" who stood still under flat black discs): a caster must move, cloth must wave, water is torn sheets with uneven edges and a bright crest, never tubes or capsules.

**Syzareth, the last boss (PLAN Tasks 20.72, 20.75, 20.81 and 20.101):** rank SS (red, his alone since 2026-12-25), ends 5-5 (Morvane is only in the story) and is a Hard Bounty target after it (`modes.json` `bounty.late`); `art_src/enemy_syzareth/`, read its `design_turns.md`; `build.sh` rebuilds all of him, `fx/wire.py` holds his attacks.
  Two states on one rig (`RigForm`): black to 50% HP, then the twin form, where gold can be parried or dodged and silver only dodged; his change is a scene of its own (`change` in `enemies.json`, Task 20.150: no attack, no turn used up) and Syzygy is rolled, 40% of his turns after it. Since Task 20.101 (2026-12-25) both forms are the owner's 124 x 124 figure with a corona behind the skull, on the common 128 grid (`rig/tools/twin.py` recolours it into the twin form); measure a new picture's real pixel before shrinking it. Every move was remade in Task 20.75.
  The owner's taste: majestic, so legs dead still when he stands and no step back when hit; he glides, never walks; fear from stillness, then a sudden rush. Darkness that swallows light, each state in its own colours; his limbs look like the picture and never leave his body; the theme is the eclipse, not eyes; no effect cut by the edge of its square.
  His blows are a deep, distorted void that is sucked back in; short dry knocks sounded "like two pieces of wood".
  His seven attacks are new since Task 20.188 (2026-12-27): flat black with one thin line of light, and the arena's own picture bent, torn and folded round it (`fx/bend.py` and seven scripts, one an attack; sounds `tools/audio/synth_syzareth_skills.py`, `syzareth_sz_*`: do not wire `syzareth_cues.json` again, it brings the old attack sounds back).
  A sheet with `"bend"` in its meta moves what is drawn under it: `"behind": "field"` bends the arena, `"behind": "over"` the hero too (spec 04). A full-field sheet is dear: keep it at 30 fps, its sides in `<id>_wide`. A row that starts after a blow is dropped when the blow is parried: start it at the blow and let the sheet wait.
  What hangs on a rig (`loops`) is drawn inside its square picture and cut at its edge (Task 20.192): a sheet for another pixel than the rig's names it (`"cell"`), a large one goes on the picture (`"free"`). After changing a figure's grid run `tools/rig/rig_edges.gd -- <unit id> [form]`.
  The owner's taste: no scattered bits and rims, one great thing an attack does to the place itself; a giant double is his own picture dyed dark, a flat silhouette cannot be read.
  In the modes (Task 20.243, 2026-12-30, the owner: two of his three rounds, never the king): once 5-5 is cleared `ModeCatalog.guest` puts him among their bosses; where and how strong is `modes.json` `guest`, measured with `tools/sim/guest_sim.gd`. A mode that lists its bosses asks `ModeCatalog.bosses(mode, pool)`. Test: `test_guest_boss`.

**King Auremont, phase 3 of 5-5 (PLAN Task 20.160, 2026-12-26):** rank SS, the king who paid for the rite, inside Syzareth (`art_src/enemy_auremont/`, read its `design_turns.md`; `build.sh` rebuilds him). The node's `becomes` brings him (`SecondLife`, spec 04), the scenes are `KingReveal` and `KingDawn`; no mode fields him. His HP loss comes 0.1 s after the touch (`lateMs`).
  His six attacks are molten gold since Task 20.187 (2026-12-27): `fx/aurum.py` (`Gold`, `metal`, `crust`, `fall_apart`), sounds `tools/audio/synth_auremont_skills.py` (`aug_*`; do not wire `auremont_cues.json` again, it brings the old attack sounds back). What shuts the hero in is a row with `"on": "HIT"`, or a parry looks lost.
  The owner's taste: he commands with one hand, the other behind his back, never fences; hands small, cape one piece; fire that flows; a sound unlike every other enemy's. Captures: `tools/rig/auremont_attack_shot.gd`, `auremont_reveal_shot.gd`, `auremont_state_shot.gd`, with sound `auremont_sound.gd`.

**The Sunpiercer (PLAN Task 20.73, 2026-12-24):** a normal B archer who shoots from his place (`art_src/enemy_sunpiercer/`, read its `design_turns.md`), an ash servant of the dead sun, from the owner's two 128 grid pictures; Emberstring Shot, Homing Shaft, Shoot Down the Sun.
  He opens 5-1 and stands in 5-5 (Task 20.166), and the modes' NORMAL pools list him too. The owner's taste: real joints (the elbow slides level behind the shoulder as the bow is drawn, never folded in front of the chest), legs still while he stands, arrows from the sky fall straight down.
  His plate is dry ash without shine (Task 20.171): `rig/tools/matte.py` holds the level; after a change run `build.sh` and draw the ARCHIVE portrait again.

**Bloodmail (PLAN Task 20.76, 2026-12-24):** a normal B enemy with a glaive (`art_src/enemy_bloodmail/`, read its `design_turns.md`), an empty armour full of altar blood that looks for a body that fits, from the owner's one 64 grid sheet; The Loose Arm, A Fitting, Night of the Filling: it takes itself apart.
  It is met from 1-4 on (Task 20.166) and in the modes' NORMAL pools. Its rig is drawn on one pixel grid (`snap`, spec 04). The owner's taste: legs dead still in a wind-up; a giant double is the figure's own rig dyed, never a sculpted figure ("ống"); sounds from whole recordings, hardly processed.

**The Gravelayer (PLAN Task 20.157, 2026-12-26):** a normal B enemy, the easiest, a stone golem who lays the dead to rest (`art_src/enemy_gravelayer/`, read its `design_turns.md`; `build.sh` rebuilds it), from the owner's one picture; Lay to Rest, Tamp the Earth, Headstone (thrown from its place).
  It always opens 1-1; the other places are in the table of Task 20.166, and the modes' NORMAL pools list it. An `event` of an attack's effects stays silent until it is in `EnemySfx.PASSIVE_EVENTS` and the validator. A thrown thing may carry `"arc"`.
  The owner's taste: a heavy enemy leaps to a spot in front of the hero, then begins; knees bent, feet planted; a normal enemy's death at most 1.8 s; stone breaks with weight.

**The Pyre Eater (PLAN Task 20.158, 2026-12-26):** a normal B enemy, the corpse burner of the marsh with nine dead in his belly (`art_src/enemy_pyre_eater/`, read its `design_turns.md`; `build.sh` rebuilds him), from the owner's 128 grid picture; Falling Pyre (lands on the hero), Open Mouth (fire breath), Rake the Coals.
  He is met from 2-3 on (Task 20.166) and in the modes' NORMAL pools. His two voices: a deep throat, and a crowd heard muffled while his mouth is shut and let out with the fire.
  The owner's taste: skin of burnt stone, not shiny; whoever breathes fire stands in his place, the fire starts in the mouth and lies over the face, arms bent and braced. Two scripts must not write a sheet of the same name: the later one replaces the earlier without a word.

**The Welltaster (PLAN Task 20.159, 2026-12-26):** a normal B enemy, the man who drank first from the village well, a winged demon with burning green water in his hand (`art_src/enemy_welltaster/`, read its `design_turns.md`; `build.sh` rebuilds him), from the owner's 128 grid picture; A Sip, The Well Rope, The Bottom of the Well.
  He is met from 2-1 on (Task 20.166) and in the modes' NORMAL pools. Water before the hero plays on a HIT only.
  The owner's taste: wings beat in time, one stroke carries him straight to the hero and one stroke goes with each blow; a tail tapers and waves like a whip, with a hook that is seen; an entrance shows the labour (1.6 s, longer than rank B's 1.3).

**The Half-Given (PLAN Task 20.161, 2026-12-26):** a normal B enemy with a great sword, a sacrifice who got off the altar with the blade half way through him (`art_src/enemy_half_given/`, read its `design_turns.md`; `build.sh` rebuilds him), from the owner's 128 grid picture; Broken Loose, Blood Stands Up, Finish It (he stabs his own cut and the point comes out by the hero).
  He stands in 5-1 and 5-4 (Task 20.166); the modes' NORMAL pools list **thirteen**. `enter.still` may carry a fourth value, the size of a cell, for a picture that waits at an enemy's own pixel.
  A first figure from the same picture (an upright smith with fire) was refused as a whole. The owner's taste: a stance with a character of its own, no running on all fours, a great cut with both hands, one knee drawn up in a leap; black effects with a thin red rim.
  Since Task 20.172 he is matte (`rig/tools/matte.py`) and his ankles bend by themselves (`given_pose.foot()`, toes a part of their own): a stretched leg stands on its toes with the heel up.

**When a blow counts (PLAN Task 20.167, 2026-12-26, spec 01 "When a blow counts", spec 04):** HP goes 60 ms after `impactTimeMs` (`TimingController.TOUCH_MS`; the king 100), as the weapon touches the hero, for every enemy; the windows and the light on the buttons moved earlier by as much.
  A throw `"to": "hero_chest"` ends and bursts at the edge of his body by itself (`HeroEdge.EDGE`: a new hero needs his number); an effect row later than 0.05 s after the impact needs `"stays": true`. Measure a new enemy with `tools/rig/contact_probe.gd`, look with `contact_shot.gd`; test: `test_misses`.

**Who stands where (PLAN Task 20.166, 2026-12-26, spec 11 section 9):** the campaign draws nothing at random any more (`enemyPool` and `EnemyPool.gd` are gone): the table is in `tools/sim/stage_foes.py`, which writes `data/stages.json` and checks the owner's rules: no enemy twice in a stage, two stages in a row share none.
  An ordinary stage's elite is a rank B enemy made stronger; Malvok and Vaelor take turns as the finale (or as the elite before a boss). `guard` in an elite node keeps the rank A numbers, which the modes read (`ModeScale.pack`): never delete it. A new enemy of the campaign: change the table, run the script, measure with `stage_run_sim.gd`, show the owner the picture first.
  The owner wants two new rank S enemies for the finales, so that Malvok and Vaelor come back only every fourth stage: his pictures are awaited.

**The second playtest, fights and modes (PLAN Task 20.190, 2026-12-27, spec 04):** once an enemy has changed for good, the sheets of his first form and of the change leave the memory (`EnemyRigLoops._let_go`, `FxWarm.changed`), never in practice, where he turns back.
  A layer over the whole field must reach the right edge of a square screen (`FalseDawn.lay`; look with `tools/rig/dawn_field_shot.gd`). What shakes or darkens an entrance goes into `rig.json` `enter`, never into its layers. Scripts that play the modes with real taps: `build/playtest2/lau_nam/scripts/`.

**One touch, one page (PLAN Task 20.216, 2026-12-28, spec 04):** every touch passes `UiTap` first: one held button at a time, and no tap for 0.3 s after a page opens, closes or changes (DODGE and PARRY always answer).
  A new page tells of itself with `UiTap.view(self)` as it opens (`UiMotion.fade_in` does it for a STOP control that fills the screen); a change inside a page is `UiTap.turn()`. A Control that answers taps through `gui_input` calls `UiTap.hold` / `let_go` and ignores a `canceled` release (`BagStrip`). A test that taps right after a page opened waits 24 frames or adds to `UiTap.clock`.
  A button on another button (the dots of a poster) takes the touch alone (`UiRouter._alone`, Task 20.236): inside a list both would hear it. Test: `test_more_button`.

**The press state (PLAN Task 20.219, 2026-12-28, spec 04):** a held button goes under a black layer of 40% (`UiPress`, by `UiRouter` for every BaseButton); nothing shrinks. Write no pressed colour or scale of your own.
  An unseen button over a picture names it with `UiPress.face(btn, node)`; a button without a face takes `UiPress.ground(btn)`; what paints itself takes `UiPress.paint`. DODGE and PARRY keep their own look (the owner). Films: `tools/rig/press_shot.gd`.

**Eighteen faults of the playtests (PLAN Task 20.162, 2026-12-26):** the save goes through `SaveFile` (whole beside the old one, `.bak` kept, `.bad` for what cannot be read); a list of whole numbers comes back as ints.
  A win is in the save as the VICTORY screen opens (`RunEnd.victory`); nothing may wait for CONTINUE. A mode that renews remembers when a fight was begun (`_begun` in `TrialRun`, `BountyRun`).
  Back: `HomeBack` alone sets `quit_on_go_back` on Home; a new page or board only closes itself on Back. A button that spends something takes no tap for a moment after its screen opened or it was last pressed. Test: `test_playtest`.

**Azkarn, the boss of 4-5 (PLAN Task 20.110, 2026-12-25):** rank S, Keeper of the Dead Hour (`art_src/enemy_azkarn/`, read its `design_turns.md`; `build.sh` rebuilds him), from the owner's 128 grid picture; five moves, the last from half his life; the Hard Bounty on a quarter of the days after 4-5 (`bounty.late` is a list).
  A hit with `"blink": true` ends behind the hero. The owner's taste: effects of coal with a red-hot rim, each move an idea of its own, force from the whole body; a cut sounds "sweet, as one thing cut in two" (an even glide, then the heavy halves), never a shrill clash of steel in front.

**Azkarn's attacks in real coal and fire (PLAN Task 20.186, 2026-12-27):** all five redrawn (`art_src/enemy_azkarn/fx/`: `cinder.py` coal, embers, cracks; `shroud.py` the air; `lantern.py` `fire()`), sounds `tools/audio/synth_azkarn_skills.py` (`azv_*`; do not wire `azkarn_cues.json` again, it brings the old attack sounds back; wiring also writes the two `hush` layers of the last move).
  The owner's taste: a wound of its own for each move, threads that sag and snap, fire that rolls. A hit-stop holds a sheet but not the layers' clock: what must not go out in between belongs into the same sheet (the sun in `cn_shade_5`).

**The ARCHIVE tab, THƯ KHỐ (PLAN Task 20.27, 2026-12-23):** it replaced TALENTS: eight posters in four groups on a page that scrolls (Task 20.96; `PosterPage`, which the MODES share, and `ModeTile`; `art_src/ui_modes/archive_posters.py`), all built (milestones that pay once and open story parts, `ArchiveBook`, spec 03 "The ARCHIVE"; Task 20.29: achievements and records counted by `BattleTally`, practice run by `PracticeCoach`; Task 20.30: a chronicle passage per stage, an origin per Relic, `docs/story/chronicle.md`).
  The lists, the page of an enemy or hero and the practice page are papers pinned on a wooden wall (Task 20.104, 2026-12-25): `ArchivePage` (title, BACK, the phone's Back), `ArchivePaper` (a sheet of any size, a window, writing in ink) and `ArchiveStage`; nothing scrolls on a page, so a new row needs its height in `ArchiveEntry.refresh`. Captures: `tools/rig/archive_foes_shot.gd`.
  What can be taken on a page is lit (Task 20.122): `WarmLight` behind it, a red dot on its corner; taken, only a check. Test a dot with `is_visible_in_tree`, not `has_node`. Captures: `tools/rig/archive_heroes_shot.gd`.
  A tap on such a gift takes that one alone (Task 20.223: `ArchiveEntry._takes`, `ArchiveBook.claim(section, id, one)`), CLAIM ALL below takes the rest. A button that takes everything reads CLAIM ALL, one that takes one thing CLAIM.
  The achievements, records, chronicle, Relics and dictionary (Task 20.105, 2026-12-25) share `ArchiveKit` (gothic title, stone card, `Tap`, tier stones, `Banner`, `Paper`) on `ArchivePage`; a new achievement needs its `group` (a tab, `featGroups`), a new record its row in `ArchiveRecords`.
  Captures: `tools/rig/archive_books_shot.gd`; it saves the true size, while the `snap` of `buttons_screens_base.gd` presses a long screen into 16:9 (the owner took that for a broken page). Show pages on a fold, a tablet, a notch and 21:9.
  A new enemy or hero needs its row, story and portrait there, a new status its entry in the dictionary (`archive.json` `lexicon`), a new stage its chronicle passage and a new Relic its origin. Every new story follows `docs/story/canon.md`: dark, no harmed children, the voice of `docs/story/monsters.md`.

**Veyrath's night (PLAN Task 20.138, 2026-12-25):** Torn-Wing Nightfall has no black sun (he did not cause the Eclipse): `VeyrathWings` grows his own wings (`rig/great_*.png` from `art_src/enemy_veyrath/fx/great.py`: run it again if a wing of the rig changes) with the joints of the rig.
  The owner refused wings drawn anew, however detailed: a giant part is the figure's own part enlarged and dyed.

**Veyrath matte, his skills in smoke and the dead (PLAN Task 20.184, 2026-12-27):** `rig/tools/veyrath_matte.py` holds his shine (LEVEL 1): a new part goes through it, then run `fx/great.py` and draw the ARCHIVE portrait and the posters again. All seven skills are new: smoke, skulls and bone hands from `fx/shroud.py`, solids (coffin, gravestones, the reaper) from `fx/solid.py`, wired by `fx/wire_shroud.py`; sounds `tools/audio/synth_veyrath_skills.py` (`vn_*`; do not wire `veyrath_cues.json` again).
  The owner's taste: hands of the dead with real joints, pointed and chipped, few of them and none over the hero; not a skull for every image (he took an iron coffin instead); pink only as a thin line where the blade touches.

**Valeria Veyr (PLAN Task 20.26, 2026-12-23), the second rank S hero, 3,600 Gems:** mechanic `crimson` (`CrimsonCombat`, spec 01: Crimson Marks that never fade, the Corrupted form at 50% HP or by Ashen Awakening), 13 skills, two sets of pictures on one rig (`RigForm`).
  Read `art_src/hero_valeria/design_turns.md` first; everything is rebuilt with `<venv python> -I art_src/hero_valeria/build.py <work dir> <project> [rig|fx]`. Since Task 20.90 (2026-12-25) she is the owner's 64 x 64 pictures at every hero's pixel, with a long sword (in guard its point is above her head) and no scarf. Left and right are the character's own.
  Her clips and effects still count in units of 4.254 pt, a cell is 7/6 unit (`fx/fxkit.py`). The belly, waist and hip are one picture for every pose (`BODY` in `rig/tools/edits.py`): the owner refused a belly that changes when the arms leave the body, and gaps at hips or armpits.
  Her head is 13 cells, smaller than in the picture (Task 20.173, `rig/tools/small_head.py`): after a change of the figure run `portraits/make.py`, the three poster scripts and the skill pictures again.
  The Corrupted form (Task 20.65): HP held at 50% or less, healing over it becomes damage; its effects are recoloured by `karma_fx.json` `tones`, the change is `fx/abyss.py`, and `AbyssAura` is the dark that rises behind her.
  What it adds just now stands beside its icon (Task 20.131): a status whose number must be read at a glance gives `show` in its `StatusBook` row.
  Sounds: every cut is the owner's recording `vv_slash`; the effects (since Task 20.185 `tools/audio/synth_valeria_skills.py`, `va_*`: do not wire `valeria_cues.json` again) must be deep, bursting and dry: no ringing metal, no chimes, no echo.
  Her 12 skills and ultimate are new since Task 20.185 (2026-12-27; old | new names there, the ids kept): `fx/trial.py`, `fx/ash.py`. New data: `hitShare` (the weight of each blow), `gone`, `front`, `bow` (`EnemyBow` bends a tall enemy down to her hand) in `skills.json`; `stark` (`StarkFx`, a two colour frame), `worldCut`, `"not": "dark"` in `karma_fx.json`.
  The owner's taste: force gathered, then an explosive rush; every skill an action no other hero has; nothing conjured, little blood, no light blades like crystal or fire; the same stones in every skill, never cut by their sheet or over her face; the last blow the heaviest; a name says what the move does. Show a grab on a low, a tall and a flying enemy.

**Althea's sounds (PLAN Task 20.36, 2026-12-24):** 17 CC0 recordings from Freesound mixed into sounds of her own by `tools/audio/synth_althea.py` (spec 04). A spell's burst is drawn in, opens in some 10 ms, growls deep and dies away: never a
  low body that falls in pitch or swells again ("bubbles"), never struck at once and gone in 0.15 s ("a drum"). Download only CC0, and ask first. A sound layer may carry `minStacks`.
  Since Task 20.175 (2026-12-26) her 15 moves have a new set, `lu_*`, by `tools/audio/synth_althea_skills.py` (only her entrance and parry keep the old one; do not wire `althea_cues.json` again). The owner's taste now: literal and hardly processed, "thiên thạch ra tiếng thiên thạch,
  chém tiếng chém"; the moon is a far choir under a silver shimmer. The raw Mixkit files must never go into git (their licence); the list is in `art_src/hero_althea/sound/mixkit/README.md`.
  Effect layers run on real time: a sound's delay is the layer's `t` in ms, no hit-stop added. A critical blow holds the picture, and `AudioManager` waits with it (`held`), so a long skill needs a file a blow, not one file. Check with the picture jumps of a film, not the CLOCK lines.

**The voices of the ultimates (PLAN Task 20.198, 2026-12-27, spec 04):** each hero calls the ultimate's name as it begins (`callout_*`, `tools/audio/synth_callouts.py`, Kokoro): a woman in Japanese for the Samurai, Aldric with his legion answering, Althea with breath, Valeria out of the scream of her change, a voice for each of her forms (layer field `form`).
  An ultimate renamed or a new hero needs its voice made again. The owner's taste: heroic means raised and shouted, never read.

**The face in the slash (PLAN Task 20.200, 2026-12-28, spec 04):** as an ultimate begins, a slash opens across the sky behind both fighters and the hero's painted eyes look out of it (`UltimateCut`, `cutin_slash.gdshader`); it closes to a line that flies at the enemy. Nothing waits for it.
  A new hero needs a painting in `art_src/hero_pictures/source/`, a row in `make.py` (what stands in the middle, the avatar's square, the two eyes) and the rows it prints, and a stuff of his own in `UltimateCut.LOOK` (a `kind` of the shader). The owner makes the paintings himself: write him the prompt. Captures: `tools/rig/cutin_shot.gd`.
  The owner's taste: a blade's shape, not an arrow; the eyes, not the whole figure; never over the whole screen or the button panel.
  All five paintings are new since Task 20.244 (2026-12-30). A replaced one needs its eyes, middle, squares and gammas read again in `make.py`, the tables it prints, its zoom in `LOOK` (by the distance of the eyes) and `HeroArt.FACE_X`.

**The warning cues and parries (PLAN Task 20.77, 2026-12-24):** the PARRY cue is a bright tap of steel, the DODGE cue a dark growl with low iron; Althea and Valeria have parries of their own (`tools/audio/synth_parry.py`, spec 04).
  Althea's is new since Task 20.177 (2026-12-26): the shield is a full moon (`luna_guard.py`) that wanes into the counter's crescent, the sound rings and echoes (`synth_althea_parry.py`; the owner: "như parry của game Sekiro"), and the shared Perfect chime is off for her.
  He refused heavy stone, dry cracks and any sound before the touch there. Let him hear a parry without the counter behind it, and at the game's own loudness: a sound at 0 dB comes out at about 0.71 in a film.

**Aldric redone (PLAN Task 20.37, 2026-12-24):** round 3 replaces the clips and effects of Task 20.3 and his placeholder sounds. His rules: arm and blade in one line, slim slashes that start with the cut, little blood, forceful blows ("mạnh hơn nữa"), scenery in layers with fine detail;
  soldiers and giants are the hero's own picture. His sounds: heavy but clear (no mud at 170 to 480 Hz), dry, no boots while he runs, and a blade never carries an explosion ("a cannon"); a beat of silence before the biggest blow.
  Since Task 20.178 (2026-12-26) his 15 moves have a new set, `ad_*`, by `tools/audio/synth_aldric_skills.py` (literal Mixkit recordings, a file a blow; raw mp3s never in git); `al_*` only serves his parry, entrance and the cutscenes: do not wire `aldric_cues.json` again.
  He wants the hammer very heavy and the counter deep and ringing on, unlike the other blows.
  A hero may have his own parry: `heroes.<id>.parry` in `data/audio.json`. A `hitStop` slows the clip but not the effect sheets: one short one at most, on the last blow. `RigSwap` hides a part by `self_modulate.a`, not `visible`.
  Since Task 20.139 (2026-12-25) nothing in his skills is magic: walls, ranks, forge, swords and the giant are his fallen legion, out of the violet ash on his plate (`art_src/hero_aldric/fx/ash.py`: `Body`, `still`, flakes that go home to him). No golden light, sky or sun for him; new sheets go through Althea's `few.py`, then `pack.py`.

**The modes checked, a rules button (PLAN Task 20.39, 2026-12-24):** the scroll beside the "?" of the Perfect bar (Task 20.201) opens `RunSheet` (the rules from `RunBook`; only in fights that have some), a tap on the Perfect bar explains it; both pause the fight. Set a mode dialog's title with `ThemeHelper.fit_title`, never `.text`
  (spec 09 section 1). The modes' old smooth effects are all redone in pixels: the two Treasure traps, the Burning Floor, the five Survival auras and the Treasure map (Tasks 20.41, 20.42, 20.44, 20.45; `art_src/traps/`, drawn by `TrapFx`, `AffixFx` and `TreasureMapArt`). A sign over an enemy must show what it does (blood, energy running out), small and slow.

**The one red dot (PLAN Task 20.180, 2026-12-26):** whatever waits is marked with `RedDot.on(<button or card>, lit)` and nothing else: a red stone that glitters, one size, lying over the top right corner, no "!" (the owner). Never move or resize it for one screen.
  It reaches 16 past the corner: the parent must not clip its contents, and a scroll whose cards carry dots goes through `RedDot.room(scroll)`. Captures, with a check of every dot: `tools/rig/red_dots_shot.gd`.
  Nothing is spent on a hero who is only on trial: every way into his skill screen asks `HeroWaits.has_skills` first (Task 20.226).

**A hero to try, on Home (PLAN Task 20.227, 2026-12-28, spec 02):** `HeroTrialBtn` under DAILY and its `HeroTrialBoard`; everything about a trial is asked of `HeroTrial` (`offers`, `running`, `left`, `start`), its data `heroTrialSeconds` and `heroTrialFrom`.
  It carries no red dot, and trials have no daily limit (the owner). A phone has no ad plugin yet, so every ad there reads OFFLINE. Captures: `tools/rig/home_trial_shot.gd`.
  A dot on Home is asked of the same function that marks the thing inside (`HeroWaits.skills`, Task 20.224), the page opens on that thing, and Home reads its dots again when the page closes; it stays lit until the thing is done (the owner). Test: `test_red_dots`.

**The MODES screen (PLAN Tasks 20.53 and 20.94, 2026-12-25):** posters in three groups, TODAY, THIS WEEK and NO LIMIT (`ModesTab`, `ModeTile`): the whole poster is the button, an emblem and a number in its corner, a red dot (`call_out`) when something waits; the rules are behind the three dots (`MoreButton`, large with a gold rim since Task 20.233; `ModeInfoDialog`; spec 09).
  Posters grow with the width and the page scrolls; never fit them to the height. A new mode needs a poster: `art_src/ui_modes/posters.py`, painted from the game's own figures, and its cell in `ModePoster.CELLS`.

**The harvest of a claim (PLAN Task 20.121, 2026-12-25, spec 02):** everything paid outside a fight flies into the wallet: `var was: Dictionary = Harvest.purse()` before the claim, `Harvest.play(self, <rect it came from>, was, <currency id -> chip>, <gear or Relics>)` after it. A new place that pays must do the same, and gets a case in `test_harvest`.
  A screen that writes its chips again asks `Harvest.shown(cur, real)`; a test or capture that reads a screen at rest calls `Harvest.finish()` first. A chip the screen lacks hangs down at the right edge by itself. Captures: `tools/rig/harvest_shot.gd`.
  It sounds by itself too (`HarvestSound`, Task 20.152, spec 04; data `audio.json` `harvest`): a new currency needs its takes in `land`. The files come from `tools/audio/synth_harvest.py`; film with sound: `tools/rig/harvest_sound.gd`.

**The small boards over Home (PLAN Task 20.107, 2026-12-25):** the AFK chest and the "+" of the wallet are a `PlinthBoard`: one picture on the candle plinth (`PlinthPicture`), the ads left as gems (`AdPips`), X in the corner.
  Two buttons side by side have the same height. The rules and Perfect sheets of a fight keep their plain list, the owner's choice; every dialog closes with the red X in its corner. Captures: `tools/rig/small_boards_shot.gd`, `run_sheet_shot.gd`.

**The pages before a mode starts (PLAN Task 20.102, 2026-12-25):** each is a scene of its own on `ScenePage` (`BountySheet` papers on a wall, `TrialSheet` a tower, `BossRushSheet` war banners, `TreasureSheet` three gates, `CursedPicker` stone tablets): laid out by hand in `_lay(size)`, no scroll, long rules only in `SceneNote` after a tap.
  Scenery: `art_src/ui_modes/scenes.py` (usage in the header), its cells in `ScenePage.CELLS`. Captures: `tools/rig/prep_shot.gd`.

**The events of a run (PLAN Task 20.103, 2026-12-25):** the cursed chest, the merchant, the altar and the Abyss's milestone are an `EventBoard` (`ov.open_board(spec)`; the spec is in its header): the thing stands in the fight where the foe stood, tiles and one plate lie on the bottom panel.
  A new event needs its thing in `art_src/ui_modes/event_props.py` and its name in `EventBoard.PROPS`. The owner's taste there: things of the ruins (cut stone, oak, iron, candles) at the backgrounds' pixel, about as tall as the hero or less; never an icon drawn large. Captures: `tools/rig/event_shot.gd`.

**First-win rewards and Torches (PLAN Task 20.181, 2026-12-26, specs 02 section 2b and 12 section 4c):** a stage pays much at its first win (`StagePay`, `economy.json` `stageRun`) and 10% of its Gold after it: the owner wants no farming in the campaign, so new income goes to the modes, the daily tasks or first wins.
  A run from 1-5 on costs a Torch (ĐUỐC, `Torches`; five, 30 minutes each, two ads a day; 1-1 to 1-4 are free, `freeUpTo`): any new way into a stage asks `TorchBoard.enter(host, ch, st)` first. Every screen writes amounts short (`UiKit.fmt_short`); a test that reads a chip compares with that. A game closed in the first fight of a run gives the Torch back at the next start (`owed`, Task 20.189). Captures: `tools/rig/torch_shot.gd`.
  The owner's taste: a number instead of five pictures; an icon even on both sides and whole inside its button.

**Hero levels (PLAN Task 20.40, 2026-12-24, spec 14):** level 30 at most, a point a level for ATK / HP / DEF / crit on the STATS screen, gifts on the hero's ARCHIVE page. Experience is shown only at the end of a run:
  a new result screen goes through `ExpeditionOverlay.end_run(spec)` (Task 20.97), which shows it. Any code that builds a hero's fight stats goes through `CombatFormula.load_hero_combat_stats`, which adds the points.
  The owner wants such effects natural: light that grows and dies, fire that flows; no rings, turning rays, white flashes or shakes there.

**Althea's effects (PLAN Task 20.43, 2026-12-24):** all fifteen redrawn as moon magic in `art_src/hero_althea/fx/moonlit.py` (sheets `luna_*`, one block of the header per move, with its beats); draw, then `few.py` (256 colours), then `art_src/enemy_veyrath/fx/pack.py` on a folder with only those sheets.
  The older `sovereign.py`, `waning.py`, `wick.py` and `smooth.py` are now only its helpers. His taste: strong and large but not busy (few shards and rings), wakes that flow and thin out, real chains with weight, gold fire that dies violet (brown looks like mud), nothing over her face or body.
  Force comes from speed gathered before the blow, a beat of darkness (`dim`) just before the last one, fire along the cut, cracked floor and thrown stones. A hit-stop halts a sheet but not the layers' timers: count it off in a sheet that runs through one. `CURSED=1` in `althea_sound.gd` films the layers that need her curse and mark.
  Her eclipse is the moon's (Task 20.136): silver moon, blood moon, a dead moon with a thin silver rim; never a black disc in a crown of fire, a bead of light or a gold burst (those are the sun's).

**The enemies' sounds (PLAN Task 20.47, 2026-12-24):** all eight redone from CC0 recordings (`art_src/enemy_sounds/`, `tools/audio/beast_kit.py`, spec 04 "The enemies' sounds"), a voice of its own for each. His taste for a cut: a hard edge clearly in front, real weight behind it, something ghostly in the wind;
  for a voice: deep, thick, torn, dark, never a plain animal. A cue starts before its contact (its lead is in the manifest's `moment`): after changing a clip, retime it and look at the frame it lands on.

**The Samurai's effects (PLAN Task 20.52, 2026-12-24):** 13 skills redrawn in ink and hellfire (`art_src/hero_samurai64/fx/ink/`, its README says which script draws what; pack the sheets after drawing), Twin Slash kept. His taste: black strokes edged with deep dark red fire (orange only in the core), solid rolling fire,
  figures carved in faceted blocks in the hero's 3/4 view (`oni3d.py`), never tubes, the weight thrown forward in a blow. The sheathing of every clip is made by `noto()` in `build_rig64.py` (table `NOTO`: the click of each clip; the `hs_sheathe` cue goes 170 ms before it). A clip must end with every joint near 0 degrees, or the arm spins while the game blends to idle. A clip with the sword in the scabbard hides both `blade` and `blade_in` (Task 20.126); the scabbard stays still while he stands (a swaying one was refused).
  A sheet that no effect layer names must be written in the skill's own data (`warm` for those the code plays), or it is not loaded with the battle.
  The ground Asura Realm splits seals right after the blow (Task 20.230): left open for the realm's three turns, the owner twice took it for a fault. The icon and the blade tell that it lasts. Film: `tools/rig/realm_floor_shot.gd`.
  Hellrend (Task 20.144): the cut catches half open for a beat (`pierce.catch`) before it bursts, and its own slow gate (`pierce.gateFx`) shows the pit and the hands; `tailMs` makes an action longer after its blow.
  Sounds (Task 20.147): `tools/audio/synth_samurai_skills.py`, each file placed by `AT` on the picture's beats; the slash, the sheathing and the ultimate are the owner's and stay. His taste: more force, iron chains clearly heard, near silence before a burst. Films with sound: `tools/rig/samurai_sound.gd`.
  A skill that costs AP and shows a blow must do damage by itself (Task 20.228: Netherworld Step did 0 without Karma Fire; now 1.2 ATK and the blast).
  His skills were renamed in Task 20.165 (the old | new list is there): ids, file names and older notes keep the old words (`rush` is Hellrend, `pyre` Heavenfire Descent, `body` Oni Possession).

**Names that say what is seen (PLAN Task 20.197, 2026-12-27):** every name was held against its story and its move (old | new list there; ids kept). The Samurai is "Samurai Hỏa Ngục" in Vietnamese, his title The Last Seal Keeper; one status, one word: Shield is Khiên, Ward Màn Chắn, Counter Phản kích.
  A new name fits the story and what the move shows, English first, and the Vietnamese says the same; when a move is redrawn, look at its name again. A name the code puts in capitals goes through `Loc.up`, never `.to_upper()`.

**Chapters 4 and 5 (PLAN Task 20.57, 2026-12-24):** the lunar and the solar eclipse, 5 stages each (30 in all), after 3-5; each has a rule of its own (`SkyRule`, `SkyHud`, spec 06: the moon's phases, the black flames) and a stage `background`.
  Azkarn ends 4-5 (Task 20.110; Ysmera is only in the story), Syzareth ends 5-5, the Black Tide Caller leads chapter 4 (and also meets the hero in chapters 1 to 3), the Eclipsed Knight chapter 5 (Task 20.58; since Task 20.166 they open only some of its stages). After any of them comes in, solve the numbers again (`tools/sim/ch45_ramp.py`, spec 11 section 7b).
  A new chapter needs nothing for old saves: `SaveMigration.open_next_stage` opens the stage after the last cleared one.

**The daily login (PLAN Task 20.67, 2026-12-24):** a 28-day calendar (`RetentionSystem`, `DailyLoginPopup`), gifts for total days, a pick-one gift on day 28 and five daily tasks (`DailyTasks`, on the QUESTS screen; spec 02). No streaks: a missed day is never lost.
  The owner's goal: a player of 30 minutes a day who watches every ad earns about 2,500 Gems in the first 5 days; check it with `tools/sim/gems_first_days.py 30 20` after any change to Gems. A new daily task needs a row in `economy.json` `dailyTasks.pool`, its Vietnamese title and a `DailyTasks.note`.
  Since Task 20.99 (2026-12-25) the calendar is one page: a `DayCell` a day, a row a week, the great gift at its right; day 28 deals three cards (`DailyPickDialog`); a calendar of more than four weeks needs new heights in `DailyLoginPopup._place`.

**Open, in the owner's order:**
1. **Pixel 3:** the bot ran clean there on 2026-12-22 at 60 fps; the 30 fps setting and a Samurai fight are not measured yet.
2. **Real sounds:** Diêm La Trảm (Yama's Slash) has the owner's own sound since 2026-12-22 (its gathering is mixed by `tools/audio/synth_samurai.py`, Task 20.71) and Heavenfire Descent sounds of fire only, without his slash (same script, Task 20.117), and Valeria, Althea, Aldric and the ten enemies have theirs. The Samurai's skills have theirs too (`synth_samurai_skills.py`); what is left is to hear them on a phone.
3. **Aldric:** his unlock price, and a balance sim of his numbers (all temporary).
4. **Azkarn on a phone:** look, sound and the frame rate of The Ninetieth Beat.
5. **Performance, what is left:** in a fight p95 21.7 ms (budget 18): the full-screen moments of the ultimates, the skill deck coming back after one; outside a fight hitches 2.0 a minute (0.5): the first SHOP tap, opening UPGRADE, RETRY BATTLE, changing hero.

`docs/TODO.md` has the full list.
