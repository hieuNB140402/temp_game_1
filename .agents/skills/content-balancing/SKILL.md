---
name: content-balancing
description: >-
  Author and validate data-driven JSON configs for Blade Pulse (heroes.json,
  skills.json, enemies.json, equipment.json, lootboxes.json, stages.json, expedition.json, mechanics.json)
  according to docs/ai_specs/03_data_and_signals.md, ensuring valid cross-ID
  references, combat timing sanity, roguelite expedition nodes, and Dark Fantasy thematic naming.
  Use when adding or balancing heroes, skills, enemies, gear, chests, stages, blessings, or contracts.
---

# Blade Pulse — Content Authoring & Data Validation

Use this skill whenever creating or editing JSON files in `res://data/`.

## Rules
1. **Exact Field Contracts:** Never rename schema keys defined in `docs/ai_specs/03_data_and_signals.md`.
2. **Dark Fantasy Naming & Flavor:** Use grounded, moody Dark Fantasy names (e.g., *Ashen Ronin*, *Eclipse Kunoichi*, *Crypt Vanguard*, *Oathbreaker's Edge*, *Hollow Knight*, *Cathedral Warden*).
3. **Timing Sanity (Deliberate Pacing):**
   - Every enemy hit MUST satisfy `0 <= telegraphCueMs < impactTimeMs`.
   - Leave at least `550ms–800ms` between `telegraphCueMs` and `impactTimeMs` so human players can read the wind-up comfortably.
   - Multi-hit combo gaps should be `>= 650ms` to maintain a deliberate, readable combat rhythm and stay well clear of the `250ms` anti-spam lockout.
   - Optional Delayed Feints (`feintOffsetMs`) MUST satisfy `350ms <= feintOffsetMs < (impactTimeMs - telegraphCueMs)`.
4. **Progression, Expedition Nodes & 1v1 Challenge Sanity:**
   - Every stage in `stages.json` should define 5–7 `nodes[]` (`BATTLE`, `EVENT`, `REST`) ending in a `BOSS` node, plus a valid `mutator` (`NONE`, `POISON_MIASMA`, `BLIND_FOG`).
   - Elite and Phase 2 Boss encounters should mix parryable yellow and unblockable red hits (`Mixed Combos`), optional `feintOffsetMs`, and `shieldLayers` (`1..4`, `shieldDamageReduction` `0.5..0.9`).
   - Equipment slots MUST be one of `WEAPON`, `ARMOR`, `RING`, `TALISMAN`, with rarities `COMMON`, `RARE`, `EPIC`.

## Validation Command
After editing any JSON in `data/`, run:
```powershell
python .agents/skills/content-balancing/scripts/validate_data.py --data-dir data
```
To also verify that every unit has its 6 key-pose PNGs and all 5 mandatory timing SFX exist (for Phase 6):
```powershell
python .agents/skills/content-balancing/scripts/validate_data.py --data-dir data --check-assets assets
```
