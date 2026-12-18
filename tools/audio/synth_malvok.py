#!/usr/bin/env python3
"""Placeholder sounds for Malvok, Vệ Binh Xương Rỉ, synthesised by code (numpy only): one wav per cue of tools/audio/malvok_cues.json.

  python3 tools/audio/synth_malvok.py <out folder> [cue id ...]     then  python3 tools/audio/wire_enemy_cues.py wire <out folder>

Built on the primitives of synth_cues.py (whooshes, booms, metal, crackle), plus a beast's voice (a rough sawtooth through vowel formants),
stick-slip creaks, metal scraping stone, rubble and wet tears. They are stand-ins: real recordings with the same cue ids replace them through
wire_enemy_cues.py. Deterministic (seeded by the cue id). Levels follow the game's SFX (peak about -1.5 dB, rms about -15 dB; the big blows -13).
"""
import json
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from synth_cues import (N, SR, ad, band, bell, boom, crackle, decay, finish, glide, hp, length_of, lp, metal, noise, place,  # noqa: E402
                        rumble, shatter, sine, sweep, tt, whoosh, write_wav)

LOUD = {"cleave_slam", "stomp_quake", "roar_howl", "death_groan"}   # mixed hotter than the rest


# ------------------------------------------------------------------ Malvok's own primitives
def voice(d, f0, r, vowel=(500, 1100, 2400), rough=0.35, drop=1.0, vib=5.0):
    """A beast's throat: a jittery sawtooth (subharmonic roughness) through three vowel formants, plus breath."""
    t = tt(d)
    jitter = np.cumsum(r.standard_normal(N(d))) / SR * 40
    f = f0 * np.geomspace(1.0, drop, N(d)) * (1 + 0.025 * np.sin(2 * np.pi * vib * t) + 0.02 * np.tanh(jitter))
    ph = np.cumsum(f) / SR
    saw = 2 * (ph % 1.0) - 1 + rough * (2 * ((ph * 0.5) % 1.0) - 1)   # the half-rate saw growls
    out = sum(band(saw, fc / 1.35, fc * 1.35) * g for fc, g in zip(vowel, (1.0, 0.55, 0.25)))
    out = np.tanh(out * 2.5) * 0.6 + 0.4 * band(noise(d, r), 300, 3000) * 0.5
    return out


def creak(d, r, fc=900.0, rate=(35, 90)):
    """Stick-slip clicks speeding up and slowing down: bone plates or leather straining."""
    out = np.zeros(N(d))
    t, i = 0.0, 0
    while t < d:
        click = band(noise(0.006, r), fc * 0.6, fc * 2.2) * np.exp(-np.arange(N(0.006)) / (SR * 0.0015))
        place(out, click * r.uniform(0.4, 1.0), t)
        t += 1.0 / (rate[0] + (rate[1] - rate[0]) * (0.5 + 0.5 * np.sin(i * 0.37)))
        i += 1
    return out


def scrape(d, r, lo=600.0, hi=5000.0, ring=1400.0):
    """Rusted metal dragged on stone: grainy band noise in bursts with a faint inharmonic ring."""
    t = tt(d)
    grain = np.clip(np.abs(lp(noise(d, r), 60)) * 6, 0, 1)
    body = band(noise(d, r), lo, hi) * (0.35 + 0.65 * grain)
    return body + metal(d, ring, d * 0.6, r, (1, 1.7, 2.9, 4.4), (0.4, 0.3, 0.2, 0.1)) * 0.25 * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t))


def rubble(d, r, count=18, lo=90.0, hi=900.0):
    """Stones landing: many short low knocks spread over the sound."""
    out = np.zeros(N(d))
    for _ in range(count):
        t0 = r.uniform(0.0, d * 0.75)
        k = min(0.09, d - t0)
        if k <= 0.005:
            continue
        knock = band(noise(k, r), lo * r.uniform(0.8, 1.6), hi * r.uniform(0.7, 1.4)) * np.exp(-tt(k) / r.uniform(0.008, 0.025))
        place(out, knock * r.uniform(0.2, 1.0) * (1 - t0 / d), t0)
    return out


def wet(d, r, fc=900.0):
    """A wet tear: low band noise chopped into fast bubbly pulses."""
    t = tt(d)
    chop = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (38 + 25 * np.sin(2 * np.pi * 7 * t)) * t))
    return band(noise(d, r), fc * 0.3, fc * 2.5) * (0.4 + 0.6 * chop)


def footfalls(d, r, steps, f0=95.0):
    out = np.zeros(N(d))
    for k, t0 in enumerate(steps):
        place(out, boom(0.12, f0 * 1.4, f0, 0.04, r, 0.9) * (0.6 + 0.4 * k / max(1, len(steps) - 1)), t0)
        place(out, band(noise(0.05, r), 300, 2500) * decay(0.05, 0.01) * 0.3, t0)
    return out


# ------------------------------------------------------------------ the cues
def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    w = lambda *a, **k: whoosh(L, *a, r, **k)
    if cid == "cleave_heft":
        place(o, voice(L, 62, r, (380, 900, 2200), drop=0.9) * ad(L, 0.15, 0.5, 0.9) * 0.8, 0); place(o, creak(L * 0.8, r, 700) * 0.5, 0.05)
        place(o, metal(0.4, 520, 0.2, r, (1, 1.8, 3.1, 4.6), (1, .6, .4, .2)) * 0.18, 0.55)
    elif cid == "cleave_wind":
        e = np.linspace(0, 1, N(L)) ** 2.4
        place(o, sweep(L, 120, 1400, r, bw=1.6) * e * 1.2, 0); place(o, lp(noise(L, r), 300) * e * 0.5, 0)
        o[int(L * SR * 0.94):] *= np.linspace(1, 0.2, len(o) - int(L * SR * 0.94))
    elif cid == "cleave_slam":
        place(o, boom(0.8, 75, 30, 0.3, r, 1.2) * 1.3, 0); place(o, band(noise(0.05, r), 400, 6000) * ad(0.05, 0.0005, 0.015) * 1.2, 0)
        place(o, rumble(L, 160, r) * ad(L, 0.01, 0.45) * 1.1, 0); place(o, rubble(L, r, 26, 120, 1400) * 0.9, 0.03)
        place(o, metal(0.7, 330, 0.35, r, (1, 2.3, 3.7, 5.9), (1, .7, .45, .25)) * 0.35, 0.0); place(o, shatter(0.4, r, 700, 2600, 6) * 0.3, 0.02)
    elif cid == "cleave_wrench":
        place(o, scrape(L, r, 500, 4500, 1100) * ad(L, 0.02, 0.2, 0.8) * 0.9, 0); place(o, rubble(L, r, 8, 200, 1500) * 0.6, 0.08)
    elif cid == "claw_snarl":
        place(o, voice(L, 150, r, (700, 1300, 2600), rough=0.6, drop=0.8, vib=11) * ad(L, 0.03, 0.15) * 0.8, 0)
    elif cid == "claw_rake":
        place(o, w(900, 4800, peak=0.35, width=0.18, bw=1.1) * 0.9, 0)
        for k in range(3):
            place(o, band(noise(0.07, r), 2200, 8000) * ad(0.07, 0.002, 0.02) * (0.9 - 0.15 * k), 0.09 + 0.025 * k)
    elif cid == "ripper_scrape":
        place(o, scrape(L, r, 700, 6000, 1700) * ad(L, 0.04, 0.25, 0.7) * 1.0, 0); place(o, crackle(L, 140, r, 2500, bright=1.2) * 0.5, 0)
    elif cid == "ripper_rip":
        place(o, w(500, 5200, peak=0.25, width=0.15, bw=1.2) * 1.0, 0)
        t = tt(L); place(o, band(noise(L, r), 1500, 6000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 70 * t))) * bell(L, 0.08, 0.04) * 0.8, 0)
        place(o, metal(0.25, 1500, 0.07, r, (1, 1.37, 2.2, 3.1), (1, .8, .5, .3)) * 0.35, 0.08)
    elif cid == "tail_swish":
        place(o, w(160, 1300, peak=0.55, width=0.25, bw=1.6) * 1.1, 0); place(o, lp(noise(L, r), 250) * bell(L, L * 0.55, L * 0.2) * 0.5, 0)
    elif cid == "tail_crack":
        place(o, band(noise(0.03, r), 1200, 9000) * ad(0.03, 0.0005, 0.006) * 1.4, 0); place(o, boom(0.18, 180, 80, 0.05, r, 0.7) * 0.7, 0.005)
        place(o, creak(0.12, r, 1600, (120, 200)) * 0.5, 0.01)
    elif cid == "dash_crouch":
        place(o, voice(L, 70, r, (420, 950, 2300), rough=0.5, drop=1.05) * ad(L, 0.2, 0.3, 0.9) * 0.5, 0); place(o, creak(L * 0.7, r, 800, (25, 60)) * 0.6, 0.1)
    elif cid == "dash_feint":
        place(o, boom(0.2, 110, 55, 0.07, r, 1.0) * 1.0, 0); place(o, rubble(0.25, r, 5, 150, 1200) * 0.5, 0.01)
        place(o, band(noise(0.18, r), 600, 3500) * ad(0.18, 0.01, 0.06) * 0.5, 0.05)
    elif cid == "dash_rush":
        place(o, footfalls(L, r, (0.0, 0.08, 0.15, 0.21)) * 0.9, 0); place(o, w(250, 2400, peak=0.6, width=0.25) * 0.9, 0)
    elif cid == "dash_thrust":
        place(o, w(900, 5500, peak=0.15, width=0.1, bw=1.0) * 0.9, 0); place(o, metal(0.25, 1250, 0.06, r, (1, 2.1, 3.4, 5.2), (1, .6, .4, .2)) * 0.5, 0.03)
        place(o, boom(0.2, 150, 70, 0.05, r, 0.8) * 0.6, 0.03)
    elif cid == "horn_snort":
        place(o, band(noise(L, r), 300, 2800) * ad(L, 0.01, 0.08) * 0.9, 0); place(o, voice(0.2, 85, r, (450, 1000, 2400), rough=0.7) * ad(0.2, 0.01, 0.07) * 0.4, 0.02)
    elif cid == "horn_gore":
        place(o, boom(0.3, 140, 55, 0.08, r, 1.0) * 1.0, 0); place(o, band(noise(0.06, r), 600, 4000) * ad(0.06, 0.001, 0.02) * 0.9, 0)
        place(o, creak(0.15, r, 1200, (150, 260)) * 0.6, 0.01)
    elif cid == "stomp_quake":
        place(o, boom(0.9, 62, 26, 0.35, r, 1.3) * 1.4, 0); place(o, rumble(L, 120, r) * ad(L, 0.02, 0.5) * 1.3, 0)
        place(o, rubble(L, r, 30, 90, 1100) * 0.8, 0.04); place(o, band(noise(0.04, r), 300, 4000) * ad(0.04, 0.0005, 0.012) * 1.0, 0)
    elif cid == "roar_howl":
        env = ad(L, 0.12, 0.9, 0.7) * (0.75 + 0.25 * np.sin(2 * np.pi * 3.2 * tt(L)))
        place(o, voice(L, 58, r, (480, 1050, 2500), rough=0.55, drop=0.82, vib=4.5) * env * 1.0, 0)
        place(o, voice(L, 116, r, (650, 1350, 2900), rough=0.3, drop=0.8, vib=5.2) * env * 0.35, 0.02); place(o, rumble(L, 100, r) * env * 0.6, 0)
    elif cid == "roar_wave":
        place(o, sweep(L, 1800, 180, r, bw=1.5) * ad(L, 0.05, 0.25, 0.9) * 1.0, 0); place(o, rumble(L, 140, r) * ad(L, 0.05, 0.3) * 0.8, 0)
    elif cid == "hurt_grunt":
        place(o, voice(L, 96, r, (520, 1150, 2500), rough=0.6, drop=0.75, vib=9) * ad(L, 0.01, 0.12, 1.2) * 0.9, 0)
    elif cid == "death_groan":
        place(o, voice(L, 74, r, (430, 980, 2300), rough=0.65, drop=0.55, vib=3.5) * ad(L, 0.06, 0.8, 0.8) * 0.9, 0)
        place(o, band(noise(L, r), 400, 3000) * ad(L, 0.6, 0.4, 0.9) * 0.25, 0.2); place(o, creak(0.5, r, 650) * 0.4, 0.15)
    elif cid == "death_knee":
        place(o, boom(0.45, 95, 38, 0.15, r, 1.1) * 1.1, 0); place(o, rubble(0.4, r, 10, 150, 1200) * 0.6, 0.02)
        place(o, metal(0.5, 410, 0.25, r, (1, 2.3, 3.7, 5.9), (1, .7, .45, .25)) * 0.4, 0.04); place(o, creak(0.15, r, 900, (60, 110)) * 0.5, 0.0)
    elif cid == "death_ash":
        place(o, hp(noise(L, r), 2500) * ad(L, 0.15, 0.6, 0.9) * 0.4, 0); place(o, crackle(L, 160, r, 1800, power=1.5) * 1.0, 0)
        place(o, rubble(L, r, 14, 400, 2500) * 0.3, 0.1); place(o, sweep(L, 2400, 500, r) * ad(L, 0.2, 0.6, 0.9) * 0.3, 0)
    elif cid == "stagger_groan":
        place(o, voice(L, 82, r, (470, 1000, 2400), rough=0.7, drop=0.7, vib=7) * ad(L, 0.03, 0.35, 0.9) * 0.8, 0)
        for t0 in (0.02, 0.09, 0.17, 0.3): place(o, metal(0.15, float(r.uniform(700, 1500)), 0.04, r) * 0.25, t0)
    elif cid == "rust_bleed":
        place(o, band(noise(L, r), 1800, 7000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 55 * tt(L)))) * ad(L, 0.005, 0.07) * 0.7, 0)
        place(o, wet(L, r, 800) * ad(L, 0.01, 0.12) * 0.9, 0.02)
        for t0 in (0.16, 0.24): place(o, sine(glide(900, 1500, 0.04)) * decay(0.04, 0.012) * 0.25, t0)
    elif cid == "rust_burst":
        place(o, wet(L, r, 700) * ad(L, 0.004, 0.18) * 1.1, 0); place(o, boom(0.35, 120, 50, 0.1, r, 1.0) * 0.8, 0)
        place(o, scrape(0.35, r, 800, 5000, 900) * ad(0.35, 0.01, 0.12) * 0.6, 0.03); place(o, rubble(L, r, 16, 600, 4000) * 0.5, 0.04)
        place(o, metal(0.4, 780, 0.12, r, (1, 1.41, 2.13, 3.3), (1, .8, .5, .3)) * 0.3, 0.02)
    elif cid == "rust_heal_choke":
        for k, f in enumerate((523, 622)):   # the heal's chime, detuned to a sour minor, muffled and cut short
            place(o, lp(metal(0.35, f, 0.09, r, (1, 2, 3.01, 4.2), (1, .4, .2, .1)), 1400) * 0.6, 0.03 * k)
        place(o, lp(noise(L, r), 500) * ad(L, 0.02, 0.1) * 0.3, 0.05)
    elif cid == "carapace_ignite":
        place(o, creak(L * 0.6, r, 750, (30, 80)) * 0.7, 0); place(o, sweep(L, 200, 2600, r) * ad(L, 0.12, 0.25, 0.9) * 0.8, 0.05)
        place(o, crackle(L, 130, r) * 0.7, 0.1); place(o, boom(0.25, 90, 50, 0.08, r, 0.8) * 0.4, 0.1)
    elif cid == "carapace_glance":
        place(o, scrape(L, r, 1500, 7500, 2600) * ad(L, 0.004, 0.1) * 0.8, 0)
        for t0 in (0.0, 0.03, 0.07): place(o, metal(0.15, float(r.uniform(2800, 4800)), 0.03, r) * 0.45, t0)
        place(o, crackle(L, 200, r, 3000, bright=1.4) * 0.8, 0.01)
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
    cues = json.loads((HERE / "malvok_cues.json").read_text(encoding="utf-8"))["cues"]
    done = 0
    for cue in cues:
        if only and cue["id"] not in only:
            continue
        r = np.random.default_rng(zlib.crc32(("malvok:" + cue["id"]).encode()))
        x = build(cue["id"], length_of(cue), r)
        write_wav(out / f"{cue['id']}.wav", finish(x, cue["id"], -13.0 if cue["id"] in LOUD else -15.0))
        done += 1
    print(f"synthesised {done} cue(s) into {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
