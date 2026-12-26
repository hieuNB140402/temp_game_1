#!/usr/bin/env python3
"""What the enemies' sounds share: their recordings (Freesound, CC0, art_src/enemy_sounds/, listed in its README.md; the heroes' folders after it) and the
tools that make a throat out of them. Every synth_<enemy>.py mixes its cues with these and calls main().

The owner's taste (2026-12-24): deep, forceful, dry; each enemy its own voice; normals lean, elites heavier, the boss heaviest. A blade never carries an
explosion, nothing rings, nothing echoes, no footsteps in a run."""
import json
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import synth_aldric as steel  # noqa: E402
import synth_althea as mix  # noqa: E402
from synth_aldric import armour, clear, cut, dried, rock, shear  # noqa: E402,F401
from synth_althea import back, bloom, cross, darken, shape, take, tilt  # noqa: E402,F401
from synth_cues import N, SR, band, finish, length_of, noise, place, write_wav  # noqa: E402,F401
from synth_valeria import soft_end  # noqa: E402,F401

FOLDERS = [HERE.parents[1] / "art_src" / f / "" for f in ("enemy_auremont/sound", "enemy_azkarn/sound", "enemy_syzareth/sound", "enemy_sounds", "enemy_cantor/sound", "enemy_bloodmail/sound", "hero_aldric/sound", "hero_althea/sound")]
_recording = mix.recording


def recording(i: int) -> np.ndarray:
    mix.SOURCE = next(f for f in FOLDERS if (f / f"{i}.mp3").exists())
    return _recording(i)


mix.recording = recording


def grain(L, r, lo=18.0, hi=55.0, depth=0.7):
    """A rough envelope: the rattle of a throat, or stone that slips and catches."""
    n = np.abs(band(noise(L, r), lo, hi))
    return 1 - depth + depth * n / (np.percentile(n, 95) + 1e-9)


def swell(L, up, down, power=1.0):
    """0 to 1 over `up` seconds, then down over the last `down`."""
    t = np.arange(N(L)) / SR
    return np.minimum(np.minimum(t / up, 1), np.minimum((L - t) / down, 1)).clip(0) ** power


def fit(x, L):
    n = N(L)
    return x[:n] if len(x) >= n else np.pad(x, (0, n - len(x)))


def bend(x, a, b):
    """The voice falls (or rises): played at speed a at its start and b at its end."""
    speed = np.linspace(a, b, int(len(x) / ((a + b) / 2)))
    p = np.cumsum(speed)
    p = p[p < len(x) - 1]
    return np.interp(p, np.arange(len(x)), x)


def level(x, to=0.3):
    w = N(0.05)
    return x * to / (np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same").max()) + 1e-9)


def under(L, r, base=46.0, fall=0.8, breath=0.5):
    """What stands behind an enemy's voice: a second throat far below it, torn and fluttering, and the black portal breathing through it. It opens softly and
    leans down; driven, so that a phone still plays its overtones."""
    g = mix.growl(L, r, base, fall)
    v = fit(mix.void(0.6, 0.6 + L * 0.8 + 0.1, 0.7, 60, 1600, 0.03, 0.1), L)
    x = level(np.tanh(3.0 * tilt(g) + 2.0 * g)) + breath * level(v)
    return darken(fit(x, L), 1500, 420, max(0.1, L * 0.5))


def weight(L, size=1.0, hold=0.06, tau=0.05):
    """The mass behind a blow, not a bang: the low end of a deep explosion, held and let go, driven until it speaks at 100 to 250 Hz."""
    x = shape(take(258195, 0.0, 1.2, 0.7, 38, 480), hold * size, tau * size, 0.004)
    return fit(np.tanh(3.2 * tilt(x) + 3.0 * x), L)


def edge(L, size=1.0, pitch=0.9):
    """The steel itself: hard, dry and bright, there at once and gone before it can ring. A click of iron in front, a torn stroke behind it."""
    o = np.zeros(N(L))
    place(o, take(733887, 0.0, 0.3, pitch, 900, 9000, 0.0003, 0.05, 0.028 * size), 0, 1.2)
    place(o, shape(take(434896, 0.03, 0.4, pitch, 1200, 9000), 0.022, 0.035 * size, 0.0004), 0, 1.0)
    place(o, take(530075, 0.55, 0.9, 1.15 * pitch, 1500, 8000, 0.001, 0.1, 0.045 * size), 0.006, 0.7)
    place(o, shape(take(332058, 0.03, 0.4, pitch, 400, 5000), 0.012, 0.025, 0.0004), 0, 0.9)
    place(o, shape(band(take(733887, 0.0, 0.25, pitch * 1.25, 1800, 9500, 0.0002), 2000, 9000), 0.006, 0.012, 0.0002), 0, 1.6)   # the snap
    return np.tanh(2.8 * o) * 0.5


def strike(x, blade, at, gain=1.0, duck=0.7):
    """The blade goes in front: whatever else sounds at second `at` steps back for some 60 ms, so the steel is heard bare."""
    t = np.arange(len(x)) / SR - at
    x = x * (1 - duck * np.where(t < -0.012, 0.0, np.where(t < 0, 1 + t / 0.012, np.exp(-np.maximum(t - 0.045, 0) / 0.03))))
    place(x, blade, at, gain)
    return x


def haunt(L, at, r, pitch=0.7, tail=0.16, scream=0.6):
    """The wind of a blade that is not only wind: a low swoosh spoken by whispers, and a far scream dragged along with it. It is drawn in up to second `at`
    (the blow), and what is left of it slips away behind."""
    air = fit(take(475135, 0.0, 0.0 + 1.0 * pitch, pitch, 200, 5000, 0.01, 0.05), L)
    ghost = cross(air + 0.35 * noise(L, r) * 0.1, take(234044, 0.8, 1.25, 0.72, 250, 6000), 1.0, 18)
    cry = fit(bend(take(469141, 1.8, 1.8 + 2.2 * L, 1.0, 300, 4500, 0.02, 0.05), 0.75, 0.5), L)
    t = np.arange(N(L)) / SR
    e = np.where(t < at, (t / at) ** 2.2, np.exp(-(t - at) / tail))
    x = level(ghost) + scream * level(cry) * grain(L, r, 10, 30, 0.6)
    return level(fit(x, L)) * e


def throat(rec, a, L, r, pitch=(0.8, 0.65), rough=0.7, lo=60, hi=2000, rattle=(16, 48), drive=2.6):
    """An enemy's voice out of a recording (from second `a`), bent from one speed to the other, driven until it tears, rattling."""
    a = min(a, max(0.0, len(recording(rec)) / SR - L * max(pitch) - 0.1))   # never past the recording's end
    g = fit(bend(take(rec, a, a + L * max(pitch) + 0.1, 1.0, 50, 6000, 0.01, 0.05), *pitch), L)
    return level(band(np.tanh(drive * tilt(g) + 1.2 * g), lo, hi) * grain(L, r, *rattle, rough))


def blade(L, r, at=0.2, air=0.95, size=1.0, pitch=1.05, steel=1.65, ghost=0.9, tail=0.26, cry=0.8, body=None, hold=0.12):
    """The cut the owner chose on the Gargoyle: the wind is drawn in and whispers, the hard edge goes in front at second `at`, the weight comes behind it, the
    ghost slips away. `body` (what the weapon is made of, or what it breaks) sounds from the blow on; everything but the ghost is dry."""
    o = np.zeros(N(L))
    place(o, take(475135, 0.04, 0.6, air, 70, 2400, 0.02, 0.16), max(0.0, at - 0.1), 0.8)
    place(o, weight(min(L - at, 0.3 + 0.1 * size), 0.8 * size), at, 0.5)
    place(o, armour(min(L - at, 0.4), r, 1.2 * size, 0.35), at, 0.55)
    if body is not None:
        place(o, body, at)
    o = dried(o, at + hold, 0.085)
    place(o, haunt(L, at, r, 0.8 * air, tail, cry), 0, ghost)
    return strike(o, edge(0.3, 1.0 + 0.25 * size, pitch), at, steel, 0.45)


def bare(x, k=2.0, low=0.7):
    """Opens a dark sound up for a phone's speaker: everything over some 450 Hz k times as strong, the sub bass held back."""
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1.0)
    return np.fft.irfft(np.fft.rfft(x) * np.interp(np.log2(f), np.log2([50, 130, 300, 600, 5000, 10000]), [low, low, 1.0, k, k, k * 0.6]), len(x))


def torn(x, L, r, bite=0.8, rip=0.3, demon=1.0, ghost=0.25, speed=0.5):
    """Makes a voice monstrous: it breaks out hard, the throat tears over it, a demon speaks the same roar an octave down, and there are souls in the breath."""
    t = np.arange(len(x)) / SR
    x = level(x) * (1 + bite * np.exp(-t / 0.08))
    o = x + demon * throat(515856, 0.25, L, r, (speed, speed * 0.8), 0.9, 45, 1500, (12, 34), 3.0)
    tear = band(np.tanh(7.0 * x), 800, 3600) * grain(L, r, 45, 120, 0.95)
    o = o + rip * level(tear)
    o = o + ghost * level(fit(take(211872, 1.2, 1.2 + L * 0.5 + 0.05, 0.5, 200, 3500, 0.05, 0.15), L))
    f = np.maximum(np.fft.rfftfreq(len(o), 1 / SR), 1.0)   # a wide chest: the body (70 to 260 Hz) forward, the middle back
    o = np.fft.irfft(np.fft.rfft(o) * np.interp(np.log2(f), np.log2([40, 70, 260, 520, 1500, 4000]), [1.2, 2.6, 2.2, 1.0, 0.75, 0.7]), len(o))
    return np.tanh(1.3 * level(o, 0.4)) * 0.9


def main(name: str, manifest: str, build, loud: set, soft: set) -> int:
    if len(sys.argv) < 2:
        print(sys.modules["__main__"].__doc__)
        return 2
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    only, done = set(sys.argv[2:]), 0
    for cue in json.loads((HERE / manifest).read_text(encoding="utf-8"))["cues"]:
        cid = cue["id"]
        if only and cid not in only:
            continue
        x = build(cid, length_of(cue), np.random.default_rng(zlib.crc32(f"{name}:{cid}".encode())))
        write_wav(out / f"{cid}.wav", finish(soft_end(x), cid, -11.0 if cid in loud else -17.0 if cid in soft else -14.0))
        done += 1
    print(f"mixed {done} cue(s) into {out}")
    return 0
