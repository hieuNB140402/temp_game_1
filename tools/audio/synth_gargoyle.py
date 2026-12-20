#!/usr/bin/env python3
"""Placeholder sounds for the Gargoyle (Crypt Sentinel), synthesised by code (numpy only): one wav per cue of tools/audio/gargoyle_cues.json.

  python3 tools/audio/synth_gargoyle.py <out folder> [cue id ...]
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/gargoyle_cues.json

Built on synth_cues.py and synth_malvok.py (voice, creak, scrape, rubble, wet). A greatsword: heavy, low whooshes and iron on stone;
lava hisses and crackles; a dragon's roar. Stand-ins until real recordings with the same cue ids replace them. Deterministic.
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

LOUD: set = {"garg_crumble"}   # cue ids mixed hotter than the rest


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "garg_draw":   # stone grinding on stone as he coils, wings rustling, a low growl
        place(o, scrape(L, r, 300, 2600, 800) * ad(L, 0.06, L * 0.8, 0.6) * 0.5, 0)
        place(o, voice(L * 0.8, 95, r, (420, 900, 2100), rough=0.6, drop=0.9) * ad(L * 0.8, 0.08, L * 0.6, 0.8) * 0.45, 0.05)
    elif cid == "garg_stab":   # a quick piercing rush, the blade's ring, a dull knock on the hit
        place(o, whoosh(L, 600, 5200, r, peak=0.35, width=0.2, bw=1.3) * 0.9, 0)
        place(o, metal(L * 0.8, 1900, 0.06, r) * 0.35, L * 0.3)
        place(o, band(noise(0.03, r), 200, 2500) * ad(0.03, 0.0005, 0.012) * 0.8, L * 0.35)
    elif cid == "garg_slash":   # a wide diagonal swish and the blade's hiss
        place(o, whoosh(L, 350, 4200, r, peak=0.42, width=0.26, bw=1.5) * 1.0, 0)
        place(o, metal(L * 0.7, 2300, 0.05, r) * 0.25, L * 0.4)
    elif cid == "garg_growl":   # a hoarse stone growl
        place(o, voice(L, 80, r, (380, 820, 1900), rough=0.8, drop=0.8) * ad(L, 0.05, L * 0.9, 0.7) * 0.8, 0)
        place(o, creak(L, r, 600, (25, 60)) * 0.3, 0)
    elif cid == "garg_shriek":   # a cracked screech
        place(o, voice(L, 260, r, (700, 1500, 2900), rough=0.7, drop=0.6, vib=9.0) * ad(L, 0.02, L * 0.85, 0.8) * 0.8, 0)
    elif cid == "garg_crumble":   # stone falling and crumbling, grit rolling, a dusty rush
        place(o, rubble(L, r, 22, 90, 1400) * 0.9, 0)
        place(o, boom(L * 0.5, 120, 60, 0.12, r, thump=0.6) * 0.6, 0)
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
    cues = json.loads((HERE / "gargoyle_cues.json").read_text(encoding="utf-8"))["cues"]
    done = 0
    for cue in cues:
        if only and cue["id"] not in only:
            continue
        r = np.random.default_rng(zlib.crc32(("gargoyle:" + cue["id"]).encode()))
        x = build(cue["id"], length_of(cue), r)
        write_wav(out / f"{cue['id']}.wav", finish(x, cue["id"], -13.0 if cue["id"] in LOUD else -15.0))
        done += 1
    print(f"synthesised {done} cue(s) into {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
