#!/usr/bin/env bash
# run_shot.sh <resolution> <scenario> [outdir] : one battle screenshot / recording under Xvfb + lavapipe (the desktop session is locked, so a real window never presents)
T=/tmp/claude-1000/s/521384565402/scratchpad; G=~/Downloads/Godot_v4.7.2-stable_linux.x86_64
R=$1; S=$2; O=${3:-$T/d5_${S}_$R}; rm -rf $O
for try in 1 2; do
  VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json timeout 240 xvfb-run -a -s "-screen 0 1400x1600x24" $G --path ${PROJ:-$T/demo5} --resolution $R --fixed-fps 30 -s $T/shot2.gd -- $O $S > $T/d5_${S}_$R.log 2>&1
  [ -f $O/f000.png ] && break
done
grep -E "SHOTDONE|SCRIPT ERROR|skip ->|state after" $T/d5_${S}_$R.log | head -3
