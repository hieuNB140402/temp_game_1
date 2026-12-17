#!/usr/bin/env bash
S=/tmp/claude-1000/s/521384565402/scratchpad; G=~/Downloads/Godot_v4.7.2-stable_linux.x86_64; P=${PROJ:-$S/demo6}
for sc in stills press settings daily tab victory defeat; do
  O=$S/ud_$sc; rm -rf $O
  VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json timeout 300 xvfb-run -a -s "-screen 0 1400x1600x24" $G --path $P --resolution 540x960 --fixed-fps 30 -s $S/ui_demo_shot.gd -- $O $sc > $S/ud_$sc.log 2>&1
  echo "== $sc: $(ls $O 2>/dev/null | wc -l) files; $(grep -c 'SCRIPT ERROR' $S/ud_$sc.log) script errors"; grep -E "SCRIPT ERROR" -A3 $S/ud_$sc.log | head -6
done
echo UIBDONE
