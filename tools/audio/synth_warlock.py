#!/usr/bin/env python3
"""Placeholder sounds for the Lantern Warlock, synthesised by code (numpy only): one wav per cue of tools/audio/warlock_cues.json.

  python3 tools/audio/synth_warlock.py <out folder> [cue id ...]
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/warlock_cues.json

Built on synth_cues.py and synth_malvok.py (voice). A hooded summoner: soul fire with whispers in it, the floor cracking,
imps, the hell gate, a horned demon that roars, slams the stones and breathes. Stand-ins until real recordings with the same cue ids replace them. Deterministic.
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

LOUD: set = {"wl_slam", "wl_rise", "wl_crush", "wl_claw", "wl_gate", "wl_roar", "wl_quake", "wl_breath", "wl_glass", "wl_shut"}   # the blows: pushed hard, the rest stays under them


def drive(x: np.ndarray, k: float) -> np.ndarray:
    """Overdriven: the bass gets overtones a phone's speaker can play, and the body stands up against the peak."""
    x = x / (np.abs(x).max() + 1e-9); return np.tanh(x * k) / np.tanh(k)


def phone(x: np.ndarray) -> np.ndarray:
    """Weight a small speaker can carry: half of the power under 160 Hz at most, the rest moved up into the punch and the crack."""
    lo, mid, hi = band(x, 0, 160), band(x, 160, 900), band(x, 900, 0); e = lambda q: float(np.mean(q ** 2)) + 1e-12; t = e(lo) + e(mid) + e(hi)
    lo = lo * min(1.0, np.sqrt(0.42 * t / e(lo))); mid = mid * min(4.0, max(1.0, np.sqrt(0.36 * t / e(mid)))); hi = hi * min(3.5, max(1.0, np.sqrt(0.20 * t / e(hi)))); return np.tanh((lo + mid + hi) / np.abs(lo + mid + hi).max() * 1.8)


def impact(L: float, r, f: float = 120.0, weight: float = 1.0, stones: float = 0.6) -> np.ndarray:
    """A blow with force: a hard crack, the punch behind it, a sub that drops, and what it broke falling after."""
    o = np.zeros(N(L)); crack = band(noise(0.045, r), 900, 9000) * ad(0.045, 0.0003, 0.02, 3.0)
    place(o, crack * 1.1, 0); place(o, band(noise(0.11, r), 180, 1600) * ad(0.11, 0.0006, 0.06, 2.0) * 1.2, 0.002)
    place(o, sine(glide(f * 3.2, f * 0.62, 0.13)) * ad(0.13, 0.0008, 0.09, 1.6) * 1.5 * weight, 0.001)
    sub = min(L * 0.85, 0.75); place(o, sine(glide(f * 0.95, f * 0.30, sub)) * ad(sub, 0.004, sub * 0.8, 1.7) * 1.5 * weight, 0.012)
    o = drive(o, 2.6)
    if stones > 0: place(o, rubble(L * 0.85, r, 34, 160.0, 2400.0) * stones, 0.07); place(o, band(noise(L * 0.8, r), 120, 900) * ad(L * 0.8, 0.02, L * 0.6, 1.6) * 0.30 * stones, 0.04)
    return o


def soul(L: float, r, f0: float = 330.0) -> np.ndarray:
    """The lantern's fire: a thin hollow flame with whispers in it."""
    o = np.zeros(N(L))
    place(o, fire_roar(L, 260, 2400, 9.0, r) * ad(L, L * 0.12, L * 0.8, 1.2) * 0.7, 0)
    place(o, whisper(L, r) * ad(L, L * 0.3, L * 0.6, 1.0) * 0.4, 0)
    place(o, sine(glide(f0 * 1.5, f0, L)) * ad(L, L * 0.2, L * 0.7, 1.4) * 0.10, 0)
    return o


def beast(L: float, f0: float, r, drop: float, rough: float) -> np.ndarray:
    """The thing in the gate: two throats an octave apart over a rumble."""
    e = ad(L, L * 0.12, L * 0.8, 0.8); return (voice(L, f0, r, (340, 800, 1900), rough=rough, drop=drop, vib=6.0) + 0.7 * voice(L, f0 * 0.5, r, (240, 620, 1500), rough=rough, drop=drop, vib=4.0)) * e + rumble(L, 140, r) * e * 0.5


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "wl_slam":   # the lantern's iron foot driven into the stones, its glass ringing
        place(o, impact(L, r, 150.0, 0.9, 0.35), 0)
        place(o, metal(L, 420, 0.16, r) * 0.55, 0.002); place(o, metal(L, 1130, 0.09, r) * 0.30, 0.002)
        place(o, chime(L * 0.8, 2300, 0.10, r) * 0.12, 0.02)
    elif cid == "wl_soulfire":
        place(o, soul(L, r), 0)
    elif cid == "wl_rise":   # the floor bulges, then bursts
        place(o, drive(rumble(L, 190, r) * ad(L, L * 0.30, L * 0.65, 1.0), 3.0) * 0.7, 0)
        place(o, impact(L * 0.75, r, 110.0, 1.0, 0.9) * 1.0, L * 0.22)
    elif cid == "wl_crush":   # it slams shut on him, bone on bone
        place(o, impact(L, r, 125.0, 1.2, 0.25), 0)
        for k in range(5): place(o, drive(band(noise(0.045, r), 500, 5200) * ad(0.045, 0.0004, 0.02), 3.0) * (0.75 - 0.1 * k), 0.05 + 0.042 * k)
        place(o, creak(L * 0.8, r, 620.0) * 0.45, 0.08)
    elif cid == "wl_throw":
        place(o, whoosh(L, 350, 2600, r, peak=0.35, width=0.3) * 0.8, 0)
        place(o, soul(L, r, 420.0) * 0.5, 0)
    elif cid == "wl_imp":   # a small throat, all spite
        place(o, voice(L, 640, r, (1200, 2500, 4100), rough=0.8, drop=1.4, vib=17.0) * ad(L, 0.02, L * 0.8, 0.8), 0)
        place(o, band(noise(L, r), 2500, 7000) * ad(L, 0.05, L * 0.5) * 0.2, 0)
    elif cid == "wl_claw":   # flesh torn by three claws
        place(o, impact(L * 0.7, r, 165.0, 0.7, 0.0) * 0.8, 0)
        for k in range(3): place(o, drive(scrape(0.17, r, 900, 8500, 2100.0) * ad(0.17, 0.002, 0.11, 1.6), 2.4) * (0.9 - 0.15 * k), 0.028 * k)
        place(o, wet(0.18, r) * 0.7, 0.03)
    elif cid == "wl_gate":   # the air ripped open like a sheet, the deep opening behind it
        place(o, drive(scrape(L * 0.4, r, 350, 7500, 700.0) * ad(L * 0.4, 0.004, L * 0.34, 1.2), 3.0) * 0.8, 0)
        place(o, impact(L * 0.9, r, 92.0, 1.3, 0.5), 0.09)
        place(o, drive(rumble(L, 170, r) * ad(L, L * 0.30, L * 0.65, 0.9), 2.6) * 0.75, 0)
        place(o, soul(L * 0.8, r, 220.0) * 0.35, L * 0.2)
    elif cid == "wl_roar":
        place(o, drive(beast(L, 84, r, 0.70, 0.95), 3.2), 0)
        place(o, band(noise(L, r), 500, 3400) * ad(L, L * 0.10, L * 0.7, 1.0) * 0.28, 0)
    elif cid == "wl_swing":
        place(o, whoosh(L, 140, 3400, r, peak=0.82, width=0.34, bw=1.7), 0); place(o, drive(rumble(L, 240, r) * ad(L, L * 0.8, L * 0.18, 1.0), 2.0) * 0.5, 0)
    elif cid == "wl_quake":   # the hand goes through the floor
        place(o, impact(L, r, 98.0, 1.5, 1.0), 0)
        place(o, impact(L * 0.7, r, 70.0, 1.0, 0.5) * 0.55, 0.055)
        place(o, drive(rumble(L, 130, r) * ad(L, 0.01, L * 0.8, 1.2), 2.8) * 0.45, 0.03)
    elif cid == "wl_inhale":
        place(o, whoosh(L, 300, 3800, r, peak=0.88, width=0.5, bw=1.1) * 0.8, 0)
        place(o, sine(glide(160, 520, L)) * ad(L, L * 0.85, L * 0.1, 1.0) * 0.14, 0)
    elif cid == "wl_breath":   # the river of fire
        e = np.minimum(1.0, np.minimum(tt(L) / 0.05, (L - tt(L)) / 0.28).clip(0, 1))
        place(o, drive(fire_roar(L, 80, 4600, 17.0, r) * e, 2.8), 0); place(o, impact(0.5, r, 105.0, 1.1, 0.0) * 0.9, 0)
        place(o, beast(L, 62, r, 0.9, 0.9) * 0.45 * e, 0)
        place(o, impact(0.6, r, 95.0, 1.2, 0.5) * 1.0, 0.24)   # it reaches him
    elif cid == "wl_shut":   # sucked shut, a dull clap
        place(o, whoosh(L * 0.7, 2600, 260, r, peak=0.75, width=0.45) * 0.6, 0)
        place(o, impact(L * 0.45, r, 88.0, 1.0, 0.0), L * 0.55)
    elif cid == "wl_groan":
        place(o, voice(L, 150, r, (420, 900, 2100), rough=0.6, drop=0.72, vib=5.0) * ad(L, 0.05, L * 0.8, 0.8), 0)
    elif cid == "wl_deathcry":   # a breath that breaks off
        place(o, voice(L * 0.65, 190, r, (480, 1100, 2300), rough=0.8, drop=0.55, vib=7.0) * ad(L * 0.65, 0.03, L * 0.55, 0.8), 0)
        place(o, whisper(L * 0.5, r) * 0.7, L * 0.45)
    elif cid == "wl_glass":
        place(o, impact(L * 0.5, r, 170.0, 0.6, 0.0) * 0.7, 0)
        place(o, shatter(L * 0.9, r, 1500.0, 8500.0, 26) * 0.9, 0)
        place(o, metal(L, 520, 0.12, r) * 0.35, 0)
        place(o, metal(L * 0.5, 610, 0.06, r) * 0.25, 0.2)
    elif cid == "wl_drag":   # the fire takes him, the whispers go down with him
        place(o, soul(L, r, 260.0), 0)
        place(o, rumble(L, 130, r) * ad(L, L * 0.3, L * 0.6, 1.0) * 0.6, 0)
        place(o, voice(L * 0.6, 120, r, (380, 820, 1900), rough=0.8, drop=0.5, vib=4.0) * ad(L * 0.6, 0.1, L * 0.45, 1.0) * 0.4, 0.15)
        place(o, crackle(L, 22, r, 1100, 2.0) * 0.4, 0)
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
    cues = json.loads((HERE / "warlock_cues.json").read_text(encoding="utf-8"))["cues"]
    done = 0
    for cue in cues:
        if only and cue["id"] not in only:
            continue
        r = np.random.default_rng(zlib.crc32(("warlock:" + cue["id"]).encode()))
        x = build(cue["id"], length_of(cue), r)
        if cue["id"] in LOUD: x = phone(x)
        write_wav(out / f"{cue['id']}.wav", finish(x, cue["id"], -9.5 if cue["id"] in LOUD else -16.0))
        done += 1
    print(f"synthesised {done} cue(s) into {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
