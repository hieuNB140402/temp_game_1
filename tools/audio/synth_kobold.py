#!/usr/bin/env python3
"""Placeholder sounds for the Kobold Mage, synthesised by code (numpy only): one wav per cue of tools/audio/kobold_cues.json.

  python3 tools/audio/synth_kobold.py <out folder> [cue id ...]
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/kobold_cues.json

Built on synth_cues.py and synth_malvok.py (voice). A fire mage: flames gathering and roaring, fireballs thrown and bursting, a
reptile hiss and shriek, the staff dropped and its flame hissing out, embers. Stand-ins until real recordings with the same cue ids replace them. Deterministic.
"""
import json
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from synth_cues import (N, SR, ad, band, bell, boom, chime, crackle, finish, fire_roar, glide, length_of, lp, metal, noise, place,  # noqa: E402,F401
                        rumble, shatter, sine, sweep, tt, whisper, whoosh, write_wav)
from synth_malvok import creak, rubble, scrape, voice, wet  # noqa: E402,F401

LOUD: set = {"kob_burst", "kob_ash"}   # cue ids mixed hotter than the rest


def flames(L: float, r, lo: float = 300.0, hi: float = 2600.0) -> np.ndarray:
    """A burning roar: band noise with a slow swell and crackles on top."""
    o = np.zeros(N(L))
    place(o, band(noise(L, r), lo, hi) * ad(L, L * 0.2, L * 0.7, 1.0) * 0.6, 0)
    place(o, crackle(L, 26, r, 900, 2.0) * 0.5, 0)
    return o


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "kob_charge":   # fire gathering at the staff's head: a rising hiss, crackles
        place(o, flames(L, r, 500, 3800) * ad(L, L * 0.7, L * 0.3, 0.8) * 0.9, 0)
        place(o, sine(glide(220, 520, L)) * ad(L, L * 0.6, L * 0.4, 1.0) * 0.12, 0)
    elif cid == "kob_cast":   # the fireball thrown: a puff of flame and a rushing whoosh
        place(o, band(noise(0.08, r), 200, 2500) * ad(0.08, 0.002, 0.05) * 0.9, 0)
        place(o, whoosh(L, 300, 3800, r, peak=0.25, width=0.3, bw=1.5) * 0.8, 0.02)
        place(o, crackle(L * 0.8, 30, r, 1200, 2.0) * 0.3, 0.03)
    elif cid == "kob_burst":   # a crisp fiery blast with embers
        place(o, boom(L * 0.6, 160, 70, 0.08, r, thump=0.6) * 0.7, 0)
        place(o, band(noise(L * 0.5, r), 400, 5000) * ad(L * 0.5, 0.001, 0.12) * 0.8, 0)
        place(o, crackle(L, 40, r, 1500, 2.0) * 0.45, 0.02)
    elif cid == "kob_orb":   # the orb hanging and burning, a low hum under it
        place(o, flames(L, r, 200, 1800) * 0.7, 0)
        place(o, sine(glide(110, 95, L)) * ad(L, 0.1, L * 0.8, 1.0) * 0.25, 0)
    elif cid == "kob_hiss":   # a hoarse reptile hiss
        place(o, band(noise(L, r), 2500, 8000) * ad(L, 0.03, L * 0.85, 0.8) * 0.6, 0)
        place(o, voice(L * 0.6, 150, r, (600, 1400, 2700), rough=0.9, drop=0.8) * ad(L * 0.6, 0.02, L * 0.5, 0.8) * 0.4, 0)
    elif cid == "kob_shriek":   # a choked shriek
        place(o, voice(L, 330, r, (750, 1600, 3000), rough=0.7, drop=0.55, vib=10.0) * ad(L, 0.02, L * 0.8, 0.8) * 0.8, 0)
    elif cid == "kob_douse":   # the staff knocking on the stones, the flame hissing out
        for at, g in ((0.0, 0.8), (0.14, 0.45), (0.24, 0.25)):
            place(o, band(noise(0.05, r), 160, 1900) * ad(0.05, 0.0005, 0.025) * g, at)
        place(o, band(noise(L, r), 2000, 7000) * ad(L, 0.02, L * 0.9, 0.9) * 0.4, 0.05)
    elif cid == "kob_ash":   # embers crackling as he burns to ash, a dry gust
        place(o, crackle(L, 34, r, 1100, 2.0) * 0.7, 0)
        place(o, band(noise(L, r), 300, 2500) * ad(L, 0.15, L * 0.75, 0.8) * 0.35, 0.05)
    else:
        raise SystemExit(f"no synth recipe for cue '{cid}'")
    return o


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[2:])
    cues = json.loads((HERE / "kobold_cues.json").read_text(encoding="utf-8"))["cues"]
    done = 0
    for cue in cues:
        if only and cue["id"] not in only:
            continue
        r = np.random.default_rng(zlib.crc32(("kobold:" + cue["id"]).encode()))
        x = build(cue["id"], length_of(cue), r)
        write_wav(out / f"{cue['id']}.wav", finish(x, cue["id"], -13.0 if cue["id"] in LOUD else -15.0))
        done += 1
    print(f"synthesised {done} cue(s) into {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
