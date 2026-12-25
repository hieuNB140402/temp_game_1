#!/bin/bash
# build.sh <venv python> <work dir> [project]: Azkarn from source: rig, sheets, packed, into the project, then his attacks into data/enemies.json
#   The venv needs numpy, scipy and Pillow. Sounds apart: tools/audio/synth_azkarn.py. Afterwards: godot --headless --path <project> --import
#   Without [project] it only builds into <work dir>. About 3 minutes.
set -e; PY=$1; mkdir -p "$2/rig" "$2/vfx"; W=$(realpath "$2"); H=$(cd "$(dirname "$0")" && pwd); T=$H/rig/tools; F=$H/fx; E=enemy_azkarn; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
AZKARN_EXTRA=$T/azkarn_miss.py:$T/azkarn_wind.py:$T/azkarn_frost.py:$T/azkarn_lamps.py:$T/azkarn_ninety.py:$T/azkarn_enter.py $PY -I $T/build_azkarn.py $H/source $W/rig
{ echo "states.py $W/vfx $H/source"; for n in shell passed thread opened rip gash_1 gash_2 back; do echo "miss.py $W/rig $W/vfx $n"; done
  for n in arc draw spin tug load tear gash_1 gash_2 gash_3; do echo "wind.py $W/rig $W/vfx $n"; done
  for n in lay1 lay2 lay3 lay4 hang1 hang2 hang3 hang4 fly1 fly2 fly3 fly4 gash1 gash2 gash3 gash4; do echo "frost.py $W/rig $W/vfx $n"; done; for n in give melt loom reap hung_1 hung_2 hung_3 hung_4 out_1 out_2 out_3 out_4 reach_1 reach_2 reach_3 gash_1 gash_2 gash_3 gash_4; do echo "lamps.py $W/rig $W/vfx $n"; done; for n in rise sky still dead part fall shade_1 shade_2 shade_3 shade_4 shade_5 cut_1 cut_2 cut_3 cut_4 cut_5 gash_1 gash_2 gash_3 gash_4 gash_5 gash_6; do echo "ninety.py $W/rig $W/vfx $n"; done; for n in lamps gather dark cut; do echo "enter.py $W/rig $W/vfx $n"; done
} | xargs -P ${JOBS:-4} -L1 bash -c "$PY -I $F/\$0 \"\$@\""
$PY -I $H/../enemy_veyrath/fx/pack.py $W/vfx
[ -z "$3" ] && exit 0
P=$(realpath "$3"); rsync -a --exclude '_*' --exclude portrait.png $W/rig/ $P/assets/sprites/units/$E/rig/; rsync -a $W/vfx/ $P/assets/sprites/vfx/$E/; $PY -I $F/wire.py $P/data/enemies.json
