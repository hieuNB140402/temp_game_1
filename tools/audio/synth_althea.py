#!/usr/bin/env python3
"""Placeholder sounds for Althea Cineris (the Amethyst Warden), synthesised by code (numpy only): one wav per cue of tools/audio/althea_cues.json.

  python3 tools/audio/synth_althea.py <out folder> [cue id ...]
  then  python3 tools/audio/wire_cues.py wire <out folder> --manifest tools/audio/althea_cues.json

Cinderfire and moonlight: soft fire, glass and small bells, low swells for the eclipse, a church bell for the ultimate. Stand-ins until real
recordings with the same cue ids replace them. Deterministic.
"""
import json
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from synth_cues import (N, ad, band, bell, boom, chime, crackle, finish, fire_roar, glide, length_of, metal, noise, place, rumble,  # noqa: E402
                        shatter, sine, whisper, whoosh, write_wav)
from synth_malvok import rubble  # noqa: E402
from synth_veyrath import links, swirl  # noqa: E402

LOUD: set = {"ac_requiem", "ac_crescent", "ac_meteor_big"}   # cue ids mixed hotter than the rest


def bells(o, L: float, r, notes, tau=0.4, gain=0.3, step=0.05) -> None:
    for i, f in enumerate(notes):
        place(o, chime(L - i * step, f, tau, r) * gain, i * step)


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "ac_flick":
        place(o, whoosh(L, 700, 4200, r, peak=0.35, width=0.25) * 0.8, 0)
        place(o, crackle(L, 60, r) * 0.2, 0)
    elif cid == "ac_pop":
        place(o, boom(L, 220, 90, 0.07, r, thump=0.5) * 0.7, 0)
        bells(o, L, r, [2100, 3150], 0.08, 0.2, 0.02)
    elif cid == "ac_burst":
        place(o, fire_roar(L, 180, 3200, 9.0, r) * ad(L, 0.01, L * 0.6) * 0.9, 0)
        place(o, boom(L, 130, 55, 0.14, r) * 0.7, 0)
    elif cid == "ac_ward":
        bells(o, L, r, [784, 988, 1175, 1568], 0.35, 0.26, 0.045)
        place(o, band(noise(L, r), 3000, 9000) * bell(L, 0.3, 0.3) * 0.1, 0)
    elif cid == "ac_bolt":
        place(o, sine(glide(2600, 900, L)) * ad(L, 0.004, L * 0.6) * 0.3, 0)
        place(o, whoosh(L, 1200, 6500, r, peak=0.3, width=0.2) * 0.6, 0)
    elif cid == "ac_mark":
        bells(o, L, r, [1760, 2637], 0.35, 0.4, 0.06)
    elif cid == "ac_whip":
        place(o, whoosh(L, 400, 5200, r, peak=0.45, width=0.2, bw=1.3) * 0.9, 0)
        place(o, band(noise(0.03, r), 900, 7000) * ad(0.03, 0.0005, 0.012) * 0.9, L * 0.4)
        place(o, crackle(L * 0.6, 90, r) * 0.3, L * 0.4)
    elif cid == "ac_chain":
        place(o, links(L, r, 34.0, 2300.0) * ad(L, 0.01, L * 0.8) * 0.9, 0)
        place(o, metal(L * 0.6, 720, 0.1, r) * 0.4, L * 0.3)
    elif cid == "ac_snap":
        place(o, metal(L, 1100, 0.09, r) * 0.6, 0)
        place(o, shatter(L, r, 1500, 6000, 10) * 0.5, 0.01)
        place(o, boom(L, 120, 60, 0.1, r) * 0.6, 0)
    elif cid == "ac_mend":
        for i, f in enumerate([392.0, 494.0, 587.0]):
            place(o, sine(np.full(N(L), f)) * bell(L, 0.45, 0.35) * 0.22, 0)
        bells(o, L, r, [1175, 1480, 1760], 0.4, 0.14, 0.12)
    elif cid == "ac_mirror":
        place(o, sine(glide(900, 1900, L)) * bell(L, 0.5, 0.3) * 0.2, 0)
        bells(o, L, r, [1318, 1976], 0.4, 0.35, 0.1)
    elif cid == "ac_beam":
        place(o, sine(glide(1500, 700, L)) * ad(L, 0.004, L * 0.5) * 0.35, 0)
        place(o, band(noise(L, r), 1500, 9000) * ad(L, 0.004, L * 0.4) * 0.6, 0)
    elif cid == "ac_rift":
        place(o, whoosh(L, 1800, 160, r, peak=0.75, width=0.4, bw=1.8) * 0.9, 0)
        place(o, rumble(L, 140, r) * bell(L, 0.6, 0.4) * 0.7, 0)
    elif cid == "ac_cut":
        place(o, whoosh(L, 900, 6800, r, peak=0.25, width=0.16, bw=1.2) * 1.0, 0)
        place(o, chime(L, 2900, 0.06, r) * 0.2, 0.03)
    elif cid == "ac_shatter":
        place(o, shatter(L, r, 1600, 7500, 26) * 0.9, 0)
        place(o, boom(L, 110, 50, 0.16, r) * 0.7, 0)
        bells(o, L, r, [1568], 0.4, 0.2)
    elif cid == "ac_drain":
        place(o, swirl(L, r, 300, 1600) * bell(L, 0.55, 0.4) * 0.8, 0)
        place(o, whisper(L, r) * 0.25, 0)
    elif cid in ("ac_meteor", "ac_meteor_big"):
        big = cid == "ac_meteor_big"
        place(o, whoosh(L * 0.3, 3000, 700, r, peak=0.8, width=0.3) * 0.5, 0)
        place(o, boom(L, 90 if big else 130, 38 if big else 55, 0.3 if big else 0.14, r, thump=0.9) * 1.0, 0.02)
        place(o, rubble(L, r, 26 if big else 10, 90, 1400) * 0.7, 0.04)
        place(o, fire_roar(L, 160, 2600, 8.0, r) * ad(L, 0.01, L * 0.5) * 0.5, 0.02)
    elif cid == "ac_eclipse":
        place(o, sine(glide(55, 82, L)) * bell(L, 0.6, 0.4) * 0.8, 0)
        place(o, swirl(L, r, 160, 900) * bell(L, 0.6, 0.4) * 0.4, 0)
        place(o, chime(L * 0.6, 659, 0.5, r) * 0.15, L * 0.3)
    elif cid == "ac_crescent":
        place(o, whoosh(L * 0.6, 200, 4800, r, peak=0.3, width=0.25, bw=1.7) * 1.0, 0)
        place(o, boom(L, 85, 38, 0.32, r, thump=0.8) * 0.9, 0.03)
        bells(o, L, r, [988, 1480, 1976], 0.6, 0.22, 0.04)
        place(o, shatter(L * 0.8, r, 2000, 8000, 16) * 0.35, 0.08)
    elif cid == "ac_pillar":
        place(o, band(noise(L, r), 300, 5200) * ad(L, 0.01, L * 0.8, 0.7) * 0.6, 0)
        place(o, rumble(L, 120, r) * 0.9, 0)
        place(o, sine(np.full(N(L), 196.0)) * ad(L, 0.01, L * 0.7) * 0.3, 0)
    elif cid == "ac_requiem":
        place(o, boom(L, 78, 32, 0.45, r, thump=1.0) * 1.0, 0)
        place(o, metal(L, 164.8, 0.95, r, (1, 2.0, 2.4, 3.0, 4.5, 5.33), (1, .8, .6, .45, .3, .2)) * 0.8, 0.01)   # the church bell
        place(o, shatter(L * 0.7, r, 1700, 8500, 40) * 0.55, 0.02)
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
    cues = json.loads((HERE / "althea_cues.json").read_text(encoding="utf-8"))["cues"]
    done = 0
    for cue in cues:
        if only and cue["id"] not in only:
            continue
        r = np.random.default_rng(zlib.crc32(("althea:" + cue["id"]).encode()))
        x = build(cue["id"], length_of(cue), r)
        write_wav(out / f"{cue['id']}.wav", finish(x, cue["id"], -13.0 if cue["id"] in LOUD else -15.0))
        done += 1
    print(f"synthesised {done} cue(s) into {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
