#!/bin/bash
# build.sh <python with numpy, scipy, Pillow> <work dir> <project>: rebuilds the Pyre Eater's rig and effect sheets from source/owner.png and puts them into the project (not his data: tools_port/port.py)
set -e; P=$1; O=$2; J=$3; H=$(dirname "$(readlink -f "$0")"); T=$H/rig/tools; mkdir -p "$O/src" "$O/rig" "$O/vfx"
"$P" -I "$H/source/native.py" "$H/source/owner.png" "$O/src/pyre_raw.png"; "$P" -I "$H/source/matte.py" "$O/src/pyre_raw.png" "$O/src/pyre.png"
PYRE_EXTRA=$T/pyre_states.py:$T/pyre_leap.py:$T/pyre_breath.py:$T/pyre_rake.py:$T/pyre_enter.py "$P" -I "$T/build_pyre.py" "$O/src" "$O/rig"
for f in states leap breath rake enter; do "$P" -I "$H/fx/$f.py" "$O/vfx" "$O/rig" & done; wait; "$P" -I "$H/../enemy_veyrath/fx/pack.py" "$O/vfx"
mkdir -p "$J/assets/sprites/units/enemy_pyre_eater/rig" "$J/assets/sprites/vfx/enemy_pyre_eater"; cp "$O"/rig/*.png "$O/rig/rig.json" "$J/assets/sprites/units/enemy_pyre_eater/rig/"; cp -r "$O"/vfx/. "$J/assets/sprites/vfx/enemy_pyre_eater/"
