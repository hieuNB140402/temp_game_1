#!/usr/bin/env python3
"""Local Dark Fantasy SFX & seamless BGM synthesizer for Blade Pulse.

Dependencies: numpy, scipy, standard library (wave, argparse, pathlib).
Produces crisp 44.1kHz 16-bit PCM WAV files with zero leading silence on timing SFX
and seamlessly loopable Dark Fantasy BGM tracks.
"""

from __future__ import annotations

import argparse
import math
import wave
from pathlib import Path
from typing import Callable, Dict, List

import numpy as np
from scipy import signal

SR = 44100


def write_wav(path: Path, samples: np.ndarray, peak_db: float = -1.0) -> None:
    """Normalize and write mono (N,) or stereo (N, 2) float audio to 16-bit PCM WAV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    arr = np.asarray(samples, dtype=np.float64)
    if arr.ndim == 1:
        channels = 1
    elif arr.ndim == 2 and arr.shape[1] == 2:
        channels = 2
    else:
        raise ValueError(f"Unsupported sample shape: {arr.shape}")

    peak = float(np.max(np.abs(arr))) if arr.size else 0.0
    target_amp = 10.0 ** (peak_db / 20.0)
    if peak > 1e-9:
        arr = arr * (target_amp / peak)
    arr = np.clip(arr, -1.0, 1.0)
    pcm = (arr * 32767.0).astype(np.int16)

    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    dur_ms = int(round(len(arr) / SR * 1000))
    print(f"[WAV] {path} ({channels}ch, {dur_ms}ms)")


def bandpass(x: np.ndarray, low_hz: float, high_hz: float, order: int = 3) -> np.ndarray:
    nyq = SR * 0.5
    sos = signal.butter(order, [max(20.0, low_hz) / nyq, min(nyq * 0.95, high_hz) / nyq], btype="band", output="sos")
    return signal.sosfilt(sos, x)


def lowpass(x: np.ndarray, cutoff_hz: float, order: int = 3) -> np.ndarray:
    nyq = SR * 0.5
    sos = signal.butter(order, min(nyq * 0.95, max(20.0, cutoff_hz)) / nyq, btype="low", output="sos")
    return signal.sosfilt(sos, x)


def highpass(x: np.ndarray, cutoff_hz: float, order: int = 3) -> np.ndarray:
    nyq = SR * 0.5
    sos = signal.butter(order, min(nyq * 0.95, max(20.0, cutoff_hz)) / nyq, btype="high", output="sos")
    return signal.sosfilt(sos, x)


def add_simple_reverb(mono: np.ndarray, wet: float = 0.28) -> np.ndarray:
    """Create dark atmospheric stereo width using prime-millisecond comb delays."""
    n = len(mono)
    left = mono.copy()
    right = mono.copy()
    delays_l = [(0.029, 0.36), (0.047, 0.24), (0.071, 0.16), (0.113, 0.10)]
    delays_r = [(0.031, 0.36), (0.053, 0.24), (0.079, 0.16), (0.127, 0.10)]
    for d_sec, gain in delays_l:
        shift = int(d_sec * SR)
        if shift < n:
            left[shift:] += mono[:-shift] * gain * wet
    for d_sec, gain in delays_r:
        shift = int(d_sec * SR)
        if shift < n:
            right[shift:] += mono[:-shift] * gain * wet
    return np.column_stack([left, right])


def midi_to_hz(midi: float) -> float:
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


# ---------------------------------------------------------------------------
# 5 MANDATORY TIMING SFX (zero leading silence for accurate ms cues)
# ---------------------------------------------------------------------------

def gen_sfx_cue_parryable() -> np.ndarray:
    """Sharp crystalline metallic glint for parryable telegraph cue."""
    dur = 0.26
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    # Rapid upward metallic shimmer + bell harmonics
    f_sweep = 1650.0 + 1850.0 * np.exp(-t * 28.0)
    phase = 2.0 * np.pi * np.cumsum(f_sweep) / SR
    glint = (
        0.55 * np.sin(phase) * np.exp(-t * 16.0)
        + 0.38 * np.sin(2.0 * np.pi * 2480.0 * t) * np.exp(-t * 12.0)
        + 0.25 * np.sin(2.0 * np.pi * 3920.0 * t) * np.exp(-t * 18.0)
        + 0.18 * np.sin(2.0 * np.pi * 5640.0 * t) * np.exp(-t * 24.0)
    )
    rng = np.random.default_rng(101)
    spark = highpass(rng.normal(0.0, 1.0, len(t)), 4500.0) * np.exp(-t * 70.0) * 0.35
    return add_simple_reverb(glint + spark, wet=0.22)


def gen_sfx_cue_unblockable() -> np.ndarray:
    """Ominous low warning horn/buzz for unblockable red attacks."""
    dur = 0.42
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    # Dissonant tritone dark brass/sawtooth (D2 + Ab2) with pitch drop
    f1 = 73.42 * (1.0 + 0.08 * np.exp(-t * 14.0))
    f2 = 103.83 * (1.0 + 0.06 * np.exp(-t * 14.0))
    p1 = 2.0 * np.pi * np.cumsum(f1) / SR
    p2 = 2.0 * np.pi * np.cumsum(f2) / SR
    raw = 0.65 * signal.sawtooth(p1) + 0.55 * signal.sawtooth(p2) + 0.35 * np.sin(p1 * 0.5)
    # Add aggressive pulsing modulation so player immediately distinguishes danger
    lfo = 0.75 + 0.25 * np.sin(2.0 * np.pi * 24.0 * t)
    env = np.minimum(1.0, t / 0.008) * np.exp(-t * 4.5)
    filtered = lowpass(raw, 820.0) * lfo * env
    # Subtle metallic grit transient at t=0
    rng = np.random.default_rng(202)
    transient = bandpass(rng.normal(0.0, 1.0, len(t)), 250.0, 1400.0) * np.exp(-t * 40.0) * 0.4
    return add_simple_reverb(np.tanh((filtered + transient) * 1.8), wet=0.25)


def gen_sfx_parry_clang() -> np.ndarray:
    """Crisp sword-on-sword metallic clash with FM steel ring."""
    dur = 0.58
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(303)
    # Instantaneous impact burst
    crack = bandpass(rng.normal(0.0, 1.0, len(t)), 900.0, 7500.0) * np.exp(-t * 65.0) * 1.1
    # FM metallic blade ring with realistic inharmonic ratios
    mod = 4.2 * np.exp(-t * 20.0) * np.sin(2.0 * np.pi * 1340.0 * t)
    partials = [
        (980.0, 0.45, 7.5),
        (1585.0, 0.42, 6.2),
        (2410.0, 0.36, 5.4),
        (3760.0, 0.28, 7.8),
        (5290.0, 0.18, 10.5),
    ]
    ring = np.zeros_like(t)
    for freq, amp, decay in partials:
        ring += amp * np.sin(2.0 * np.pi * freq * t + mod) * np.exp(-t * decay)
    # Punchy body thump
    sub = np.sin(2.0 * np.pi * (170.0 * np.exp(-t * 22.0) + 55.0) * t) * np.exp(-t * 24.0) * 0.55
    sig = np.tanh((crack + ring + sub) * 1.35)
    return add_simple_reverb(sig, wet=0.35)


def gen_sfx_dodge_whoosh() -> np.ndarray:
    """Fast air swoosh for evasion / shadow step."""
    dur = 0.28
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(404)
    noise = rng.normal(0.0, 1.0, len(t))
    # Layer 3 overlapping frequency bands staggered in time to simulate Doppler air sweep
    env_low = np.sin(np.pi * np.clip(t / 0.22, 0.0, 1.0)) ** 1.4
    env_mid = np.sin(np.pi * np.clip((t - 0.02) / 0.20, 0.0, 1.0)) ** 1.6
    env_hi = np.sin(np.pi * np.clip((t - 0.04) / 0.16, 0.0, 1.0)) ** 2.0
    s = (
        bandpass(noise, 180.0, 650.0) * env_low * 0.7
        + bandpass(noise, 650.0, 2100.0) * env_mid * 0.9
        + bandpass(noise, 2100.0, 5200.0) * env_hi * 0.55
    )
    # Subtle pitched wind core
    wind_tone = np.sin(2.0 * np.pi * np.cumsum(520.0 - 300.0 * (t / dur)) / SR) * env_mid * 0.18
    return add_simple_reverb(s + wind_tone, wet=0.18)


def gen_sfx_guard_break() -> np.ndarray:
    """Heavy glass/armor shatter + dramatic sub-bass drop on Break Stun."""
    dur = 0.85
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(505)
    # Deep sub-bass impact drop
    sub_f = 135.0 * np.exp(-t * 9.0) + 34.0
    sub = np.sin(2.0 * np.pi * np.cumsum(sub_f) / SR) * np.exp(-t * 4.2) * 0.95
    # Initial armor crack
    crack = bandpass(rng.normal(0.0, 1.0, len(t)), 300.0, 6500.0) * np.exp(-t * 32.0) * 1.0
    # Cascading crystalline shards scattered across 0..0.45s
    shards = np.zeros_like(t)
    for _ in range(28):
        start_s = float(rng.uniform(0.0, 0.36))
        idx = int(start_s * SR)
        seg_len = min(len(t) - idx, int(rng.uniform(0.05, 0.18) * SR))
        if seg_len <= 10:
            continue
        st = np.linspace(0.0, seg_len / SR, seg_len, endpoint=False)
        f = float(rng.uniform(2200.0, 7200.0))
        grain = (
            np.sin(2.0 * np.pi * f * st) * 0.6
            + np.sin(2.0 * np.pi * f * 1.47 * st) * 0.4
        ) * np.exp(-st * rng.uniform(18.0, 42.0)) * rng.uniform(0.06, 0.18)
        shards[idx : idx + seg_len] += grain
    sig = np.tanh((sub + crack + shards) * 1.35)
    return add_simple_reverb(sig, wet=0.40)


# ---------------------------------------------------------------------------
# ADDITIONAL COMBAT & UI SFX
# ---------------------------------------------------------------------------

def gen_sfx_hit_light() -> np.ndarray:
    dur = 0.22
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(601)
    thump = np.sin(2.0 * np.pi * np.cumsum(160.0 * np.exp(-t * 25.0) + 48.0) / SR) * np.exp(-t * 20.0)
    slash = bandpass(rng.normal(0.0, 1.0, len(t)), 1100.0, 4800.0) * np.exp(-t * 34.0) * 0.65
    return add_simple_reverb(np.tanh((thump + slash) * 1.4), wet=0.15)


def gen_sfx_hit_heavy() -> np.ndarray:
    dur = 0.38
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(602)
    boom = np.sin(2.0 * np.pi * np.cumsum(140.0 * np.exp(-t * 14.0) + 38.0) / SR) * np.exp(-t * 9.0) * 1.0
    crunch = bandpass(rng.normal(0.0, 1.0, len(t)), 280.0, 3800.0) * np.exp(-t * 22.0) * 0.85
    return add_simple_reverb(np.tanh((boom + crunch) * 1.6), wet=0.25)


def gen_sfx_counter_slash() -> np.ndarray:
    dur = 0.50
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(603)
    whoosh = bandpass(rng.normal(0.0, 1.0, len(t)), 700.0, 5800.0) * np.exp(-t * 14.0) * 0.75
    blade = (
        np.sin(2.0 * np.pi * np.cumsum(1900.0 * np.exp(-t * 12.0) + 420.0) / SR) * np.exp(-t * 10.0) * 0.6
        + np.sin(2.0 * np.pi * 2750.0 * t) * np.exp(-t * 14.0) * 0.35
    )
    impact = np.sin(2.0 * np.pi * np.cumsum(180.0 * np.exp(-t * 18.0) + 44.0) / SR) * np.exp(-t * 10.0) * 0.8
    return add_simple_reverb(np.tanh((whoosh + blade + impact) * 1.45), wet=0.35)


def gen_sfx_qte_perfect() -> np.ndarray:
    dur = 0.34
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    # Crisp ascending fifth chime (A5 -> E6)
    s = np.zeros_like(t)
    for delay, hz in [(0.0, 880.0), (0.045, 1318.51), (0.09, 1760.0)]:
        mask = t >= delay
        lt = t[mask] - delay
        s[mask] += (np.sin(2.0 * np.pi * hz * lt) + 0.35 * np.sin(4.0 * np.pi * hz * lt)) * np.exp(-lt * 13.0) * 0.45
    return add_simple_reverb(s, wet=0.30)


def gen_sfx_ui_click() -> np.ndarray:
    dur = 0.08
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    click = np.sin(2.0 * np.pi * 680.0 * t) * np.exp(-t * 65.0) + 0.4 * np.sin(2.0 * np.pi * 1420.0 * t) * np.exp(-t * 95.0)
    return click


def gen_sfx_victory() -> np.ndarray:
    dur = 1.45
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    # Dark fantasy heroic D-minor -> D-major Picardy third resolution (D4, F4, A4, D5, F#5)
    notes = [(0.0, 62), (0.14, 65), (0.28, 69), (0.44, 74), (0.60, 78)]
    s = np.zeros_like(t)
    for start, midi in notes:
        mask = t >= start
        lt = t[mask] - start
        hz = midi_to_hz(midi)
        env = np.minimum(1.0, lt / 0.015) * np.exp(-lt * 2.4)
        s[mask] += (0.6 * np.sin(2.0 * np.pi * hz * lt) + 0.25 * np.sin(4.0 * np.pi * hz * lt) + 0.12 * np.sin(6.0 * np.pi * hz * lt)) * env * 0.35
    return add_simple_reverb(s, wet=0.45)


def gen_sfx_defeat() -> np.ndarray:
    dur = 1.5
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    # Descending mournful minor cadence (A3 -> F3 -> E3 -> D3)
    notes = [(0.0, 57), (0.26, 53), (0.52, 52), (0.78, 50)]
    s = np.zeros_like(t)
    for start, midi in notes:
        mask = t >= start
        lt = t[mask] - start
        hz = midi_to_hz(midi)
        env = np.minimum(1.0, lt / 0.03) * np.exp(-lt * 2.2)
        tone = lowpass(signal.sawtooth(2.0 * np.pi * hz * lt), 650.0)
        s[mask] += (0.5 * tone + 0.5 * np.sin(2.0 * np.pi * hz * lt)) * env * 0.4
    return add_simple_reverb(s, wet=0.50)


# ---------------------------------------------------------------------------
# SEAMLESS LOOPING DARK FANTASY BGM
# ---------------------------------------------------------------------------

def _render_pad_note(length: int, hz: float, amp: float = 0.2) -> np.ndarray:
    t = np.linspace(0.0, length / SR, length, endpoint=False)
    # Detuned dark string/choir pair
    s = (
        0.5 * signal.sawtooth(2.0 * np.pi * hz * 0.997 * t)
        + 0.5 * signal.sawtooth(2.0 * np.pi * hz * 1.003 * t)
        + 0.4 * np.sin(2.0 * np.pi * hz * 0.5 * t)
    )
    s = lowpass(s, 900.0)
    fade = min(length // 4, int(0.18 * SR))
    env = np.ones(length)
    env[:fade] = np.linspace(0.0, 1.0, fade)
    env[-fade:] = np.linspace(1.0, 0.0, fade)
    return s * env * amp


def _render_pluck(length: int, hz: float, amp: float = 0.22, decay: float = 5.0) -> np.ndarray:
    t = np.linspace(0.0, length / SR, length, endpoint=False)
    s = (
        0.65 * np.sin(2.0 * np.pi * hz * t)
        + 0.25 * np.sin(2.0 * np.pi * hz * 2.0 * t)
        + 0.12 * np.sin(2.0 * np.pi * hz * 3.0 * t)
    )
    return s * np.minimum(1.0, t / 0.005) * np.exp(-t * decay) * amp


def _render_war_drum(length: int, pitch_hz: float = 95.0, amp: float = 0.65) -> np.ndarray:
    t = np.linspace(0.0, length / SR, length, endpoint=False)
    f = pitch_hz * np.exp(-t * 16.0) + 38.0
    body = np.sin(2.0 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)
    rng = np.random.default_rng(int(pitch_hz * 100))
    skin = lowpass(rng.normal(0.0, 1.0, length), 420.0) * np.exp(-t * 28.0) * 0.35
    return np.tanh((body + skin) * 1.4) * amp


def _make_seamless_loop(stereo: np.ndarray, tail_sec: float = 0.6) -> np.ndarray:
    """Wrap reverb/decay tail cleanly onto the start so the track loops without clicks."""
    tail_n = int(tail_sec * SR)
    main_n = len(stereo) - tail_n
    if main_n <= tail_n:
        return stereo
    looped = stereo[:main_n].copy()
    looped[:tail_n] += stereo[main_n:]
    return looped


def gen_bgm_home() -> np.ndarray:
    """Moody D-minor Gothic Dark Fantasy Hub theme (8 bars at 80 BPM, seamless loop)."""
    bpm = 80.0
    beat_sec = 60.0 / bpm
    bars = 8
    total_sec = bars * 4 * beat_sec
    tail_sec = 1.0
    n_total = int((total_sec + tail_sec) * SR)
    mix = np.zeros(n_total, dtype=np.float64)

    # Chord progression in D minor: Dm | Bb | Gm | A7 (x2)
    chords = [
        [50, 57, 62],  # Dm
        [46, 53, 58],  # Bb
        [43, 50, 55],  # Gm
        [45, 52, 57],  # A(sus/5)
        [50, 57, 65],  # Dm (high F)
        [46, 53, 62],  # Bbmaj7
        [43, 55, 62],  # Gm
        [45, 52, 61],  # A7
    ]
    arp_patterns = [
        [62, 65, 69, 74, 69, 65, 62, 57],
        [58, 62, 65, 70, 65, 62, 58, 53],
        [55, 58, 62, 67, 62, 58, 55, 50],
        [57, 61, 64, 69, 64, 61, 57, 52],
    ]

    bar_n = int(4 * beat_sec * SR)
    for b, chord in enumerate(chords):
        start = b * bar_n
        for midi in chord:
            pad = _render_pad_note(bar_n + int(0.3 * SR), midi_to_hz(midi), amp=0.14)
            end = min(n_total, start + len(pad))
            mix[start:end] += pad[: end - start]

        arp = arp_patterns[b % len(arp_patterns)]
        step_n = bar_n // 8
        for i, midi in enumerate(arp):
            s_idx = start + i * step_n
            pluck = _render_pluck(int(0.85 * SR), midi_to_hz(midi), amp=0.22, decay=3.2)
            end = min(n_total, s_idx + len(pluck))
            mix[s_idx:end] += pluck[: end - s_idx]

    stereo = add_simple_reverb(mix, wet=0.55)
    return _make_seamless_loop(stereo, tail_sec=tail_sec)


def _gen_battle_track(bpm: float, is_boss: bool) -> np.ndarray:
    beat_sec = 60.0 / bpm
    bars = 8
    total_sec = bars * 4 * beat_sec
    tail_sec = 0.8
    n_total = int((total_sec + tail_sec) * SR)
    mix = np.zeros(n_total, dtype=np.float64)

    # Dark Phrygian/Harmonic Minor progression
    roots = [38, 38, 39, 36, 38, 38, 41, 40] if is_boss else [38, 38, 41, 39, 38, 38, 36, 40]
    bar_n = int(4 * beat_sec * SR)
    eighth_n = bar_n // 8
    sixteenth_n = bar_n // 16

    for b, root in enumerate(roots):
        start = b * bar_n
        # Dark string power-fifth pad
        for offset, amp in [(0, 0.16), (7, 0.11), (12, 0.08)]:
            pad = _render_pad_note(bar_n + int(0.2 * SR), midi_to_hz(root + offset), amp=amp)
            end = min(n_total, start + len(pad))
            mix[start:end] += pad[: end - start]

        # Driving low ostinato pulses on 8th notes
        ostinato_steps = [0, 0, 7, 0, 3, 0, 7, 10] if is_boss else [0, 0, 7, 0, 0, 3, 7, 5]
        for i, semi in enumerate(ostinato_steps):
            s_idx = start + i * eighth_n
            hz = midi_to_hz(root + 12 + semi)
            note = _render_pluck(int(0.32 * SR), hz, amp=0.20, decay=7.5)
            end = min(n_total, s_idx + len(note))
            mix[s_idx:end] += note[: end - s_idx]

        # War drums / taiko hits
        drum_hits = [0, 3, 6, 8, 11, 14] if is_boss else [0, 4, 6, 10, 12]
        for step in drum_hits:
            s_idx = start + step * sixteenth_n
            pitch = 105.0 if step in (0, 8) else 82.0
            amp = 0.65 if step in (0, 8) else 0.42
            drum = _render_war_drum(int(0.36 * SR), pitch_hz=pitch, amp=amp)
            end = min(n_total, s_idx + len(drum))
            mix[s_idx:end] += drum[: end - s_idx]

        # Haunting high bell/melody motif on alternating bars
        if b % 2 == 1:
            lead_seq = [(0, 62), (2, 65), (4, 64), (6, 61)] if is_boss else [(0, 62), (3, 65), (6, 69)]
            for step, midi in lead_seq:
                s_idx = start + step * eighth_n
                lead = _render_pluck(int(0.65 * SR), midi_to_hz(midi), amp=0.20, decay=3.8)
                end = min(n_total, s_idx + len(lead))
                mix[s_idx:end] += lead[: end - s_idx]

    stereo = add_simple_reverb(np.tanh(mix * 1.15), wet=0.38)
    return _make_seamless_loop(stereo, tail_sec=tail_sec)


def gen_bgm_battle() -> np.ndarray:
    return _gen_battle_track(bpm=126.0, is_boss=False)


def gen_bgm_boss() -> np.ndarray:
    return _gen_battle_track(bpm=140.0, is_boss=True)


SFX_REGISTRY: Dict[str, Callable[[], np.ndarray]] = {
    "sfx_cue_parryable": gen_sfx_cue_parryable,
    "sfx_cue_unblockable": gen_sfx_cue_unblockable,
    "sfx_parry_clang": gen_sfx_parry_clang,
    "sfx_dodge_whoosh": gen_sfx_dodge_whoosh,
    "sfx_guard_break": gen_sfx_guard_break,
    "sfx_hit_light": gen_sfx_hit_light,
    "sfx_hit_heavy": gen_sfx_hit_heavy,
    "sfx_counter_slash": gen_sfx_counter_slash,
    "sfx_qte_perfect": gen_sfx_qte_perfect,
    "sfx_ui_click": gen_sfx_ui_click,
    "sfx_victory": gen_sfx_victory,
    "sfx_defeat": gen_sfx_defeat,
}

BGM_REGISTRY: Dict[str, Callable[[], np.ndarray]] = {
    "bgm_home": gen_bgm_home,
    "bgm_battle": gen_bgm_battle,
    "bgm_boss": gen_bgm_boss,
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Synthesize Blade Pulse Dark Fantasy SFX & BGM.")
    parser.add_argument("--output", default="assets/audio", help="Output audio root folder")
    parser.add_argument("--preset", choices=["all", "sfx", "bgm"], default="all")
    parser.add_argument("--only", nargs="*", help="Optional list of specific asset names to generate")
    args = parser.parse_args()

    out_root = Path(args.output)
    targets: List[str] = args.only if args.only else []

    if targets:
        for name in targets:
            if name in SFX_REGISTRY:
                write_wav(out_root / "sfx" / f"{name}.wav", SFX_REGISTRY[name](), peak_db=-1.0)
            elif name in BGM_REGISTRY:
                write_wav(out_root / "bgm" / f"{name}.wav", BGM_REGISTRY[name](), peak_db=-3.0)
            else:
                raise SystemExit(f"Unknown audio asset '{name}'. Available: {sorted(list(SFX_REGISTRY) + list(BGM_REGISTRY))}")
        return

    if args.preset in ("all", "sfx"):
        for name, fn in SFX_REGISTRY.items():
            write_wav(out_root / "sfx" / f"{name}.wav", fn(), peak_db=-1.0)
    if args.preset in ("all", "bgm"):
        for name, fn in BGM_REGISTRY.items():
            write_wav(out_root / "bgm" / f"{name}.wav", fn(), peak_db=-3.0)


if __name__ == "__main__":
    main()
