#!/usr/bin/env python3
"""Placeholder sounds for the Skullbeak, synthesised by code (numpy only): one wav per cue of tools/audio/skullbeak_cues.json.

  python3 tools/audio/synth_skullbeak.py <out folder> [cue id ...]
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/skullbeak_cues.json

Built on synth_cues.py and synth_malvok.py (voice). A giant skull-headed crow: plumes rustling, wings
beating, quills thrown and stabbing home, a hoarse caw, the plunge and the beak through the stones, embers. Stand-ins until real recordings with the same cue ids replace them. Deterministic.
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

LOUD: set = {"sk_pierce", "sk_lift", "sk_ash"}   # cue ids mixed hotter than the rest


def flap(L: float, r, hi: float = 900.0) -> np.ndarray:
    """A big wing beating: a low push of air with feathers ruffling on it."""
    o = np.zeros(N(L))
    place(o, band(noise(L, r), 60, hi) * ad(L, L * 0.18, L * 0.55, 1.2) * 0.9, 0)
    place(o, band(noise(L, r), 1800, 5200) * ad(L, L * 0.25, L * 0.4, 1.5) * 0.18, 0)
    return o


def caw(L: float, f0: float, r, drop: float, rough: float) -> np.ndarray:
    """A crow's throat: a hoarse, narrow, nasal cry."""
    return voice(L, f0, r, (900, 1700, 3300), rough=rough, drop=drop, vib=13.0) * ad(L, 0.02, L * 0.85, 0.7)


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "sk_rustle":   # plumes brushing as the wings fold
        for k in range(5): place(o, band(noise(0.09, r), 1500, 6000) * ad(0.09, 0.02, 0.05) * (0.3 + 0.1 * k), 0.06 * k)
        place(o, flap(L, r, 500) * 0.4, 0)
    elif cid == "sk_flick":   # a sharp whip of air, quills hissing away
        place(o, whoosh(L, 500, 5200, r, peak=0.18, width=0.2, bw=1.3) * 0.9, 0)
        for k in range(5): place(o, band(noise(0.06, r), 3500 + 500 * k, 9000) * ad(0.06, 0.004, 0.04) * 0.35, 0.05 + 0.022 * k)
    elif cid == "sk_quills":   # a quick row of dry stabs
        for k in range(5):
            place(o, band(noise(0.05, r), 250, 2600) * ad(0.05, 0.0006, 0.022) * (0.95 - 0.1 * k), 0.024 * k)
            place(o, metal(0.09, 2100 + 260 * k, 0.02, r) * 0.18, 0.024 * k)
        place(o, boom(0.14, 170, 80, 0.05, r, thump=0.6) * 0.5, 0)
    elif cid == "sk_lift":   # the take-off: one huge beat, the air hitting the stones
        place(o, flap(L * 0.8, r, 700), 0)
        place(o, boom(L * 0.6, 95, 45, 0.12, r, thump=0.4) * 0.6, 0.03)
        place(o, band(noise(L * 0.7, r), 250, 1800) * ad(L * 0.7, 0.12, L * 0.4, 1.0) * 0.3, 0.12)
    elif cid == "sk_wing":
        place(o, flap(L, r, 850), 0)
    elif cid == "sk_screech":   # the cry before the plunge
        place(o, caw(L, 520, r, 1.35, 0.6), 0)
    elif cid == "sk_plunge":   # air torn faster and faster
        place(o, whoosh(L, 350, 6500, r, peak=0.8, width=0.5, bw=1.2), 0)
        place(o, sine(glide(500, 1500, L)) * ad(L, L * 0.8, L * 0.15, 1.0) * 0.12, 0)
    elif cid == "sk_pierce":   # the beak through, the stones cracking under it
        place(o, band(noise(0.07, r), 200, 5000) * ad(0.07, 0.0005, 0.03), 0)
        place(o, boom(L * 0.7, 140, 42, 0.14, r, thump=0.8) * 0.9, 0)
        place(o, wet(0.16, r) * 0.5, 0.01)
        place(o, rubble(L * 0.85, r) * 0.5, 0.07)
    elif cid == "sk_croak":   # a thick, dazed croak in two breaths
        place(o, caw(L * 0.45, 210, r, 0.75, 0.95) * 0.9, 0)
        place(o, caw(L * 0.45, 180, r, 0.7, 0.95) * 0.7, L * 0.48)
    elif cid == "sk_deathcry":   # a long cry that chokes
        place(o, caw(L * 0.7, 470, r, 0.55, 0.75), 0)
        place(o, caw(L * 0.25, 190, r, 0.6, 1.0) * 0.5, L * 0.72)
    elif cid == "sk_fall":   # the body on the stones, a wing after it
        place(o, boom(L * 0.6, 110, 50, 0.1, r, thump=0.7) * 0.9, 0)
        place(o, flap(L * 0.6, r, 700) * 0.5, 0.1)
    elif cid == "sk_ash":   # embers crackling, a dry gust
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
    cues = json.loads((HERE / "skullbeak_cues.json").read_text(encoding="utf-8"))["cues"]
    done = 0
    for cue in cues:
        if only and cue["id"] not in only:
            continue
        r = np.random.default_rng(zlib.crc32(("skullbeak:" + cue["id"]).encode()))
        x = build(cue["id"], length_of(cue), r)
        write_wav(out / f"{cue['id']}.wav", finish(x, cue["id"], -13.0 if cue["id"] in LOUD else -15.0))
        done += 1
    print(f"synthesised {done} cue(s) into {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
