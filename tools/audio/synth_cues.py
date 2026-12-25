#!/usr/bin/env python3
"""Placeholder sounds for the Hellfire Samurai, synthesised by code (numpy only): one wav per cue of tools/audio/samurai_cues.json.

  python3 tools/audio/synth_cues.py <out folder> [cue id ...]     then  python3 tools/audio/wire_cues.py wire <out folder>

Whooshes (swept band-limited noise), fire (crackle + roaring noise), impacts (pitch-dropping sine + noise thump), metal and ice (inharmonic partials),
chimes, a growl, whispers. They are stand-ins: real recordings with the same cue ids replace them through wire_cues.py. Deterministic (seeded by the cue id).
Needs numpy. Levels follow the game's SFX (peak about -1.5 dB, rms about -15 dB).
"""
import json
import sys
import wave
import zlib
from pathlib import Path

import numpy as np

SR = 44100
HERE = Path(__file__).resolve().parent


# ------------------------------------------------------------------ primitives
def N(d): return max(1, int(round(d * SR)))
def tt(d): return np.arange(N(d)) / SR
def noise(d, r): return r.standard_normal(N(d))


def band(x, lo=0.0, hi=0.0):
    """FFT band-pass with half-octave raised-cosine skirts; lo / hi of 0 leave that side open."""
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1e-3)
    m = np.ones_like(f)
    if lo > 0:
        m *= 0.5 - 0.5 * np.cos(np.pi * np.clip(np.log2(f / lo) + 0.5, 0, 1))
    if hi > 0:
        m *= 0.5 + 0.5 * np.cos(np.pi * np.clip(np.log2(f / hi) + 0.5, 0, 1))
    return np.fft.irfft(np.fft.rfft(x) * m, len(x))


def lp(x, hi): return band(x, 0, hi)
def hp(x, lo): return band(x, lo, 0)


def ad(d, a=0.005, dec=0.15, power=2.0):
    """Attack then a decay that reaches ~0 at the end."""
    t = tt(d)
    e = np.minimum(t / max(a, 1e-4), 1.0) * np.clip(1 - np.maximum(t - a, 0) / max(d - a, 1e-4), 0, 1) ** power
    return e * np.exp(-np.maximum(t - a, 0) / max(dec, 1e-3))


def bell(d, peak, width):
    t = tt(d)
    return np.exp(-0.5 * ((t - peak) / width) ** 2)


def decay(d, tau): return np.exp(-tt(d) / tau)


def sine(f, d=None):
    """Sine of a frequency curve (array) or constant."""
    if d is not None:
        f = np.full(N(d), float(f))
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def glide(f0, f1, d): return np.geomspace(f0, f1, N(d))


def sweep(d, f0, f1, r, k=10, bw=1.4):
    """Noise whose band moves from f0 to f1: the whoosh body."""
    t = tt(d) / d
    x = noise(d, r)
    out = np.zeros(N(d))
    for i, c in enumerate(np.geomspace(f0, f1, k)):
        out += band(x, c / 2 ** (bw / 2), c * 2 ** (bw / 2)) * np.exp(-0.5 * ((t - i / (k - 1)) / (0.62 / (k - 1) * 1.5)) ** 2)
    return out / (np.abs(out).max() + 1e-9)


def whoosh(d, f0, f1, r, peak=0.4, width=0.28, k=10, bw=1.4):
    return sweep(d, f0, f1, r, k, bw) * bell(d, d * peak, d * width)


def metal(d, f, tau, r, partials=(1, 2.76, 5.4, 8.93), amps=(1, .6, .35, .2)):
    t = tt(d)
    out = np.zeros(N(d))
    for i, (p, a) in enumerate(zip(partials, amps)):
        out += a * np.sin(2 * np.pi * f * p * t + r.uniform(0, 6.28)) * np.exp(-t / (tau / (1 + 0.55 * i)))
    return out


def chime(d, f, tau, r): return metal(d, f, tau, r, (1, 2, 3, 4.2, 5.4), (1, .5, .3, .2, .1))


def crackle(d, rate, r, lo=700.0, power=2.0, bright=1.0):
    """Sparse random pops: fire / sparks. `rate` pops per second."""
    n = N(d)
    out = np.zeros(n)
    for _ in range(r.poisson(rate * d)):
        p = int(r.integers(0, n))
        length = int(r.uniform(0.0015, 0.007) * SR)
        pop = r.standard_normal(length) * np.exp(-np.arange(length) / (length / 3.5)) * r.uniform(0.15, 1.0) ** power
        out[p:p + length] += pop[:max(0, min(length, n - p))] if p + length <= n else pop[:n - p]
    return hp(out, lo) * bright * 0.5   # pops sit under the body of a mix, so a hit's peak stays on its transient


def boom(d, f0, f1, tau, r, thump=0.5):
    body = sine(glide(f0, f1, d)) * decay(d, tau)
    return body + thump * lp(noise(d, r), 260) * decay(d, tau * 0.6)


def rumble(d, fc, r): return lp(np.cumsum(noise(d, r)) * 1.0 / SR * 60, fc)   # brown-ish noise


def fire_roar(d, lo, hi, mod_hz, r, depth=0.45):
    t = tt(d)
    body = band(noise(d, r), lo, hi)
    return body * (1 - depth + depth * np.sin(2 * np.pi * mod_hz * t + r.uniform(0, 6)) * np.sin(2 * np.pi * (mod_hz * 0.37) * t + r.uniform(0, 6)))


def growl(d, f0, r):
    t = tt(d)
    f = f0 * (1 + 0.03 * np.sin(2 * np.pi * 6 * t))
    saw = 2 * ((np.cumsum(f) / SR) % 1.0) - 1
    voiced = band(saw, 80, 900) + 0.6 * band(saw, 1100, 1500)
    return voiced + 0.35 * band(noise(d, r), 200, 2200)


def whisper(d, r):
    t = tt(d)
    x = band(noise(d, r), 1500, 5500)
    mod = np.clip(np.sin(2 * np.pi * 5.1 * t + 1.3) * np.sin(2 * np.pi * 2.3 * t + 0.4) + 0.4, 0, 1)
    return x * mod


def shatter(d, r, f_lo=1800.0, f_hi=7000.0, count=14):
    out = np.zeros(N(d))
    for _ in range(count):
        t0 = r.uniform(0, d * 0.55)
        ping = metal(min(0.25, d), float(r.uniform(f_lo, f_hi)), float(r.uniform(0.02, 0.09)), r) * r.uniform(0.2, 0.9)
        i = int(t0 * SR)
        out[i:i + len(ping)] += ping[:len(out) - i]
    return out + 0.5 * hp(noise(d, r), 3000) * decay(d, d * 0.22)


def place(out, sig, t0, gain=1.0):
    i = int(round(t0 * SR))
    if i < len(out) and len(sig) > 0:
        seg = sig[:len(out) - i]
        out[i:i + len(seg)] += seg * gain


def norm(x): return x / (np.abs(x).max() + 1e-9)


HARD_CUT = {"step_vanish"}   # a reverse swell that stops dead


def finish(x, cid="", rms_db=-15.0, peak_db=-1.5):
    x = x - x.mean()
    n = len(x)
    fade_in, fade_out = min(int(0.002 * SR), n // 4), min(int((0.012 if cid in HARD_CUT else 0.045) * SR), n // 3)
    x[:fade_in] *= np.linspace(0, 1, fade_in)
    x[n - fade_out:] *= np.linspace(1, 0, fade_out)
    x = x * (10 ** (rms_db / 20) / (np.sqrt(np.mean(x ** 2)) + 1e-9))
    peak = 10 ** (peak_db / 20)
    if np.abs(x).max() > peak:   # soft-limit the transients, then fit the peak
        x = np.tanh(x / peak * 0.9) / np.tanh(0.9) * peak
        x = x * min(1.0, peak / (np.abs(x).max() + 1e-9))
    return x


# ------------------------------------------------------------------ the cues
def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    w = lambda *a, **k: whoosh(L, *a, r, **k)
    if cid == "chain_wind":
        place(o, w(400, 3200, peak=0.6, width=0.3) * 0.9, 0); place(o, crackle(L, 60, r) * 0.5, 0)
    elif cid == "chain_cut1":
        place(o, w(1400, 5500, peak=0.25, width=0.14, bw=1.0), 0); place(o, metal(0.12, 3300, 0.03, r) * 0.45, 0.04); place(o, crackle(0.2, 90, r), 0.03)
    elif cid == "chain_cut3":
        place(o, w(700, 4500, peak=0.2, width=0.12, bw=1.2) * 1.2, 0); place(o, metal(0.3, 2400, 0.09, r) * 0.6, 0.06)
        place(o, boom(0.3, 120, 55, 0.1, r) * 0.6, 0.07); place(o, fire_roar(0.35, 250, 2500, 17, r) * ad(0.35, 0.02, 0.12) * 0.5, 0.1); place(o, crackle(0.4, 80, r) * 0.7, 0.1)
    elif cid == "wave_charge":
        place(o, w(250, 1600, peak=0.8, width=0.3) * 0.7, 0); place(o, sine(glide(70, 170, L)) * ad(L, 0.05, 0.3) * 0.5, 0)
    elif cid == "wave_sweep":
        place(o, w(600, 6500, peak=0.3, width=0.15, bw=1.0) * 1.2, 0); place(o, sine(glide(220, 90, L)) * ad(L, 0.02, 0.2) * 0.4, 0); place(o, hp(noise(L, r), 5000) * bell(L, 0.12, 0.05) * 0.25, 0)
    elif cid == "wave_fly":
        place(o, w(2600, 450, peak=0.35, width=0.3) * 0.9, 0); place(o, fire_roar(L, 300, 2200, 30, r) * ad(L, 0.03, 0.2) * 0.5, 0)
    elif cid == "wave_hit":
        for t0, f in ((0.0, 3600), (0.07, 2900)):
            place(o, band(noise(0.08, r), 1500, 7000) * ad(0.08, 0.002, 0.03), t0, 0.8); place(o, metal(0.15, f, 0.04, r) * 0.4, t0)
        place(o, boom(0.35, 110, 48, 0.12, r) * 0.9, 0.05); place(o, crackle(0.35, 120, r), 0.06)
    elif cid == "rush_draw":
        place(o, band(noise(L, r), 2200, 6500) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 38 * tt(L)))) * ad(L, 0.02, 0.15) * 0.7, 0); place(o, boom(0.1, 90, 60, 0.05, r) * 0.5, 0.12)
    elif cid == "rush_dash":
        place(o, w(300, 2800, peak=0.35, width=0.16) * 1.3, 0)
    elif cid == "rush_pierce":
        place(o, metal(0.4, 1900, 0.12, r, (1, 2.4, 4.1, 6.7), (1, .7, .5, .3)) * 0.7, 0); place(o, shatter(L, r, 2500, 8000, 10) * 0.7, 0.02)
        place(o, band(noise(0.1, r), 1000, 6000) * ad(0.1, 0.002, 0.03), 0); place(o, crackle(0.4, 90, r) * 0.5, 0.04)
    elif cid == "pyre_plant":
        place(o, boom(0.4, 90, 38, 0.15, r) * 1.1, 0); place(o, lp(noise(0.35, r), 700) * ad(0.35, 0.005, 0.12) * 0.6, 0.01); place(o, metal(0.2, 900, 0.05, r) * 0.25, 0)
    elif cid == "pyre_pillar":
        place(o, sweep(L, 180, 2400, r) * ad(L, 0.04, 0.2) * 1.0, 0); place(o, boom(0.45, 70, 42, 0.18, r) * 0.9, 0)
        place(o, fire_roar(0.45, 150, 2800, 19, r) * ad(0.45, 0.02, 0.25) * 0.7, 0.03); place(o, crackle(0.5, 110, r) * 0.6, 0.1)
    elif cid == "guard_raise":
        place(o, w(1500, 3200, peak=0.5, width=0.25) * 0.5, 0); place(o, metal(0.25, 2100, 0.07, r) * 0.3, 0.05); place(o, sine(1900 + 200 * np.sin(2 * np.pi * 7 * tt(L))) * ad(L, 0.05, 0.2) * 0.08, 0)
    elif cid == "guard_stroke":
        t = tt(L)
        place(o, sweep(L, 2000, 6500, r) * ad(L, 0.04, 0.5, 1.0) * 0.55, 0); place(o, crackle(L, 160, r, 2500, bright=1.5) * 0.9, 0)
        place(o, sine(glide(800, 2600, L)) * ad(L, 0.05, 0.4, 1.0) * 0.18, 0); place(o, band(noise(L, r), 3000, 5200) * (0.6 + 0.4 * np.sin(2 * np.pi * 25 * t)) * ad(L, 0.05, 0.4, 1.0) * 0.3, 0)
    elif cid == "guard_flick":
        place(o, chime(0.4, 3000, 0.15, r) * 0.6, 0); place(o, crackle(0.3, 200, r, 3000, bright=1.5) * 0.8, 0); place(o, w(2000, 6000, peak=0.1, width=0.08) * 0.8, 0)
    elif cid == "absorb_orb":
        t = tt(L); f = glide(220, 255, L)
        hum = (sine(f) + 0.6 * sine(f * 1.5) + 0.4 * sine(f * 2) + 0.15 * sine(f * 3)) * (0.8 + 0.2 * np.sin(2 * np.pi * 6 * t))
        place(o, hum * ad(L, 0.35, 0.8, 0.8) * 0.6, 0); place(o, crackle(L, 40, r, 2500, bright=0.8) * 0.4, 0)
        for t0 in np.sort(r.uniform(0.15, 0.85, 7)): place(o, chime(0.2, float(r.uniform(2200, 4400)), 0.08, r) * 0.18, float(t0))
    elif cid == "absorb_threads":
        place(o, w(2200, 400, peak=0.5, width=0.3) * 0.8, 0); place(o, fire_roar(L, 400, 2500, 22, r) * ad(L, 0.05, 0.3) * 0.3, 0); place(o, crackle(L, 70, r) * 0.4, 0)
    elif cid == "absorb_heal":
        for k, f in enumerate((523, 659, 784)): place(o, chime(0.45, f, 0.18, r) * 0.5, 0.0 + 0.04 * k)
    elif cid == "riposte_sink":
        place(o, w(1600, 250, peak=0.5, width=0.3) * 0.6, 0); place(o, boom(0.2, 100, 45, 0.08, r) * 0.7, 0.1)
        for t0 in (0.02, 0.07, 0.16): place(o, metal(0.1, float(r.uniform(900, 1600)), 0.03, r) * 0.25, t0)
    elif cid == "riposte_cut":
        place(o, w(350, 4200, peak=0.4, width=0.16, bw=1.2) * 1.2, 0); place(o, crackle(0.3, 130, r) * 0.9, 0.12); place(o, metal(0.15, 3200, 0.04, r) * 0.4, 0.15)
    elif cid == "riposte_burst":
        place(o, boom(0.5, 140, 42, 0.17, r, 0.8) * 1.1, 0); place(o, lp(noise(0.4, r), 3500) * ad(0.4, 0.002, 0.14) * 0.9, 0)
        place(o, shatter(0.4, r, 2500, 7500, 8) * 0.45, 0.01); place(o, fire_roar(0.45, 180, 2600, 16, r) * ad(0.45, 0.02, 0.2) * 0.5, 0.03); place(o, crackle(0.5, 130, r) * 0.6, 0.08)
    elif cid == "body_plant":
        place(o, boom(0.3, 85, 40, 0.1, r) * 1.0, 0); place(o, metal(0.15, 1100, 0.04, r) * 0.3, 0)
    elif cid == "body_roar":
        place(o, growl(L, 70, r) * ad(L, 0.2, 0.55, 0.9) * 0.9, 0); place(o, fire_roar(L, 120, 2200, 11, r) * ad(L, 0.2, 0.6, 0.9) * 0.6, 0.05); place(o, rumble(L, 90, r) * ad(L, 0.1, 0.5) * 0.5, 0)
    elif cid == "body_ignite":
        t = tt(L)
        place(o, sweep(L, 200, 1900, r) * ad(L, 0.12, 0.5, 0.7) * 0.8, 0); place(o, fire_roar(L, 140, 2400, 13, r) * (0.35 + 0.65 * np.minimum(t / 0.25, 1)) * ad(L, 0.1, 0.6, 0.7) * 0.7, 0); place(o, crackle(L, 120, r) * 0.6, 0.05)
    elif cid == "mark_signal":
        place(o, metal(0.1, 2600, 0.025, r) * 0.4, 0.02); place(o, band(noise(L, r), 500, 2600) * ad(L, 0.08, 0.1) * 0.3, 0)
    elif cid == "mark_thrust":
        place(o, w(1400, 6500, peak=0.3, width=0.12, bw=1.0) * 1.3, 0); place(o, metal(0.08, 4200, 0.02, r) * 0.3, 0.06)
    elif cid == "mark_flare":
        place(o, band(noise(L, r), 1200, 7000) * ad(L, 0.03, 0.5, 0.8) * (0.5 + 0.5 * np.linspace(0.3, 1, N(L))) * 0.6, 0); place(o, crackle(L, 170, r, 2500, bright=1.3) * 0.7, 0)
        place(o, sine(glide(1100, 3300, L)) * ad(L, 0.06, 0.4, 1.0) * 0.12, 0)
    elif cid == "mark_stamp":
        place(o, metal(0.5, 180, 0.3, r, (1, 1.5, 2.0, 3.0), (1, .7, .4, .25)) * 0.9, 0); place(o, boom(0.2, 95, 50, 0.08, r) * 0.6, 0); place(o, crackle(0.4, 60, r, 3000) * 0.3, 0.05)
    elif cid == "step_vanish":
        e = np.linspace(0, 1, N(L)) ** 2.2
        place(o, sweep(L, 300, 3800, r) * e * 0.8, 0); place(o, band(noise(L, r), 1000, 4500) * e * 0.4, 0)
        o[int(L * SR * 0.9):] *= np.linspace(1, 0, len(o) - int(L * SR * 0.9))
    elif cid == "step_stab":
        place(o, metal(0.12, 3800, 0.025, r) * 0.5, 0.04); place(o, band(noise(0.08, r), 800, 5000) * ad(0.08, 0.001, 0.025), 0.04); place(o, boom(0.1, 160, 70, 0.04, r) * 0.4, 0.04)
    elif cid == "step_burst":
        for t0, g in ((0.0, 1.0), (0.12, 0.7), (0.25, 0.5)):
            place(o, sweep(0.35, 300, 3500, r) * ad(0.35, 0.01, 0.12) * g, t0)
        place(o, fire_roar(0.7, 150, 2400, 14, r) * ad(0.7, 0.02, 0.35) * 0.6, 0.05); place(o, crackle(L, 170, r) * 0.7, 0.03)
    elif cid == "sever_draw":
        place(o, lp(noise(L, r), 900) * ad(L, 0.1, 0.15) * 0.15, 0); place(o, sine(glide(2400, 2500, L)) * ad(L, 0.1, 0.15) * 0.05, 0)
    elif cid == "sever_dash":
        place(o, w(500, 3600, peak=0.4, width=0.18) * 1.2, 0)
    elif cid == "sever_cut":
        place(o, metal(0.5, 2400, 0.22, r, (1, 1.55, 2.1, 3.1), (1, .8, .6, .3)) * 0.65, 0.03); place(o, band(noise(0.1, r), 3000, 9000) * ad(0.1, 0.002, 0.03), 0.0)
        place(o, chime(0.4, 4800, 0.12, r) * 0.25, 0.03)
    elif cid == "sever_souls":
        t = tt(L)
        place(o, whisper(L, r) * ad(L, 0.2, 0.5, 0.8) * 0.9, 0); place(o, sine(520 + 14 * np.sin(2 * np.pi * 5 * t)) * ad(L, 0.3, 0.5, 0.8) * 0.12, 0); place(o, sweep(L, 600, 2200, r) * ad(L, 0.25, 0.5) * 0.15, 0)
    elif cid == "realm_crouch":
        place(o, rumble(L, 180, r) * ad(L, 0.2, 0.2, 0.8) * 1.0, 0); place(o, metal(0.15, 700, 0.05, r) * 0.2, 0.1); place(o, sine(glide(55, 80, L)) * ad(L, 0.2, 0.2, 0.8) * 0.4, 0)
    elif cid == "realm_leap":
        place(o, boom(0.1, 120, 60, 0.04, r) * 0.5, 0); place(o, w(300, 2600, peak=0.45, width=0.2) * 1.0, 0.0)
    elif cid == "realm_slam":
        place(o, boom(0.7, 80, 32, 0.32, r, 1.0) * 1.3, 0); place(o, lp(noise(0.5, r), 2200) * ad(0.5, 0.002, 0.15) * 0.9, 0); place(o, band(noise(0.04, r), 800, 7000) * ad(0.04, 0.0005, 0.012), 0)
        place(o, rumble(0.7, 140, r) * ad(0.7, 0.05, 0.4) * 1.0, 0); place(o, shatter(0.5, r, 600, 3000, 8) * 0.3, 0.05)
    elif cid == "realm_rift":
        t = tt(L)
        place(o, band(noise(L, r), 120, 1600) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * t + 0.7 * np.sin(2 * np.pi * 3 * t)))) * ad(L, 0.03, 0.35, 0.9) * 0.8, 0)
        place(o, crackle(L, 150, r, 300) * 0.9, 0); place(o, rumble(L, 120, r) * ad(L, 0.05, 0.3) * 0.7, 0); place(o, sine(600 + 150 * np.sin(2 * np.pi * 4 * t)) * ad(L, 0.1, 0.3) * 0.08, 0)
    elif cid == "realm_pillar":
        t = tt(L)
        pad = sum(sine(f * (1 + 0.004 * np.sin(2 * np.pi * 4.5 * t))) * a for f, a in ((110, 1), (165, .7), (220, .6), (330, .35))) / 3
        place(o, fire_roar(L, 130, 2600, 12, r) * ad(L, 0.15, 0.5, 0.9) * 0.8, 0); place(o, pad * ad(L, 0.3, 0.6, 0.9) * 0.7, 0); place(o, boom(0.4, 70, 38, 0.15, r) * 0.7, 0)
        for t0 in np.sort(r.uniform(0.1, 0.7, 6)): place(o, chime(0.25, float(r.uniform(2400, 5200)), 0.1, r) * 0.15, float(t0))
    elif cid == "stance_ash":
        place(o, sine(glide(112, 100, L)) * ad(L, 0.08, 0.25) * 0.5, 0); place(o, lp(noise(L, r), 700) * ad(L, 0.06, 0.2) * 0.3, 0); place(o, hp(noise(L, r), 4000) * ad(L, 0.03, 0.08) * 0.08, 0)
    elif cid == "stance_inferno":
        place(o, w(300, 3000, peak=0.35, width=0.2) * 1.0, 0); place(o, crackle(L, 120, r) * 0.7, 0.02); place(o, boom(0.4, 90, 45, 0.15, r) * 0.7, 0.0)
    elif cid == "stance_purgatory":
        for k, f in enumerate((1200, 1810, 2750)): place(o, chime(0.45, f, 0.2, r) * (0.5 - 0.1 * k), 0.03 * k)
        place(o, hp(noise(L, r), 3500) * ad(L, 0.05, 0.2) * 0.12, 0)
    elif cid == "stance_realm":
        place(o, sine(glide(80, 110, L)) * ad(L, 0.15, 0.4) * 0.6, 0); place(o, w(300, 3400, peak=0.4, width=0.25) * 0.8, 0.0)
        for k, f in enumerate((1200, 1810)): place(o, chime(0.6, f, 0.3, r) * 0.35, 0.1 + 0.06 * k)
        place(o, crackle(L, 80, r) * 0.4, 0.05)
    elif cid == "karma_burn":
        place(o, crackle(L, 220, r, 1500, power=1.2, bright=1.4) * 0.9, 0); place(o, hp(noise(L, r), 3500) * ad(L, 0.02, 0.1) * 0.25, 0)
    elif cid == "shield_block":
        place(o, metal(0.35, 2200, 0.12, r, (1, 1.5, 2.3, 3.5), (1, .8, .5, .3)) * 0.7, 0); place(o, band(noise(0.06, r), 1500, 8000) * ad(0.06, 0.001, 0.02), 0); place(o, boom(0.15, 110, 60, 0.05, r) * 0.4, 0)
    elif cid == "shield_break":
        place(o, shatter(L, r, 1800, 7500, 16) * 0.9, 0); place(o, boom(0.2, 100, 55, 0.06, r) * 0.4, 0)
    elif cid == "body_reflect":
        place(o, boom(0.5, 130, 48, 0.16, r, 0.8) * 1.0, 0); place(o, lp(noise(0.35, r), 3200) * ad(0.35, 0.002, 0.12) * 0.8, 0); place(o, metal(0.35, 2000, 0.12, r) * 0.4, 0.01)
        place(o, fire_roar(0.4, 200, 2600, 18, r) * ad(0.4, 0.02, 0.18) * 0.5, 0.03); place(o, crackle(0.5, 130, r) * 0.6, 0.06)
    else:
        raise SystemExit(f"no synth recipe for cue '{cid}'")
    return o


def length_of(cue) -> float:
    return float(str(cue["length"]).split()[0])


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


def write_wav(path: Path, x: np.ndarray) -> None:
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[2:])
    cues = json.loads((HERE / "samurai_cues.json").read_text(encoding="utf-8"))["cues"]
    done = 0
    for cue in cues:
        if (only and cue["id"] not in only) or "by" in cue:   # "by": another script mixes it from recordings
            continue
        r = np.random.default_rng(zlib.crc32(cue["id"].encode()))
        x = build(cue["id"], length_of(cue), r)
        write_wav(out / f"{cue['id']}.wav", finish(x, cue["id"]))
        done += 1
    print(f"synthesised {done} cue(s) into {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
