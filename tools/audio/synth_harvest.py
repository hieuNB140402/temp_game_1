#!/usr/bin/env python3
"""The sounds of the harvest (scenes/ui/HarvestSound.gd): what a claim outside a fight sounds like on its way into the wallet.
  <venv python> -I tools/audio/synth_harvest.py <out folder> [ids]     (needs numpy and GStreamer; set TMPDIR to a disk folder)
Mixed from the project's own CC0 recordings (chains, armour, stone, glass, fire, a bell: the README.md of each sound folder); only the coins are made here, as
struck discs of gold, for no recording of coins is in the project. The taste: heavy and dry, a treasury under the ground, no arcade chime, nothing that rings on.
Each file starts on its contact; what lands often has several takes, so that a handful of icons does not sound like one noise repeated."""
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from beast_kit import N, SR, band, bare, darken, noise, place, recording, shape, soft_end, take, write_wav  # noqa: E402
import synth_althea as mix  # noqa: E402

DISC = ((1.0, 1.0), (1.73, 0.75), (2.33, 0.6), (3.9, 0.4), (4.12, 0.3), (6.2, 0.18))   # the bending modes of a free disc: not a chime's
CHAIN, LANTERN, SHARDS, STONE, CONCRETE, ARMOUR, THUD, CLANK, BELL, FLASH, SWOOSH = 536737, 411530, 802591, 513694, 321477, 443746, 640204, 616492, 530914, 539972, 517877


def hit(rec, k, lo=0.0):
    """Second at which the k-th loudest stroke of a recording begins."""
    x = band(recording(rec), lo) if lo else recording(rec)
    w = N(0.01)
    e = np.sqrt((x[:len(x) // w * w].reshape(-1, w) ** 2).mean(1))
    for _ in range(k):
        i = int(e.argmax())
        e[max(0, i - 12):i + 13] = 0
    i = int(e.argmax())
    top = np.abs(x[max(0, i - 3) * w:(i + 1) * w])
    return max(0, i - 3) * 0.01 + int(np.argmax(top > 0.25 * top.max())) / SR


def disc(f, tau, r, L=0.25):
    t = np.arange(N(L)) / SR
    o = np.zeros(N(L))
    for m, a in DISC:
        o += a * r.uniform(0.7, 1.0) * np.sin(2 * np.pi * f * m * (1 + r.uniform(-0.012, 0.012)) * t + r.uniform(0, 6.28)) * np.exp(-t / (tau / m ** 0.8))
    o[:12] *= np.linspace(0, 1, 12)
    return o * 0.3


def coin(L, r, f):
    """A thick gold piece falls among others: it knocks, chinks against one, settles."""
    o = np.zeros(N(L))
    place(o, shape(take(CONCRETE, 0.0, 0.1, 1.25, 180, 2600, 0.0004), 0.006, 0.014), 0, 0.55)   # its weight on the heap
    place(o, disc(f, 0.050, r), 0, 0.75)
    place(o, disc(f * r.uniform(1.12, 1.3), 0.038, r), r.uniform(0.014, 0.022), 0.6)
    place(o, disc(f * r.uniform(0.82, 0.93), 0.034, r), r.uniform(0.045, 0.062), 0.34)
    a = hit(CLANK, 0)
    place(o, take(CLANK, a, a + 0.08, 1.2, 1500, 7000, 0.0004, 0.03, 0.014), 0, 0.35)   # the rough of real metal
    return band(o, 160, 8500)


def build(cid, r):
    if cid.startswith("hv_gold"):
        return coin(0.26, r, {"1": 2150.0, "2": 2420.0, "3": 1930.0, "4": 2290.0}[cid[-1]])
    if cid.startswith("hv_gem"):   # a cut stone set down among stones: hard, glassy, dark
        o, k = np.zeros(N(0.24)), int(cid[-1]) - 1
        a = hit(SHARDS, k, 1500)
        place(o, take(SHARDS, a, a + 0.14, 0.62, 700, 7500, 0.0005, 0.05, 0.045), 0, 1.0)
        place(o, take(SHARDS, a, a + 0.09, 0.41, 350, 3500, 0.0005, 0.04, 0.04), 0.004, 0.6)
        place(o, shape(take(STONE, hit(STONE, 0), hit(STONE, 0) + 0.12, 1.5, 250, 3000, 0.0005), 0.004, 0.012), 0, 0.4)
        return o
    if cid.startswith("hv_stone"):
        o, p = np.zeros(N(0.24)), {"1": 1.05, "2": 1.22}[cid[-1]]
        a = hit(STONE, 0)
        place(o, shape(take(STONE, a, a + 0.25, p, 120, 4500, 0.0005), 0.012, 0.030), 0, 1.0)
        place(o, shape(take(CONCRETE, 0.0, 0.1, p * 1.3, 300, 5000, 0.0005), 0.004, 0.016), 0.034, 0.45)
        return bare(o, 1.6, 0.9)
    if cid.startswith("hv_key"):   # an iron key drops onto its ring
        o, k = np.zeros(N(0.32)), int(cid[-1]) - 1
        a = hit(LANTERN, 1, 800)   # its loudest stroke squeaks
        place(o, take(LANTERN, a, a + 0.2, 0.8 - 0.1 * k, 350, 6000, 0.0005, 0.08, 0.06), 0, 1.0)
        a = hit(CLANK, 0)
        place(o, take(CLANK, a, a + 0.15, 0.8 + 0.12 * k, 400, 5000, 0.0005, 0.05, 0.035), 0.002, 0.6)
        place(o, take(CHAIN, 0.36 + 0.1 * k, 0.56 + 0.1 * k, 1.1, 900, 7000, 0.004, 0.08, 0.05), 0.07, 0.35)
        return o
    if cid.startswith("hv_ember"):   # it is swallowed by the brazier: a dull puff that spits
        o, p = np.zeros(N(0.32)), {"1": 1.5, "2": 1.8}[cid[-1]]
        place(o, darken(bare(take(FLASH, 0.0, 0.42, p, 90, 5000, 0.006, 0.1), 3.5, 0.5), 4200, 500, 0.06), 0, 1.0)
        for _ in range(7):
            t0 = 0.02 + r.exponential(0.06)
            place(o, band(noise(0.006, r), 1800, 7000) * np.exp(-np.arange(N(0.006)) / SR / 0.0012), t0, r.uniform(0.10, 0.30))
        return o
    if cid == "hv_gear":   # iron and leather into the bag
        o = np.zeros(N(0.42))
        a = hit(THUD, 0)
        place(o, shape(bare(take(THUD, max(0, a - 0.02), a + 0.25, 1.35, 70, 2500, 0.002), 3.0, 0.8), 0.02, 0.045), 0, 0.9)
        a = hit(ARMOUR, 0, 500)
        place(o, take(ARMOUR, a, a + 0.25, 0.75, 300, 6000, 0.002, 0.12, 0.08), 0.01, 0.9)
        place(o, take(CHAIN, 0.3, 0.55, 0.8, 500, 5000, 0.02, 0.1, 0.07), 0.09, 0.3)
        return o
    if cid == "hv_relic":   # the thing is older than the bag: a muffled bell, and the dark takes it in
        o = np.zeros(N(0.85))
        a = hit(BELL, 0)
        place(o, darken(take(BELL, a, a + 0.8, 1.35, 120, 3500, 0.002, 0.25, 0.20), 2600, 500, 0.16), 0, 1.0)
        place(o, mix.void(0.6, 1.2, 0.8, 90, 1800, 0.05, 0.3), 0.02, 0.55)
        a = hit(THUD, 0)
        place(o, shape(bare(take(THUD, a, a + 0.2, 1.1, 70, 2000, 0.002), 3.0, 0.8), 0.02, 0.04), 0, 0.6)
        return bare(o, 2.4, 0.7)
    if cid == "hv_leave":   # a hand goes through the heap and throws it up
        o = np.zeros(N(0.46))
        place(o, bare(take(SWOOSH, 0.0, 0.62, 1.45, 120, 5000, 0.03, 0.2), 2.6, 0.6), 0, 0.8)
        a = hit(ARMOUR, 1, 1500)
        place(o, take(ARMOUR, max(0, a - 0.02), a + 0.2, 0.9, 900, 7000, 0.01, 0.12, 0.07), 0.015, 0.35)
        for i in range(5):
            place(o, disc(r.uniform(1700, 2600), 0.020, r, 0.12), 0.012 + 0.03 * i + r.uniform(0, 0.012), 0.16 * (1 - 0.13 * i))
        return darken(o, 7000, 1500, 0.2)
    if cid == "hv_chain_down":   # the chip comes down 0.3 s and hangs
        o = np.zeros(N(0.46))
        place(o, take(CHAIN, 0.05, 0.42, 0.95, 350, 7000, 0.02, 0.06), 0, 0.8)
        a = hit(CLANK, 0)
        place(o, take(CLANK, a, a + 0.18, 0.55, 250, 3500, 0.0006, 0.06, 0.04), 0.245, 0.75)
        place(o, take(CHAIN, 0.42, 0.62, 0.8, 400, 5000, 0.004, 0.1, 0.06), 0.26, 0.5)
        return o
    if cid == "hv_chain_up":
        o = np.zeros(N(0.24))
        place(o, take(CHAIN, 0.05, 0.32, 1.25, 500, 7000, 0.02, 0.09), 0, 0.8)
        return o
    raise KeyError(cid)


CUES = ["hv_leave", "hv_gold1", "hv_gold2", "hv_gold3", "hv_gold4", "hv_gem1", "hv_gem2", "hv_gem3", "hv_stone1", "hv_stone2", "hv_key1", "hv_key2", "hv_ember1", "hv_ember2",
        "hv_gear", "hv_relic", "hv_chain_down", "hv_chain_up"]


def level(x, to=-20.0):
    """Every cue as loud as the next: by its loudest 60 ms, heard as a phone plays it (over 300 Hz); the peak stays under -3 dB."""
    y = band(x, 300) ** 2
    w = N(0.06)
    x = x * 10 ** (to / 20) / (np.sqrt(np.convolve(y, np.ones(w) / w, "same").max()) + 1e-9)
    top = 10 ** (-3 / 20)
    return np.tanh(x / top) * top if np.abs(x).max() > top * 0.8 else x


def main():
    if len(sys.argv) < 2: print(__doc__); return 2
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for cid in sys.argv[2:] or CUES:
        x = level(build(cid, np.random.default_rng(zlib.crc32(cid.encode()))))
        write_wav(out / f"{cid}.wav", soft_end(x - x.mean()))
        print(f"{cid:14s} {len(x) / SR:.2f} s  peak {20 * np.log10(np.abs(x).max()):.1f} dB")
    return 0


if __name__ == "__main__": sys.exit(main())
