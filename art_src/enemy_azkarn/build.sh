#!/bin/bash
# build.sh <venv python> <work dir> [project]: Azkarn from source: rig, sheets, packed, into the project, then his attacks into data/enemies.json
#   The venv needs numpy, scipy and Pillow. Sounds apart: tools/audio/synth_azkarn_skills.py (his attacks), synth_azkarn.py (his states and entrance). Afterwards: godot --headless --path <project> --import
#   Without [project] it only builds into <work dir>. About 3 minutes.
set -e; PY=$1; mkdir -p "$2/rig" "$2/vfx"; W=$(realpath "$2"); H=$(cd "$(dirname "$0")" && pwd); T=$H/rig/tools; F=$H/fx; E=enemy_azkarn; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
AZKARN_EXTRA=$T/azkarn_miss.py:$T/azkarn_wind.py:$T/azkarn_frost.py:$T/azkarn_lamps.py:$T/azkarn_ninety.py:$T/azkarn_enter.py $PY -I $T/build_azkarn.py $H/source $W/rig
{ echo "states.py $W/vfx $H/source"; for n in lamps gather dark cut; do echo "enter.py $W/rig $W/vfx $n"; done
  J() { f=$1; shift; for n in "$@"; do echo "$f.py $W/rig $W/vfx $n"; done; }      # his five attacks since Task 20.186 (cb_ cw_ ch_ cl_ cn_)
  J beat cb_husk cb_pass cb_seam cb_split cb_burn_1 cb_haul cb_burn_2 cb_leave cb_home; J skein cw_throw cw_run cw_hole cw_pluck cw_back; J stopped {lay,hang,fly,stab}{1,2,3,4}
  J lantern cl_give cl_melt cl_loom cl_reap cl_{lamp,out,burn}_{1,2,3,4} cl_reach_{1,2,3}; J sun cn_rise cn_sky cn_still cn_dead cn_part cn_fall cn_split cn_{shade,cut,vein}_{1,2,3,4,5}
} | xargs -P ${JOBS:-4} -L1 bash -c "$PY -I $F/\$0 \"\$@\""
$PY -I $H/../enemy_veyrath/fx/pack.py $W/vfx
[ -z "$3" ] && exit 0
P=$(realpath "$3"); rsync -a --exclude '_*' --exclude portrait.png $W/rig/ $P/assets/sprites/units/$E/rig/; rsync -a $W/vfx/ $P/assets/sprites/vfx/$E/; $PY -I $F/wire.py $P/data/enemies.json
