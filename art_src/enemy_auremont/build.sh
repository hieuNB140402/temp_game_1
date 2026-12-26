#!/bin/bash
# build.sh <venv python> <work dir> [project]: King Auremont from source: rig, sheets, packed, into the project, then his attacks into data/enemies.json
#   The venv needs numpy, scipy and Pillow. Sounds apart: tools/audio/synth_auremont_skills.py (the six attacks), synth_auremont.py (states and scenes). Afterwards: godot --headless --path <project> --import
#   Without [project] it only builds into <work dir>.
set -e; PY=$1; mkdir -p "$2/rig" "$2/vfx"; W=$(realpath "$2"); H=$(cd "$(dirname "$0")" && pwd); T=$H/rig/tools; F=$H/fx; E=enemy_auremont; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 KING_RIG=$W/rig      # where the sheets read his joints
$PY -I $T/build_king.py $H/source $W/rig; $PY -I $T/spent.py $W/rig $W/spent.npy
printf '%s\n' "reveal.py $W/vfx $H/source/syzareth_open.png" "decree.py $W/vfx" "grasp.py $W/vfx" "tribute.py $W/vfx" "throne.py $W/vfx" "nights.py $W/vfx" "noon.py $W/vfx" "dawn.py $W/vfx $W/rig $W/spent.npy" | xargs -P ${JOBS:-3} -L1 bash -c "$PY -I $F/\$0 \"\$@\""
$PY -I $H/../enemy_veyrath/fx/pack.py $W/vfx
[ -z "$3" ] && exit 0
P=$(realpath "$3"); rsync -a --exclude '_*' $W/rig/ $P/assets/sprites/units/$E/rig/; rsync -a $W/vfx/ $P/assets/sprites/vfx/$E/; $PY -I $F/wire.py $P/data/enemies.json
