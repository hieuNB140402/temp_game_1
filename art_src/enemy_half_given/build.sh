#!/bin/bash
# build.sh <python with numpy, scipy, Pillow> <work dir> <project>: rebuilds the Half-Given's rig and effect sheets from source/owner.png and puts them into the project (not his data: tools_port/port.py)
set -e; P=$1; O=$2; J=$3; H=$(dirname "$(readlink -f "$0")"); T=$H/rig/tools; mkdir -p "$O/src" "$O/rig" "$O/vfx"
"$P" -I "$H/source/native.py" "$H/source/owner.png" "$O/src/given.png"
GIVEN_EXTRA=$T/given_states.py:$T/given_loose.py:$T/given_blood.py:$T/given_finish.py:$T/given_enter.py "$P" -I "$T/build_given.py" "$O/src" "$O/rig"
for f in states enter loose maul clot unshut; do "$P" -I "$H/fx/$f.py" "$O/vfx" "$O/rig" & done; wait; "$P" -I "$H/../enemy_veyrath/fx/pack.py" "$O/vfx"
mkdir -p "$J/assets/sprites/units/enemy_half_given/rig" "$J/assets/sprites/vfx/enemy_half_given"; cp "$O"/rig/*.png "$O/rig/rig.json" "$J/assets/sprites/units/enemy_half_given/rig/"; cp -r "$O"/vfx/. "$J/assets/sprites/vfx/enemy_half_given/"
