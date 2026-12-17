#!/usr/bin/env bash
# Runs the autoplay bot on a USB-connected Android device in a separate app (package com.bladepulse.darkrpg.autoplay,
# export preset "Android Autoplay"), so the real game and its save are untouched. Waits for the bot to finish
# (AutoplayRunner.BUDGET_SEC of real play), saves the game log and the report, then uninstalls the test app.
#   tools/android/autoplay.sh [out_dir]          (default build/autoplay)
# Overrides: GODOT, ANDROID_SDK, SERIAL, KEEP=1 (do not uninstall), WAIT (max seconds, default 1200).
# Every 30 s it also reads the app's memory (PSS / RSS from /proc/<pid>/smaps_rollup through run-as, so the app does
# no work for it) and judges the peak against tests/autoplay/perf_budget.json ("== device memory" in the report).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
GODOT="${GODOT:-$HOME/Downloads/Godot_v4.7.2-stable_linux.x86_64}"
ADB="${ANDROID_SDK:-$HOME/Android/Sdk}/platform-tools/adb"
PKG="com.bladepulse.darkrpg.autoplay"
APK="$ROOT/build/blade_pulse_autoplay.apk"
OUT="${1:-$ROOT/build/autoplay}"
WAIT="${WAIT:-1200}"
A=("$ADB"); [ -n "${SERIAL:-}" ] && A=("$ADB" -s "$SERIAL")
mkdir -p "$OUT" "$ROOT/build"
echo "== exporting \"Android Autoplay\""
"$GODOT" --headless --path "$ROOT" --export-debug "Android Autoplay" "$APK" > "$OUT/export.log" 2>&1
[ -f "$APK" ] || { echo "export failed (see $OUT/export.log)" >&2; exit 1; }
echo "== installing $PKG"
"${A[@]}" install --no-incremental -r "$APK" > /dev/null
"${A[@]}" logcat -c
"${A[@]}" shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 > /dev/null 2>&1
echo "== playing (up to ${WAIT}s); log: $OUT/logcat.txt"
"${A[@]}" logcat -v time > "$OUT/logcat.txt" 2>&1 &
LOGPID=$!
MISS=0
: > "$OUT/memory.txt"
for ((i = 0; i < WAIT; i += 10)); do
  sleep 10
  grep -q "AUTOPLAY_FINISHED" "$OUT/logcat.txt" && break
  PID="$("${A[@]}" shell pidof "$PKG" 2> /dev/null | tr -d '\r' || true)"
  if [ -n "$PID" ]; then MISS=0; else MISS=$((MISS + 1)); fi
  if [ -n "$PID" ] && [ $((i % 30)) -eq 0 ]; then
    "${A[@]}" shell run-as "$PKG" cat "/proc/$PID/smaps_rollup" 2> /dev/null \
      | awk -v t="$((i + 10))" '/^Rss:/ { r = $2 } /^Pss:/ { p = $2 } END { if (p) print t, int(p / 1024), int(r / 1024) }' \
      >> "$OUT/memory.txt" || true
  fi
  if [ "$MISS" -ge 3 ]; then echo "the app is not running any more (3 checks in a row)" >&2; break; fi
done
kill "$LOGPID" 2> /dev/null || true
"${A[@]}" shell dumpsys activity exit-info "$PKG" > "$OUT/exit-info.txt" 2>&1 || true   # why Android ended it, if it did
"${A[@]}" shell run-as "$PKG" cat files/autoplay_report.txt > "$OUT/report.txt" 2> /dev/null || true
if [ -s "$OUT/memory.txt" ]; then
  [ -s "$OUT/report.txt" ] && [ -n "$(tail -c1 "$OUT/report.txt")" ] && echo >> "$OUT/report.txt"
  python3 -I - "$ROOT/tests/autoplay/perf_budget.json" "$OUT/memory.txt" >> "$OUT/report.txt" << 'PY'
import json, sys
lim = json.load(open(sys.argv[1])).get("android", {}).get("pss_mb_max")
rows = [line.split() for line in open(sys.argv[2]) if line.strip()]
pss, rss = max(int(r[1]) for r in rows), max(int(r[2]) for r in rows)
if lim is None:
    verdict = "NOT ASSESSED (no budget)"
elif pss > lim:
    verdict = f"OVER (budget {lim})"
elif pss > 0.9 * lim:
    verdict = f"WARNING (budget {lim})"
else:
    verdict = f"OK (budget <= {lim})"
print(f"== device memory (adb, {len(rows)} samples, every 30 s): PSS peak {pss} MB, RSS peak {rss} MB  {verdict}")
print("  PSS MB by second: " + " ".join(f"{r[0]}:{r[1]}" for r in rows))
PY
fi
grep -E "AUTOPLAY|== errors|== violations" "$OUT/logcat.txt" | tail -6 || true
grep -E "^== performance|^  (frame ms|scene changes|other hitches|draw calls|video memory|nodes peak)|^== device memory" "$OUT/report.txt" || true
if [ -z "${KEEP:-}" ]; then "${A[@]}" uninstall "$PKG" > /dev/null && echo "== uninstalled $PKG"; fi
