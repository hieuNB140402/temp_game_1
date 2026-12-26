#!/bin/bash
# build.sh <python with numpy, scipy, Pillow> <work dir> <project>: rebuilds the Gravelayer's rig and effect sheets from source/owner.png and puts them into the project (not his data: tools_port/port.py)
set -e; P=$1; O=$2; J=$3; H=$(dirname "$(readlink -f "$0")"); mkdir -p "$O/rig" "$O/vfx"
"$P" -I "$H/rig/tools/native.py" "$H/source/owner.png" "$O/native.png"; "$P" -I "$H/rig/tools/build_gravelayer.py" "$O/native.png" "$O/rig"
"$P" -I "$H/fx/states_fx.py" "$O/vfx"; for f in rest tamp headstone cairn; do "$P" -I "$H/fx/$f.py" "$O/rig/rig.json" "$O/vfx"; done; "$P" -I "$H/fx/pack.py" "$O/vfx"
mkdir -p "$J/assets/sprites/units/enemy_gravelayer/rig" "$J/assets/sprites/vfx/enemy_gravelayer"; cp "$O"/rig/* "$J/assets/sprites/units/enemy_gravelayer/rig/"; cp -r "$O"/vfx/. "$J/assets/sprites/vfx/enemy_gravelayer/"
