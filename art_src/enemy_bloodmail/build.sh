#!/bin/bash
# build.sh <python with numpy, scipy, Pillow> <work dir> <project>: the rig, then every effect sheet, packed, into the project
set -e; PY=$1; W=$2; H=$(cd "$(dirname "$0")" && pwd); P=$3; N=enemy_bloodmail; rm -rf "${W:?}/vfx" "${W:?}/rig"; mkdir -p "$W/vfx" "$W/rig" "$P/assets/sprites/units/$N/rig" "$P/assets/sprites/vfx/$N"
$PY -I "$H/rig/tools/build_bloodmail.py" "$H/source" "$W/rig" > "$W/rig.txt"; for f in "$W"/rig/*; do case $(basename "$f") in _rest*) ;; *) cp "$f" "$P/assets/sprites/units/$N/rig/";; esac; done
$PY -I "$H/fx/states_fx.py" "$W/vfx" > "$W/states.txt"; for f in loose fitting filled; do $PY -I "$H/fx/$f.py" "$W/rig/rig.json" "$W/vfx" > "$W/$f.txt"; done
$PY -I "$H/fx/enter.py" "$W/vfx" > "$W/enter.txt"   # the entrance
$PY -I "$H/fx/pack.py" "$W/vfx" > "$W/pack.txt"; cp -r "$W/vfx/." "$P/assets/sprites/vfx/$N/"; tail -1 "$W/pack.txt"
