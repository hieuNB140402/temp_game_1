---
name: game-audio-pipeline
description: >-
  Synthesize and maintain 100% local Dark Fantasy SFX and seamless looping BGM
  (.wav) for Blade Pulse using Python (numpy + scipy). Generates the 5 mandatory
  combat timing cues (sfx_cue_parryable, sfx_cue_unblockable, sfx_parry_clang,
  sfx_dodge_whoosh, sfx_guard_break), combat/UI SFX, and Dark Fantasy BGM loops.
  Use when creating, regenerating, or tuning game audio assets.
---

# Blade Pulse — Local Python Audio Pipeline (Dark Fantasy)

Use this skill to generate or tune all sound effects and looping Dark Fantasy BGM locally without external APIs or downloads. Aligns with `docs/ai_specs/04_ai_asset_and_juice.md`.

## Timing Precision Rule (CRITICAL)
All 5 mandatory combat timing SFX MUST have **zero leading silence** (`< 2ms` attack onset) so `AudioStreamPlayer` playback aligns accurately with `telegraphCueMs` and `impactTimeMs`:
1. `sfx_cue_parryable.wav` — crisp metallic glint (parryable attack warning).
2. `sfx_cue_unblockable.wav` — low warning horn/buzz (`canParry == false`).
3. `sfx_parry_clang.wav` — sharp sword clash with ringing steel harmonics.
4. `sfx_dodge_whoosh.wav` — fast bandpass air swoosh.
5. `sfx_guard_break.wav` — armor/crystal shatter + heavy sub-bass drop.

## Usage

### Generate All SFX & BGM into `res://assets/audio/`
```powershell
python .agents/skills/game-audio-pipeline/scripts/generate_audio.py `
  --output assets/audio `
  --preset all
```

### Generate Only Specific Packs
- Mandatory + combat/UI SFX only:
  ```powershell
  python .agents/skills/game-audio-pipeline/scripts/generate_audio.py --output assets/audio --preset sfx
  ```
- Seamless Dark Fantasy BGM loops only (`bgm_home.wav`, `bgm_battle.wav`, `bgm_boss.wav`):
  ```powershell
  python .agents/skills/game-audio-pipeline/scripts/generate_audio.py --output assets/audio --preset bgm
  ```
- Regenerate a single named sound (e.g., tweak `sfx_parry_clang`):
  ```powershell
  python .agents/skills/game-audio-pipeline/scripts/generate_audio.py --output assets/audio --only sfx_parry_clang
  ```

## Output Directory Layout
- `assets/audio/sfx/*.wav` — 44.1 kHz, 16-bit PCM mono/stereo, peak-normalized to `-1.0 dBFS`, zero leading silence.
- `assets/audio/bgm/*.wav` — 44.1 kHz, 16-bit PCM stereo, seamlessly crossfaded at loop boundary (enable `edit/loop_mode = 1` in Godot `.import` or `AudioStreamWAV.LOOP_FORWARD`).

## Godot 4 Integration Tips
- Route audio through 3 buses: `Master`, `BGM` (default `-6 dB`), and `SFX` (default `0 dB`).
- Keep dedicated pooled `AudioStreamPlayer` nodes in `AudioManager.gd` so rapid multi-hit enemy combos (`ENEMY_HIT_RESOLVE`) can overlap parry clangs and cues without cutting each other off.
- When tweaking timbre, edit the corresponding synthesizer function in [generate_audio.py](./scripts/generate_audio.py), re-run `--only <name>`, and verify peak levels & duration in the CLI summary.
