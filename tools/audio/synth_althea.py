#!/usr/bin/env python3
"""Sounds of Althea Cineris (the Amethyst Warden): recordings from Freesound (CC0, art_src/hero_althea/sound/, listed in its README.md) mixed into sounds of
her own: one recording takes the colour of another (cross), and a rough low voice made by code growls in every burst. One wav per cue of althea_cues.json.

  python3 tools/audio/synth_althea.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_cues.py wire <out folder> --manifest tools/audio/althea_cues.json

The owner's taste (2026-12-24): deep, bursting, "energy that growls", a flame out of a black hole. A burst is drawn in, opens in some 10 ms and roars down:
one that swells again after its peak or whose low body falls in pitch sounds like a bubble, one struck at once and gone in 0.15 s like a drum. Nothing rings.
Deterministic.
"""
import json
import subprocess
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "art_src" / "hero_althea" / "sound"
sys.path.insert(0, str(HERE))
from synth_cues import N, SR, band, finish, length_of, noise, place, write_wav  # noqa: E402
from synth_valeria import soft_end  # noqa: E402

BLOWS: set = {"ac_ward", "ac_pop", "ac_cleave", "ac_burst", "ac_shard", "ac_seal", "ac_whip", "ac_clamp", "ac_break", "ac_slam", "ac_cut", "ac_thorns", "ac_surge", "ac_doom", "ac_moon", "ac_pillar"}   # mixed hotter than the rest
# the recordings by what they are used for
FIRE_WALL, EXPLOSION, COMBUST, DEEP_EXPLOSION = 186932, 431174, 412558, 258195
SWOOSH, DEEP_WHOOSH, WHIP = 517877, 523978, 529925
CONCRETE, STONE, DEBRIS, CHAIN, CHAIN_DROP, SCRAPE = 321477, 513694, 703247, 536737, 167917, 530075
BREATH, RISER, PORTAL, DARK = 353147, 683667, 657653, 442825
_cache: dict = {}


def recording(i: int) -> np.ndarray:
    if i not in _cache:
        raw = subprocess.run(["gst-launch-1.0", "-q", "filesrc", f"location={SOURCE / f'{i}.mp3'}", "!", "decodebin", "!", "audioconvert", "!", "audioresample", "!",
                              f"audio/x-raw,format=S16LE,channels=1,rate={SR}", "!", "fdsink", "fd=1"], check=True, capture_output=True).stdout
        _cache[i] = np.frombuffer(raw, np.int16) / 32768.0
    return _cache[i]


def take(i: int, a: float, b: float, pitch: float = 1.0, lo: float = 0.0, hi: float = 0.0, attack: float = 0.004, tail: float = 0.08, tau: float = 0.0) -> np.ndarray:
    """Seconds a to b of a recording, played `pitch` times as fast (0.7 = lower and longer), its band kept to lo..hi, faded in over `attack` and out over
    `tail`; `tau` lets it die on its own (the room of the recording goes). Its loudest 50 ms sit at the same level whatever the recording."""
    x = recording(i)[int(a * SR):int(b * SR)]
    x = np.interp(np.arange(0, len(x) - 1, pitch), np.arange(len(x)), x)
    if lo or hi:
        x = band(x, lo, hi)
    if tau:
        x = x * np.exp(-np.arange(len(x)) / SR / tau)
    k, e = max(1, N(attack)), min(len(x), N(tail))
    x[:k] *= np.linspace(0, 1, k)
    x[-e:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, e))
    w = N(0.05)
    loud = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same").max())
    return x * 0.3 / (loud + 1e-9)


def _stft(x, n=2048, h=512):
    x = np.concatenate([np.zeros(n), x, np.zeros(n)])
    return np.array([np.fft.rfft(x[i:i + n] * np.hanning(n)) for i in range(0, len(x) - n, h)])


def _istft(S, size, n=2048, h=512):
    o, w = np.zeros(len(S) * h + n), np.zeros(len(S) * h + n)
    for i, f in enumerate(S):
        o[i * h:i * h + n] += np.fft.irfft(f, n) * np.hanning(n)
        w[i * h:i * h + n] += np.hanning(n) ** 2
    return (o / np.maximum(w, 1e-3))[n:n + size]


def cross(body, mouth, amount=1.0, smooth=24):
    """One sound spoken by another: the body keeps its grain and its timing, the mouth gives it its colour (its smoothed spectrum, frame by frame).
    Fire through a breath, an explosion through the black portal: something neither recording holds."""
    if len(mouth) < len(body):
        mouth = np.tile(mouth, len(body) // len(mouth) + 1)
    A, B = _stft(body), _stft(mouth[:len(body)])
    k = np.ones(smooth) / smooth
    def env(M):
        return np.array([np.convolve(np.abs(f), k, "same") for f in M]) + 1e-4
    ea, eb = env(A), env(B)
    g = (eb / eb.mean(1, keepdims=True)) / (ea / ea.mean(1, keepdims=True))
    x = _istft(A * np.clip(g, 0.05, 12) ** amount, len(body))
    w = N(0.05)
    return x * 0.3 / (np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same").max()) + 1e-9)


def back(x):
    """Played backwards: it is drawn in and stops dead."""
    return x[::-1].copy()


def shape(x, hold, tau, attack=0.0008):
    """One stroke: the sound's own swells are levelled out (a recording of a blast bubbles: "bop bop"), then it is struck once, held and let go."""
    w = N(0.02)
    e = np.sqrt(np.convolve(x ** 2, np.hanning(w) / np.hanning(w).sum(), "same") + 1e-7)
    t = np.arange(len(x)) / SR
    y = x / np.maximum(e, e.max() * 0.03) * np.exp(-np.maximum(t - hold, 0) / tau)
    k = max(1, N(attack))
    y[:k] *= np.linspace(0, 1, k)
    return y * 0.3


def tilt(x):
    """The recordings are mostly sub bass, which a phone cannot play: that is held back and the crack above 400 Hz brought up."""
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1.0)
    return np.fft.irfft(np.fft.rfft(x) * np.interp(np.log2(f), np.log2([40, 90, 160, 350, 700, 5000, 9000]), [0.18, 0.4, 0.8, 1.2, 2.3, 2.6, 1.8]), len(x))


def drive(x, amount=1.5, hold=0.09, tau=0.075):
    """A blow: its force held for `hold` seconds, then it dies in the same way whatever it is made of (dry)."""
    t = np.arange(len(x)) / SR
    return np.tanh(amount * 0.75 * tilt(x)) * np.exp(-np.maximum(t - hold - 0.25, 0) / (tau * 2.2))


def voidfire(a, b, pitch=0.9, attack=0.02, tail=0.15):
    """The flame comes out of a hole in the world. Fire spoken by the black portal, torn by the dark magic's flutter."""
    f = take(FIRE_WALL, 1.2 + a, 1.2 + b, pitch, attack=attack, tail=tail)
    x = cross(f, take(PORTAL, 1.6, 2.2, 1.0, 60, 6000), 0.45, 60)
    d = take(DARK, 0.2, 0.2 + (b - a) * 1.2, 1.2, 80, 4000, attack, tail)
    e = np.interp(np.arange(len(x)), np.arange(len(d)), np.abs(d))
    e = np.convolve(e, np.ones(441) / 441, "same")
    return x * (0.45 + 0.55 * e / (e.max() + 1e-9))


LEAD = 0.09   # seconds a blow is drawn in before it bursts; spec.py starts its cue that much earlier


def darken(x, f0, f1, tau):
    """A low pass that closes from f0 to f1 (Hz) as the sound goes on: the light goes out of the blast, the roar stays."""
    S = _stft(x)
    f = np.fft.rfftfreq(2048, 1 / SR)
    t = np.maximum(np.arange(len(S)) * 512 / SR - 2048 / SR, 0)
    fc = f1 + (f0 - f1) * np.exp(-t / tau)
    return _istft(S / (1 + (f[None, :] / fc[:, None]) ** 4), len(x))


def bloom(x, rise, hold, tau):
    """It opens instead of being hit: up over `rise`, held, then a long way down."""
    return shape(x, rise + hold, tau) * np.sin(np.minimum(np.arange(len(x)) / SR / rise, 1) * np.pi / 2) ** 1.5


def growl(L, r, base=52.0, bend=0.88):
    """The spell's own voice, deep and rough: beating low tones driven until they tear; they lean down a little, no falling kick, no ring."""
    t = np.arange(N(L)) / SR
    g = np.cumsum(base * (bend + (1 - bend) * np.exp(-t / 0.25)) * (1 + 0.012 * np.sin(2 * np.pi * 7.3 * t))) / SR * 2 * np.pi
    x = sum(np.sin(g * k + k) * a for k, a in ((1, .8), (1.06, .7), (1.5, .6), (2.03, .6), (3.02, .4), (4.11, .3)))
    n = band(noise(L, r), 30, 90)
    return band(np.tanh(2.6 * x * (0.7 + 0.6 * n / (np.abs(n).max() + 1e-9))), 60, 1800) * 0.3


def voidblast(L, r, size, lead=0.0):
    """Her blow, a spell bursting (the owner chose it, "energy that growls"): (drawn in for `lead` s,) it opens in some 10 ms instead of being struck, the growl
    in front and the fire torn by it, then it darkens and dies away."""
    o, k, B = np.zeros(N(L)), min(1.6, size ** 0.5), L - lead
    if lead:
        place(o, back(voidfire(0.0, lead * 1.6, 1.5, 0.004, lead * 0.9)) * 0.55, 0)
    n = min(B, 1.4)
    fire = take(FIRE_WALL, 1.2, 1.2 + n, 0.85, tail=0.05)[:N(B)]
    roar = take(DEEP_EXPLOSION, 0.3, 0.3 + n, 0.8, 55, 3000, 0.002, 0.05)[:N(B)]
    g = growl(B, r, 49)
    x = darken(cross(fire, take(PORTAL, 1.6, 2.3, 1.0, 60, 7000), 0.5, 40), 7000, 420, 0.13 * k)
    m = min(len(x), len(g))
    rough = 0.35 + 0.65 * np.abs(g[:m]) / (np.abs(g).max() + 1e-9)
    place(o, bloom(x[:m] * rough, 0.01, 0.06 * k, 0.13 * k) * 1.4, lead)
    place(o, bloom(g, 0.012, 0.07 * k, 0.15 * k) * 1.1, lead)
    place(o, bloom(darken(roar, 1800, 240, 0.12 * k), 0.018, 0.05 * k, 0.12 * k) * 0.8, lead)
    return o


def push(L, r, size=1.0):
    """The force of a throw: the growl alone, opened softly."""
    return bloom(growl(L, r, 55), 0.02, 0.03 * size, 0.06 * size)


def void(a, b, pitch=1.0, lo=60, hi=6000, attack=0.1, tail=0.15):
    """The hole itself: the portal's low voice, fluttering."""
    x = cross(take(PORTAL, a, b, pitch, lo, hi, attack, tail), take(DARK, 0.1, 1.2, 1.0), 0.4, 60)
    return x


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "ac_flick":   # the flame leaves the palm
        place(o, voidfire(0.05, 0.4, 1.1, 0.03, 0.18), 0)
    elif cid == "ac_pop":   # and bursts on the enemy
        o = drive(voidblast(L, r, 1.0, LEAD), 2.1)
    elif cid == "ac_gather":   # drawn together: the flame backwards
        place(o, back(voidfire(0.05, 0.42, 1.35, 0.03, 0.2)), 0)
    elif cid == "ac_crescent":   # a blade of flame thrown flat
        place(o, take(SWOOSH, 0.05, 0.5, 1.4, attack=0.02, tail=0.15) * 0.8, 0)
        place(o, voidfire(0.05, 0.42, 1.4, 0.03, 0.12), 0)
    elif cid == "ac_cleave":   # it goes through
        place(o, voidblast(L, r, 1.8, LEAD), 0)
        place(o, take(SWOOSH, 0.13, 0.4, 1.6, attack=0.004, tail=0.1) * 0.6, LEAD)
        o = drive(o, 2.2)
    elif cid == "ac_swell":   # the flame fed until it is a ball
        place(o, back(voidfire(0.05, 0.5, 1.05, 0.03, 0.4)), 0)
        place(o, take(RISER, 3.3, 4.0, 1.6, attack=0.3, tail=0.03, hi=2500) * 0.4, 0)
    elif cid == "ac_hurl":   # a heavy ball of fire pushed off
        place(o, voidfire(0.05, 0.55, 1.0, 0.012, 0.25) * 1.1, 0)
        place(o, take(DEEP_WHOOSH, 0.55, 0.9, 1.1, attack=0.02, tail=0.15) * 0.6, 0)
    elif cid == "ac_burst":   # it bursts and burns on
        o = drive(voidblast(L, r, 2.2, LEAD), 2.4)
    elif cid == "ac_tap":   # the staff's foot on stone, and the hole answers
        place(o, take(CONCRETE, 0.0, 0.055, 0.7, tail=0.03) * 0.9, 0)
        place(o, shape(take(STONE, 0.085, 0.25, 0.65, hi=3000), 0.02, 0.04) * 0.9, 0)
        place(o, push(L, r, 0.9) * 0.6, 0)
        place(o, voidfire(0.05, 0.35, 0.9, 0.03, 0.2) * 0.4, 0.02)
    elif cid == "ac_draught":   # air and flame turning round her, rising
        place(o, take(DEEP_WHOOSH, 0.25, 0.95, 1.15, attack=0.25, tail=0.08) * 0.7, 0)
        place(o, voidfire(0.0, 0.55, 0.95, 0.25, 0.08) * 0.9, 0)
    elif cid == "ac_ward":   # it closes round her: drawn in, then the shield bursts open
        o = drive(voidblast(L, r, 1.4, LEAD), 1.9)
    elif cid == "ac_bolt":   # a crystal torn loose and thrown
        place(o, take(SWOOSH, 0.1, 0.42, 1.7, attack=0.003, tail=0.1) * 0.8, 0)
        place(o, voidfire(0.05, 0.3, 1.5, 0.004, 0.1) * 0.6, 0)
        place(o, take(CONCRETE, 0.0, 0.05, 1.0, tail=0.03) * 0.4, 0)
    elif cid == "ac_shard":   # driven in: a dry crack of stone, and the spell in it
        place(o, voidblast(L, r, 0.6), 0)
        place(o, shape(take(STONE, 0.085, 0.3, 0.9), 0.02, 0.05) * 0.6, 0)
        o = drive(o, 1.8)
    elif cid == "ac_seal":   # the mark pressed into the enemy
        place(o, voidblast(L, r, 1.8), 0)
        place(o, bloom(growl(L, r, 40), 0.03, 0.12, 0.15) * 0.5, 0.01)
        o = drive(o, 2.0)
    elif cid == "ac_whip":   # the flame swung (its crack is at 0.17 s) and burning down
        place(o, take(SWOOSH, 0.02, 0.19, 1.0, attack=0.1, tail=0.02) * 0.8, 0)
        place(o, take(WHIP, 0.195, 0.4, 0.75, attack=0.001, tail=0.12) * 0.6, 0.17)
        place(o, voidblast(L - 0.17, r, 0.7) * 1.0, 0.17)
        o = drive(o, 1.7, 0.25)
    elif cid == "ac_links":   # chains dragged up out of the hole, dull
        place(o, take(CHAIN, 0.15, 0.62, 0.65, 120, 1900, 0.05, 0.12), 0)
        place(o, take(CHAIN_DROP, 0.1, 0.5, 0.55, 100, 1400, 0.1, 0.15) * 0.7, 0)
        place(o, void(0.1, 0.55, 0.9, 60, 1200, 0.1, 0.2) * 0.5, 0)
    elif cid == "ac_strain":   # drawn taut: the owner's metal scrape, dropped under its screech
        place(o, take(SCRAPE, 0.3, 0.52, 0.68, 110, 3600, 0.04, 0.05) * 1.2, 0)
        place(o, take(SCRAPE, 0.45, 0.6, 0.45, 90, 1500, 0.05, 0.05) * 0.7, 0)
    elif cid == "ac_clamp":   # pulled tight
        place(o, voidblast(L, r, 0.8), 0)
        place(o, take(CHAIN_DROP, 0.44, 0.75, 0.6, 90, 1500, 0.004, 0.12, 0.08) * 0.6, 0)
        o = drive(o, 1.8)
    elif cid == "ac_break":   # chains and all
        place(o, voidblast(L, r, 2.0, LEAD), 0)
        place(o, take(CHAIN_DROP, 0.44, 0.95, 0.7, 120, 2000, 0.006, 0.2, 0.12) * 0.45, LEAD)
        o = drive(o, 2.1)
    elif cid == "ac_slam":   # the last beat: the ground answers
        place(o, voidblast(L, r, 2.4), 0)
        place(o, bloom(take(DEEP_EXPLOSION, 1.0, 1.6, 0.8, 50, 700), 0.02, 0.1, 0.12) * 0.8, 0)
        o = drive(o, 2.2)
    elif cid == "ac_float":   # the circle lifts her: warm air, the flame low and slow
        place(o, take(DEEP_WHOOSH, 0.2, 1.3, 1.4, attack=0.3, tail=0.3) * 0.7, 0)
        place(o, voidfire(0.0, 0.75, 0.85, 0.25, 0.35) * 0.7, 0.03)
        place(o, take(BREATH, 0.4, 1.3, 1.0, attack=0.2, tail=0.35) * 0.35, 0.05)
    elif cid == "ac_absorb":   # the life goes in: one thick beat of flame
        place(o, shape(voidfire(0.05, 0.42, 0.75, 0.02, 0.2), 0.08, 0.1, 0.02) * 1.0, 0.02)
        place(o, push(0.3, r, 1.0) * 0.5, 0.02)
    elif cid == "ac_kindle":   # the flame sent out sets into the mirror
        place(o, back(voidfire(0.05, 0.36, 1.3, 0.03, 0.2)) * 0.9, 0)
        place(o, take(STONE, 0.085, 0.25, 1.0, attack=0.002, tail=0.1) * 0.6, L - 0.17)
    elif cid == "ac_beam":   # it fires
        place(o, voidfire(0.05, 0.5, 1.35, 0.002, 0.15) * 1.1, 0)
        place(o, take(COMBUST, 0.53, 0.8, 1.2, attack=0.002, tau=0.1) * 0.7, 0)
        place(o, push(0.25, r, 1.2) * 0.7, 0)
    elif cid == "ac_rift":   # the air torn open in four places
        place(o, take(DEBRIS, 0.05, 0.7, 1.0, 90, 4500, 0.001, 0.25, 0.22) * 0.7, 0)
        place(o, voidfire(0.0, 0.45, 0.75, 0.01, 0.3) * 0.8, 0)
        place(o, voidblast(L, r, 1.4) * 0.6, 0)
    elif cid == "ac_cut":   # a short blow among many
        place(o, voidblast(L, r, 0.45), 0)
        place(o, take(SWOOSH, 0.12, 0.35, 1.8, attack=0.002, tail=0.08) * 0.7, 0)
        o = drive(o, 1.9)
    elif cid == "ac_thorns":   # the ring of thorns bursts and breaks up
        place(o, voidblast(L, r, 2.3, LEAD), 0)
        place(o, take(DEBRIS, 0.07, 0.8, 0.95, 60, 6000, 0.008, 0.3, 0.2) * 0.7, LEAD)
        o = drive(o, 2.3)
    elif cid == "ac_wave":   # a wave of moon and fire rolls off her palm
        place(o, take(DEEP_WHOOSH, 0.35, 1.0, 1.5, attack=0.03, tail=0.15) * 0.8, 0)
        place(o, voidfire(0.05, 0.55, 0.95, 0.01, 0.2) * 1.0, 0)
        place(o, push(0.25, r, 1.0) * 0.5, 0)
    elif cid == "ac_drain":   # the life drawn home, breath by breath
        for i in range(4):
            place(o, take(BREATH, 0.5, 0.95, 1.4 - 0.12 * i, attack=0.12, tail=0.1) * (0.25 + 0.08 * i), i * L * 0.19)
        place(o, back(voidfire(0.0, 0.6, 1.0, 0.05, 0.4)) * 0.8, 0)
    elif cid == "ac_omen":   # the sky opens, the moon comes up: the hole's own voice, swelling
        place(o, void(0.1, 1.2, 1.3, 110, 3500, 0.25, 0.3) * 1.0, 0)
        place(o, take(RISER, 2.9, 3.9, 1.5, attack=0.3, tail=0.2, hi=2200) * 0.45, 0)
    elif cid == "ac_fall":   # a burning stone comes down (it lands at the end)
        x = take(FIRE_WALL, 1.1, 1.75, 1.0, attack=0.2, tail=0.02)
        t = np.linspace(0, 1, N(L))
        place(o, cross(np.interp(t ** 0.8 * (len(x) - 1) * 0.6, np.arange(len(x)), x), take(PORTAL, 1.6, 2.2, 1.0, 60, 6000), 0.45, 60) * t ** 1.2, 0)
        place(o, take(DEEP_WHOOSH, 0.4, 0.4 + L, 1.0, attack=L * 0.7, tail=0.03) * 0.6, 0)
    elif cid == "ac_surge":   # the pyre leaps higher
        place(o, voidblast(L, r, 0.9), 0)
        place(o, bloom(voidfire(0.0, 0.45, 0.95, 0.004, 0.2), 0.01, 0.08, 0.1) * 0.8, 0)
        o = drive(o, 1.9)
    elif cid == "ac_inhale":   # the fire falls into the black sun: everything backwards, cut dead
        place(o, back(voidfire(0.0, L * 0.85, 0.8, 0.02, L * 0.6)) * 1.1, 0)
        place(o, back(take(EXPLOSION, 0.02, 0.36, 0.9, tau=0.14)) * 0.5, max(0, L - 0.38))
    elif cid == "ac_doom":   # the largest burst
        place(o, voidblast(L, r, 2.6, LEAD) * 1.1, 0)
        place(o, bloom(take(DEEP_EXPLOSION, 0.9, 1.7, 0.75, 50, 1200), 0.02, 0.16, 0.2) * 0.8, LEAD)
        place(o, bloom(voidfire(0.0, 0.75, 0.75, 0.05, 0.5), 0.05, 0.15, 0.22) * 0.5, LEAD + 0.05)
        o = drive(o, 2.5, 0.35, 0.2)
    elif cid == "ac_moon":   # the moon itself goes through: a long tearing edge, then the weight
        place(o, voidblast(L, r, 2.6, LEAD) * 1.1, 0)
        place(o, take(SWOOSH, 0.12, 0.5, 1.0, attack=0.004, tail=0.15) * 0.8, LEAD)
        place(o, bloom(voidfire(0.0, 0.7, 1.1, 0.01, 0.4), 0.01, 0.12, 0.2) * 0.6, LEAD)
        o = drive(o, 2.5, 0.35, 0.2)
    elif cid == "ac_pillar":   # a column of fire stands on the enemy
        place(o, voidblast(L, r, 2.0), 0)
        place(o, bloom(voidfire(0.0, 0.9, 0.85, 0.03, 0.4), 0.03, 0.3, 0.2) * 1.0, 0)
        place(o, bloom(growl(L, r, 44), 0.05, 0.35, 0.2) * 0.6, 0)
        o = drive(o, 2.0, 0.5, 0.15)
    else:
        raise SystemExit(f"no recipe for cue '{cid}'")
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
        if cue.get("source") or (only and cue["id"] not in only):   # ac_parry: synth_althea_parry.py makes it
            continue
        r = np.random.default_rng(zlib.crc32(("althea:" + cue["id"]).encode()))
        x = build(cue["id"], length_of(cue), r)
        x = soft_end(x if cue["id"] in BLOWS else tilt(x))
        write_wav(out / f"{cue['id']}.wav", finish(x, cue["id"], -11.0 if cue["id"] in BLOWS else -15.0))
        done += 1
    print(f"made {done} cue(s) into {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
