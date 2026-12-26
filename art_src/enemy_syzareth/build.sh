#!/bin/bash
# build.sh <venv python> <work dir> [project]: the whole boss from source: rig, sheets, packed, into the project, then his attacks into data/enemies.json
#   The venv needs numpy, scipy and Pillow. Sounds apart: tools/audio/synth_syzareth_skills.py (his attacks), synth_syzareth.py (states, entrance, change). Afterwards: godot --headless --path <project> --import
#   source/twin.png comes from rig/tools/twin.py, the 124 x 124 figure from source/redraw_2026_12_25/clean.py.
#   Without [project] it only builds into <work dir>. About 6 minutes.
set -e; PY=$1; mkdir -p "$2/rig" "$2/vfx"; W=$(realpath "$2"); H=$(cd "$(dirname "$0")" && pwd); T=$H/rig/tools; F=$H/fx; E=enemy_syzareth
SYZARETH_EXTRA=$T/syzareth_hunt.py:$T/syzareth_through.py:$T/syzareth_devour.py:$T/syzareth_closing.py:$T/syzareth_hands.py:$T/syzareth_halves.py:$T/syzareth_eclipse.py:$T/syzareth_enter.py:$T/syzareth_burn.py $PY -I $T/build_syzareth.py $H/source $W/rig
$PY -I $F/states.py $W/vfx & $PY -I $F/umbral.py $W/rig $W/vfx parting_total parting_twin & printf '%s\n' enter shadow pierce swallow_light fold_night grasp split_world drain | xargs -P ${JOBS:-4} -I{} $PY -I $F/{}.py $W/rig $W/vfx; wait
$PY -I $F/pack.py $W/vfx
[ -z "$3" ] && exit 0
P=$(realpath "$3"); rsync -a --exclude '_*' $W/rig/ $P/assets/sprites/units/$E/rig/; rsync -a --exclude hs_hit2_bend --exclude tt_hit_3_bend $W/vfx/ $P/assets/sprites/vfx/$E/; $PY -I $F/wire.py $P/data/enemies.json
