#!/bin/bash
# build.sh <python with numpy, scipy, Pillow> <work dir> <project>: the rig, then every effect sheet, packed, into the project
set -e; PY=$1; W=$2; H=$(cd "$(dirname "$0")" && pwd); P=$3; N=enemy_sunpiercer; rm -rf "$W/vfx" "$W/rig" "$W/pk"; mkdir -p "$W/vfx" "$P/assets/sprites/units/$N/rig" "$P/assets/sprites/vfx/$N"
$PY -I "$H/rig/tools/build_archer.py" "$H/source" "$W/rig"; cp "$W"/rig/* "$P/assets/sprites/units/$N/rig/"
for f in "$H"/fx/*.py; do case $(basename $f) in fxkit.py|pack.py) ;; *) $PY -I $f "$W/vfx" "$H/source" "$W/rig" > "$W/$(basename $f).txt";; esac; done
cp -r "$W/vfx" "$W/pk"; $PY -I "$H/fx/pack.py" "$W/pk" > "$W/pack.txt"; cp -r "$W/pk/." "$P/assets/sprites/vfx/$N/"
