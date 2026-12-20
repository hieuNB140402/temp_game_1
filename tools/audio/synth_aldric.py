#!/usr/bin/env python3
"""Placeholder sounds for Aldric Veyr (the Eclipse Bastion), synthesised by code (numpy only): one wav per cue of tools/audio/aldric_cues.json.

  python3 tools/audio/synth_aldric.py <out folder> [cue id ...]
  then  python3 tools/audio/wire_cues.py wire <out folder> --manifest tools/audio/aldric_cues.json

Built on synth_cues.py and synth_malvok.py. A knight with a heavy sword and a great iron shield: deep whooshes, steel on steel and on
stone, dull shield thuds, a pale shimmer for the Shield and the Counter; the ultimate's eclipse is a low swell, the giant sword a long
falling whistle and a huge impact. Stand-ins until real recordings with the same cue ids replace them. Deterministic.
"""
import json
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from synth_cues import (N, ad, band, boom, chime, finish, glide, length_of, metal, noise, place, rumble, shatter, sine, whoosh,  # noqa: E402
                        write_wav)
from synth_malvok import rubble, scrape, wet  # noqa: E402

LOUD: set = {"al_ult_impact", "al_heaven_chop", "al_collapse"}   # cue ids mixed hotter than the rest


def thud(L: float, r, f0: float = 110.0, gain: float = 1.0) -> np.ndarray:
    """The great shield's dull iron thud: a low boom and a short knock."""
    o = np.zeros(N(L))
    place(o, boom(L, f0, f0 * 0.6, 0.12, r, thump=0.8) * gain, 0)
    place(o, band(noise(0.04, r), 150, 1800) * ad(0.04, 0.0005, 0.02) * 0.7 * gain, 0)
    place(o, metal(L * 0.8, 620, 0.09, r) * 0.25 * gain, 0.005)
    return o


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "al_basic_swing":
        place(o, whoosh(L, 260, 3200, r, peak=0.55, width=0.3, bw=1.6) * 1.0, 0)
    elif cid == "al_basic_hit":
        place(o, metal(L, 1500, 0.08, r) * 0.55, 0)
        place(o, thud(L, r, 140, 0.6), 0)
    elif cid == "al_counter_cut":
        place(o, whoosh(L * 0.6, 500, 5200, r, peak=0.5, width=0.25) * 0.9, 0)
        place(o, metal(L * 0.7, 1800, 0.07, r) * 0.5, L * 0.3)
    elif cid == "al_drag":
        place(o, scrape(L, r, 900, 6000, 1700) * ad(L, 0.03, L * 0.8, 0.7) * 0.7, 0)
    elif cid == "al_upcut":
        place(o, whoosh(L, 300, 4800, r, peak=0.4, width=0.25, bw=1.4) * 1.0, 0)
        place(o, metal(L * 0.8, 2100, 0.06, r) * 0.4, L * 0.35)
    elif cid == "al_thrust":
        place(o, whoosh(L, 900, 6400, r, peak=0.3, width=0.18, bw=1.2) * 0.9, 0)
        place(o, band(noise(0.03, r), 300, 3000) * ad(0.03, 0.0005, 0.012) * 0.8, L * 0.32)
    elif cid == "al_rip":
        place(o, whoosh(L, 400, 3000, r, peak=0.35, width=0.3) * 0.6, 0)
        place(o, wet(L * 0.8, r, 800) * 0.7, L * 0.15)
    elif cid == "al_shield_bash":
        place(o, thud(L, r, 105, 1.0), 0)
    elif cid == "al_flat_slam":
        place(o, metal(L, 900, 0.14, r) * 0.6, 0)
        place(o, thud(L, r, 90, 0.9), 0)
    elif cid == "al_ram_dash":
        place(o, whoosh(L, 120, 1400, r, peak=0.6, width=0.4, bw=1.8) * 0.8, 0)
    elif cid == "al_hilt_jab":
        place(o, band(noise(0.05, r), 300, 2500) * ad(0.05, 0.0005, 0.02) * 0.9, 0)
        place(o, metal(L, 2400, 0.04, r) * 0.35, 0.005)
    elif cid == "al_edge_sweep":
        place(o, whoosh(L, 350, 4200, r, peak=0.45, width=0.3, bw=1.5) * 0.8, 0)
        place(o, scrape(L * 0.6, r, 1200, 7000, 2600) * ad(L * 0.6, 0.01, L * 0.4, 0.6) * 0.5, L * 0.3)
    elif cid == "al_ground_slam":
        place(o, boom(L, 80, 45, 0.25, r, thump=0.9) * 1.0, 0)
        place(o, rubble(L, r, 16, 90, 1200) * 0.7, 0.02)
        place(o, thud(0.3, r, 100, 0.5), 0)
    elif cid == "al_heavy_chop":
        place(o, whoosh(L * 0.6, 180, 2600, r, peak=0.7, width=0.35, bw=1.6) * 0.9, 0)
        place(o, metal(L * 0.7, 1300, 0.1, r) * 0.45, L * 0.38)
        place(o, boom(L * 0.6, 90, 50, 0.16, r, thump=0.7) * 0.7, L * 0.38)
    elif cid == "al_shield_plant":
        place(o, thud(L, r, 95, 0.8), 0)
        place(o, rubble(L, r, 8, 120, 1400) * 0.4, 0.02)
    elif cid == "al_ward_up":
        place(o, chime(L, 880, 0.35, r) * 0.35, 0)
        place(o, chime(L, 1320, 0.3, r) * 0.25, 0.04)
        place(o, band(noise(L, r), 2500, 9000) * ad(L, 0.08, L * 0.8, 0.8) * 0.15, 0)
    elif cid == "al_steel_glint":
        place(o, chime(L, 2600, 0.18, r) * 0.45, 0)
        place(o, chime(L, 3900, 0.12, r) * 0.2, 0.02)
    elif cid == "al_knock":
        place(o, metal(L, 980, 0.18, r) * 0.8, 0)
        place(o, thud(0.25, r, 160, 0.4), 0)
    elif cid == "al_hammer_swing":
        place(o, whoosh(L * 0.7, 90, 1100, r, peak=0.65, width=0.4, bw=1.9) * 0.9, 0)
        place(o, thud(L * 0.6, r, 85, 1.0), L * 0.4)
    elif cid == "al_collapse":
        place(o, whoosh(L * 0.4, 200, 3000, r, peak=0.6, width=0.3) * 0.8, 0)
        place(o, boom(L * 0.8, 70, 38, 0.35, r, thump=1.0) * 1.0, L * 0.15)
        place(o, metal(L * 0.6, 1100, 0.12, r) * 0.4, L * 0.15)
        place(o, rubble(L * 0.8, r, 24, 80, 1300) * 0.8, L * 0.18)
    elif cid == "al_uppercut":
        place(o, thud(L * 0.6, r, 120, 0.8), 0)
        place(o, whoosh(L, 300, 4200, r, peak=0.45, width=0.3) * 0.6, 0.03)
    elif cid == "al_pin_chop":
        place(o, whoosh(L * 0.4, 220, 3400, r, peak=0.6, width=0.3) * 0.8, 0)
        place(o, metal(L * 0.8, 1200, 0.16, r) * 0.5, L * 0.2)
        place(o, boom(L * 0.8, 75, 42, 0.3, r, thump=0.9) * 0.9, L * 0.2)
        place(o, rubble(L * 0.6, r, 12, 90, 1200) * 0.5, L * 0.22)
    elif cid == "al_rise_cut":
        place(o, whoosh(L, 220, 5200, r, peak=0.45, width=0.35, bw=1.7) * 1.0, 0)
        place(o, metal(L * 0.6, 1900, 0.08, r) * 0.3, L * 0.4)
    elif cid == "al_heaven_chop":
        place(o, whoosh(L * 0.35, 150, 2600, r, peak=0.7, width=0.35) * 0.8, 0)
        place(o, boom(L, 60, 32, 0.45, r, thump=1.0) * 1.0, L * 0.12)
        place(o, metal(L * 0.7, 1000, 0.2, r) * 0.45, L * 0.12)
        place(o, rubble(L * 0.9, r, 28, 70, 1200) * 0.8, L * 0.14)
        place(o, shatter(L * 0.5, r, 1500, 6000, 10) * 0.3, L * 0.14)
    elif cid == "al_ult_dim":
        place(o, rumble(L, 140, r) * ad(L, L * 0.55, L * 0.45, 1.2) * 1.2, 0)
        place(o, sine(glide(55, 42, L)) * ad(L, L * 0.5, L * 0.5, 1.5) * 0.4, 0)
        place(o, band(noise(L, r), 600, 2600) * ad(L, L * 0.4, L * 0.6, 1.0) * 0.12, 0)
    elif cid == "al_giant_fall":
        place(o, sine(glide(2400, 500, L)) * ad(L, L * 0.2, L * 0.8, 0.8) * 0.3, 0)
        place(o, whoosh(L, 300, 3800, r, peak=0.75, width=0.45, bw=1.6) * 0.8, 0)
    elif cid == "al_ult_impact":
        place(o, boom(L, 55, 28, 0.55, r, thump=1.0) * 1.0, 0)
        place(o, metal(L, 700, 0.45, r) * 0.45, 0)
        place(o, metal(L * 0.8, 1400, 0.3, r) * 0.3, 0.01)
        place(o, rubble(L * 0.9, r, 32, 70, 1300) * 0.9, 0.02)
        place(o, shatter(L * 0.6, r, 1500, 6500, 14) * 0.35, 0.02)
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
    cues = json.loads((HERE / "aldric_cues.json").read_text(encoding="utf-8"))["cues"]
    done = 0
    for cue in cues:
        if only and cue["id"] not in only:
            continue
        r = np.random.default_rng(zlib.crc32(("aldric:" + cue["id"]).encode()))
        x = build(cue["id"], length_of(cue), r)
        write_wav(out / f"{cue['id']}.wav", finish(x, cue["id"], -13.0 if cue["id"] in LOUD else -15.0))
        done += 1
    print(f"synthesised {done} cue(s) into {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
