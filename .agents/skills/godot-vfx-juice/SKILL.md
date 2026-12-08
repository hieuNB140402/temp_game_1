---
name: godot-vfx-juice
description: >-
  Author Godot 4 2D Dark Fantasy VFX, shaders (.gdshader), GPUParticles2D bursts,
  procedural Tween animations, hit-stop, and Camera2D shake for Blade Pulse.
  Use when implementing combat visuals, telegraph glows, parry sparks, slash arcs,
  or guard-break shatters.
---

# Blade Pulse — Godot 4 Dark Fantasy VFX & Juice

Use this skill when building or polishing shaders, particles, procedural combat motion, and screen-space feedback in Godot 4. Always align with `docs/ai_specs/04_ai_asset_and_juice.md` and `SKILL.md` (strict EventBus decoupling, <300 lines per script).

## Core Visual Contract (Dark Fantasy Readability)
| Combat Event | Color Language | Motion / Camera / Time Feedback |
| :--- | :--- | :--- |
| **Parryable Telegraph** | Bright White-Gold (`#FFE98A`) pulsing outline | Brief glint flash at `telegraphCueMs` |
| **Unblockable Telegraph** | Intense Crimson-Red (`#FF2A3B`) outline | Warning pulse; flashes red so player immediately chooses Dodge |
| **Perfect Parry** | Gold sparks (`GPUParticles2D`) + white flash | Hit-stop (`0.06s`, `time_scale = 0.05`) + Medium Shake (`10px`, `0.12s`) |
| **Counterattack** | Ember Gold & Crimson slash arc | Dash tween (`0.12s` out / `0.20s` back) + Hit-stop + Heavy Shake (`16px`, `0.15s`) |
| **Guard Break (Stun)** | Ice Cyan / White shards (`#66F0FF`) | Hit-stop (`0.07s`, `time_scale = 0.05`) + Heavy Shake (`16px`, `0.18s`) |
| **Normal Hit Taken** | White hit-flash (`0.08s`) + subtle dark vignette | Recoil tween + Light Shake (`6px`, `0.12s`) |
| **Dodge / Perfect Dodge** | Ghost afterimage trail (Spectral Cyan for Perfect) | Quick lean-back / horizontal slip tween (`0.14s`) |

## Workflow
1. Read [shader_and_juice_cookbook.md](./references/shader_and_juice_cookbook.md) for ready-to-use Godot 4 `canvas_item` shader templates (`hit_flash.gdshader`, `telegraph_glow.gdshader`, `slash_arc.gdshader`) and Tween/Hit-stop/Shake patterns.
2. Subscribe VFX controllers exclusively to `EventBus` signals (`enemy_telegraph_cue`, `defense_resolved`, `counterattack_triggered`, `hit_stop_requested`, `camera_shake_requested`, `enemy_break_changed`, `player_action_impact`). NEVER couple VFX scripts to `BattleFSM.gd` internals.
3. For hit-stop, ALWAYS use `get_tree().create_timer(duration_sec, true, false, true)` (with `ignore_time_scale = true`) and guard against overlapping hit-stops so `Engine.time_scale` always restores cleanly to `1.0`.
4. Keep particles lightweight for 60 FPS mobile Android (`amount` 16–36, `one_shot = true`, `explosiveness = 0.9`, simple additive radial/spark textures or procedural `GradientTexture2D`).
5. **Device-Adaptive Portrait Positioning:** Always compute VFX spawn positions, atmospheric emitters, and ground crack coordinates relative to `hero_actor.global_position`, `enemy_actor.global_position`, or `get_viewport().get_visible_rect().size` — never hardcode `1080`, `1920`, or `1056` pixel coordinates.

## Validation Checklist
- All shaders compile with zero warnings under Godot 4 Compatibility / Mobile renderer.
- `Engine.time_scale` returns to `1.0` even if two hit-stops overlap or the scene changes mid-combat.
- Unblockable red glow is unmistakably distinct from parryable gold glow even on dim mobile screens.
