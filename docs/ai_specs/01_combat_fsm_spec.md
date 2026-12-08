# SPEC 01: COMBAT STATE MACHINE, TIMING & FORMULAS

## 1. Finite State Machine (`BattleFSM.gd`)
Do NOT bypass states. All transitions must go through `change_state(next_state: State)`.
Combat pacing is **deliberate and readable** (no QTE tapping during player attacks; generous telegraph wind-ups before enemy strikes).

### State Flow
1. `BATTLE_INIT`:
   - Load Hero base stats + sum equipped Gear stats & passives.
   - Spawn Wave 1 enemy. Set `ap = hero.startAp` (default 3, max 9), `revive_used = false`.
   - Next -> `TURN_START` (Player turn).
2. `TURN_START`:
   - Tick status effects (Bleed, Burn, Buff/Debuff durations).
   - If active unit `is_stunned == true`: clear stun, reset Break Gauge to 0, switch turn -> `TURN_START`.
   - Else if Player turn -> `PLAYER_DECISION`.
   - Else if Enemy turn -> `ENEMY_TELEGRAPH`.
3. `PLAYER_DECISION`:
   - Display Enemy's pre-rolled `Intent` icon above enemy.
   - Wait for UI signal: Basic Attack (`apCost = 0`, `+1 AP`) or Skill (`apCost = 2..5`).
   - Next -> `PLAYER_ACTION`.
4. `PLAYER_ACTION`:
   - Deliberate attack cadence (~`850ms` total): Hero enters `telegraph` wind-up (`0..320ms`), dashes forward into `strike` impact (`320ms`), triggers hit-flash/SFX and applies Damage, Break Damage, and Status Effects directly (no QTE prompts).
   - Settles back to `idle` (`320..850ms`), then transitions -> `POST_ACTION_CHECK`.
5. `ENEMY_TELEGRAPH`:
   - Hide skill bar; show 2 large thumb buttons: `DODGE` (left) and `PARRY` (right).
   - Set `hit_index = 0`, `all_hits_parried = true`.
   - Hold readable wind-up (`450ms`) in `telegraph` pose before starting combo timeline -> `ENEMY_HIT_RESOLVE`.
6. `ENEMY_HIT_RESOLVE`:
   - Trigger telegraph cue (`telegraphCueMs`) when enemy begins dashing from home toward Hero in `telegraph` wind-up pose (`time_to_impact_ms` duration).
   - Just as enemy arrives at melee clash range (`impactTimeMs - parryWindowMs`), emit `enemy_strike_frame_started`: enemy swaps to crisp `strike` pose right in front of the Hero — **this active strike frame IS the Parry / Dodge window**!
   - Evaluate player tap timestamp against `hits[hit_index].impactTimeMs` via `TimingController.gd`.
   - On `PARRY`: Hero guards (`parry_dodge`), gold sparks + hit-stop + clang, enemy recoils. On `DODGE`: Hero slips back (`parry_dodge`). On `HIT`: Hero takes damage (`hurt`).
   - If more hits remain in combo AND Player HP > 0 -> increment `hit_index`, stay in `ENEMY_HIT_RESOLVE`.
   - If combo ends AND Player HP > 0 AND `all_hits_parried == true` -> `PLAYER_COUNTERATTACK`.
   - Else -> enemy returns to home -> `POST_ACTION_CHECK`.
7. `PLAYER_COUNTERATTACK`:
   - Execute Hero's `counterAttackId` automatically after a brief beat (~`600ms`) (high damage + heavy Break damage + hit-stop).
   - Next -> `POST_ACTION_CHECK`.
8. `POST_ACTION_CHECK`:
   - Check Break Gauge: if `enemy_break >= maxBreakGauge`, set `enemy.is_stunned = true`.
   - If Enemy HP <= 0 AND waves remain -> spawn next wave -> `TURN_START`.
   - If Enemy HP <= 0 AND no waves remain -> `BATTLE_VICTORY`.
   - If Player HP <= 0 AND `!revive_used` -> `REVIVE_PROMPT`.
   - If Player HP <= 0 AND `revive_used` -> `BATTLE_DEFEAT`.
   - Otherwise -> swap active turn -> `TURN_START`.
9. `REVIVE_PROMPT`:
   - Pause combat. Show Rewarded Ad / VIP Skip Ads modal.
   - On Ad Rewarded -> `revive_used = true`, restore 50% Max HP, clear debuffs -> `TURN_START` (Player turn).
   - On Decline / Offline -> `BATTLE_DEFEAT`.
10. `BATTLE_VICTORY` / `BATTLE_DEFEAT`:
    - Victory offers `x2 Loot (Rewarded Ad)` before committing rewards to `SaveManager`.

## 2. Timing Rules (`TimingController.gd`)
Let `delta_ms = abs(tap_time_ms - impact_time_ms)`.
- **Anti-Spam Lockout:** Any failed/early tap outside valid windows triggers `INPUT_LOCKOUT_MS = 280` where subsequent taps are ignored.
- **PARRY (`canParry == true`):**
  - Success if `delta_ms <= hero.parryWindowMs + gear_parry_bonus_ms` (deliberate default 120ms each side = 240ms total).
  - Result: 0 damage taken, `+1 AP`, deal parry Break damage to enemy.
  - Fail: take full damage, `all_hits_parried = false`.
- **DODGE (`canDodge == true`):**
  - Success if `delta_ms <= hero.dodgeWindowMs` (deliberate default 200ms each side = 400ms total).
  - Result: 0 damage taken, `all_hits_parried = false`.
  - **Perfect Dodge:** If `delta_ms <= 85ms`, grant `+1 AP`.
- **Unblockable Attacks (`canParry == false`):** Telegraph flashes RED. Pressing Parry always fails; player must Dodge.

## 3. Core Combat Formulas (`CombatFormula.gd`)
- **Defense Mitigation:** `mitigation = 100.0 / (100.0 + target_def * (1.0 - ignore_def_ratio))`
- **Final Damage:** `dmg = max(1, round(attacker_atk * skill_mult * mitigation * crit_mult * stunned_mult))`
  - `crit_mult`: `attacker.critDamage` if `randf() < attacker.critRate`, else `1.0`.
  - `stunned_mult`: `1.30` while target is Stunned, else `1.0`.
- **Break Damage:** Added directly to `enemy_break`. When `enemy_break >= maxBreakGauge`, enemy is Stunned for 1 full turn and takes `+30%` bonus damage while stunned.
