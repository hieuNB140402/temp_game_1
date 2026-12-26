# 08 — Relics

Task 17.1, the first piece of the endgame (Relics, then Endless Abyss, then Trial Tower), decided with the owner on 2026-12-18.
Relics are kept items that change how a fight plays, apart from the 4 gear slots. The numbers live in `data/relics.json`; the save
side in `autoload/RelicVault.gd` (static, not an autoload); the fight side in `scenes/battle/RelicEffects.gd` (`BattleFSM.relics`,
rebuilt every fight); the screens in `scenes/home/RelicSlots.gd`, `RelicPopup.gd`, `RelicAltar.gd`, `RelicCell.gd` (Hero tab) and `scenes/battle/RelicHud.gd`.
Tests: `tests/test_relics.gd`. Data checks: `.agents/skills/content-balancing/scripts/validate_relics.py`.

## 1. Slots

- 3 Relic slots, one set for every hero (`relics.worn`, owner 2026-12-24), opened in order: slot 1 when stage 1-10 is cleared, slot 2 at Abyss floor 10, slot 3 at Abyss floor 25
  (`slots[]`; `abyss.bestFloor` in the save, written by the Endless Abyss in 17.2). A closed slot shows a lock and what opens it.
- A Relic sits in one slot at a time; putting it in another slot empties the first. Taking one out costs nothing.

## 2. Getting and growing them

- No new currency. Drops: `drops[role]` gives a chance and rarity weights for ELITE (5%), BOSS (10%) and CHAPTER_BOSS (the boss of
  1-10, 2-5, 3-5: 35%), in STAGE expeditions, once slot 1 is open. A Relic not owned yet is preferred within the rolled rarity.
  The Endless Abyss gives Relics too: its ELITE / BOSS floors roll those tables, and the first clears of floors 10, 20, 25, 30, 40
  and 50 give one (`09_modes.md`).
- `firstRelic`: the 1-10 boss always gives Serrated Tsuba to a player who owns no Relic, so the slot that opens there is never empty.
- A Relic won in an expedition goes into the bag (`bonus_loot.relics`) and is lost with it on a defeat, like the rest of the bag.
- A duplicate becomes Hell Ember: `duplicateEmber` COMMON 1, RARE 2, EPIC 4.
- Levels 1-5. `upgradeCost[rarity]` lists the 4 steps in Upgrade Stones and Gold. Every value of an effect is a list of 5, one per level.

## 3. The Relics

| Relic | Rarity | Effect (Lv.1 → Lv.5) |
|---|---|---|
| Broken Bell | COMMON | A Perfect Parry deals +8 → +16 Break |
| Flaying Hook | COMMON | Each Bleed tick takes 3 → 8 Break |
| Oathkeeper's Guard | COMMON | Counterattacks +15% → +40% damage and +5 → +12 Break |
| Infernal Mask | COMMON | In Hỏa Ngục or A Tu La Giới, skills +10% → +20% damage |
| Serrated Tsuba | RARE | The basic attack makes the enemy Bleed 10% → 20% ATK for 2 turns (with Nghiệp Hỏa it sets off Bloodfire) |
| Crimson Chalice | RARE | When a Bleed ticks, heals 1% → 3% Max HP, once a turn |
| Ashen Heart | RARE | Nghiệp Hỏa burns +20% → +45% |
| Phantom Feather | RARE | A Perfect Dodge gives +1 AP (once per enemy turn) and the next skill +10% → +30% |
| Headsman's Seal | RARE | Execution kills at +4% → +8% more HP, and its gold +10% → +30% |
| Soul Mirror | EPIC | 60% → 100% of every hit taken is dealt back |
| Cursed Crown | EPIC | +18% → +30% ATK, −15% Max HP |
| Branding Iron | EPIC | A Perfect Parry strikes back for 50% → 80% ATK and engraves 1 Nghiệp Hỏa (once per enemy turn) |

- Stat bonuses (`effect.bonuses`) go through `RunEffects` as a source RELIC entry, so they stack with Blessings and show on the Hero tab.
- The other effects are hooks in `RelicEffects`: `on_parry`, `on_dodge`, `shape` (damage of a skill or counter), `on_hit` (the basic
  attack's Bleed), `on_enemy_tick` (Bleed ticks), `on_hit_taken` (reflect), `on_turn_start` (the once-per-enemy-turn flags).
- Serrated Tsuba is the hero's only Bleed for now: Flaying Hook and Crimson Chalice do nothing without it (bot sims).

## 4. Screens

- HERO screen: a column of 3 Relic slots at the hero's right (picture and level; a closed slot shows its unlock text). A tap opens the Relic screen with that slot lit.
- Relic screen (`RelicPopup`, an altar since PLAN Task 20.91): the Relic on show over the candle plinth with its name and its level as five studs, the three slots down the left (`RelicAltar`); what it does, and each number the next
  level changes (`RelicVault.next_numbers`); EQUIP (into the lit slot, taking the place of what is there) or TAKE OUT, and UPGRADE with its price, locked with the red number when short; at the foot all twelve Relics (`RelicCell`), the owned
  ones first, one not found yet as a dark shape that says where Relics come from. A long phone shows them larger, four to a row. The number on a cell is the slot it is worn in.
- Battle: the equipped Relics' icons sit at the right of the stance line on the hero's card. When one acts, its icon pops and its
  name (rarity colour) and what it did rise above the hero or the enemy, above the combat words.
- Expedition: a Relic won flies into the bag with the loot (`+1 BROKEN BELL`); the end screen shows it as a tile, NEW or the Hell Ember it became, and a tap names it.
- Icons reuse the UI kit's atlas for now (bell, swords, armour, helmet, sword, drop, heart, bolt, skull, shield, star, talisman).
