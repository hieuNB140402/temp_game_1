#!/usr/bin/env bash
# Converts any audio file GStreamer can decode (m4a/aac, mp3, flac, ogg...) to the WAV format the game's SFX use: 44.1 kHz, stereo, 16-bit.
# Godot cannot import m4a/aac, so every new character / skill sound goes through this first.
#   tools/audio/to_wav.sh <input> <output.wav>
# Example: tools/audio/to_wav.sh ~/Downloads/basic.m4a assets/audio/sfx/heroes/hero_ronin/basic_attack.wav
set -euo pipefail
if [ "$#" -ne 2 ]; then
	echo "usage: $0 <input> <output.wav>" >&2
	exit 2
fi
mkdir -p "$(dirname "$2")"
gst-launch-1.0 -q filesrc location="$1" ! decodebin ! audioconvert ! audioresample ! audio/x-raw,format=S16LE,rate=44100,channels=2 ! wavenc ! filesink location="$2"
echo "wrote $2"
