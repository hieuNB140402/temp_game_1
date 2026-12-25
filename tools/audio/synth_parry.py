#!/usr/bin/env python3
"""The two warning cues every fight uses and the parries of Althea and Valeria, mixed from CC0 recordings (art_src/parry_sounds/README.md and the heroes' folders).

  <venv python> -I tools/audio/synth_parry.py <out folder>   (needs numpy and GStreamer)

sfx_cue_parryable    PARRY: a short clean tap of steel, bright (over 1.5 kHz)
sfx_cue_unblockable  DODGE: a beast's short growl with one low blow of iron, dark (under 4 kHz). Under the Blind Fog only these two tell a parry from a dodge: keep them far apart.
ac_parry             Althea's ward: the hole swallows the blow; her spell blooms, growls deep, then everything is sucked back in
vv_parry             Valeria: two blades meet and grind past each other; heavy, dry, no ring
The files go to the game as they are (no to_wav.sh): assets/audio/sfx/ and assets/audio/sfx/heroes/<hero>/. Deterministic.
"""
import subprocess
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ART = HERE.parent.parent / "art_src"
sys.path.insert(0, str(HERE))
import synth_althea as althea  # noqa: E402
from synth_cues import N, SR, band, place, write_wav  # noqa: E402

FOLDERS = [ART / d for d in ("parry_sounds", "hero_althea/sound", "enemy_sounds")]
TAP, SHINE, BLOCK, IRON, CLASH, BEAST = 844258, 641389, 616493, 815763, 881403, 469123
_cache: dict = {}


def recording(i: int) -> np.ndarray:
    if i not in _cache:
        path = next(d / f"{i}.mp3" for d in FOLDERS if (d / f"{i}.mp3").exists())
        raw = subprocess.run(["gst-launch-1.0", "-q", "filesrc", f"location={path}", "!", "decodebin", "!", "audioconvert", "!", "audioresample", "!",
                              f"audio/x-raw,format=S16LE,channels=1,rate={SR}", "!", "fdsink", "fd=1"], check=True, capture_output=True).stdout
        _cache[i] = np.frombuffer(raw, np.int16) / 32768.0
    return _cache[i]


althea.recording = recording   # her kit reads from all three folders
take = althea.take


def parry_cue(o, _r):
    place(o, take(TAP, 0.148, 0.5, 0.95, 700, 9000, 0.0005, 0.08, 0.07), 0)
    place(o, take(SHINE, 2.74, 3.3, 0.8, 1500, 7000, 0.002, 0.12, 0.13) * 0.5, 0.004)
    place(o, take(BLOCK, 0.085, 0.25, 1.3, 300, 1500, 0.0005, 0.05, 0.03) * 0.35, 0)


def dodge_cue(o, _r):
    x = take(BEAST, 0.35, 1.1, 1.25, 150, 3200, 0.004, 0.08)
    x = np.tanh(3 * x / np.abs(x).max())
    n = min(len(x), N(0.42))
    place(o, band(x, 260, 2800)[:n] * np.exp(-np.arange(n) / SR / 0.16) * 0.4, 0)
    place(o, take(IRON, 3.875, 4.1, 0.6, 250, 2500, 0.0005, 0.06, 0.05) * 0.7, 0)


def ward(o, r):
    place(o, althea.voidblast(len(o) / SR, r, 0.8) * 0.9, 0)
    place(o, take(BLOCK, 0.085, 0.32, 0.7, 90, 1600, 0.001, 0.08, 0.07) * 0.8, 0)   # something heavy stopped dead
    place(o, althea.back(althea.voidfire(0.05, 0.5, 1.0, 0.03, 0.35)) * 0.9, 0.1)
    o[:] = band(o, 85, 0) * 0.55 + band(o, 350, 6500) * 1.3   # opened up for a phone's speaker


def grind(o, _r):
    place(o, take(CLASH, 0.012, 0.5, 0.88, 300, 8000, 0.0005, 0.1, 0.075), 0)
    place(o, take(althea.SCRAPE, 0.3, 0.75, 0.75, 500, 6500, 0.01, 0.12, 0.1) * 0.6, 0.045)
    place(o, take(BLOCK, 0.085, 0.3, 0.8, 90, 2000, 0.0005, 0.06, 0.05) * 0.8, 0)
    x = take(althea.DEEP_EXPLOSION, 0.3, 0.65, 0.95, 70, 900, 0.003, 0.05)[:N(0.35)]
    place(o, np.tanh(3 * x / (np.abs(x).max() + 1e-9)) * np.exp(-np.arange(len(x)) / SR / 0.06) * 0.27, 0)


# file: (recipe, seconds, level of its loudest 50 ms, seed)
SOUNDS = {"sfx_cue_parryable": (parry_cue, 0.42, 0.16, "cue_parry_B"), "sfx_cue_unblockable": (dodge_cue, 0.46, 0.2, "cue_dodge_B"),
          "ac_parry": (ward, 0.8, 0.3, "althea_D"), "vv_parry": (grind, 0.65, 0.3, "valeria_B")}


def make(name: str) -> np.ndarray:
    recipe, length, level, seed = SOUNDS[name]
    o = np.zeros(N(length))
    recipe(o, np.random.default_rng(zlib.crc32(seed.encode())))
    e, w = N(0.05), N(0.05)
    o[-e:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, e))
    o = o * (level / np.sqrt(np.convolve(o ** 2, np.ones(w) / w, "same")[::50].max()))
    return np.tanh(o * 1.1) / np.tanh(1.1) * 0.95 if np.abs(o).max() > 0.95 else o


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for sound in SOUNDS:
        write_wav(out / f"{sound}.wav", make(sound))
