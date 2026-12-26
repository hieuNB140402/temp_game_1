#!/bin/bash
# build.sh <python with numpy, scipy, Pillow> <work dir> <project>: the rig, then every effect sheet, packed, into the project. A new fx point needs a second run (trails read the rig in the project).
set -e; PY=$1; W=$2; H=$(cd "$(dirname "$0")" && pwd); P=$3; N=enemy_eclipsed_knight; mkdir -p "$W/vfx" "$P/assets/sprites/units/$N/rig" "$P/assets/sprites/vfx/$N"
$PY -I "$H/rig/tools/build_knight.py" "$H/source" "$P/assets/sprites/units/$N/rig"; rm -f "$P/assets/sprites/units/$N/rig/"_*
for f in flames state_fx atk_vanguard atk_eclipse; do $PY -I "$H/fx/$f.py" "$W/vfx" > /dev/null; done
$PY -I "$H/fx/swallow.py" "$W/vfx" "$P/assets/sprites/units/$N/rig" > /dev/null   # needs the rig just built
$PY -I "$H/fx/umbral.py" "$W/vfx" "$P/assets/sprites/units/$N/rig" > /dev/null   # his three attacks (torn darkness)
$PY -I "$H/fx/enter.py" "$W/vfx" > /dev/null   # the entrance
$PY -I "$H/fx/pack.py" "$W/vfx"; cp -r "$W/vfx/." "$P/assets/sprites/vfx/$N/"
