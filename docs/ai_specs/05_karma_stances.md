# 05 — Hellfire Samurai: "The Last Seal Keeper" (Thủ Ấn Cuối Cùng) (stances, Nghiệp Hỏa, 12 skills)

Replaces the old Hellfire Samurai kit (BURN + 8 skills). Code: `scenes/battle/KarmaCombat.gd` (state and rules), `PlayerActionResolver.gd` (the hero's side of a turn, moved out of `BattleFSM`),
`KarmaHud.gd` (HUD), `SkillTreeManager.migrate()`. Data: `data/heroes.json` (`mechanic`, `mechanicConfig`), `data/skills.json` (`karma` blocks), `data/skill_tree.json` (tree v2).
Tests: `tests/test_karma.gd`, `tests/fuzz_karma.gd`, `tests/test_audio.gd`; balance: `tools/sim/karma_sim.gd`.

## Decisions (confirmed with the user)
- **One enemy per wave stays.** Area / "adjacent enemies" / "random enemy" effects became single-target equivalents (below).
- **The 8 old skills are gone**; the 12 new ones use only the plain attack animation until their own animations / VFX are made (the old rig clips and `SkillVfx` stay in the repo, unused).
- **Parry AP stays +1 (parry) / +2 (perfect)**; Thế Tàn Tro adds +1 on top.
- **Old skill-tree progress is reset and the spent Hell Ember / Gold refunded** (`legacyRefund` in the tree, tree `version` 2 vs the saved version).
- Defaults below were confirmed as a block ("xác nhận").

## Resource and mechanic
- AP: max 9, the samurai starts with **4**. Basic attack (0 AP): 2 hits x 0.6 ATK, engraves 1 Nghiệp Hỏa, +1 AP (**+2 in Tàn Tro**). Parry +1 / perfect +2, **+1 more in Tàn Tro**.
- **Nghiệp Hỏa** (max 9, on the enemy; replaces BURN): at the start of the enemy's turn each stack deals `0.15 x ATK` (≈8 at 54 ATK) (`burnPctAtk`). No decay; reset per enemy. It thins the phase-2 mechanic shield the enemy gets back
  (-10% of the layers per stack, min 1 layer; enemies have no heals or armour gain yet, so "less healing" has no target).
- **Stances** (switch only through skills, applied AFTER the action: an action's bonuses use the stance and stacks it started with):
  - *Tàn Tro* (start): basic / parry give +1 AP more.
  - *Hỏa Ngục*: +35% damage dealt, +20% damage taken, every damaging action engraves +1 more (per action, not per hit).
  - *Luyện Ngục*: -30% damage taken; a Counterattack doubles the enemy's stacks (cap 9).
  - *A Tu La* (skill 12): both of the above for 3 of the player's turns (damage taken x0.84); stance changes are ignored while it lasts; ends in Tàn Tro.
- **Dấu Ấn** (mark, 2 player turns): the next hit (the first blow of a skill with several, `firstHit`) gets +50% damage and doubles what it engraves. **Vỡ Giáp**: the enemy takes +25% damage for 2 player turns.
- **Fire shield** (hero): a layer blocks one enemy hit completely; it lasts until the end of the next enemy turn. **Counter flag**: set when a Counterattack lands in an enemy turn, readable during the next player turn.
- **Extra action** (skill 9 on a clean target): the enemy turn is skipped once; it cannot chain (a second Dấu Ấn on a clean target in the same turn ends the turn).

## The 12 skills (cost / numbers are in data; stacks = Nghiệp Hỏa)
| # | Skill | AP | Stance after | Effect (single target) |
|---|---|---|---|---|
| 1 | Xích Ngục Liên Trảm `sk_karma_chain` | 2 | Hỏa Ngục | 3 x 0.5, engrave 2. From Tàn Tro: +0.25 (3rd hit +50%) and engrave +1 |
| 2 | Huyết Viêm Thập Tự `sk_karma_wave` | 3 | Tàn Tro | 1.5x, engrave 2; target already at 3+ stacks: +1 |
| 3 | Liệt Ngục Trảm `sk_karma_rush` | 4 | keep | 1.6x, 30% armour pierce, +10% per stack; 5+ stacks: +2 AP refund, 50% pierce |
| 4 | Thiên Hỏa Giáng Thế `sk_karma_pyre` | 7 | Hỏa Ngục | 5 x 0.6, engrave 5; cast in Hỏa Ngục: Vỡ Giáp |
| 5 | Quỷ Diện Thủ `sk_karma_guard` | 2 | Luyện Ngục | 1 shield layer, parry window +45 ms until the next player turn; HP < 60% or any debuff: +1 AP and 2 layers |
| 6 | Phệ Hỏa Hồi Nguyên `sk_karma_absorb` | 3 | Tàn Tro | absorb up to 3 stacks, heal 25% max HP x absorbed/3; in Hỏa Ngục: 0 AP and cleanse |
| 7 | Nghịch Lân Trảm `sk_karma_riposte` | 4 | Hỏa Ngục | 3.2x, engrave 3; after a Counterattack: 1 AP and a guaranteed crit |
| 8 | Quỷ Thần Nhập Thể `sk_karma_body` | 6 | Luyện Ngục | 2 turns: each successful parry burns the enemy for 0.8 ATK and engraves 1 |
| 9 | Nghiệp Hỏa Ấn `sk_karma_mark` | 2 | keep | mark (2 turns); target with 0 stacks: extra action |
| 10 | U Minh Bộ `sk_karma_step` | 4 | Tàn Tro | 1.2 ATK (engraves nothing, Task 20.228), then true damage = stacks x 0.5 ATK, consumes all stacks; from 6 stacks or on a kill: +3 AP and a mark |
| 11 | Đoạn Hồn Trảm `sk_karma_sever` | 6 | Tàn Tro | 3.0 + 1.5 x enemy HP lost + 0.12 per stack, stacks kept; in Hỏa Ngục with 7+ stacks: ignores 100% armour and the mechanic shield |
| 12 | Khai Mở: A Tu La Giới `sk_karma_realm` | 9 | A Tu La | 3.5x, engrave 4; inside the realm U Minh Bộ keeps the stacks and every Counterattack sets off a free blast (stacks x 0.5 ATK) |

Tree (`data/skill_tree.json`, version 2): 3 branches x 4 tiers (Hỏa Ngục Trảm: 1-4, Khai Ấn Phản Kích: 5-8, A Tu La Đạo: 9-12), loadout max 6, the whole first branch free (Task 20.204), each other node needs the one before it in its branch.
Cost about 3 Hell Ember + 110 Gold per AP (total ~150 Ember, ~5.5k Gold).

## Data schema
`heroes.json`: `"mechanic": "karma"`, `mechanicConfig` {maxStacks, burnPctAtk, shieldRefreshCutPerStack, markDealt, brittleTaken, blastTrueDmgPerStackAtk, reflectMult, stances{ASH,INFERNO,PURGATORY,REALM: parryApBonus | dealt | taken | engrave | counterDouble | counterBlast}}.
`skills.json` per skill: `noDamage` (no hit, e.g. mark / absorb / step), `info` (short button text), and a `karma` block: `stanceTo`, `engrave`, `perStackMult`, `lostHpMult`, `stackMult`, `mark`, `absorb` + `healPctPerAbsorb`, `blast`,
`shield`, `brittle`, `body`, `realm`, `apGainIn {stance: n}`, `bonus: [{when, ...}]`. A bonus `when` uses `stance` (name or list), `karmaMin`, `karmaZero`, `hpBelowPct`, `hasDebuff`, `counterLast`, `killed`, `any [..]`;
its effects: `mult`, `engrave`, `costTo`, `apGain`, `refundAp`, `ignoreDef`, `ignoreShield`, `forceCrit`, `extraAction`, `cleanse`, `shield`, `autoMark`, `brittle`. Bonuses see the state before the action (except `killed`).
`validate_data.py` checks every key, stance and condition.

## Code map
- `BattleFSM.karma` (null for other heroes), `skill_cost(skill)` (dynamic AP), hooks: cast cost / AP, parry (`PlayerActionResolver.on_parry`), skill landing (`resolve`), incoming hit (`modify_incoming`: shield, stance), turn start (`on_turn_start`, Nghiệp Hỏa burn),
  counter trigger, new enemy (`reset_for_enemy`: clears only what sits on the enemy, stacks / mark / Vỡ Giáp; the stance, shield, realm and Bất Diệt stay on the hero, and `RunCarry` takes them to the next expedition node), extra action in `_enter_post_action_check`. `EventBus.karma_changed(state)` drives the HUD (stance + buffs under the AP row, pips and marks on the enemy card, dynamic AP on skill buttons).
- `BattleFSM.gd` stays under 300 lines (270): the skill and parry resolution moved to `PlayerActionResolver`.

## Balance (karma_sim: real FSM, bots, parry tap offset N(0, sigma) ms)
Enemy turns to clear a stage / HP left, sigma 110 ms: Build 1 (Dấu Ấn, Xích Hỏa, Xung Kích, U Minh Bộ, Đoạn Hồn) clears boss stages in ~30-40% fewer turns than the free hero Ronin;
Build 2 (Thế Thủ, Nghịch Lân, Hỏa Thân, Hấp Thụ, U Minh Bộ, A Tu La) is about as fast as Ronin but keeps 15-20% more HP; samurai with only the basic attack is ~10% slower than Ronin.
Sigma 220 ms (casual timing): basic / Ronin win 28-60% of the hard stages (2:x, 3:5), Build 1 78-98%, Build 2 75-100%. Re-run: `godot --headless --path . -s tools/sim/karma_sim.gd -- 40 110`.

## Effects (phase 4, pilot done)
Code map: `KarmaVfx.gd` (one effect per `vfxId`, plus `burst` pixel-particle bursts, `scar` glowing cuts, `cracks`), `SkillMotion.gd` (`motion`: `pierce` = coil, dash through the enemy and stop behind him; `shadow_step` = vanish in smoke, reappear behind the enemy facing back, stab), `KarmaAura.gd` (see below), rig clips in `rig_skills.py`. A skill opts in with `anim` / `windupAnim` + `windupMs`, `motion`, `vfxId` in `skills.json`; `windupMs` must equal the clip length - 250 ms for a self-only skill (test checks it).
- **Stance on the katana:** `KarmaAura` sets the rig look per stance (`karma_ash`, `karma_inferno`, `karma_purgatory`, `karma_realm`; ramps in `RigFx`). A stance change flares along the blade and floats the stance name; nothing is drawn round the body or in front of the hero (no shield wall: the layers are shown by the HUD badge, a lost layer throws sparks off the blade).
- **Enemy:** flames at his feet and body grow with Nghiệp Hỏa (`6 + 6 x stacks` particles, max 60), a burst on each burn tick (`EventBus.karma_burn(stacks, damage)`), Dấu Ấn = diamond with a cross, Vỡ Giáp = cracked diamond above his head.
- `EventBus.karma_burn` is emitted by `KarmaCombat.burn()` at the start of the enemy's turn; `KarmaCombat.last_blast` / `snapshot()["last_blast"]` tell the effect how many stacks U Minh Bộ blasted.
- Piloted: Xích Ngục Liên Trảm (three scarring cuts), Liệt Ngục Trảm (armour cracks, dash through), Quỷ Diện Thủ (katana turned back across the chest, the free hand strokes it from the middle to the tip while the cold fire runs ahead, then flicks off), U Minh Bộ (smoke, stab from behind, a burst of fire per stack).

### Second half of the kit (pixelfx)
Phệ Hỏa Hồi Nguyên (a gold energy orb charges in front of his chest while the threads of fire run into it), Đoạn Hồn Trảm (a white-blue cleave through the enemy, then a flash and dust on the floor), Huyết Viêm Thập Tự (a crimson crescent flies from the sweep and cuts an X into him), Nghiệp Hỏa Ấn (a signal flare rises over the enemy and hangs as a star above the diamond) and, before that, Thiên Hỏa Giáng Thế (five pillars of fire rise under the enemy while he stays bowed over the planted katana), Nghịch Lân Trảm (he sinks low, lunges and cuts UP: an ember comet ending in a star on his face), Quỷ Thần Nhập Thể (the katana planted, arms wide, a roar; a column of fire stands behind him while the buff lasts; a parry makes the blade go off in the attacker's face: `EventBus.karma_reflect`) and Khai Mở: A Tu La Giới (leap, slam, a violet rift along the floor and a violet pillar through the enemy, the world darkens) play pixelfx effects (`data/karma_fx.json`).

### The 64 x 64 samurai (Task 18.2, 2026-12-20)
The hero is now the owner's 64 x 64 chibi samurai on a cut-out rig at x1.5 (`art_src/hero_samurai64/`, built by `rig/tools/build_rig64.py <src> <out> 6`, one clip file per skill in `rig/tools/clips/`). Every skill has its own clip and pixel effects, each approved on its own demo; the effects above are replaced where `data/karma_fx.json` `drop` lists a part.
- Effect layers: `data/karma_fx.json` `layers.<vfxId>` is a list of sheets from `assets/sprites/vfx/karma/<id>/` placed on an anchor (`hero_ground`, `hero_chest`, `enemy_ground`, `enemy_chest`, `blade_hand`, `blade_tip`) with `dx` / `dy`, `t` (s from the skill's start), `px` (4.963 = one art pixel of the hero), `z`, optional `to` / `travel`, `minStacks` / `maxStacks`, `minShield`, `big`, `behind: "hero"` / `"enemy"` + `behindZ` (just behind that fighter in the arena), `between` (over the enemy, under the hero), `shake` / `shakeT` / `hitStop`. A layer with `flash` [r, g, b, a, secs], `shake` [amp, secs], `hitStop` [secs, scale] or `dim` [alpha, in, hold, out] instead of `fx` is a screen beat at its `t` (Aldric's skills). A sheet's `meta.pivot` (frame px) is the point put on the anchor (default its centre). `FxLayers.play` draws them.
- The floor Asura Realm splits seals right after the blow: `RealmFloor` plays the `persistent` layer `close` `after` 1.02 s behind the blow, where the skill's own split ends. Nothing stays on the floor for the realm's turns (the owner took it for a fault, Task 20.230); the status icon and the blade's colour show that the realm lasts.
- Added with Aldric's rework (2026-12-22, `data/skills.json` and `karma_fx.json`): a layer's `part` draws it on a rig picture (`blade`...) and moves with it; `needs` (`bleed`, `armorBreak`, `weak`, `shield`, `atkUp`, `hexburn`, `moonmark`) draws it only while that state is on. A skill's `motion: "march"` with `march` [[s, 0..1], ...] walks the hero along the clip's own steps to `stopPx` from the enemy; `push` and `sink` [[s, px], ...] move the enemy back or down during the skill; `landedFx: "none"` leaves an EXECUTE's ending to the skill's own layers.
- Added with the Samurai's rework (2026-12-22): `pierce.blink` (s) teleports him home after the hold instead of a slide (Hellrend, Soulsever; the flares are layers `blink_out` / `blink_in`, `blink_cold_*`); `shadowStep.homeAnim` / `homeSecs` play a clip of their own when he is back (Netherworld Step). A hit-stop holds the actor but not the layers: a layer after it must be timed about 0.15 s later than the actor's own time.
- Added with the ink effects (Task 20.52, 2026-12-24): `shadowStep.fx` / `hands` / `handsF` are the gate of hell and its hands, `leadOut` the time it opens before he sinks; `pierce.gate` and `leapArc.gate` (s) send him home through that gate and then play `homeAnim` (`HeroStateFx.gate_home`; `gateFx` gives Soulsever its blue one). `leapArc.wind` (s) hides him from there to the landing and makes the leap go straight up.
- Added with Task 20.144 (2026-12-25): `pierce.catch` [s after the blow, s it lasts] freezes the fight as the cut hangs half open; `pierce.gateFx` replaces fields of `shadowStep` for this gate (sheets, `secs`, `leadOut`), `wake` in it starts the clip at home that long after he began to sink; `tailMs` makes the whole action longer without moving the blow.
  `executeFx.night` blacks the arena out, `executeFx.world` [[t, slip, gap], ...] parts the picture along the cut (`WorldCut`), `executeFx.scar` is the mark left on a survivor. A skill's `warm` lists sheets its code plays, for `FxWarm`.
- Timing lives in `skills.json`: `impactMs` (the blow, the whole action grows by how much it is later than 340 ms), `stayMs` (a clip played on the spot or a leap lasts this long), `executeStayMs`, `leapArc`, `severFx`, `executeFx`. Motions: `""` (dash and strike), `stay`, `march`, `pierce`, `shadow_step`, `leap` (A Tu La Giới), `execute` (Diêm La Trảm on the spot). `test_karma` checks each clip against these.
- Diêm La Trảm (since Task 20.52): a low iai charge that breathes the fire of the floor into the scabbard while the sky darkens, the blade 2/10 out, then the draw: the arena goes black but for him and one white line across the screen, and the two halves of the picture slip apart with hell welling out between them; a kill splits him along the curved cut and burns him to ash (`ExecutionAsh.gd`), a survivor keeps a burning scar.

## Open (next phase)
- Effects for the basic attack and the counter if desired (all 12 skills now have clips and effects). Follow "no circular effects" (spec 04) and the demo-first workflow.
- Sounds per skill (only from files the user supplies; `data/audio.json`).
- A sound of its own for Diêm La Trảm (it plays the hero's default sounds).

### Fields of Valeria's skills (Task 20.185)
- `skills.json`: `"gone": [from, to]` hides her for that part of the clip (she is wind and afterimages), `"front": [from, to]` puts her over the split picture of the arena, `"bow"` bends a tall enemy at the waist until his neck reaches her hand (`EnemyBow`, worked out from each rig).
- `karma_fx.json`: `"stark"` shows the arena in two colours with both fighters as black shapes for a moment (`StarkFx`; great blows only), `"worldCut"` splits the picture of the arena, `"not": "dark"` leaves a layer out in the Corrupted form.
- One `hitStop` a skill at most, on its last blow: the sheets do not stop with the clip.

### Colours of a second form
`data/karma_fx.json` `tones`: `"<hero id>:<form>"` maps palette colours of the sheets to others. While the hero wears that form every layer of theirs is drawn in them (`FxLayers._tone_of`, `FxFlip.ink`); a layer with its own `"tone"` always is, and a colour that is not in the map stays. Valeria: red, white and gold in the mortal form, violet in the Corrupted one.
