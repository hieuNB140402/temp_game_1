# The Samurai's skill effects in ink and hellfire (PLAN Task 20.52)

Draw into a scratch folder, pack, then copy the sheets to `assets/sprites/vfx/hero_samurai/`:

    <venv python> -I art_src/hero_samurai64/fx/ink/<script>.py <out dir>          (yama.py: <out dir> x [names])
    <venv python> -I art_src/enemy_veyrath/fx/pack.py <out dir>                   (118 MB of pictures in memory become 26)

| Script | Skill | Sheets |
|---|---|---|
| `wave.py` | Bloodfire Wave | `wave_ink_*` |
| `guard.py` | Purgatory Guard (blue) | `guard_ink_*` |
| `mark.py`, `oni_home.py` | Hellfire Mark, the Oni mask that brings the extra turn home | `mark_ink_*` |
| `step.py` | Netherworld Step, the gate of hell and its hands | `step_ink_*` |
| `rush.py` | Hell Rush, with a slow gate of its own (`step.py`, `slow`) | `rush_ink_*` |
| `riposte.py` | Reverse Scale Riposte | `riposte_ink_*` |
| `absorb.py` | Ash Absorption | `absorb_ink_*` |
| `sever.py` | Soulsever (blue, with its own gate) | `sever_ink_*` |
| `chain.py` | Crimson Chain Slash (the three old cuts stay) | `chain_ink_*` |
| `pyre.py` | Heavenfire Pyre | `pyre_ink_*` |
| `body.py` | Undying Flame Body | `body_ink_*` |
| `asura.py`, `oni3d.py` | Asura Realm, the giant oni carved from faceted blocks | `asura_ink_*` |
| `yama.py` | Yama's Slash | `yama_ink_*` |
| `enter.py` | He comes into a fight: the pit of hell, the landing, the fire going home | `enter_ink_*` |

Helpers: `sumi.py` (brush, thorns, canvas, `write`), `oni.py` (the mask), `brush.py`, `warlord.py`.
Twin Slash keeps its older effect. The lasting seal over a marked enemy is `assets/sprites/vfx/karma/mark64_glyph`.
