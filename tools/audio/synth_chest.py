#!/usr/bin/env python3
"""The sounds of a chest opening in the Shop (scenes/home/ChestShow.gd).
  <venv python> -I tools/audio/synth_chest.py <out folder> [ids]     (needs numpy and GStreamer; set TMPDIR to a disk folder)
Mixed from the project's own CC0 recordings (the README.md of each sound folder). A key in an old lock, the wood that groans under what pushes from inside, higher with
every rank, a breath drawn in before an SSS, the lid thrown open on fire; the great opening has coins and a far choir in it. Deep and dry, no arcade chime."""
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from beast_kit import N, SR, back, band, bloom, darken, noise, place, recording, shape, soft_end, take, write_wav  # noqa: E402
import synth_althea as mix  # noqa: E402
from synth_harvest import ARMOUR, CLANK, CONCRETE, FLASH, LANTERN, THUD, hit, level  # noqa: E402

GRIND, COINS, CHOIR, DOOR, SLAM, BELL = 347149, 363089, 207809, 475313, 591380, 530914


def loudest(rec, L):
    """The start of the loudest L seconds."""
    x = recording(rec) ** 2
    w = N(0.05)
    e = x[:len(x) // w * w].reshape(-1, w).mean(1)
    k = max(1, int(L / 0.05))
    return float(np.convolve(e, np.ones(k), "valid").argmax()) * 0.05


def build(cid, r):
    if cid == "chest_key":   # it goes in, bites, and the bolt falls back (0.2 s later, as the key turns)
        o = np.zeros(N(0.5))
        a = hit(LANTERN, 0)
        place(o, take(LANTERN, a, a + 0.09, 1.25, 900, 7500, 0.0004, 0.03, 0.016), 0, 0.5)
        place(o, take(CLANK, hit(CLANK, 1), hit(CLANK, 1) + 0.07, 1.4, 1200, 7000, 0.0004, 0.03, 0.014), 0.07, 0.35)
        b = hit(CLANK, 0)
        place(o, take(CLANK, b, b + 0.2, 0.62, 200, 3800, 0.0005, 0.06, 0.04), 0.2, 0.95)
        place(o, shape(take(CONCRETE, 0.0, 0.16, 0.95, 90, 1500, 0.0006), 0.012, 0.03), 0.2, 0.7)
        return o
    if cid.startswith("chest_climb"):   # wood under strain and fire behind it, higher and nearer each time
        k = int(cid[-1]) - 1
        L = 0.34 + 0.03 * k
        o = np.zeros(N(L + 0.05))
        a = loudest(GRIND, 0.6)
        groan = take(GRIND, a + 0.09 * k, a + 0.09 * k + L * (0.8 + 0.12 * k), 0.8 + 0.12 * k, 140, 4200, 0.012, 0.12)
        place(o, groan[:N(L)] * np.exp(-np.arange(min(len(groan), N(L))) / SR / 0.2), 0, 0.7)
        place(o, shape(take(THUD, hit(THUD, 0), hit(THUD, 0) + 0.2, 0.85 + 0.09 * k, 70, 2200, 0.0008), 0.02, 0.05), 0, 0.75)
        f = take(FLASH, 0.0, 0.32, 0.75 + 0.14 * k, 250, 3000 + 900 * k, 0.03, 0.14)
        place(o, f[:N(L)], 0.02, 0.28 + 0.13 * k)
        return o
    if cid == "chest_dark":   # all of it is drawn back in and stops dead
        x = back(darken(mix.voidfire(0.0, 0.5, 1.1, 0.01, 0.2), 5000, 500, 0.12))[:N(0.42)]
        o = np.zeros(N(0.46))
        place(o, x * np.linspace(0.15, 1, len(x)) ** 1.6, 0, 1.0)
        o[N(0.42):] = 0
        return o
    if cid in ("chest_open", "chest_open_great"):
        great = cid.endswith("great")
        L = 2.3 if great else 1.25
        o = np.zeros(N(L))
        d = hit(DOOR, 0)
        place(o, shape(take(DOOR, d, d + 0.35, 0.8, 70, 3500, 0.0008), 0.03, 0.09), 0, 1.0)   # the lid strikes back
        a = hit(ARMOUR, 0)
        place(o, take(ARMOUR, a, a + 0.3, 0.8, 250, 5000, 0.0008, 0.1, 0.08), 0.01, 0.5)   # its iron
        fire = darken(take(mix.FIRE_WALL, 1.2, 1.2 + (1.6 if great else 0.9), 0.85, 90, 7000, 0.03, 0.3), 6500, 500, 0.35 if great else 0.18)
        place(o, bloom(fire, 0.05, 0.22 if great else 0.08, 0.42 if great else 0.2), 0.02, 1.3 if great else 0.9)
        place(o, mix.voidblast(1.3 if great else 0.8, r, 1.7 if great else 0.7), 0, 0.9 if great else 0.4)
        c = loudest(COINS, 0.9)
        coins = take(COINS, c, c + (1.3 if great else 0.5), 0.85, 500, 7000, 0.02, 0.5)
        place(o, coins * np.exp(-np.arange(len(coins)) / SR / (0.6 if great else 0.25)), 0.16, 0.42 if great else 0.22)
        if great:
            v = loudest(CHOIR, 2.0)
            ch = take(CHOIR, v, v + 1.7, 0.84, 160, 2600, 0.35, 0.9)
            place(o, ch[:N(L - 0.12)], 0.1, 0.42)
        return o[:N(L)]
    if cid == "chest_land":   # a piece set down
        o = np.zeros(N(0.24))
        place(o, shape(take(THUD, hit(THUD, 0), hit(THUD, 0) + 0.12, 1.35, 150, 3200, 0.0005), 0.01, 0.022), 0, 0.8)
        a = hit(ARMOUR, 1)
        place(o, take(ARMOUR, a, a + 0.12, 1.3, 700, 6500, 0.0005, 0.05, 0.03), 0.004, 0.45)
        return o
    if cid == "chest_land_great":   # a great one: iron, a bell held in the hand, a breath of fire
        o = np.zeros(N(1.15))
        s = hit(SLAM, 0)
        place(o, shape(take(SLAM, s, s + 0.3, 0.8, 90, 3800, 0.0006), 0.03, 0.07), 0, 1.0)
        b = hit(BELL, 0)
        place(o, take(BELL, b, b + 0.95, 0.9, 110, 2400, 0.001, 0.5, 0.26), 0, 0.6)
        place(o, bloom(darken(take(FLASH, 0.0, 0.7, 0.75, 120, 5000, 0.02, 0.2), 5000, 500, 0.15), 0.03, 0.08, 0.16), 0.01, 0.8)
        return o
    raise KeyError(cid)


CUES = ["chest_key", "chest_climb1", "chest_climb2", "chest_climb3", "chest_climb4", "chest_climb5", "chest_dark", "chest_open", "chest_open_great", "chest_land", "chest_land_great"]
LOUD = {"chest_open": -16.0, "chest_open_great": -14.0, "chest_land_great": -16.5, "chest_land": -23.0, "chest_climb1": -24.0, "chest_climb2": -22.5, "chest_climb3": -21.0, "chest_climb4": -19.5, "chest_climb5": -18.0}


def main():
    if len(sys.argv) < 2: print(__doc__); return 2
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for cid in sys.argv[2:] or CUES:
        x = level(build(cid, np.random.default_rng(zlib.crc32(cid.encode()))), LOUD.get(cid, -20.0))
        write_wav(out / f"{cid}.wav", soft_end(x - x.mean()))
        print(f"{cid:18s} {len(x) / SR:.2f} s  peak {20 * np.log10(np.abs(x).max()):.1f} dB")
    return 0


if __name__ == "__main__": sys.exit(main())
