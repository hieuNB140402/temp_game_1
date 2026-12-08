# SPEC 02: HOME HUB, RETENTION LOOPS, MONETIZATION & OFFLINE SAFETY

## 1. Adaptive Portrait Home Screen Layout (Central Hub, Portrait-Only)
All home panels and modals MUST use Godot `Control` anchors + Safe-Area insets (`ResponsiveLayout`) so the layout adapts cleanly across any portrait aspect ratio (9:16, 9:19.5, 9:20, 3:4 tablets) without hardcoded pixel offsets:
- **Top Bar:** Anchored top-wide (plus top safe-area inset); Gold, Gems, Keys, Settings (Audio, Cloud Save, Restore Purchases).
- **Left Column:** Anchored top-left; Daily Login (red dot badge), Quests (Daily + Achievements), Free Ad Rewards.
- **Right Column:** Anchored top-right; IAP Packs (Starter Pack / No Ads / Chapter Pass), AFK Chest (filling animation).
- **Center Stage:** Centered dynamically between columns; Active Hero idle display (tap to quick-swap), Current Chapter/Stage label, Primary `PLAY` button.
- **Bottom Nav (5 Tabs):** Anchored bottom-wide (plus bottom safe-area inset); `Shop & Lootbox` | `Hero & Gear` | `Home (Default)` | `Modes (Tower/Daily Boss)` | `Talents`.

## 2. Retention & Progression Loops
1. **Daily Login:** 7-day repeating cycle. Modal includes optional `x2 Reward (Watch Ad)` button.
2. **AFK Rewards:** Generates Gold & Upgrade Stones per minute scaled by `highestChapter` & `highestStage`.
   - Cap: `maxAccumulateSeconds = 43200` (12 hours).
   - Fast Forward: Watch 1 Rewarded Ad -> instant 2 hours of AFK output (max 3/day).
3. **Ad Milestones:** Daily shop items claimable via 1 Ad + Weekly milestone chest at 3 / 5 / 10 ads watched.
4. **Lootbox & Pity System:**
   - `Standard Chest`: Keys or Gold, plus 2 free ad-opens/day (4h cooldown).
   - `Golden Chest`: Golden Keys or Gems. **Hard Pity:** Every 10th pull guarantees `EPIC` (`pityCounters["box_golden"]` resets to 0 on Epic drop).
5. **Equipment System:**
   - 4 Slots: `WEAPON`, `ARMOR`, `RING`, `TALISMAN`.
   - **Upgrade:** Spend Gold + Upgrade Stones to increase `level` (scales `baseStats`).
   - **Merge:** Combine 3 identical `templateId` + `rarity` items into 1 item of next rarity (`COMMON -> RARE -> EPIC`), unlocking `passivesByRarity`.

## 3. Hybrid-Casual Monetization Rules
- **Rewarded Ads (Primary):** Revive (1/battle), x2 Victory Loot, Free Trial Hero (1 stage), Tower Buff Reroll, AFK Fast Forward, Daily Login x2, Ad Chests.
  - If offline: hide or disable Ad buttons cleanly with "Requires Internet" tooltip.
- **Interstitial Ads (Strict Guardrails):**
  - NEVER show during Stages 1–5 (new player protection).
  - NEVER show immediately after Boss Defeat.
  - Minimum cooldown: `180 seconds` since `interstitialLastShownTimestamp`.
  - Disabled permanently if `hasNoAds == true` OR `hasVipSkipAds == true`.
- **VIP Skip Ads (`hasVipSkipAds == true`):** Bypasses all Rewarded Ad video playback and immediately grants rewards.
- **IAP Products (Non-Consumable priority):** `no_ads`, `vip_skip_ads`, `starter_pack_v1`, `hero_unlock_<id>`, `chapter_pass_ch1`. Always support `Restore Purchases`.

## 4. Offline Anti-Time-Cheat
- Track `antiCheat.maxTimestampEverSeen` (Unix seconds).
- On app launch / claim check:
  - If `now < maxTimestampEverSeen`: clock rollback detected -> return `afk_elapsed = 0` and do NOT advance `dailyLogin` until `now >= maxTimestampEverSeen`.
  - Else: update `maxTimestampEverSeen = now`.
- Whenever online (during Ad load or Cloud Save), optionally sync `lastServerSyncedTimestamp` from HTTP `Date` header.
