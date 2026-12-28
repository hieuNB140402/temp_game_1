# 10 — The redesign of 2026-12-21: ranks, gear, chests, shop, pacing, combat targets, language, button roles

The owner's brief (12 points) and the answers to 5 rounds of questions, written down before any building. **Every number marked
TBD comes from a sim and goes to the owner before it lands** (CLAUDE.md: "Numbers need approval"). Work goes in phases; each
phase ends in a demo or a sim sheet, the owner's "Duyệt", then the port, then the suites and the bot. Old saves are wiped (the
game is not released); there is no migration.

## 1. Goal and pacing

- Everything the game offers is unlocked in **about 1 month at 1 to 2 hours a day** (30 to 60 play hours). 1 to 2 hours must
  never unlock everything (today the two skill trees, 282 Hell Ember + 10,340 Gold, come after 25 to 30 stage runs, 2 to 3
  hours; AFK alone pays up to about 12,000 Gold a day at stage 10).
- **"Everything" means (owner):** every hero's skill tree + every hero bought + one best set of 4 gear pieces at full level + the
  Relics. Collecting every SSS piece and fully levelling several sets for several heroes is the long tail past 1 month.
- A stage run (5 to 6 nodes, 3 to 4 fights, boss included) takes **6 to 8 minutes** (owner's answer): 1 hour is 8 to 10 runs,
  1.5 hours 12 to 15. Re-measure on the phone later.
- No IAP at all (owner): the products (Starter Pack, no interstitials, VIP, Chapter Pass) and their code are removed; money comes
  only from rewarded ads. Plan the ad count and the rewards so the 1 month target holds with and without ads.

## 2. Ranks: heroes and enemies

| Rank | Colour (frame) | Heroes | Enemies |
|---|---|---|---|
| B | blue | Aldric Veyr, **the default hero** (the only one unlocked at the start) | normal: `enemy_gargoyle`, `enemy_kobold_mage`, `enemy_spearman`, `enemy_skullbeak`, `enemy_lantern_warlock` (both since 2026-12-23), `enemy_eclipse_cantor` (since 2026-12-24) |
| A | orange | Hellfire Samurai (bought in the Shop) | elite: `enemy_malvok`, `enemy_vaelor` |
| SS | red | none | the last boss alone: `enemy_syzareth` (since 2026-12-25) |
| S | gold | Althea Cineris (bought in the Shop, 3,600 Gems; since 2026-12-22, she took the coming-soon place); Valeria Veyr (3,600 Gems, since 2026-12-23) | boss: `enemy_veyrath` |

- A hero's rank is **rarity only** (frame colour, price, how late he can be bought); his stats and kit are balanced one by one so
  an A hero is a little stronger or harder than a B hero, and a B hero can finish the game. Heroes cost **Gems** (price TBD).
- **Removed from the game** (data, nodes, pools, sprites, sounds): `enemy_hollow_footman`, `enemy_plague_acolyte`,
  `enemy_crypt_hound`, `enemy_iron_flagellant`, `enemy_choir_inquisitor`, `enemy_cathedral_warden`.
- Stages (since 2026-12-26 who stands where is fixed: spec 11 section 9; before): normal nodes drew from the six B enemies, an elite node drew Malvok or Vaelor, an ordinary stage ends
  with a stronger A elite (boss-sized numbers), and only a chapter's last stage (1-10, 2-5, 3-5) ends with Veyrath.
- The 7 endgame modes stay; their pools are rebuilt from the six enemies (normal = B, elite = A, boss = Veyrath; Boss Rush
  becomes Malvok, Vaelor, Veyrath). They repeat enemies until more are drawn. More enemies and a fourth hero come later.
- The battle HUD and the Hero tab show the rank as a coloured frame plus a letter badge (a demo will show it).

## 3. Gear

- Ranks, low to high: **R (white), SR (blue), S (orange), SS (gold), SSS (red)**. The rank belongs to the item, not to the drop.
- **16 kinds, 4 a slot, each in all five ranks = 80 items** (PLAN Task 20.24, 2026-12-23; before that 20 items, one per slot per rank). One picture per kind
  (`assets/sprites/items/eq_<kind>.png`), the rim shows the rank. Item id `eq_<kind>_<rank>`. The RING slot is called ACCESSORY on screen.
  - WEAPON: Bloodcore Longsword (`sword`: balanced: ATK, parry), Crimson Moon Katana (`katana`: crit), Violet Flame Grimoire (`grimoire`: start AP, ATK), Thornspire Spear (`spear`: Break, ATK).
  - RING: Blood Ruby Ring (`ruby_ring`: ATK), Azure Star Ring (`sapphire_ring`: parry window), Abyss Pendant (`pendant`: crit damage), Thornveil Bracelet (`bracelet`: dodge window, a little ATK).
  - TALISMAN: Fury Seal (`seal`: ATK (more ATK, less HP)), Breaker Scroll (`scroll`: Break), Soulflame Stone (`soulstone`: start AP), Yin Yang Charm (`taiji`: parry and dodge windows).
  - ARMOR: Bloodguard Plate (`plate`: balanced: HP, DEF), Nightveil Cloak (`cloak`: dodge window, HP), Sanctum Vestment (`vestment`: HP), Dreadspike Warplate (`warplate`: DEF, ATK).
- **Numbers** (approved 2026-12-23): `tools/sim/gear_kinds.json` is the source, `tools/sim/build_gear.py` writes `data/equipment.json` from it (never edit that by hand), `tools/sim/gear_sim.gd`
  measures a kind. Base stats x1 / 1.25 / 1.6 / 2 / 2.5 by rank; passives per rank, none at R. A parry or dodge window is worth far more than it looks (15 ms of dodge is about +20% power): keep it small.
  An SSS set no longer makes the hero nearly immortal, as the old one did by stacking windows (accepted by the owner). The reference gear of the combat sim is sword, plate, ruby ring, scroll at R: the old R numbers.
- **Signature passives** (Task 20.79, approved 2026-12-24): from rank S up each kind also has a passive of its own, the same at S / SS / SSS with a bigger number, on top of the stat passives.
  `signature` {id, name, desc with `{v}`, value, and what never changes: `turns`, `cost`, `under`, `most`}. Numbers S / SS / SSS:
  - `sword` Blood Oath: after a Perfect Parry the next skill +20 / 28 / 38%. `katana` Moonwound: a crit makes the enemy Bleed 10 / 14 / 20% ATK a turn, 2 turns (one at a time, renewed). `grimoire` Lingering Flame: a skill of 4 AP or more gives 1 AP back, once every 3 / 2 / 1 turns. `spear` Heartpiercer: +18 / 26 / 35% to a Staggered enemy.
  - `plate` Blood Ward: once a fight, under 30% HP, a shield of 12 / 18 / 25% Max HP. `cloak` Night Cover: after a Perfect Dodge the next hit taken is 8 / 12 / 16% lighter. `vestment` Sanctum Grace: each of your turns heals 1 / 1.5 / 2% of the HP lost. `warplate` Demon Thorns: a parry strikes back for 25 / 40 / 60% ATK.
  - `ruby_ring` Bloodthirst: under 50% HP +20 / 30 / 40%. `sapphire_ring` Star Cluster: each Perfect +2 / 3 / 4%, 5 at most, a hit taken ends it. `pendant` Call of the Abyss: +12 / 18 / 25% to an enemy under 35% HP. `bracelet` Violet Thorns: a Perfect Dodge strikes for 4 / 6 / 8% ATK.
  - `seal` Rising Fury: each of your turns +1 / 2 / 3%, 5 at most. `scroll` Broken Guard: a Stagger gives 1 / 2 / 3 AP. `soulstone` Soul Drain: a kill heals 1 / 2 / 3% Max HP and gives 1 AP (it goes with the hero to the next fight). `taiji` Yin and Yang: every 7 / 6 / 5 hits answered give 1 AP.
  - Code: `GearPassives` (its hooks are called through `fsm.relics.gear`; `dealt()` changes nothing, so `SkillFacts.estimate` counts it too), `GearHud` (an `ActTag` with the piece and the passive's name; Demon Thorns has no picture of its own; icon pop and `assets/sprites/vfx/gear/`), `GearSignature` (texts on the gear screens).
    Measure with `gear_sim.gd` (env `SIG=0` none, `SIG=<kind>` only that one); the aim is about +15 to 20% for a full SSS set (measured 13 to 27%). Dodges come 5 times as often as parries in the sim: keep what a dodge gives small.
- **Merge:** any 3 items of one slot and one rank become one item a rank up; **the player keeps the kind of one of the three** (`InventoryManager.merge_items(ids, keep_id)`).
  The new item is **level 1**; upgrade after merging. The merge screen (an altar since Task 20.89) offers the three not worn and lowest in level; a tap on a piece of the group puts it in or takes it out, a tap on one of the three above keeps its kind.
  **QUICK MERGE** (Task 20.118) merges every spare piece (not worn, level 1) of the ranks taken in, slot by slot, and merges on what comes out if the next rank is taken in too; the player sees the exact result first (`GearMerge`, `MergeAllDialog`).
- Chests and drops: every kind of the slot and rank is equally likely. An old save's items become new ones (`SaveMigration.OLD_GEAR`: same slot, rank, level, wearer).
- Upgrading stays gold + stones per level; the costs and the level cap per rank are TBD. Stat multipliers per rank are TBD.

## 4. Chests, keys, shop, ads

| Chest | Look | Opens with | R | SR | S | SS | SSS | Pity |
|---|---|---|---|---|---|---|---|---|
| A (normal) | pale | a normal key, or Gold (price TBD) | 80% | 19.2% | 0.7% | 0.1% | 0% | none |
| S (special) | purple | a special key, or Gems (price TBD) | 30% | 54% | 8% | 5% | 3% | the 50th pull is SSS (an SSS drawn by luck resets the count) |

(Owner approved the table. Expected: one SSS about every 28 pulls of the S chest.)

- **Shop tab**: two scrolling parts. Top: the two chest cards. Below: heroes (Gems), keys (a normal key for Gold, a special key
  for Gems; bundles cost less than opening one by one), and the free-reward ads. Only the first hero is free at the start.
- **Ads in the Shop** (limits a day): Gold x3, Gems x3, one special key x1. The amounts come from the economy sim. The "+" on the
  top bar and the AFK fast forward share the same daily limits where they give the same thing.
- Gold and Gem values (what one chest costs in each) are computed from income per hour (TBD, sim).

## 5. Combat targets (TBD numbers come from a sim)

- Hero actions to win with gear that suits the stage: **B 5 to 7, A 9 to 12, S 18 to 24**. Ordinary enemy hits to bring a full-HP
  hero down: **B 8, A 7, S 6 at least**; the heaviest hit at most 18% of max HP, an ordinary one at most 8%. Enemy strength
  follows the stage so gear keeps these targets (no one-shots either way).
- **Break (stagger, EXECUTE):** the gauge is about 2.3 times larger; parry and skill amounts stay; the gauge **decays 20% after
  each enemy turn with no parry**; **2 enemy turns of immunity after a stagger**. Target: a normal enemy staggers in about 1 of 2
  fights, an elite once a fight, a boss once a phase. Today 2 to 3 parries + 1 skill (20 + 32 + 32 + 34 against a gauge of 100)
  fill it in one or two turns.
- **Blessings (buffs):** one pick after a fight (the elite "take two" is removed). Keep the Ashen Crossroads event but with no
  healing of note (Campfire small, no full-heal Bonfire, Altar and Merchant give small buffs). Keep 3 rarities with small
  numbers (about +5% / +8% / +12%). **Removed:** Blood Chalice, Sanctified Guard, Vampiric Covenant, Aegis of Cinders and any
  immediate HP gain from a Max HP buff; replacements are small buffs on parry window, AP, gold, break. The 12 new blessings go to
  the owner as a table.

## 6. Language

English by default, Vietnamese in Settings (saved). A translation table replaces the hard-coded strings: the UI, the content
(enemies, gear, stages, events, blessings, Relics), and the skills, **including their names** (the owner approves each English
skill name). Skill names no longer stay Vietnamese in English mode (this overrides the old rule in CLAUDE.md).

## 7. Button roles (`HomeChrome`, every screen)

Every button has 5 states (normal, hover, pressed, selected, locked); one primary button per dialog.

| Role | Colour | Used for |
|---|---|---|
| Primary | ember orange | EQUIP, START, MERGE, OPEN, BUY |
| Reward | gold | UPGRADE, CLAIM, WATCH AD |
| Secondary | slate | CLOSE, CANCEL, UNEQUIP |
| Danger | blood red | the corner X of a screen, abandon, give up |
| Special | violet | the S chest, Curses |
| Selected | bright ember | tabs and filter chips |
| Locked | dimmed | not yet usable |

**The ButtonKit (Phase 4A, `scenes/ui/ButtonKit.gd` + `ButtonKitFaces.gd`, `tests/test_buttons.gd`, sheet `tools/rig/buttons_kit_shot.gd`).** The reading agreed with the lead: **5 role faces** (`primary`, `reward`, `secondary`, `danger`, `special`) x the states `normal`, `hover`, `pressed`, `locked`, plus **one shared `selected` face** (bright ember, the `nav_active` look) for tab-like buttons (bottom tabs, filter chips, the language / FPS choice, an avatar card). Locked is the disabled state of any role, not a role of its own; "one primary button per modal dialog" is enforced by a later test (it reads the `btn_role` meta), not by the kit.
API: `ButtonKit.ROLES`, `ButtonKit.STATES`; `box(role, state)` returns a cached `ChamferBox` (one object per role and state, shared by every button, never changed by a caller: `duplicate()` it for a margin change; `box(role, "selected")` is the shared selected face, `box("selected", state)` that face in any state); `style(btn, role, selected = false)` sets the five stylebox overrides (normal, hover, pressed, disabled = locked, focus empty), the label colours (cream, locked muted grey-brown, ink outline) and `btn_role`; `set_faces(btn, role_or_family)` does the same without the label colours (what `HomeChrome.states`, `HudChrome.states`, `ShopStyle.states`, `SlateButton` and `HomeIconButton` call); `attach_lock_dim(btn, targets = [])` dims the children of a disabled button (or `targets`) on its redraw and gives them back when it opens (`set_faces` attaches it, so every kit button dims); `locked_of(box)` greys any other `ChamferBox` (DODGE / PARRY); `accent_box(color, state)` is the secondary face with a coloured rim for a button that still carries a free colour; `role_of(family)` maps the old names (`slate` secondary, `gold` reward, `play` primary, `nav_active` selected, `violet` and `cursed` special, `btn` secondary). `UiTheme` types: `Button` and `BtnSecondary` = secondary, `BtnPrimary`, `BtnGold` = reward, `BtnDanger`, `BtnCursed` = special.
Faces: normal keeps the approved looks (primary = PLAY, reward = the gold frame, secondary = the slate side button, special = the violet S chest button, selected = the ember nav tab; danger is a new blood red of the same family, with studs); hover is a little lighter; pressed is the normal face under the black layer of `UiPress` (Task 20.219); **locked is the grey of the face's own brightness, about 60% of it, a trace of the hue, no glow, no studs, and its content is dimmed**, so a locked primary never looks like an active one.

**Roles at the call sites (Phase 4A, part 2).** Every button plays the role the table above gives it, set where the button is made: `ButtonKit.style` / `set_faces` for a code-drawn button, `ButtonKit.assign(btn, role)` for a theme-drawn one (a `.tscn` button, a plain `Button.new()`; it picks the UiTheme type of the role), `make_modal_button(txt, accent, min_h, font, role)` and `ExpeditionModalBuilder.add_choice_btn(box, txt, role, ...)` (a role string, no colour any more) for the modals. Each one carries a `btn_role` meta. A card, or a bare tap target (a poster, a floor, a vault tier, a Curse row, a Blessing card, a skill-tree node, a gear tile, a map node, the tap over the hero) is not a role button: it carries `ButtonKit.card(btn, reason)` (`btn_card`); DODGE, PARRY and the green "+" of a currency chip are deliberate accents (`btn_accent`). The audit is `tests/test_button_roles.gd` (Home, popups, Shop, Hero, Modes, sheets) and `tests/test_button_roles_battle.gd` (battle, pause, end dialogs, every mode's choice list), with `tests/button_audit.gd`: every Button has a role, an accent or a card mark; a corner X is danger; a modal dialog has at most one primary; WATCH AD is reward; a disabled button shows the locked face of its role and dims its content.

| Screen | Primary (the one to press) | Others |
|---|---|---|
| Home hub | PLAY | DAILY (reward while a gift waits), QUESTS, SKILLS, AFK (reward while gold waits), CURSED (special): secondary; stage arrows lock at the first / last open stage |
| Settings | none | the corner X danger; the FPS tiles, the language row and its list are cards, the picked one lit (Task 20.100) |
| Daily login | CLAIM (primary, owner 2026-12-21) | x2 AD reward, the total-days CLAIM reward; in the day 28 choice TAKE is primary, BACK secondary |
| Quests | per row: CLAIM is reward (CLAIMED / LOCKED = the same button, locked) | CLOSE secondary |
| AFK chest | CLAIM (primary, owner 2026-12-21) | bonus AD reward; X danger |
| "+" ad dialog | none (WATCH AD reward) | X danger |
| Shop | per chest: key OPEN (S chest: special); BUY, key buys | paying with the currency (the chest's fallback) secondary; FREE ad, WATCH AD, weekly tiers reward |
| Hero tab | CHANGE HERO, MERGE | UPGRADE reward; STATS, SKILLS, relic slots secondary; the filter chip on show selected |
| Choose a hero | - | FREE TRIAL (AD) reward; UNLOCK and CLOSE secondary; the active hero's row selected |
| Item dialog | EQUIP | UPGRADE reward; UNEQUIP and CLOSE secondary |
| Upgrade screen | none (UPGRADE and the relief ad are reward) | corner X danger |
| Merge screen | MERGE | BACK and QUICK MERGE secondary; the open group's tab selected |
| Quick merge board | MERGE ALL, then OK | the ranks taken in selected; corner X danger |
| Stats dialog | none | CLOSE secondary |
| Skill tree | UNLOCK, EQUIP | UNEQUIP and the loadout slots secondary; corner X danger |
| Relics | per card: EQUIP, MOVE HERE | TAKE OUT secondary; UPGRADE reward; corner X danger |
| Modes tab | per card: HUNT, DESCEND, CLIMB, TRACK, CHALLENGE, ENTER | +1 MAP [AD] reward; a closed mode is the locked primary |
| Archive tab | CLAIM on a page (CLAIM takes every waiting reward) | the section cards and cells are slate; a shut one is locked |
| Bounty, Boss Rush, Trial sheets | per row: FIGHT, CHALLENGE (a claimed week and REPLAY are secondary) | +1 TRY [AD] reward; corner X danger |
| Treasure sheet | START HUNT | corner X danger |
| Cursed picker | none (START is special, violet) | corner X danger |
| Battle | the basic attack; EXECUTE (an attack: primary) | the other skills and SKIP TURN secondary; DODGE / PARRY keep their accents |
| Pause | RESUME | EXIT TO HOME secondary; LEAVE (the give-up) danger; KEEP FIGHTING primary |
| Revive | none (REVIVE by ad is reward) | ACCEPT DEFEAT secondary |
| Victory | NEXT STAGE (CONTINUE when there is none) | the x2 loot ad reward; RETURN HOME secondary |
| Defeat | RETRY BATTLE | RETURN HOME secondary |
| Blessing / Curse sheet | the cards (cards, not role buttons) | REROLL [AD] reward; back secondary |
| Crossroads / Rest | none (cards since Task 20.95) | none |
| Blood Contract | none (cards since Task 20.95) | none |
| Abyss | BLESSING (milestone) | REST, RETREAT secondary; TAKE A CURSE special; KEEP IT ALL [AD] reward; LEAVE and RETURN HOME secondary |
| Trial, Bounty, Boss Rush, Survival results | NEXT, RETRY, AGAIN, TRY AGAIN | +1 TRY [AD] reward; RETURN HOME secondary |
| Treasure events | OFFER BLOOD (altar) | BREAK THE CHAINS and ACCEPT A CURSE special; LEAVE, MOVE ON, WALK ON, merchant items, RETURN HOME secondary |

## 8. Phases

**Phase 1 is built (PLAN Task 19.1, 2026-12-21, approved on a demo).** Decisions taken while building it: the A chest is `box_standard` and the S chest `box_golden` (ids kept, a special key is `goldenKeys`); the 16 old gear ids are kept as R to SS items and the four SSS items are new (`eq_eclipse_reaver`, `eq_hellforged_plate`, `eq_dying_sun_band`, `eq_black_sun_heart`, tinted placeholder icons); stage drops are R or SR only and Treasure gear S at most (TEMPORARY, the economy phase decides); the interstitial ad went with the IAP; the final node of an ordinary stage is a Malvok or Vaelor with `statScale` = the mid elite x 1.2 (TEMPORARY).

**Phase 4 is built (PLAN Tasks 19.4a and 19.4b, 2026-12-21).** Section 7 above is the ButtonKit and its role table; section 6 became `13_language.md` (English source, `data/i18n/vi_*.json`, the Settings choice). The redesign is complete: four phases, each approved by the owner.

**Phase 3 is built (PLAN Task 19.3, 2026-12-21, `12_economy.md`).** Every economy number is data now (`economy.json`) and the sim `tools/sim/economy_sim.py` is the owner's way to see a retune; "everything" (both trees, the Samurai, one SSS set at level 30, 12 Relics at level 5) comes after about 31 days at 90 minutes a day without ads and about 29 with 5 ads a day (46 play hours); the Shop tab is one scrolling page of two parts; Trial, Abyss and Treasure take their enemy numbers from campaign nodes.

**Phase 2 is built (PLAN Task 19.2, 2026-12-21, `11_combat_balance.md`).** What it settled beyond this spec: the enemy numbers are set for a reference gear per stage (`balance.json`), the Break gauge multiplier is per rank (B 5.4, A 2.4, S 4.3; the literal x2.3 gives a stagger in every normal fight), the hit caps are 18% and 8% with 9% for rank A, a hero may carry `breakDamageBonus`, the endless modes are not rebalanced yet.

1. **Foundation (data, no balance):** ranks on heroes, enemies, gear (the 20 items and their chain, temporary numbers); remove the
   6 enemies and rebuild stages and mode pools; the save reset; the Hero tab and bag with the new ranks and frames; the rank frames
   and badges; remove IAP. A sheet of the 20 items goes to the owner.
2. **Combat balance:** the TTK targets, enemy stat scale per stage, Break, blessings; a sim sheet, then the port.
3. **Economy:** income per source, sinks, the 1 month curve, Gold and Gem values, chest prices, hero prices, ad amounts, the
   skill tree and upgrade and Relic costs, AFK, daily login, quests; the Shop tab, the two chests, keys, merge by chain.
4. **Buttons and language:** the button roles on every screen, then the translation table and the Settings choice.

## 9. Numbers

All proposed with a sim and approved: combat in `11_combat_balance.md`, the economy (gear upgrade cost, chest and key prices, hero price, ad amounts, skill tree and Relic costs, AFK, daily login, quests) in `12_economy.md`. The names and stats of the 20 items are the Phase 1 numbers.
