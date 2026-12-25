"""The Kobold Mage's furnace lid falling shut, out of two sounds the game has (the Spearman's fall and clatter), slowed and laid together: python -I make_hatch.py <enemies sfx dir>
writes enemy_kobold_mage/kob_hatch.wav (44.1 or 48 kHz as they are, mono)."""
import sys
import wave
from pathlib import Path

import numpy as np


def load(p: Path) -> tuple:
    w = wave.open(str(p))
    a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
    return a.reshape(-1, w.getnchannels()).mean(1), w.getframerate()


def slow(a: np.ndarray, k: float) -> np.ndarray:
    return np.interp(np.arange(0, len(a) - 1, k), np.arange(len(a)), a)


D = Path(sys.argv[1])
fall, sr = load(D / "enemy_spearman" / "spear_fall.wav")
clat, _ = load(D / "enemy_spearman" / "spear_clatter.wav")
a, b = slow(fall, 0.78), slow(clat, 0.62)
n = int(sr * 0.75)
out = np.zeros(n)
out[: min(n, len(a))] += a[:n]
out[: min(n, len(b))] += 0.8 * b[:n]
out *= np.minimum(1, (n - np.arange(n)) / (sr * 0.12))
out *= 0.8 / np.abs(out).max()
w = wave.open(str(D / "enemy_kobold_mage" / "kob_hatch.wav"), "wb")
w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((out * 32767).astype("<i2").tobytes()); w.close()
print("kob_hatch", round(n / sr, 2), "s", sr)
