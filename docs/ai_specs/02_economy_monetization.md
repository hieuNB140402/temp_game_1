# SPEC 02: HOME HUB, PUSH-YOUR-LUCK LOOPS, NATURAL AD PLACEMENTS & OFFLINE SAFETY

## 1. Adaptive Portrait Home Screen Layout (Central Hub, Portrait-Only)
All home panels and modals use Godot `Control` anchors + Safe-Area insets (`ResponsiveLayout`) across any portrait aspect ratio (`9:16`, `9:20`, `3:4`):
- **Top Bar (`HomeTopBar`):** currency chips with pixel icons (Gold, Gems, Keys `std/golden`, Hell Ember) and a gear button (Settings: Audio, Offline Simulation Toggle, Restore Purchases).
- **Left Column (`HomeStageView`):** icon buttons Daily Login (gift icon + red dot badge), Quests (scroll), Free Ad Rewards (play screen).
- **Right Column:** IAP Packs, AFK Chest.
- **Center Stage:** Active Hero standing on a runed podium (tap the hero or use the side chevrons to cycle unlocked heroes), a name plate with an archetype line and a `SKILLS` shortcut to the Skill Tree, Chapter/Stage selector across Chapters 1–3 (showing Boss / Poison / Fog tag icons), Primary `PLAY` button (red lacquer, sword icon) (launches 5–7 Node Mini-Expedition).
- **Tabs:** Shop = chest cards (pity bar, key/gold/gem cost buttons, free-ad button); Hero & Gear = hero podium + stats, 4 gear slots, inventory; Modes = Treasure Hunt / Endless Abyss / Trial Tower / Bounty Hunt / Boss Rush cards (the tab scrolls) (`09_modes.md`); Talents = Skill Tree entry + Temper Blade.
- **Bottom Nav (5 Tabs, `HomeBottomNav`):** icon + caption tabs `Shop & Lootbox` (stall) | `Hero & Gear` (helmet) | `Home` (torii) | `Modes` (crossed swords) | `Talents` (star); the selected tab uses the ember frame.

## 2. Retention, Progression & Push-Your-Luck Loops
1. **Daily Login & AFK Rewards:** 7-day repeating login (`x2` via Ad); AFK Gold & Stones capped at `12h` (`43200s`) + Fast Forward `2h` (`3/day` via Ad).
2. **Equipment & Lootbox Pity:** 4 slots (`WEAPON`, `ARMOR`, `RING`, `TALISMAN`), Gold + Stone upgrades, `3-to-1` Merge (`COMMON -> RARE -> EPIC`), Golden Chest hard pity at `10` pulls.
3. **Blood Contracts (Khế Ước Huyết Chiến — Pre-Elite / Pre-Boss):**
   - Optional Push-Your-Luck modal before Elite/Boss nodes (e.g., *Enemy +25% ATK -> +1 Standard Key & x1.5 Node Gold*; *Parry Window -20ms -> Guaranteed EPIC Blessing & x1.5 Upgrade Stones*).
4. **Endless Abyss (Vực Thẳm Vô Tận — `Modes` Tab, replaces the Greed Dungeon):**
   - Floor after floor with persistent HP/AP; loot banked every 5 floors at a milestone (Blessing, rest, a Curse for more loot, or Retreat with everything).
   - On a fall: the banked loot is kept; the stretch since the last milestone is lost unless the player watches **`abyss_insurance`** (`KEEP IT ALL`). Details in `09_modes.md`.
5. **Cursed Expedition (Home, CURSED beside PLAY on a cleared stage):** replay a stage under up to 3 Curses; their sum (+15-25% each) multiplies its gold, Upgrade Stones and Hell Ember (a loss loses it all). The first clear with 3 Curses pays the stage's first-clear gems once more (1,400 Gems over the 20 stages). Details in `09_modes.md` §4.
6. **Trial Tower (`Modes` Tab):** a new 10-floor tower every Monday; one fight a floor under the week's rules. The first clear of each floor each week pays (a whole tower: 5,860 Gold, 266 Upgrade Stones, 140 Gems, 1 Golden Key, 1 Relic roll); a replay pays 20% of the floor's Gold. 5 tries a week (a win gives the try back); with none left, a rewarded ad (`trial_retry`) gives one more, at most 10 a week. Details in `09_modes.md` §5.
7. **Treasure Hunt (`Modes` Tab):** one map a day (a rewarded ad `treasure_map` gives one more once a day; the day turns at 00:00 device time). Three tiers (after 1-5, 1-10, 2-5; loot x1.0 / x1.6 / x2.3). Battles, chests, trap gauntlets (all dodged perfectly: bonus gold) and the boss fill a bag of Gold, Upgrade Stones, Gems and Standard Keys; gear and Relics found are kept at once. The merchant sells for the bag's Gold. The boss pays the whole bag, a fall half. A map pays about 2.5-3 replays of the tier's stage (tier 2 about 1,860 Gold, 94 Stones, 65 Gems for a strong player). Details in `09_modes.md` §6.
8. **Bounty Hunt (`Modes` Tab, replaces the Daily Boss card):** three bounties a day (Easy / Medium / Hard), each a duel with a target under a trait and conditions; breaking one fails it at once, tries are free. Each pays once a day, by the highest stage cleared: Easy one replay of that stage's Gold and Upgrade Stones, Medium x1.5, Hard x2 + 25 Gems; all three add 40 Gems and a Golden Key (at 1-10 a day pays 3,380 Gold, 158 Stones, 65 Gems and a key, about 215 Gems' worth: the largest gem source, accepted by the owner). Details in `09_modes.md` §7.
9. **Boss Rush (`Modes` Tab, after 2-5):** three bosses back to back (Choir Inquisitor, Cathedral Warden, Malvok as the Rustbone Warlord), HP carried, a pick after each (a RARE Blessing, a 35% heal, or +50% of that boss's gold). Free and unlimited; each of the four variants (Normal, Brutal, Perfect, Cursed) pays once a week (Monday 00:00), by the highest stage cleared: at 2-5 Normal 2,000 Gold, 96 Stones, 40 Gems; the others 3,000, 144 and 80 (all four: 11,000 Gold, 528 Stones, 280 Gems a week). A variant's first clear adds a Relic (Normal, Perfect) or a Golden Key (Brutal, Cursed). A fall pays nothing (one Second Wind a run). Details in `09_modes.md` §8.

## 3. Natural High-Intent Rewarded Ad Map & Monetization Guardrails
| Emotional Moment | Placement ID | Location | Reward Granted |
| :--- | :--- | :--- | :--- |
| Bad RNG / Optimizing build | `blessing_reroll` / `blessing_take_two` | Blessing Picker Popup | Reroll 3 new Blessings (`1/popup`), or Take 2 Blessings on Elite clear (`1/expedition`). |
| Pre-Boss anxiety | `campfire_overcharge` | Campfire / Rest Node (Node 3 or Pre-Boss) | Upgrade free `40% HP` rest to **`100% Max HP + +5 AP`** entering the Boss fight. |
| Near-win frustration | `expedition_second_wind` | Defeat Modal (Node 4+ / Boss) | Revive with **`60% Max HP`** + clear debuffs + preserve all active Blessings (`1/expedition`). |
| Jackpot / Boss clear hype | `boss_double_loot` | Expedition Victory Modal | **`x2` Gold & Upgrade Stones** + **`+1` bonus equipment drop roll** (or `abyss_insurance` on an Endless Abyss fall). |
| Out of tries on a hard floor | `trial_retry` | Trial Tower fall card / tower sheet | **`+1` try** this week (`max 10/week`; only when no try is left). |
| Today's treasure map used | `treasure_map` | Treasure Hunt card (`+1 MAP [AD]`) | **`+1` map** today (`max 1/day`; only with no map left and none in progress). |
| Small resource shortfall | `upgrade_relief_pack` | `HeroGearTab` Upgrade Bar | Grants exact missing Gold (`<= 200`) & Upgrade Stones (`<= 10`) to finish an upgrade immediately (`max 3/day`). |

- **Offline & VIP Guardrails:** When offline, hide/disable Ad buttons cleanly without blocking gameplay. `hasVipSkipAds == true` grants all Rewarded Ad perks instantly. Interstitial Ads remain blocked on Stages 1–5, blocked after Boss defeat, gated by `180s` cooldown, and disabled permanently by `no_ads` / `vip_skip_ads`.

## 4. Offline Anti-Time-Cheat
Track `antiCheat.maxTimestampEverSeen`. If `now < maxTimestampEverSeen`, return `0` AFK elapsed time and block daily login/relief counter resets until clock catches up.

## Skill Tree Economy (Hellfire Samurai)
- Hell Ember drops: `2` per stage clear, `+4` on Boss stages (`6`), `+3` per Elite expedition node (a normal 7-node run is about 5 Ember). Full tree = 139 Ember + 5,750 Gold (about 25 runs), vs 13,380 Gold from a first clear of all 20 stages.
- Costs (Ember / Gold): Grudge Slash 5/250, Hellfire Eruption 12/500, Blood Oath 12/500, Burning Ward 15/700, Ashen Chains 25/1000, Soul Sever 25/1000, Naraka Gate 45/1800.
- Skill power target: damage above a Basic Attack per AP spent (AP cost + the forfeited Basic `+1`) of about 40-50 for tier 1-3 skills (Brand 43, Eruption 48, Chains 48, Grudge 33 avg and higher when low HP, Sever 32 and about 47 when executing) and about 57 for the 6-AP Naraka Gate (it also burns the caster).
