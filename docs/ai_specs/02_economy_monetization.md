# SPEC 02: HOME HUB, PUSH-YOUR-LUCK LOOPS, NATURAL AD PLACEMENTS & OFFLINE SAFETY

## 1. Adaptive Portrait Home Screen Layout (Central Hub, Portrait-Only)
All home panels and modals use Godot `Control` anchors + Safe-Area insets (`ResponsiveLayout`) across any portrait aspect ratio (`9:16`, `9:20`, `3:4`):
- **Top Bar (`HomeTopBar`):** currency chips with pixel icons (Gold, Gems, Keys `std/golden`, Hell Ember) and a gear button (Settings: Audio, Offline Simulation Toggle, Restore Purchases).
- **Left Column (`HomeStageView`):** icon buttons Daily Login (gift icon + red dot badge), Quests (scroll), Free Ad Rewards (play screen).
- **Right Column:** IAP Packs, AFK Chest.
- **Center Stage:** Active Hero standing on a runed podium (tap the hero or use the side chevrons to cycle unlocked heroes), a name plate with an archetype line and a `SKILLS` shortcut to the Skill Tree, Chapter/Stage selector across Chapters 1–3 (showing Boss / Poison / Fog tag icons), Primary `PLAY` button (red lacquer, sword icon) (launches 5–7 Node Mini-Expedition).
- **Tabs:** Shop = chest cards (pity bar, key/gold/gem cost buttons, free-ad button); Hero & Gear = hero podium + stats, 4 gear slots, inventory; Modes = Greed Dungeon / Daily Boss cards; Talents = Skill Tree entry + Temper Blade.
- **Bottom Nav (5 Tabs, `HomeBottomNav`):** icon + caption tabs `Shop & Lootbox` (stall) | `Hero & Gear` (helmet) | `Home` (torii) | `Modes (Greed Dungeon & Daily Boss)` (crossed swords) | `Talents` (star); the selected tab uses the ember frame.

## 2. Retention, Progression & Push-Your-Luck Loops
1. **Daily Login & AFK Rewards:** 7-day repeating login (`x2` via Ad); AFK Gold & Stones capped at `12h` (`43200s`) + Fast Forward `2h` (`3/day` via Ad).
2. **Equipment & Lootbox Pity:** 4 slots (`WEAPON`, `ARMOR`, `RING`, `TALISMAN`), Gold + Stone upgrades, `3-to-1` Merge (`COMMON -> RARE -> EPIC`), Golden Chest hard pity at `10` pulls.
3. **Blood Contracts (Khế Ước Huyết Chiến — Pre-Elite / Pre-Boss):**
   - Optional Push-Your-Luck modal before Elite/Boss nodes (e.g., *Enemy +25% ATK -> +1 Standard Key & x1.5 Node Gold*; *Parry Window -20ms -> Guaranteed EPIC Blessing & x1.5 Upgrade Stones*).
4. **Greed Dungeon (Hầm Ngục Tham Lam — `Modes` Tab):**
   - Escalating 1v1 floors (`x1.0 -> x1.5 -> x2.0 -> x2.5 -> x3.0+` reward multiplier) with persistent HP/AP and accumulated temporary loot pot.
   - After every floor victory: choose **Retreat (claim 100% pot)** or **Push Deeper (increase multiplier & difficulty)**.
   - On defeat mid-run: `50%` of the accumulated pot is lost unless the player uses the **Greed Insurance (`greed_insurance` Rewarded Ad)** button on the Defeat modal to keep **`100%`**.

## 3. Natural High-Intent Rewarded Ad Map & Monetization Guardrails
| Emotional Moment | Placement ID | Location | Reward Granted |
| :--- | :--- | :--- | :--- |
| Bad RNG / Optimizing build | `blessing_reroll` / `blessing_take_two` | Blessing Picker Popup | Reroll 3 new Blessings (`1/popup`), or Take 2 Blessings on Elite clear (`1/expedition`). |
| Pre-Boss anxiety | `campfire_overcharge` | Campfire / Rest Node (Node 3 or Pre-Boss) | Upgrade free `40% HP` rest to **`100% Max HP + +5 AP`** entering the Boss fight. |
| Near-win frustration | `expedition_second_wind` | Defeat Modal (Node 4+ / Boss) | Revive with **`60% Max HP`** + clear debuffs + preserve all active Blessings (`1/expedition`). |
| Jackpot / Boss clear hype | `boss_double_loot` | Expedition Victory Modal | **`x2` Gold & Upgrade Stones** + **`+1` bonus equipment drop roll** (or `greed_insurance` on Greed Dungeon loss). |
| Small resource shortfall | `upgrade_relief_pack` | `HeroGearTab` Upgrade Bar | Grants exact missing Gold (`<= 200`) & Upgrade Stones (`<= 10`) to finish an upgrade immediately (`max 3/day`). |

- **Offline & VIP Guardrails:** When offline, hide/disable Ad buttons cleanly without blocking gameplay. `hasVipSkipAds == true` grants all Rewarded Ad perks instantly. Interstitial Ads remain blocked on Stages 1–5, blocked after Boss defeat, gated by `180s` cooldown, and disabled permanently by `no_ads` / `vip_skip_ads`.

## 4. Offline Anti-Time-Cheat
Track `antiCheat.maxTimestampEverSeen`. If `now < maxTimestampEverSeen`, return `0` AFK elapsed time and block daily login/relief counter resets until clock catches up.

## Skill Tree Economy (Hellfire Samurai)
- Hell Ember drops: `2` per stage clear, `+4` on Boss stages (`6`), `+3` per Elite expedition node (a normal 7-node run is about 5 Ember). Full tree = 139 Ember + 5,750 Gold (about 25 runs), vs 13,380 Gold from a first clear of all 20 stages.
- Costs (Ember / Gold): Grudge Slash 5/250, Hellfire Eruption 12/500, Blood Oath 12/500, Burning Ward 15/700, Ashen Chains 25/1000, Soul Sever 25/1000, Naraka Gate 45/1800.
- Skill power target: damage above a Basic Attack per AP spent (AP cost + the forfeited Basic `+1`) of about 40-50 for tier 1-3 skills (Brand 43, Eruption 48, Chains 48, Grudge 33 avg and higher when low HP, Sever 32 and about 47 when executing) and about 57 for the 6-AP Naraka Gate (it also burns the caster).
