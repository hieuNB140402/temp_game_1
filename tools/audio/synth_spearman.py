#!/usr/bin/env python3
"""Placeholder sounds for the Gargoyle Spearman (Crypt Lancer), synthesised by code (numpy only): one wav per cue of tools/audio/spearman_cues.json.

  python3 tools/audio/synth_spearman.py <out folder> [cue id ...]
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/spearman_cues.json

Built on synth_cues.py and synth_malvok.py (voice, creak, scrape, rubble). A long spear: a wooden shaft and an iron head; stone grinding
and crumbling, as the Gargoyle's. Stand-ins until real recordings with the same cue ids replace them. Deterministic.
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

LOUD: set = {"spear_crumble"}   # cue ids mixed hotter than the rest


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "spear_draw":   # stone grinding as he coils, the wooden shaft creaking, a low growl
        place(o, scrape(L, r, 260, 2200, 700) * ad(L, 0.06, L * 0.8, 0.6) * 0.45, 0)
        place(o, creak(L * 0.7, r, 420, (18, 40)) * 0.35, 0.04)
        place(o, voice(L * 0.8, 90, r, (400, 860, 2000), rough=0.6, drop=0.9) * ad(L * 0.8, 0.08, L * 0.6, 0.8) * 0.4, 0.06)
    elif cid == "spear_thrust":   # a long piercing rush, the iron head's ring, a wooden knock on the hit
        place(o, whoosh(L, 450, 4600, r, peak=0.32, width=0.24, bw=1.4) * 0.95, 0)
        place(o, metal(L * 0.7, 1500, 0.07, r) * 0.3, L * 0.3)
        place(o, band(noise(0.04, r), 150, 1800) * ad(0.04, 0.0005, 0.02) * 0.85, L * 0.32)
    elif cid == "spear_cut":   # a wide, heavy downward swish, the blade's hiss, wind behind it
        place(o, whoosh(L, 260, 3600, r, peak=0.4, width=0.3, bw=1.6) * 1.0, 0)
        place(o, metal(L * 0.6, 2000, 0.05, r) * 0.22, L * 0.42)
        place(o, band(noise(L * 0.6, r), 120, 900) * ad(L * 0.6, 0.05, L * 0.4, 0.6) * 0.25, L * 0.3)
    elif cid == "spear_growl":   # a hoarse stone growl
        place(o, voice(L, 76, r, (360, 800, 1850), rough=0.8, drop=0.8) * ad(L, 0.05, L * 0.9, 0.7) * 0.8, 0)
        place(o, creak(L, r, 560, (25, 60)) * 0.3, 0)
    elif cid == "spear_shriek":   # a cracked screech
        place(o, voice(L, 240, r, (680, 1450, 2800), rough=0.7, drop=0.6, vib=8.0) * ad(L, 0.02, L * 0.85, 0.8) * 0.8, 0)
    elif cid == "spear_clatter":   # the shaft knocking on stone, bouncing once, the iron head ringing
        for k, (at, g) in enumerate(((0.0, 0.9), (0.16, 0.5), (0.27, 0.3))):
            place(o, band(noise(0.05, r), 180, 2200) * ad(0.05, 0.0005, 0.025) * g, at)
        place(o, metal(L * 0.8, 2600, 0.12, r) * 0.25, 0.01)
    elif cid == "spear_crumble":   # stone falling and crumbling, grit rolling, a dusty rush
        place(o, rubble(L, r, 22, 90, 1400) * 0.9, 0)
        place(o, boom(L * 0.5, 115, 58, 0.12, r, thump=0.6) * 0.6, 0)
        place(o, band(noise(L, r), 300, 3000) * ad(L, 0.05, L * 0.8, 0.8) * 0.3, 0.05)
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
    cues = json.loads((HERE / "spearman_cues.json").read_text(encoding="utf-8"))["cues"]
    done = 0
    for cue in cues:
        if only and cue["id"] not in only:
            continue
        r = np.random.default_rng(zlib.crc32(("spearman:" + cue["id"]).encode()))
        x = build(cue["id"], length_of(cue), r)
        write_wav(out / f"{cue['id']}.wav", finish(x, cue["id"], -13.0 if cue["id"] in LOUD else -15.0))
        done += 1
    print(f"synthesised {done} cue(s) into {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
