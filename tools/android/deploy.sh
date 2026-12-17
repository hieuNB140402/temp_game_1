#!/usr/bin/env bash
# Build a debug APK and run it on a USB-connected Android device.
#   tools/android/deploy.sh            export, install, launch
#   tools/android/deploy.sh --log      ...then follow the game's log (Ctrl+C to stop)
#   tools/android/deploy.sh --no-build install and launch the last APK
# Overrides: GODOT (editor binary), ANDROID_SDK (SDK root), SERIAL (device serial when several are plugged in).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
GODOT="${GODOT:-$HOME/Downloads/Godot_v4.7.2-stable_linux.x86_64}"
ANDROID_SDK="${ANDROID_SDK:-$HOME/Android/Sdk}"
ADB="$ANDROID_SDK/platform-tools/adb"
PRESET="Android Debug"
APK="$ROOT/build/blade_pulse_debug.apk"
PACKAGE="com.bladepulse.darkrpg"
BUILD=1; LOG=0
for arg in "$@"; do
  case "$arg" in
    --log) LOG=1 ;;
    --no-build) BUILD=0 ;;
    -h|--help) sed -n '2,6p' "$0"; exit 0 ;;
    *) echo "unknown option: $arg" >&2; exit 2 ;;
  esac
done

[ -x "$GODOT" ] || { echo "Godot not found at $GODOT (set GODOT=...)" >&2; exit 1; }
[ -x "$ADB" ] || { echo "adb not found at $ADB (set ANDROID_SDK=...)" >&2; exit 1; }
ADB_ARGS=()
[ -n "${SERIAL:-}" ] && ADB_ARGS=(-s "$SERIAL")

mapfile -t DEVICES < <("$ADB" devices | awk 'NR>1 && $2=="device" {print $1}')
if [ "${#DEVICES[@]}" -eq 0 ]; then
  echo "No authorised device. Plug the phone in by USB, turn on USB debugging and accept the prompt on the phone." >&2
  "$ADB" devices >&2
  exit 1
fi
if [ -z "${SERIAL:-}" ] && [ "${#DEVICES[@]}" -gt 1 ]; then
  echo "Several devices are connected (${DEVICES[*]}); pick one with SERIAL=<id>." >&2
  exit 1
fi

if [ "$BUILD" -eq 1 ]; then
  # Godot's Android export needs a Java SDK path in the editor settings (even without Gradle): fill it in when it is empty.
  GODOT_MM="$("$GODOT" --version | cut -d. -f1-2)"
  SETTINGS="${XDG_CONFIG_HOME:-$HOME/.config}/godot/editor_settings-$GODOT_MM.tres"
  if [ -f "$SETTINGS" ] && grep -q 'export/android/java_sdk_path = ""' "$SETTINGS"; then
    JDK="${JAVA_HOME:-$(dirname "$(dirname "$(readlink -f "$(command -v javac)")")")}"
    sed -i "s|export/android/java_sdk_path = \"\"|export/android/java_sdk_path = \"$JDK\"|" "$SETTINGS"
    echo "== Java SDK path set in the editor settings: $JDK"
  fi
  mkdir -p "$ROOT/build"
  echo "== exporting \"$PRESET\" -> $APK"
  "$GODOT" --headless --path "$ROOT" --export-debug "$PRESET" "$APK"
  [ -f "$APK" ] || { echo "export failed: no APK" >&2; exit 1; }
fi

echo "== installing on ${SERIAL:-${DEVICES[0]}}"
"$ADB" "${ADB_ARGS[@]}" install --no-incremental -r "$APK"
[ "$LOG" -eq 1 ] && "$ADB" "${ADB_ARGS[@]}" logcat -c
echo "== launching $PACKAGE"
"$ADB" "${ADB_ARGS[@]}" shell monkey -p "$PACKAGE" -c android.intent.category.LAUNCHER 1 > /dev/null 2>&1

if [ "$LOG" -eq 1 ]; then
  echo "== game log (Ctrl+C to stop)"
  "$ADB" "${ADB_ARGS[@]}" logcat -s godot:V GodotApp:V AndroidRuntime:E
fi
