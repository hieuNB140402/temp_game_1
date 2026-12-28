# 13 — Language (redesign phase 4B, 2026-12-21)

English is the default language; Vietnamese is chosen in Settings (the drop-down list under the frame-rate choice, `DropPick`, filled from `Loc.LANGS`) and saved (`settings.language`: "en", "vi", "ja", "ko" or "de"). The choice rebuilds Home in the new language (it only exists on Home, never mid-fight).
The owner approved the English names of all 30 skills and the shared terms (Karma Fire, Ash / Inferno / Purgatory stance, Asura Realm, Mark, Armor Break, Bleed, Weak, Shield, Atk Up, Counter) on 2026-12-21; character names (Aldric Veyr, Malvok,
Vaelor, Veyrath) stay the same in Vietnamese, everything else is translated (Hellfire Samurai is Samurai Hỏa Ngục since Task 20.197).

## How it works
- **English text is the key.** `data/i18n/vi_*.json` are flat tables `{"English text": "Vietnamese text"}` (keys starting with `_` are notes). `autoload/Loc.gd` (`class_name Loc`, static, no node) loads every `vi_*.json` once, installs them as a Godot `Translation`
  for the locale "vi" and sets the TranslationServer locale. `data/i18n/keep.json` lists texts that are the same in both languages (`keep`) and single words that stay English inside Vietnamese text (`words`: AP, HP, ATK, DEF, Break, Parry, Dodge, FPS...).
- **Plain literals translate by themselves.** A Label, Button or RichTextLabel that shows an English literal as it is (a `.tscn` text, `label.text = "CLAIM"`, a data text such as a skill name or a relic description) is translated by the engine when the locale is "vi".
- **Built texts go through `Loc`.** A `%` format, a concatenation, `to_upper()`: translate the template first, then fill it: `Loc.t("%d KEYS   SAVE %d%%") % [n, pct]`, `Loc.up(name)`, `Loc.n("%d MAP", "%d MAPS", n)` (Vietnamese has no plural: both
  English forms map to one text), `Loc.tc(context, text)` for the same English word with two meanings (table key `context|text`), `Loc.fill(template, values)` for `{placeholders}`. A line made of data texts translates each part before it joins them.
- **Save and start:** `SaveManager._ready` applies `Loc.set_language(Loc.saved(data))` before any screen is built; the Settings row calls `Loc.choose` (saves, applies) then reloads Home through `UiRouter.go`.
- **Tools:** `BLADE_LANG=vi` in the environment switches a headless or capture run to Vietnamese (`Loc.apply_env`). `tools/i18n/extract_data.py` lists the 325 data texts, `validate_i18n.py` checks the data tables (missing, placeholders, conflicts),
  `scan_code.py` / `validate_code.py` list and check the string literals of GDScript (`data/i18n/code_ignore.json` holds the literals that are not player text), `LocAudit.gd` finds texts still English on a Vietnamese screen (the capture scripts print `LOCMISS <screen> | <text>`;
  `tests/test_loc.gd` runs it over the screens). A new English string needs one table entry in the right file: `vi_data_a.json` skills / tree / heroes, `vi_data_b.json` gear / stages / quests / relics / enemies, `vi_data_c.json` blessings / events / modes data,
  `vi_home.json`, `vi_battle.json`, `vi_modes.json` for the code.
- **Fonts:** the UI fonts (Grenze Gotisch for titles, Grenze for text and numbers) have every Vietnamese letter (checked with `Font.has_char`). Vietnamese is 20 to 30 percent longer: layouts were checked with `BLADE_LANG=vi tests/test_layout.gd` and captures.

## Content owned by the data tables
Skills and the skill tree were Vietnamese; the JSON now holds the English and `vi_data_a.json` the old Vietnamese verbatim. The four relic descriptions that mixed languages are rewritten. English source fixes made on the way: "Standard Key" is "Normal Key" everywhere,
stage 3-3 is "Lantern Grave", the quest "Own 3+ Reliquary Gear" is "Own 3+ Gear". Vietnamese words for the game's nouns are in the glossary of the phase (Gold = Vàng, Gems = Đá quý, Hell Ember = Tro Địa Ngục, Relic = Thánh vật, Blessing = Ân phước, Curse = Lời nguyền,
chest = rương, Abyss = Vực Thẳm Vô Tận...); rarity tags are THƯỜNG / HIẾM / SỬ THI.

## Japanese, Korean and German (Task 20.199, 2026-12-27)
- **Languages:** `Loc.LANGS` = en, ja, ko, de, vi. `Loc` loads the table of the language in use only (`data/i18n/<lang>_*.json`, 13 files, 1,781 entries each: the 12 of Vietnamese and `<lang>_names.json`, the texts that Vietnamese leaves in English through `keep.json`).
  A new or changed English text needs its entry in **all four** tables: run `python3 tools/i18n/validate_lang.py all` (missing entries, placeholders, their order) beside `validate_i18n.py`. The game starts in English and the first question lights no language; the phone's own language is not read (the owner, 2026-12-28). `Loc.LANGS` is the order of both lists: English first, Vietnamese last.
- **Fonts:** `CjkSans-Bold.otf` and `CjkSerif-Bold.otf` stand behind the Latin fonts as fallbacks (`UiTokens`) and hold only the letters the tables use. After any change of a ja or ko text run `<venv python with fontTools> tools/i18n/make_cjk_fonts.py`, then import; `tests/test_loc.gd` names a letter that is missing.
- **Numbers:** `Loc.comma_decimal()` (vi, de: 12.000 and 0,8; the others 12,000 and 0.8). `Loc.is_cjk()`: no spaces between words. `Loc.noun(text)` keeps the capital of a German noun where the code lowers a word inside a sentence. `Loc.up` turns the German sharp s into SS.
- **Colour words** of the skill texts: `data/skill_terms.json` has the words of each language; `SkillText` builds its patterns again when the language changes.
- **Room:** German is the widest. The last row of the STATS board takes one smaller size for its three words; narrow cards got short German words ("Aussetzen", "NEU", "CRIT-DMG", "Exekutionen"). Look with `BLADE_LANG=<lang>`: `tests/test_layout.gd`, `tests/test_daily.gd`, `tools/rig/buttons_screens_[a-f].gd` (they print LOCMISS and CUT), `lang_board_shot.gd`.
- **English everywhere (the owner):** the drawn words PARRY, DODGE and PERFECT of a fight, and the narrator. Not read by native speakers yet.

## Your area (the workers add a paragraph each)

**Home, Shop, Hero tab, popups, UI kit and autoloads (`data/i18n/vi_home.json`).** Plain captions (nav tabs, CLAIM, CLOSE, slot names, the .tscn texts of the popups) are table entries only. Built texts go through `Loc`: `Loc.t("%d KEYS   SAVE %d%%")`, `Loc.up(name)` for hero and chest names,
`Loc.t(rarity)`, `Economy.label` (translates the currency name, so the Daily Login tiles and weekly tiers read "300 Vàng"), `GearInfo.item_name` / `hero_name` (already translated, safe to put in a sentence), `RelicVault.describe` (translates the data template, then fills it), `SkillTreeManager.can_unlock` reasons,
the mode names `ExpeditionManager._begin_mode` stores. The upgrade relief ad names only what is missing (never "+0 gold"). Layout: `UiKit.fit_font(label, room, max, min)` shrinks a one-line label to its room (the stage banner, the Shop buttons through `ShopButton._fit_label`);
skill-tree nodes use a size 2 smaller and 10 px of side padding (`PixelKinds.tinted(..., pad_x)`) in Vietnamese only. `tests/layout/LayoutCheck.gd` measures the text a label draws (`atr(text)`), not the English key, so `BLADE_LANG=vi tests/test_layout.gd` is meaningful.
Not translated on purpose: ids and node names (`data/i18n/code_ignore.json`), placeholders the code overwrites in the .tscn (`"Ready"`, `"x2 REWARD (AD)"`, `"Weekly Ads Watched: 0 / 10"`...), the QA-only toggle is translated but only shown in QA builds.

**Battle (`scenes/battle/*.gd`, `BattleScene.tscn`, `data/i18n/vi_battle.json`).** The cue words, status chips and HUD calls are table entries; the built ones go through `Loc` (`Loc.t("BLEED x%d") % n`, `Loc.up(skill_name)` for the banner and the hold card, `Loc.n("%d turn", "%d turns", n)`, `Loc.tc("karma", "ARMOR BREAK %d")`).
The 21 Vietnamese literals of the Karma and Veyrath HUDs are English keys now (`ASH STANCE`, `ASURA REALM`, `SHIELD x%d`, `FLAME BODY %d`, `REVERSE SCALE!`, `MARK %d`, `GUARD`...) and the old Vietnamese is their table value; the samurai keeps "Vỡ Giáp" (context `karma`), Aldric's chips say "Giảm giáp" and "Giáp ảo" like his skill texts.
Text drawn by `_draw()` (the BLEED / RUST / MIASMA / BLINDED / FEAR chips) measures the translated word. Layout: `BattleThemeHelper.set_banner` shrinks the banner font to the plaque (down to 20), `fit_title` does the same for modal titles (Crossroads, Blood Contract),
`BattleHUD._spawn_floating_text` widens a long floating text to both sides and keeps it on the screen, `BastionHud` keeps both chip rows on the screen. `BLADE_LANG=vi tools/rig/s2_battle_vi.gd` (karma, bastion, malvok, veyrath, cues) and `tools/rig/s2_screens_d.gd` capture the battle in Vietnamese and print `OFFSCREEN` / `LOCMISS` (the translated text is audited).
Stale texts fixed: "REVIVE [WATCH AD]" (no VIP), the revive description lives in the scene, the Bastion counter hit is "Bastion Counter", the fallback hero name is "Hero".

**Modes (`scenes/modes/*.gd`, the mode cards and sheets of `scenes/home/`, `data/i18n/vi_modes.json`).** The card captions, sheet titles and buttons are table entries; every built line goes through `Loc` (`Loc.t("%d/%d CLAIMED TODAY  •  NEW BOUNTIES IN %s") % [...]`, `Loc.n("%d MAP LEFT TODAY", "%d MAPS LEFT TODAY", n)`,
`Loc.up(name)` where a data name is upper-cased, `Loc.t(rarity)`). A reward line (`TrialRun.reward_text`, shared by Bounty, Boss Rush, Survival and Trial) translates each currency word; time spans (`GameClock.span_text`) are table entries too ("3D 4H" is "3NG 4H": NG day, H hour, P minute).
Texts that Run classes build and cache are built in the player's language: `BountyRun._pool` formats the condition texts (`Loc.t(template) % n`), the board's `name` is the translated enemy plus epithet, and the board cache key holds `Loc.lang()`. The Boss Rush title is `Loc.t("%s RUSH") % Loc.up(variant)`.
Stale English fixed: "GOLDEN KEY" is "SPECIAL KEY" (the Shop's word; `tests/test_bounty.gd` pins it), "%d hits taken" has a singular, and the Treasure merchant's relic toast fills the {placeholders} (`RelicVault.describe`) instead of showing the raw template.
Layout: `ModeCatalog.fit_line(label)` (Vietnamese only) steps the font of a one-line row label down to its width (never below 20) and back up when it widens: the Bounty, Boss Rush and Trial rows use it. `BLADE_LANG=vi tools/rig/loc_modes_shots.gd` captures what the button captures do not reach (the hold cards, the call at the start of each mode's fight, the altar).

## Owner decisions (2026-12-21)
Althea (2026-12-22, `data/i18n/vi_althea.json`): her English names are the design doc's, the Vietnamese ones approved as proposed (Moonwick = Đốm Trăng, Hexburn = Lửa Nguyền, Moonmark = Nguyệt Ấn, Ward = Màn Chắn).
Valeria (2026-12-23, `data/i18n/vi_valeria.json`, her story too): Crimson Mark = Huyết Ấn, Corrupted form = Hắc Hóa, Ashen Awakening = Tro Tàn Thức Tỉnh, The Last Heartbeat = Tuyệt Mạch Nhất Trảm; the other skill names are in PLAN Task 20.185.
The 30 English skill names and terms: approved as proposed. Character names stay; everything else is translated (Hell Ember = Tro Địa Ngục). A language change reloads Home. Numbers: English 12,000, Vietnamese 12.000 (`UiKit.fmt_int`). Two terms differ per hero on purpose, as the old texts had them:
Armor Break is VỠ GIÁP (Hellfire Samurai) and GIẢM GIÁP (Aldric); Shield is KHIÊN for both, Ward is Màn Chắn and Counter is Phản kích everywhere (Task 20.197) (`Loc.tc("karma", ...)`).
