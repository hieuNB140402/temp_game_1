#!/usr/bin/env python3
"""Placeholder sounds for Veyrath, Sứ Giả Hắc Dực, synthesised by code (numpy only): one wav per cue of tools/audio/veyrath_cues.json.

  python3 tools/audio/synth_veyrath.py <out folder> [cue id ...]
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/veyrath_cues.json

Built on synth_cues.py and synth_malvok.py (voice, creak, scrape). A scythe sings thinner and higher than Malvok's cleaver; the Tử Khí mark
is a cold whisper and a low bell. Stand-ins until real recordings with the same cue ids replace them. Deterministic (seeded by the cue id).
"""
import json
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from synth_cues import (N, SR, ad, band, boom, chime, crackle, finish, length_of, metal, noise, place, rumble, shatter, sine,  # noqa: E402
                        sweep, tt, whisper, whoosh, write_wav)
from synth_malvok import creak, rubble, scrape, voice, wet  # noqa: E402

LOUD = {"death_wail", "rend_slam", "nightfall_sky", "nightfall_roar"}


def hum(d, f, r, vib=4.0):
    """The blade's violet ring: a detuned pair of sines with a slow wobble."""
    t = tt(d)
    return (np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * vib * t)) + 0.6 * np.sin(2 * np.pi * f * 1.503 * t)) * 0.5


def flap(r, size=1.0):
    """One beat of a great membrane wing (Vũ Dực Hắc Phong): a low push of air with a leathery snap on top."""
    d = 0.22 * size
    o = band(noise(d, r), 60, 900) * ad(d, 0.012, d * 0.45) * 0.9 + sine(62 / size, d) * ad(d, 0.004, d * 0.35) * 0.6
    place(o, band(noise(0.03, r), 900, 4000) * ad(0.03, 0.001, 0.012) * 0.35, 0.0)
    return o


def swirl(d, r, f0, f1, rate=(5.0, 11.0)):
    """Wind turning in a vortex: a band sweep whose loudness and centre wobble faster and faster."""
    t = tt(d)
    ph = 2 * np.pi * np.cumsum(np.linspace(rate[0], rate[1], N(d))) / SR
    return sweep(d, f0, f1, r, bw=1.1) * (0.55 + 0.45 * np.sin(ph)) + whisper(d, r) * 0.25 * (0.5 + 0.5 * np.cos(ph * 0.5))
def links(d, r, rate=28.0, f=2600.0):
    """A chain's links rattling: short metal ticks at `rate` per second, a little random."""
    o = np.zeros(N(d))
    t = 0.0
    while t < d - 0.03:
        place(o, metal(0.05, f * (0.85 + 0.3 * r.random()), 0.012, r, (1, 1.9, 3.1), (1, .5, .3)) * (0.5 + 0.5 * r.random()), t)
        t += (0.6 + 0.8 * r.random()) / rate
    return o


def souleye(o, cid: str, L: float, r) -> None:
    """Nhãn Hồn Phệ Mệnh: the eyes charge and fire violet beams; the gem flares; the soul chain flies, binds, bursts, breaks; the soul is drained."""
    if cid == "souleye_charge":
        place(o, voice(L, 70, r, (380, 900, 2200), rough=0.7, drop=1.2, vib=9) * ad(L, 0.15, 0.3, 0.8) * 0.6, 0)
        e = np.linspace(0, 1, N(L)) ** 2
        place(o, hum(L, 440, r, 11) * e * 0.35, 0); place(o, whisper(L, r) * ad(L, 0.2, 0.3) * 0.3, 0)
    elif cid == "souleye_beam":
        t = tt(L)
        buzz = np.sign(np.sin(2 * np.pi * 180 * t)) * 0.3 + band(noise(L, r), 1500, 7000) * 0.6
        place(o, buzz * ad(L, 0.004, 0.18, 1.2) * 0.8, 0); place(o, sweep(0.2, 5000, 900, r, bw=1.2) * ad(0.2, 0.002, 0.08) * 0.7, 0)
        place(o, hum(L, 880, r, 14) * ad(L, 0.01, 0.25) * 0.3, 0.02)
    elif cid == "souleye_gem":
        place(o, chime(L, 1320, 0.25, r) * 0.45, 0); place(o, sine(55, L) * ad(L, 0.02, 0.2, 1.2) * 0.6, 0)
        place(o, hum(L, 660, r, 6) * ad(L, 0.1, 0.25) * 0.25, 0)
    elif cid == "souleye_chain_throw":
        place(o, whoosh(L, 500, 4000, r, peak=0.4, width=0.3) * 0.7, 0); place(o, links(L, r, 34) * 0.6, 0.02)
    elif cid == "souleye_burst":
        place(o, links(0.18, r, 45, 2200) * 0.7, 0); place(o, metal(0.12, 1800, 0.03, r) * 0.6, 0.07)
        place(o, boom(L - 0.08, 120, 45, 0.25, r, thump=0.7) * 1.0, 0.08); place(o, shatter(0.5, r) * 0.5, 0.1)
        place(o, hum(0.5, 330, r, 8) * ad(0.5, 0.01, 0.3) * 0.3, 0.1)
    elif cid == "souleye_bind":
        place(o, links(L * 0.7, r, 22, 2000) * 0.7, 0); place(o, whisper(L, r) * ad(L, 0.05, 0.3) * 0.5, 0.05)
        place(o, metal(0.3, 900, 0.1, r) * 0.3, 0.12)
    elif cid == "souleye_break":
        place(o, links(0.3, r, 18, 1700) * 0.7, 0); place(o, shatter(L - 0.1, r, 1200, 5000, 10) * 0.6, 0.08)
        place(o, rumble(0.3, 220, r) * ad(0.3, 0.005, 0.12) * 0.4, 0.05)
    elif cid == "souleye_drain":
        e = np.linspace(0, 1, N(L)) ** 1.5
        place(o, whisper(L, r) * e * 0.7, 0); place(o, sweep(L, 300, 2400, r, bw=1.6) * e * 0.5, 0)
        place(o, hum(L, 520, r, 7) * ad(L, 0.25, 0.2, 0.6) * 0.3, 0)
    elif cid in ("souleye_heal_block", "souleye_weaken"):
        f = 520 if cid == "souleye_heal_block" else 330
        place(o, chime(L, f, 0.3, r) * 0.4, 0); place(o, sine(f / 4, L) * ad(L, 0.03, 0.25, 1.2) * 0.5, 0)
        place(o, whisper(L, r) * ad(L, 0.05, 0.25) * 0.35, 0.03)


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "scythe_draw":
        place(o, whoosh(L, 180, 1100, r, peak=0.6, width=0.35) * 0.8, 0); place(o, hum(L, 330, r) * ad(L, 0.2, 0.25, 0.8) * 0.25, 0)
        place(o, creak(L * 0.6, r, 800) * 0.4, 0.05); place(o, metal(0.5, 1900, 0.25, r, (1, 2.4, 3.9), (1, .5, .25)) * 0.15, 0.25)
    elif cid == "scythe_cut":
        place(o, whoosh(L, 700, 6200, r, peak=0.7, width=0.18, bw=1.2) * 1.0, 0)
        place(o, metal(0.25, 3100, 0.08, r, (1, 1.6, 2.7, 4.1), (1, .6, .4, .2)) * 0.35, L * 0.66)
    elif cid == "scythe_bite":
        place(o, band(noise(0.04, r), 300, 5000) * ad(0.04, 0.0005, 0.012) * 0.9, 0)
        place(o, scrape(L * 0.8, r, 800, 6000, 1900) * ad(L * 0.8, 0.005, 0.12, 0.8) * 0.6, 0.01); place(o, rumble(L, 180, r) * ad(L, 0.005, 0.15) * 0.5, 0)
    elif cid == "scythe_hook":
        place(o, scrape(0.2, r, 700, 5500, 1700) * ad(0.2, 0.01, 0.1, 0.8) * 0.6, 0)
        e = np.linspace(0, 1, N(L - 0.12)) ** 1.6
        place(o, sweep(L - 0.12, 350, 6500, r, bw=1.3) * e * 1.1, 0.1)
        place(o, metal(0.25, 3500, 0.08, r, (1, 1.6, 2.7, 4.1), (1, .6, .4, .2)) * 0.3, L * 0.5)
    elif cid == "miasma_mark":
        place(o, whisper(L, r) * ad(L, 0.06, 0.25, 0.9) * 0.7, 0); place(o, chime(L, 660, 0.3, r) * 0.25, 0.02)
        place(o, sine(98, L) * ad(L, 0.1, 0.3, 1.2) * 0.4, 0)
    elif cid == "stagger_groan":
        place(o, voice(L, 88, r, (420, 950, 2300), rough=0.5, drop=0.75, vib=6) * ad(L, 0.04, 0.4, 0.9) * 0.9, 0)
        place(o, whoosh(0.5, 900, 200, r, peak=0.3, width=0.3) * 0.4, 0.15)
    elif cid == "death_wail":
        place(o, voice(L, 170, r, (650, 1250, 2700), rough=0.55, drop=0.45, vib=7) * ad(L, 0.03, 0.7, 0.8) * 0.9, 0)
        place(o, whisper(L, r) * ad(L, 0.3, 0.6, 0.8) * 0.4, 0.2); place(o, hum(L, 220, r, 6) * ad(L, 0.1, 0.5) * 0.15, 0)
    elif cid == "death_ash":
        place(o, crackle(L, 90, r, 1800, bright=1.1) * ad(L, 0.1, 0.5, 0.8) * 0.6, 0); place(o, whisper(L, r) * ad(L, 0.2, 0.4, 0.8) * 0.5, 0)
        place(o, sweep(L, 3000, 400, r, bw=1.5) * ad(L, 0.15, 0.5) * 0.4, 0)
    elif cid == "rend_coil":   # Tử Trảo & Vĩ Gai (skill 2)
        place(o, creak(L * 0.8, r, 700, (25, 70)) * 0.5, 0.02); place(o, voice(L, 70, r, (380, 820, 2100), rough=0.6, drop=0.9) * ad(L, 0.08, 0.3, 1.2) * 0.45, 0)
    elif cid == "rend_claw":
        place(o, whoosh(L, 900, 7000, r, peak=0.3, width=0.16, bw=1.2) * 0.9, 0)
        place(o, wet(0.2, r, 1100) * ad(0.2, 0.002, 0.08) * 0.8, 0.1); place(o, band(noise(0.03, r), 2000, 9000) * ad(0.03, 0.0005, 0.01) * 0.6, 0.1)
    elif cid == "rend_spin":
        place(o, whoosh(L, 200, 2600, r, peak=0.36, width=0.3) * 0.8, 0)
        place(o, band(noise(0.025, r), 1500, 9000) * ad(0.025, 0.0003, 0.008) * 1.2, 0.18); place(o, wet(0.12, r, 700) * ad(0.12, 0.002, 0.05) * 0.4, 0.19)
    elif cid == "rend_rise":
        place(o, creak(L, r, 1300, (40, 110)) * 0.5, 0); place(o, hum(L, 520, r, 9) * ad(L, 0.15, 0.25, 0.8) * 0.2, 0.05)
        place(o, metal(0.4, 2400, 0.18, r, (1, 2.3, 3.7), (1, .5, .25)) * 0.18, 0.25)
    elif cid == "rend_slam":
        place(o, whoosh(0.1, 300, 2400, r, peak=0.7, width=0.3) * 0.7, 0)
        place(o, boom(L - 0.06, 110, 38, 0.22, r, 0.9) * 1.0, 0.06); place(o, rubble(L - 0.1, r, 22, 80, 1200) * 0.7, 0.08)
        place(o, band(noise(0.05, r), 200, 4000) * ad(0.05, 0.0005, 0.02) * 0.9, 0.06)
    elif cid == "rend_bleed":
        place(o, wet(L, r, 800) * ad(L, 0.003, 0.12) * 0.8, 0); place(o, band(noise(0.06, r), 1500, 6000) * ad(0.06, 0.001, 0.03) * 0.3, 0)
    elif cid == "rend_daze":
        t = tt(L)
        place(o, sine(1900, L) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * t)) * ad(L, 0.02, 0.35, 0.8) * 0.18, 0)
        for k, t0 in enumerate((0.0, 0.12, 0.24)): place(o, chime(0.3, 1320 * (1.0, 1.19, 0.94)[k], 0.12, r) * 0.25, t0)
    elif cid == "rend_burst":
        place(o, boom(0.25, 90, 45, 0.08, r, 0.6) * 0.8, 0); place(o, wet(L - 0.05, r, 900) * ad(L - 0.05, 0.003, 0.18) * 0.9, 0.05)
    elif cid == "rend_armor":
        place(o, shatter(L, r, 1500, 6500, 12) * 0.6, 0.01); place(o, metal(L, 820, 0.12, r, (1, 1.5, 2.6, 3.9), (1, .6, .4, .2)) * 0.5, 0)
        place(o, band(noise(0.03, r), 1000, 8000) * ad(0.03, 0.0005, 0.01) * 0.8, 0)
    elif cid == "gale_spread":
        place(o, whoosh(L, 120, 700, r, peak=0.55, width=0.4) * 0.7, 0); place(o, flap(r, 0.8) * 0.8, 0.04); place(o, flap(r, 0.9), 0.3)
        place(o, rumble(L, 260, r) * ad(L, 0.2, 0.3, 0.8) * 0.4, 0)
    elif cid == "gale_gust":
        place(o, flap(r, 1.4) * 1.1, 0.03)
        place(o, whoosh(L - 0.05, 1100, 140, r, peak=0.16, width=0.3, bw=1.6) * 1.2, 0.05); place(o, rumble(L, 320, r) * ad(L, 0.05, 0.25) * 0.6, 0.08)
    elif cid == "gale_vortex":
        e = np.concatenate([np.linspace(0.15, 1, N(0.32)) ** 1.5, np.linspace(1, 0, N(L - 0.32)) ** 1.2])
        place(o, swirl(L, r, 280, 2600) * e[:N(L)] * 1.0, 0); place(o, flap(r, 1.1) * 0.6, 0.26)
        place(o, crackle(L - 0.2, 70, r, 1600, bright=1.2) * ad(L - 0.2, 0.08, 0.3, 0.8) * 0.35, 0.2)
    elif cid == "gale_takeoff":
        place(o, flap(r, 1.0), 0); place(o, flap(r, 0.9) * 0.8, 0.17); place(o, whoosh(L, 200, 1300, r, peak=0.4, width=0.3) * 0.5, 0)
    elif cid == "gale_dive":
        e = np.linspace(0.2, 1, N(L)) ** 2
        place(o, sweep(L, 2600, 600, r, bw=0.8) * e * 0.8, 0)
        place(o, whoosh(0.2, 800, 6000, r, peak=0.6, width=0.2, bw=1.2) * 1.0, 0.18)
        place(o, metal(0.2, 3300, 0.06, r, (1, 1.6, 2.7, 4.1), (1, .6, .4, .2)) * 0.3, 0.3)
    elif cid == "gale_impact":
        place(o, boom(L, 140, 45, 0.12, r, thump=0.7) * 0.9, 0); place(o, band(noise(0.04, r), 300, 5000) * ad(0.04, 0.0005, 0.012) * 0.8, 0)
        place(o, scrape(0.3, r, 800, 6000, 1900) * ad(0.3, 0.005, 0.1, 0.8) * 0.45, 0.01)
    elif cid == "gale_blind":
        place(o, band(noise(L, r), 2500, 9000) * ad(L, 0.01, 0.25, 0.8) * 0.5, 0); place(o, whisper(L, r) * ad(L, 0.05, 0.3) * 0.5, 0.02)
        place(o, sine(110, L) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * tt(L))) * ad(L, 0.03, 0.3, 1.2) * 0.45, 0)
    elif cid == "gale_torn":
        place(o, shatter(L, r, 1500, 6500, 16) * 0.8, 0); place(o, whoosh(L - 0.05, 2200, 300, r, peak=0.25, width=0.3) * 0.5, 0.05)
        place(o, chime(L, 520, 0.2, r) * 0.2, 0)
    elif cid.startswith("souleye_"):
        souleye(o, cid, L, r)
    elif cid.startswith("frenzy_"):
        o = frenzy(cid, L, r, o)
    elif cid.startswith("grave_"):
        grave(o, cid, L, r)
    elif cid.startswith("nightfall_"):
        nightfall(o, cid, L, r)
    else:
        raise SystemExit(f"no synth recipe for cue '{cid}'")
    return o


def frenzy(cid: str, L: float, r, o: np.ndarray) -> np.ndarray:
    """Loạn Trảm Oan Hồn: a fast scythe flurry, a leaping cleave, the soul bone shield."""
    if cid == "frenzy_twirl":   # the blade whirls once: a pulsing whoosh (one swell per half turn) over a thin metal shriek
        t = tt(L)
        place(o, whoosh(L, 400, 3200, r, peak=0.5, width=0.45) * (0.6 + 0.4 * np.sin(2 * np.pi * 7.0 * t)) * 0.9, 0)
        place(o, sweep(L, 2600, 4200, r, bw=0.25) * ad(L, 0.05, 0.25, 0.8) * 0.3, 0); place(o, hum(L, 520, r, 9) * ad(L, 0.05, 0.3) * 0.2, 0)
    elif cid == "frenzy_thrust":
        place(o, whoosh(L, 900, 7000, r, peak=0.8, width=0.15, bw=1.0) * 0.9, 0)
        place(o, metal(0.16, 3600, 0.05, r, (1, 1.7, 2.9, 4.4), (1, .6, .4, .2)) * 0.4, L * 0.72)
    elif cid == "frenzy_hook":
        place(o, whoosh(L, 600, 5200, r, peak=0.55, width=0.2, bw=1.2) * 0.9, 0)
        place(o, scrape(0.1, r, 900, 6000, 2100) * ad(0.1, 0.002, 0.05) * 0.5, L * 0.6)
    elif cid == "frenzy_spin":
        place(o, whoosh(L, 300, 4800, r, peak=0.65, width=0.3, bw=1.3) * 1.0, 0); place(o, hum(L, 392, r, 6) * ad(L, 0.1, 0.2) * 0.25, 0)
        place(o, metal(0.2, 2900, 0.07, r, (1, 1.6, 2.7, 4.1), (1, .6, .4, .2)) * 0.3, L * 0.62)
    elif cid == "frenzy_hip":
        place(o, whoosh(L, 250, 3800, r, peak=0.6, width=0.22, bw=1.4) * 1.0, 0)
        place(o, band(noise(0.06, r), 1200, 7000) * ad(0.06, 0.001, 0.03) * 0.5, L * 0.62)
    elif cid == "frenzy_leap":
        place(o, whoosh(0.22, 160, 700, r, peak=0.4, width=0.4) * 0.8, 0); place(o, rumble(0.25, 140, r) * ad(0.25, 0.005, 0.1) * 0.6, 0)
        place(o, whoosh(L - 0.1, 300, 2400, r, peak=0.7, width=0.35) * 0.6, 0.1)
    elif cid == "frenzy_cleave":
        e = np.linspace(0, 1, N(0.12)) ** 1.5
        place(o, sweep(0.12, 600, 5000, r, bw=1.3) * e * 1.0, 0)
        place(o, boom(L - 0.1, 120, 40, 0.22, r, thump=0.8) * 1.0, 0.1); place(o, crackle(L - 0.12, 120, r, 900, bright=1.2) * ad(L - 0.12, 0.002, 0.25) * 0.6, 0.11)
        place(o, rumble(L - 0.1, 160, r) * ad(L - 0.1, 0.005, 0.3) * 0.7, 0.1)
    elif cid == "frenzy_shield":
        place(o, crackle(0.25, 60, r, 1500, bright=1.3) * ad(0.25, 0.002, 0.12) * 0.6, 0)
        place(o, chime(L - 0.1, 880, 0.35, r) * 0.35, 0.1); place(o, chime(L - 0.15, 1320, 0.25, r) * 0.2, 0.16)
        place(o, whisper(L, r) * ad(L, 0.1, 0.3) * 0.3, 0)
    elif cid == "frenzy_absorb":
        place(o, band(noise(0.03, r), 400, 6000) * ad(0.03, 0.0005, 0.012) * 0.8, 0); place(o, chime(L, 1100, 0.12, r) * 0.4, 0)
    elif cid == "frenzy_break":
        place(o, shatter(L, r, 1400, 6500, 18) * 0.9, 0); place(o, crackle(L, 90, r, 1200) * ad(L, 0.01, 0.3) * 0.4, 0.05)
    elif cid == "frenzy_rend":
        place(o, scrape(L, r, 700, 6500, 1800) * ad(L, 0.003, 0.15, 0.8) * 0.7, 0)
        place(o, metal(0.25, 2200, 0.08, r, (1, 1.5, 2.3, 3.6), (1, .7, .4, .2)) * 0.3, 0.02)
    return o
def grave(o: np.ndarray, cid: str, L: float, r) -> None:
    """Mưa Khí Mộ Địa (skill 6): wings and mist, the ground cracking, bone spikes, the phantom scythe."""
    if cid == "grave_rise":
        place(o, whoosh(L, 120, 700, r, peak=0.3, width=0.25, bw=1.6) * 1.0, 0); place(o, rumble(L, 140, r) * ad(L, 0.04, 0.3) * 0.5, 0)
        place(o, hum(L, 300, r) * ad(L, 0.25, 0.25, 0.8) * 0.22, 0.12)
    elif cid == "grave_mist":
        place(o, whoosh(0.3, 600, 4800, r, peak=0.6, width=0.2, bw=1.2) * 0.7, 0)
        e = np.clip(np.linspace(0, 1.6, N(L - 0.1)), 0, 1) ** 1.5 * ad(L - 0.1, 0.01, 0.35, 0.6)
        place(o, band(noise(L - 0.1, r), 300, 3800) * e * 0.9, 0.08); place(o, rumble(L, 120, r) * ad(L, 0.2, 0.3) * 0.6, 0.1)
        place(o, whisper(L, r) * ad(L, 0.15, 0.3) * 0.35, 0.1)
    elif cid == "grave_tell":
        e = np.linspace(0, 1, N(L)) ** 1.8
        place(o, rumble(L, 110, r) * e * 0.9, 0); place(o, crackle(L, 70, r, 900, bright=0.9) * e * 0.5, 0)
        place(o, sine(55, L) * e * 0.3, 0)
    elif cid in ("grave_spike", "grave_spikes_big"):
        big = cid == "grave_spikes_big"
        place(o, boom(L, 120, 45, 0.18, r, thump=0.8) * (0.9 if big else 0.75), 0)
        place(o, band(noise(0.05, r), 400, 7000) * ad(0.05, 0.0005, 0.015) * 1.0, 0)
        place(o, rubble(L, r, 26 if big else 16, 120, 1400) * 0.7, 0.02); place(o, shatter(L * 0.7, r, 1500, 5200, 10 if big else 6) * 0.35, 0.01)
        place(o, hum(L, 200, r) * ad(L, 0.01, 0.2) * 0.2, 0)
    elif cid == "grave_buffs":
        for k, f in enumerate((1320, 1100, 880)):
            place(o, metal(0.18, f, 0.05, r, (1, 2.7, 5.1), (1, .4, .2)) * 0.5, 0.06 + k * 0.11)
        place(o, chime(L, 392, 0.35, r) * 0.25, 0.3); place(o, sweep(L, 2600, 500, r, bw=1.3) * ad(L, 0.1, 0.3) * 0.35, 0)
    elif cid == "grave_land":
        place(o, boom(L, 90, 40, 0.1, r, thump=0.9) * 0.8, 0); place(o, creak(L * 0.6, r, 700) * 0.3, 0.02)
        place(o, whoosh(L, 900, 250, r, peak=0.2, width=0.3) * 0.4, 0)
    elif cid == "grave_sweep":
        place(o, whoosh(L, 300, 5200, r, peak=0.32, width=0.22, bw=1.3) * 1.0, 0); place(o, hum(L, 440, r, 7) * ad(L, 0.08, 0.2) * 0.3, 0.05)
        place(o, metal(0.25, 2900, 0.08, r, (1, 1.6, 2.7, 4.1), (1, .6, .4, .2)) * 0.3, L * 0.3); place(o, whisper(L, r) * ad(L, 0.1, 0.2) * 0.3, 0.1)
def nightfall(o, cid: str, L: float, r) -> None:
    """Đêm Tàn Cánh Rách, his ultimate: a roar and a torn wing, a heartbeat, the gem's burst, the cuts, the wing spikes, the sky split."""
    if cid == "nightfall_roar":
        place(o, voice(L, 74, r, (380, 900, 2100), rough=0.7, drop=0.8, vib=5) * ad(L, 0.12, 0.6, 0.7) * 1.0, 0)
        place(o, crackle(0.5, 160, r, 900, bright=1.4) * ad(0.5, 0.01, 0.2) * 0.7, 0.18)   # the wing's membrane tears
        place(o, whoosh(0.6, 120, 900, r, peak=0.35, width=0.3) * 0.6, 0.2); place(o, rumble(L, 120, r) * ad(L, 0.1, 0.5) * 0.6, 0)
    elif cid == "nightfall_heart":
        for t0 in (0.0, 0.26):
            place(o, boom(0.3, 70, 42, 0.09, r, thump=0.9) * 1.0, t0); place(o, boom(0.2, 95, 60, 0.05, r, thump=0.4) * 0.5, t0 + 0.09)
    elif cid == "nightfall_gem":
        place(o, shatter(L * 0.6, r, 2200, 8000, 18) * 0.9, 0.18); place(o, boom(L, 110, 38, 0.25, r, thump=0.8) * 1.0, 0.2)
        place(o, sweep(0.22, 400, 3000, r, bw=1.2) * np.linspace(0, 1, N(0.22)) ** 2 * 0.6, 0.0)
        place(o, hum(L * 0.7, 440, r, 7) * ad(L * 0.7, 0.02, 0.35) * 0.25, 0.2)
    elif cid == "nightfall_glide":
        place(o, whoosh(L, 200, 1400, r, peak=0.55, width=0.3) * 0.8, 0); place(o, whisper(L, r) * ad(L, 0.05, 0.15) * 0.5, 0)
    elif cid == "nightfall_cut":
        place(o, whoosh(L, 800, 6800, r, peak=0.68, width=0.16, bw=1.2) * 1.0, 0)
        place(o, metal(0.22, 3300, 0.07, r, (1, 1.6, 2.7, 4.1), (1, .6, .4, .2)) * 0.35, L * 0.66)
    elif cid == "nightfall_xcut":
        e = np.linspace(0, 1, N(0.2)) ** 1.5
        place(o, sweep(0.2, 400, 7000, r, bw=1.3) * e * 1.1, 0); place(o, metal(0.25, 3600, 0.08, r, (1, 1.6, 2.7, 4.1), (1, .6, .4, .2)) * 0.35, 0.19)
        place(o, chime(L - 0.18, 1320, 0.18, r) * 0.3, 0.19); place(o, chime(L - 0.2, 1760, 0.14, r) * 0.2, 0.21)
    elif cid == "nightfall_wings":
        for t0 in (0.12, 0.31, 0.49):
            place(o, band(noise(0.16, r), 90, 900) * ad(0.16, 0.02, 0.08) * 0.9, t0); place(o, boom(0.18, 85, 50, 0.06, r, thump=0.5) * 0.5, t0 + 0.02)
        for k in range(9):
            place(o, whoosh(0.18, 1800, 5200, r, peak=0.6, width=0.2, bw=1.0) * 0.35, 0.2 + k * 0.045)
    elif cid == "nightfall_hook":
        place(o, whoosh(0.3, 250, 1600, r, peak=0.6, width=0.3) * 0.7, 0)
        place(o, scrape(0.14, r, 700, 5500, 1700) * ad(0.14, 0.005, 0.08, 0.8) * 0.5, 0.18)
        e = np.linspace(0, 1, N(0.16)) ** 1.6
        place(o, sweep(0.16, 350, 6500, r, bw=1.3) * e * 1.1, 0.16); place(o, metal(0.25, 2900, 0.08, r, (1, 1.6, 2.7, 4.1), (1, .6, .4, .2)) * 0.3, 0.31)
    elif cid == "nightfall_rise":
        e = np.linspace(0, 1, N(L)) ** 2
        place(o, sweep(L, 200, 2400, r, bw=1.6) * e * 0.8, 0); place(o, hum(L, 220, r, 9) * e * 0.3, 0)
    elif cid == "nightfall_sky":
        place(o, crackle(0.25, 400, r, 2500, bright=2.0) * ad(0.25, 0.002, 0.08) * 1.0, 0.0)   # the crack of the sky
        place(o, boom(L, 90, 28, 0.45, r, thump=1.0) * 1.1, 0.05); place(o, rumble(L, 140, r) * ad(L, 0.02, 0.6, 0.8) * 0.9, 0.05)
        place(o, scrape(0.3, r, 500, 4500, 1200) * ad(0.3, 0.005, 0.12) * 0.5, 0.1); place(o, shatter(0.5, r, 1200, 5000, 10) * 0.4, 0.06)
    elif cid == "nightfall_drain":
        e = np.linspace(1, 0, N(L)) ** 1.2
        place(o, sweep(L, 2600, 500, r, bw=1.4) * e * 0.6, 0); place(o, whisper(L, r) * ad(L, 0.05, 0.2) * 0.5, 0)
    elif cid == "nightfall_fear":
        place(o, voice(L, 140, r, (600, 1300, 2600), rough=0.2, drop=0.7, vib=3) * ad(L, 0.08, 0.4, 0.9) * 0.5, 0)
        place(o, chime(L, 233, 0.4, r) * 0.35, 0); place(o, chime(L, 247, 0.4, r) * 0.25, 0.01)


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[2:])
    cues = json.loads((HERE / "veyrath_cues.json").read_text(encoding="utf-8"))["cues"]
    done = 0
    for cue in cues:
        if only and cue["id"] not in only:
            continue
        r = np.random.default_rng(zlib.crc32(("veyrath:" + cue["id"]).encode()))
        x = build(cue["id"], length_of(cue), r)
        write_wav(out / f"{cue['id']}.wav", finish(x, cue["id"], -13.0 if cue["id"] in LOUD else -15.0))
        done += 1
    print(f"synthesised {done} cue(s) into {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
