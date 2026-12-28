# 12 — Economy (redesign phase 3, 2026-12-21)

Phase 3 of `10_redesign.md`. Every number below is data (`economy.json`, `stages.json`, `skill_tree.json`, `relics.json`, `lootboxes.json`, `heroes.json`, `quests.json`,
`shop.json`); `tools/sim/economy_sim.py` reads the same files and `tools/sim/apply_economy.py` writes the numbers (idempotent, from a pristine copy). The owner approved the
numbers on a sheet of the sim, not on a feel.

## 1. The target (owner)

**Since 2026-12-22 there are three heroes.** "Everything" = the skill trees of all three, the Samurai and Althea bought, ONE set of four SSS gear pieces at level 30, all 12 Relics at level 5. The first two heroes must take about one month at 1 to 2 hours
a day (30 to 60 play hours; the owner accepts more than a month with the third), **with and without ads**; ads may only make parts of it come earlier. The sim's reference player plays 90 minutes a day (about 46 hours in all), follows the
campaign as fast as his gear allows (the Phase 2 gear ladder, `balance.json` `gearLevels`), does the Bounty and Treasure maps daily and the weekly modes once a week, merges greedily,
opens chests with keys first and spends spare Gold on A chests, claims the AFK chest twice a day.

| Play a day | No ads | 5 ads a day | 10 ads a day |
|---|---|---|---|
| 60 min | 65 days | 65 | 65 |
| 90 min | 46 days (45-48) | 40 | 40 |
| 120 min | 41 days | 32 | 30 |

By part (90 min, no ads, median): Samurai bought day 13, all 12 Relics at level 5 day 19, the gear set done day 31, Althea bought day 45, the three trees done day 46. With 5 ads a day: Samurai day 8,
gear day 25, Althea day 34, trees day 40 (Hell Ember only, no ad pays it). The sim player saves his Gems for Althea once he has the Samurai; one who shares them with S chests gets her later.

**Since the newcomer ramp (2026-12-23, spec 11 section 0)** the early stages ask for less gear, so everything ends about 3 days sooner at 90 minutes without ads: all three heroes on day 43, all skills at level 5 on day 47. The table above is older.

**Since 2026-12-23 there is a fourth hero, Valeria Veyr.** With her as well, "everything" is day 77 at 90 minutes a day without ads and every skill at level 5 day 81 (`heroes_wanted` with her id in the scenario; the default stays the first three heroes: day 43).

**Hero levels pay gifts (owner, 2026-12-24, `data/hero_levels.json`):** 11,500 Gold and 100 Gems per hero over six levels; everything with four heroes on day 63 instead of 67. A reset costs 1,000 Gold after the first (spec 14).

**The ARCHIVE pays by milestones (owner, 2026-12-23, `data/archive.json`):** 42,800 Gold and 725 Gems with three heroes, 50,800 and 840 with four, each once. The days above are without it (`--set archive=0`); with it (the sim's default) every skill at level 5 as well is day 41 instead of 47 for three heroes, and "everything" is day 70 instead of 77 for four; the Samurai comes on day 7 instead of 10. The sim counts campaign fights only. **Its achievements (owner, 2026-12-23):** 300 / 900 / 2,000 Gold and 5 / 10 / 15 Gems for the three tiers of 10 kinds, 32,000 and 300 in all; all four heroes with every skill at level 5 is day 69 instead of 73 (`--set feats=0` leaves them out; `feat_skill` scales the guessed Perfects per fight). The chronicle and the Relics pay nothing.

**Correction (2026-12-22):** the table approved on 2026-12-21 (31 days at 90 minutes, 29 with 5 ads) was wrong: `check_done` counted the trees as done two nodes early. Counting every node, the first two
heroes took 37 days (36 with ads). Every tree is 15% cheaper in Hell Ember since then, which puts the first two heroes at 33 days (31 with ads).

**Skill levels (owner, 2026-12-22; dearer since 2026-12-28, Task 20.212)** are on top of "everything", which does not get later: 5 levels, Gold only, `[100, 450, 1400, 3300]` x the skill's AP (1 AP: 5,250 Gold to level 5; 9 AP: 47,250; all four heroes, 194 AP: 1,018,500).
The owner wants them slow, a reason to play on; level 2 is cheap for a newcomer. Before it was `[100, 200, 350, 550]`, and all Gold put into six skills had them at level 5 on day 3.
| Without ads (sim, `tools/sim/skill_pace.py`) | 90 minutes, was > now | 30 minutes, was > now |
|---|---|---|
| Six skills at level 5, all Gold into them | day 3 > 12 | day 4 > 15 |
| Six skills at level 5, gear first | day 28 > 54 | day 40 > 89 |
| One hero, every skill at level 5 | day 33 > 75 | day 45 > 112 to 119 |
| All four heroes at level 5 | day 44 > 78 to 80 | day 82 > 118 |

Power: +8% a level. Level 5 on all six skills ends fights about 10% sooner (Samurai 11, Aldric 10, Althea 9; 40 fights a node on 6 stages, `SKLV=5 SKPCT=0.08` with `combat_sim.gd`); no enemy number changed.

## 2. What the numbers are

Income per play hour (90 min a day, no ads, one sample): Gold about 9,800 (campaign 49%, modes 26%, AFK 20%, login 5%), Stones about 110, Gems about 95, Hell Ember about 29.

| Area | Number |
|---|---|
| Campaign gold per win | x0.75 of the Phase 1 table (90 at 1-1 to 940 at 3-5; 10,040 for the 20 stages) |
| Campaign stones per win | 1 to 7, +1 per elite node (`stageRun.eliteStones`) |
| Repeat gems of a boss stage | 0; first-clear gems unchanged (1,400 over the 20 stages) |
| Gear drop chance per win | x0.5 below 1.0 (12% to 33%); the three chapter finales stay sure |
| Hell Ember | 1 per win, 3 per boss win, 2 per elite node (`skill_tree.json emberDrops`) |
| AFK | 12 h window; Gold 0.3 + 0.11 per stage position a minute, Stones 0.01 + 0.003 (one window at 3-5: 1,721 Gold, 48 Stones, about a quarter of what the same day's play pays) |
| AFK Fast Forward | is the Gold ad offer (`afk.fastForwardOfferId`): same amount, same 3 a day as the Home "+" and the Shop's free rewards |
| Modes | Gold x0.5, Stones x0.1, Gems x0.4 on every table (`economy.json modeRewards`, `scenes/modes/ModePay.gd`); keys, Ember, Relics and gear untouched |
| Gear upgrade | `110 x L` Gold and `2 + L` Stones from level L to L+1, cap 30 (one item: 47,850 Gold and 493 Stones; the SSS set 191,400 Gold and 1,972 Stones) |
| A chest | 1,500 Gold or a normal key |
| S chest | 200 Gems or a special key |
| Keys (Shop, `shop.json`) | a normal key is priced as the A chest (1,500 Gold), a special key as the S chest (200 Gems); a bundle of 5 is 10% cheaper per key, a bundle of 10 is 20% cheaper |
| Samurai | 2,400 Gems |
| Althea Cineris | 3,600 Gems |
| Valeria Veyr | 3,600 Gems (owner, 2026-12-23); her tree 600 Hell Ember and 14,190 Gold |
| Skill trees | Hell Ember x4.675 rounded to 5 (Samurai 505, Aldric 520, Althea 490 since Task 20.204; 15 to 125 a node), Gold x3 (35,640 for the three). One whole branch of every hero is free (the first; Aldric that of Tempo Ram) (owner, 2026-12-22); of Aldric the whole branch of Tempo Ram (owner, 2026-12-25: everything about a day sooner) |
| Relics | drop chances x0.5 (2.5% elite, 5% boss, 17.5% chapter boss); upgrade costs unchanged (30,750 Gold and 495 Stones for all 12 to level 5); drop-only, a duplicate is Hell Ember |
| Daily login (Task 20.67) | 28 days: 24,500 Gold, 110 Stones, 1,010 Gems (300 of them the day 28 pick), 12 normal and 4 special keys; calendar 1 adds 480 Gems on days 1 to 5; the ad doubles a day. Total days: 7 3 normal keys, 14 5 normal keys, 30 2 special keys, 60 300 Gems, 100 5 special keys, 180 600 Gems, 365 1,000 Gems and an SSS item, then 3 special keys every 100 days |
| Daily tasks (Task 20.67) | 5 a day; 400 Gold, 8 Hell Ember (5 Stones until Task 20.181), 10 Gems at 20, 40, 80 points |
| The first 5 days | the owner's goal (2026-12-24): about 2,500 Gems from every source with every ad watched. 30 minutes a day 2,512 (1,242 without ads), 60 minutes 3,997, 90 minutes 4,204 (`tools/sim/gems_first_days.py <minutes> 20`). After that the long run holds: at 90 minutes without ads "everything" stays day 56, the four heroes come on day 43 instead of 55 |
| Free reward ads | Gold 1,000 x3, Gems 20 x3, one special key x1 a day; the A chest has 2 free ads a day (4 h apart); upgrade relief pays up to 500 missing Gold; weekly tiers (3 ads 60 Gems, 5 ads 2 keys, 10 ads 1 special key) stay |
| Quests (6, one time) | 1,500 Gold, 15 Stones, 100 Gems, 2 special keys, 15 Stones, 2 keys |
| Start wallet | unchanged: 250 Gold, 60 Gems, 5 Stones, 1 key |

Gear stats are the Phase 1 numbers (rank multipliers 1.0 / 1.25 / 1.6 / 2.0 / 2.5 on base and growth per level; SSS level 30 is 2.5 times the R level 30 set, 3.5 times the power
of the reference gear of 3-5). The sheet of the 20 items is `build/demo/redesign_phase3/econ_6_gear.png`.

## 3. The gear ladder

The reference gear of `balance.json` (a full R set at level 0 to 30 over the 20 stages) is met by the sim player at the pace of the table above (campaign cleared on day 8
with 90 minutes a day). Chests and drops are what put him ahead of an all-R ladder; the upgrade cost is what holds him back.

## 4. Modes

Trial, Abyss and Treasure no longer have their own enemy numbers: their enemies are campaign nodes of a reference stage times a mode multiplier (like Bounty, Boss Rush and Survival
already were; `scenes/modes/ModeScale.gd`, tables in `11_combat_balance.md` section "Modes"). Their payouts follow section 2.

## 4b. Chapters 4 and 5 (PLAN Task 20.57, approved 2026-12-24)

Gold a win 930 to 1,360, Stones 7 to 10, first-clear Gems 70 a stage (180 more at 4-5) and 75 (250 more at 5-5); AFK keeps growing by stage position, now to 30. At 90 minutes a day without ads the campaign is cleared on day 12
(was 7), at 30 minutes on day 27 (was 17); "everything" with four heroes is day 56 (was 63), with every skill at level 5 day 58 (was 66). Run with `--set 'heroes_wanted=[the three bought heroes]'`.

## 4c. First win and repeats (PLAN Task 20.181, approved 2026-12-26)

The owner: a stage is played again for the feeling, not to farm. This replaces the per-win lines of section 2 (campaign gold, stones, gear chance, Hell Ember).

| | First win | Every later win |
|---|---|---|
| Gold | x4 of `stages.json` | 10% |
| Upgrade Stones, the elite's too | x4 | none |
| Hell Ember | x5 | none |
| Gems | `firstClearGems`, as before | none |
| Gear | one piece for sure | none |
| Relic | rolls as before; sure at 1-10, 2-5, 3-5, 4-5, 5-5 | none |
| Hero experience | full | full |

What was farmed moved: the middle chest of the daily tasks pays 8 Hell Ember (was 5 Stones), a Bounty adds 2 / 3 / 4, a boss floor of the Abyss 3 (was 2). A run costs a Torch (`02_economy_monetization.md` section 2b); the sim finds they rarely bind.

| `economy_sim.py` | Before | Now |
|---|---|---|
| 90 minutes, no ads: everything | day 54 | day 50 |
| ... an SSS set at level 30 | day 20 | day 27 |
| ... all 12 Relics | day 20 | day 34 |
| ... all heroes | day 41 | day 31 |
| 90 minutes, every ad: everything | day 33 | day 40 |
| 30 minutes: everything | over 140 | about 94 |
| Gems in the first 5 days, 30 minutes, every ad | 2,513 | 2,533 |

Gold a day (90 minutes, no ads) 24,800, now 20,200; Hell Ember 44, now 47 (Abyss 21, other modes 9, campaign 9, tasks 8). A newcomer who goes straight on is stronger (2-5 won 45% of the time, was 8%).

## 5. Open (owner, later)

- The Pixel 3 has not run any of this; the bot's play is not a player's.
- The sim assumes a player who uses every ad he is offered and spends Gold on A chests; a player who saves his Gold finishes the gear later.
- `Temper Blade` (200 Gold, no effect) is still a sink with no effect.
- The weekly ad tiers count placements (the A-chest ad, the login x2, relief and the free rewards); they are reached in two days at 5 ads a day.
- The SSS icons are still placeholders.
