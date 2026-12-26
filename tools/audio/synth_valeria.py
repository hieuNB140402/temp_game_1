#!/usr/bin/env python3
"""Placeholder sounds for Valeria Veyr (the Scarlet Executioner), synthesised by code (numpy only): one wav per cue of tools/audio/valeria_cues.json.

  python3 tools/audio/synth_valeria.py <out folder> [cue id ...]
  then  python3 tools/audio/wire_cues.py wire <out folder> --manifest tools/audio/valeria_cues.json

Her skills, parry and scream come from synth_valeria_skills.py since Task 20.185: do NOT wire valeria_cues.json again, it would bring the old sounds back.
Built on synth_cues.py and synth_malvok.py. Every cut is the owner's own recording (vv_slash, never made here); these are
the effects round it: sword waves, blasts, breaking stone, heat and black fire. Stand-ins until real recordings with the same cue ids replace them. Deterministic.
"""
import json
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from synth_cues import (N, SR, ad, band, boom, crackle, decay, finish, fire_roar, glide, growl, length_of, metal, noise, place, rubble, rumble, sine,  # noqa: E402
                        whisper, whoosh, write_wav)

LOUD: set = {"vv_breaker", "vv_slam", "vv_bloom", "vv_crush", "vv_cross", "vv_pit"}   # mixed hotter than the rest


def punch(L, r, f0=190.0, f1=70.0, drive=5.0, bite=1.0):
    """A blow with weight that a phone speaker can still play: a hard click, a driven body (its overtones carry the force above 250 Hz), a short sub, thick low steel."""
    o = np.zeros(N(L))
    place(o, band(noise(0.025, r), 700, 6000) * ad(0.025, 0.0004, 0.012) * 1.5 * bite, 0)
    body = np.tanh(drive * boom(L, f0, f1, min(0.13, L * 0.32), r, thump=1.0))
    place(o, (band(body, 90, 0) * 0.3 + band(body, 380, 0) * 1.1) * ad(L, 0.0005, min(0.2, L * 0.5), 1.4), 0)   # short, and clear of the muddy 200 to 400 Hz
    place(o, sine(glide(85, 48, L)) * ad(L, 0.004, L * 0.6, 2.0) * 0.16, 0.004)
    place(o, np.tanh(3.0 * band(noise(L * 0.5, r), 600, 2600)) * ad(L * 0.5, 0.001, min(0.1, L * 0.25), 2.0) * 0.55, 0.001)
    place(o, metal(L * 0.8, 880, 0.025, r) * 0.4, 0.001)
    place(o, metal(L * 0.9, 2150, 0.035, r) * 0.65 * bite, 0.002)   # the blade itself, bright
    place(o, metal(L * 0.8, 3400, 0.03, r) * 0.35 * bite, 0.003)
    return o


def soft_end(x):
    """No sound stops short, and none has a hall behind it (the owner wants his explosions dry)."""
    e = N(min(0.06, len(x) / SR * 0.3))
    x = x.copy()
    x[-e:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, e))
    return x


def blast(L, r, size=1.0, bright=1.0, stones=12):
    """An explosion of nothing but air, dust and stone: no note, no ring (the owner wants his effects deep and bursting, never "boong" or "blink").
    The high bands die first and the low ones last, all driven hard; `size` stretches the low end, `bright` is the crack at the front."""
    o, k = np.zeros(N(L)), size ** 0.5   # dry: even the biggest is over in about a fifth of a second
    place(o, band(noise(0.02, r), 500, 7000) * ad(0.02, 0.0003, 0.012) * 1.1 * bright, 0)
    mix = np.zeros(N(L))
    for lo, hi, tau, g in ((2400, 6500, 0.02, 0.6 * bright), (1000, 2600, 0.032, 0.95), (420, 1100, 0.036 * k, 1.3), (170, 460, 0.046 * k, 1.35), (55, 190, 0.055 * k, 1.2)):
        x = band(noise(L, r), lo, hi)
        mix += x / (np.sqrt((x ** 2).mean()) + 1e-9) * 0.34 * g * decay(L, tau)
    place(o, np.tanh(2.2 * mix) * 0.95, 0.001)
    sub = sine(glide(105, 36, L)) * decay(L, 0.045 * k)
    place(o, np.tanh(2.4 * sub) * 0.5, 0.002)
    if stones:
        place(o, rubble(min(L * 0.9, 0.25), r, stones // 2, 130, 1300) * 0.22, 0.02)
    return o


def surge(L, r, lo, hi, peak=0.8, power=1.6):
    """Air and fire drawn in, swelling: low roaring noise only."""
    x = fire_roar(L, lo, hi, 13, r, 0.35)
    x += 0.7 * band(noise(L, r), lo, lo * 3.5)
    return x * ad(L, L * peak, L * (1 - peak), power)


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "vv_thrust":
        place(o, whoosh(L, 420, 5200, r, peak=0.3, width=0.2, bw=1.6), 0)
        place(o, whoosh(L, 1400, 8000, r, peak=0.28, width=0.13, bw=1.1) * 0.6, 0)
    elif cid == "vv_pierce":
        place(o, punch(min(L, 0.5), r, 210, 78, 7.0, 1.3), 0)
        place(o, boom(min(L, 0.4), 120, 55, 0.06, r, thump=1.0) * 0.4, 0)
        place(o, np.tanh(3.0 * band(noise(L, r), 450, 3200)) * ad(L, 0.002, L * 0.28, 2.0) * 0.6, 0.006)   # the air bursting out behind the enemy
        place(o, whoosh(L * 0.7, 3800, 500, r, peak=0.12, width=0.3, bw=1.5) * 0.5, 0.02)
        place(o, metal(L * 0.8, 1750, 0.035, r) * 0.4, 0.004)
    elif cid == "vv_scrape":
        grain = np.clip(np.abs(band(noise(L, r), 0, 70)) * 7, 0, 1)
        place(o, band(noise(L, r), 350, 2600) * (0.25 + 0.75 * grain) * ad(L, 0.02, L * 0.8, 0.9), 0)   # an edge through grit
    elif cid == "vv_fall":   # her entrance: a body falling down the Pit, only deep air that swells until the stones
        t = np.arange(N(L)) / SR; swell = (t / L) ** 1.6
        o += np.tanh(2.2 * band(noise(L, r), 90, 420) * swell) * 0.9 + band(noise(L, r), 380, 1500) * swell ** 1.5 * 0.55
        o *= np.interp(t, [0, 0.05, L - 0.02, L], [0, 1, 1, 0])
    elif cid == "vv_stir":   # armour and grit as she pushes herself up, twice
        for at, l in ((0.0, 0.17), (0.27, 0.24)):
            g = np.clip(np.abs(band(noise(l, r), 0, 45)) * 8, 0, 1); place(o, np.tanh(1.6 * band(noise(l, r), 260, 1700) * (0.15 + 0.85 * g)) * ad(l, l * 0.35, l * 0.6, 1.0), at)
    elif cid == "vv_wave":
        place(o, blast(L * 0.7, r, 0.7, 0.4, 0) * 0.7, 0)   # it leaves the blade
        place(o, surge(L, r, 90, 900, 0.3, 1.1) * 0.8, 0)
        place(o, whoosh(L, 160, 1500, r, peak=0.4, width=0.4, bw=1.8) * 0.7, 0)
        place(o, rubble(L * 0.7, r, 10, 110, 1100) * 0.35, 0.05)
    elif cid == "vv_burst":
        place(o, blast(L, r, 1.0, 1.0, 14), 0)
    elif cid == "vv_heat":
        place(o, surge(L, r, 110, 1300, 0.72, 1.3), 0)
        place(o, crackle(L, 40, r, 700) * 0.3, 0)
    elif cid == "vv_breaker":
        place(o, blast(L, r, 1.5, 1.1, 26), 0)
    elif cid == "vv_lance":
        place(o, blast(L, r, 1.5, 1.2, 0), 0)   # the whole body behind it
        place(o, punch(0.4, r, 170, 60, 6.0, 0.8) * 0.6, 0)
        place(o, whoosh(L * 0.7, 300, 3600, r, peak=0.2, width=0.25, bw=1.8) * 0.6, 0)
    elif cid == "vv_clash":
        place(o, blast(L, r, 0.6, 0.5, 4), 0)
    elif cid == "vv_charge":
        place(o, surge(L, r, 80, 1500, 0.9, 1.9), 0)
        place(o, np.tanh(2.0 * sine(glide(60, 130, L))) * ad(L, L * 0.9, L * 0.1, 1.8) * 0.3, 0)
        place(o, crackle(L, 55, r, 600) * ad(L, L * 0.9, L * 0.1, 1.0) * 0.5, 0)
    elif cid == "vv_implode":
        place(o, whoosh(0.11, 2600, 260, r, peak=0.75, width=0.35, bw=1.8) * 0.6, 0)
        place(o, blast(L * 0.9, r, 1.3, 1.1, 16), 0.05)
    elif cid == "vv_motes":
        for i in range(5):
            place(o, whoosh(L * 0.35, 240, 1100, r, peak=0.6, width=0.35, bw=1.7) * (0.5 + 0.1 * i), i * L * 0.12)   # breaths of blood drawn home
        place(o, surge(L, r, 80, 520, 0.7, 1.3) * 0.7, 0)
    elif cid == "vv_slam":
        place(o, blast(L, r, 1.8, 1.0, 30), 0)
    elif cid == "vv_bloom":
        place(o, blast(L, r, 1.7, 1.2, 18), 0)
    elif cid == "vv_crack":
        for i in range(4):
            place(o, band(noise(0.05, r), 300, 3200) * ad(0.05, 0.0004, 0.022) * (0.9 - i * 0.15), i * 0.05)
        place(o, blast(L * 0.9, r, 0.9, 0.7, 18), 0)
    elif cid == "vv_dim":
        place(o, rumble(L, 140, r) * ad(L, L * 0.5, L * 0.5, 1.2) * 1.2, 0)
        place(o, sine(glide(58, 40, L)) * ad(L, L * 0.5, L * 0.5, 1.5) * 0.4, 0)
    elif cid == "vv_gather":
        place(o, surge(L, r, 70, 1500, 0.88, 1.7), 0)
        place(o, np.tanh(2.0 * sine(glide(48, 92, L))) * ad(L, L * 0.88, L * 0.12, 1.8) * 0.3, 0)
    elif cid == "vv_crush":
        place(o, blast(L, r, 2.4, 1.1, 38), 0)
    elif cid == "vv_marks":
        for i in range(5):
            place(o, blast(0.22, r, 0.35, 0.25, 0) * (0.45 + 0.13 * i), i * 0.055)   # five heartbeats, each harder
    elif cid == "vv_cross":
        place(o, blast(L * 0.8, r, 1.5, 1.2, 0), 0.02)
        place(o, blast(L * 0.85, r, 2.2, 1.0, 34), 0.15)
    elif cid == "vv_plant":
        place(o, blast(L, r, 0.6, 1.1, 10), 0)
    elif cid == "vv_order":   # her entrance: a black sword driven into the flags behind her, deep and short, grit after it
        place(o, blast(L, r, 0.8, 0.45, 8), 0)
        place(o, band(noise(0.09, r), 260, 1500) * ad(0.09, 0.002, 0.05) * 0.5, 0.012)
    elif cid == "vv_whisper":
        place(o, whisper(L, r) * ad(L, L * 0.6, L * 0.4, 1.0) * 0.6, 0)
        place(o, rumble(L, 120, r) * ad(L, L * 0.8, L * 0.2, 1.2) * 0.9, 0)
    elif cid == "vv_pit":
        place(o, blast(L * 0.9, r, 1.8, 0.9, 12), 0)
        place(o, surge(L * 0.75, r, 70, 1000, 0.2, 1.5) * 0.8, 0.02)
        place(o, growl(L * 0.6, 62, r) * 0.2, 0.05)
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
    done = 0
    for cue in json.loads((HERE / "valeria_cues.json").read_text(encoding="utf-8"))["cues"]:
        if cue.get("source") or (only and cue["id"] not in only):   # a real recording
            continue
        r = np.random.default_rng(zlib.crc32(("valeria:" + cue["id"]).encode()))
        write_wav(out / f"{cue['id']}.wav", finish(soft_end(build(cue["id"], length_of(cue), r)), cue["id"], -13.0 if cue["id"] in LOUD else -15.0))
        done += 1
    print(f"synthesised {done} cue(s) into {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
