#!/bin/bash
# build.sh <python with numpy, scipy, Pillow> <work dir> <project>: rebuilds the Welltaster's rig and effect sheets from source/native.png and puts them into the project (not his data: tools_port/port.py)
set -e; P=$1; O=$2; J=$3; H=$(dirname "$(readlink -f "$0")"); T=$H/rig/tools; mkdir -p "$O/rig" "$O/vfx"
"$P" -I "$T/matte.py" "$H/source/native.png" "$O/matte.png"; "$P" -I "$T/build_welltaster.py" "$O/matte.png" "$O/rig"
"$P" -I "$H/fx/states_fx.py" "$O/vfx"; for f in gulp enter; do "$P" -I "$H/fx/$f.py" "$O/rig/rig.json" "$O/vfx" & done; for f in lash deep; do "$P" -I "$H/fx/$f.py" "$O/vfx" & done; "$P" -I "$H/fx/rope.py" "$O/rig/rig.json" "$O/vfx"; wait; "$P" -I "$H/fx/pack.py" "$O/vfx"
mkdir -p "$J/assets/sprites/units/enemy_welltaster/rig" "$J/assets/sprites/vfx/enemy_welltaster"; cp "$O"/rig/*.png "$O/rig/rig.json" "$J/assets/sprites/units/enemy_welltaster/rig/"; cp -r "$O"/vfx/. "$J/assets/sprites/vfx/enemy_welltaster/"
