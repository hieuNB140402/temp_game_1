#!/usr/bin/env python3
"""Sounds of Aldric Veyr (the Eclipse Bastion): recordings from Freesound (CC0, art_src/hero_aldric/sound/, listed in its README.md) and the owner's own slash
(slpash_2), lowered and thickened, mixed into sounds of his: a heavy longsword, a tower shield, plate, breaking stone. One wav per cue of aldric_cues.json.

  python3 tools/audio/synth_aldric.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_cues.py wire <out folder> --manifest tools/audio/aldric_cues.json

Since Task 20.178 only 14 of these are still in the game: his parry, his entrance and the cutscenes. His moves are synth_aldric_skills.py: do not wire aldric_cues.json again.

The owner's taste: deep, heavy, bursting, dry. Steel is short and dull (it never rings), a cut ends softly, a blow has one stroke and no hall behind it.
Deterministic.
"""
import json
import subprocess
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "art_src" / "hero_aldric" / "sound"
sys.path.insert(0, str(HERE))
import synth_althea as mix  # noqa: E402
from synth_althea import shape, take, tilt  # noqa: E402
from synth_cues import N, SR, band, finish, length_of, place, write_wav  # noqa: E402
from synth_valeria import soft_end  # noqa: E402

mix.SOURCE = SOURCE
SLASH, PARRY = "slpash_2", "parry_khien"
THUD, SWORD, SWORD_B, ANVIL, COLLIDE, CLANK, IRON = 640204, 733887, 434896, 841804, 332058, 616492, 589621
LOW_SWOOSH, DEEP_WHOOSH, SCRAPE = 475135, 523978, 530075
QUAKE, GATE, GATE_B, COLLAPSE, COLLAPSE_B, THUNDER, CROWD = 431859, 528264, 530061, 712918, 845932, 475094, 764158
ROCK, FALL, DEBRIS, DEEP_EXPLOSION, FIREBALL = 524312, 109360, 703247, 258195, 431174
HUGE = {"al_hammer", "al_verdict"}
QUIET = {"al_rush", "al_drag", "al_cut", "al_upcut", "al_plough", "al_land", "al_gather", "al_charge", "al_forge", "al_dim", "al_blades", "al_roar"}   # everything else is a blow and is mixed hotter


def _owner(name: str) -> np.ndarray:
    raw = subprocess.run(["gst-launch-1.0", "-q", "filesrc", f"location={SOURCE / (name + '.m4a')}", "!", "decodebin", "!", "audioconvert", "!", "audioresample", "!",
                          f"audio/x-raw,format=S16LE,channels=1,rate={SR}", "!", "fdsink", "fd=1"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.int16) / 32768.0


def cut(L, r, pitch=0.74, weight=1.0, start=0.0):
    """The owner's slash, played lower and slower, on a bed of deep wind: a long, heavy blade. Its own end stops short, so it is let die away."""
    x = _owner(SLASH)
    x = x[int(start * SR):]
    x = np.interp(np.arange(0, len(x) - 1, pitch), np.arange(len(x)), x)
    e = min(len(x), N(0.24))
    x = x.copy()
    x[-e:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, e))
    o = np.zeros(N(L))
    place(o, band(x, 110, 7500) * 0.9 / np.abs(x).max(), 0)
    place(o, take(LOW_SWOOSH, 0.06, 0.62, 0.8, 70, 900, 0.03, 0.2), 0.0, 0.7 * weight)
    return o


def clear(x, dip=0.42):
    """The muddy band (170 to 480 Hz) taken down, the rest left alone."""
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1.0)
    return np.fft.irfft(np.fft.rfft(x) * np.interp(np.log2(f), np.log2([110, 190, 420, 700]), [1.0, dip, dip, 1.0]), len(x))


def shear(size=1.0):
    """Steel through plate: a bright, torn stroke, over before it can ring."""
    o = np.zeros(N(0.45))
    place(o, shape(take(SWORD_B, 0.03, 0.45, 0.8, 900, 7500), 0.03, 0.05 * size), 0, 1.0)
    place(o, take(SWORD, 0.0, 0.4, 0.72, 1200, 8000, 0.0008, 0.1, 0.04 * size), 0, 0.8)
    place(o, take(SCRAPE, 0.55, 0.85, 1.05, 1300, 6500, 0.002, 0.1, 0.05 * size), 0.012, 0.5)
    return o


def armour(L, r, size=1.0, boom=1.0):
    """A blade or a shield into plate: a stroke of iron with the weight of the man behind it. The body (a deep explosion, driven so a phone speaker carries
    it) is held some 0.1 s and dies; the mud between body and steel is taken out, and the steel is torn, not struck: neither a drum nor a bell."""
    o = np.zeros(N(L))
    low = shape(take(DEEP_EXPLOSION, 0.0, 0.9, 0.84, 45, 900), 0.06 + 0.03 * size, 0.035 + 0.02 * size, 0.003)
    place(o, np.tanh(2.8 * tilt(low) + 2.2 * low), 0, 0.6 * size ** 0.5 * boom)
    thud = shape(take(THUD, 0.35, 0.75, 0.95, 45, 700), 0.05, 0.05)
    place(o, np.tanh(3.2 * tilt(thud) + 1.6 * thud), 0, 0.5)
    place(o, shape(take(ANVIL, 0.0, 0.6, 0.55, 110, 1900), 0.03, 0.04 * size), 0, 1.1)
    place(o, shape(take(COLLIDE, 0.03, 0.6, 0.75, 130, 4200), 0.04, 0.05 * size), 0.002, 1.1)
    place(o, take(DEBRIS, 0.0, 0.7, 0.9, 500, 4500, 0.04, 0.3, 0.1 * size), 0.04, 0.22 * size)
    o = clear(o)
    place(o, shear(size), 0, 0.95)
    return o


def rock(L, r, size=1.0):
    """Stone bursting: one deep stroke, then slabs and grit that fall and stop."""
    o = np.zeros(N(L))
    low = shape(take(DEEP_EXPLOSION, 0.0, 1.0, 0.9, 40, 1200), 0.07 * size, 0.09 * size, 0.004)
    place(o, np.tanh(2.6 * tilt(low) + low), 0, 0.6 * size)
    place(o, take(ROCK, 0.0, 0.9, 0.66, 90, 3600, 0.001, 0.3, 0.13 * size), 0, 0.95)
    place(o, take(DEBRIS, 0.0, 1.1, 0.8, 140, 4200, 0.05, 0.35, 0.22 * size), 0.05, 0.4 * size)
    return o


def shield(L, r, size=1.0):
    """The tower shield into a body: broad, dull iron. More iron and wood than explosion, so it is a wall that hits, not a gun."""
    o = np.zeros(N(L))
    low = shape(take(DEEP_EXPLOSION, 0.0, 0.8, 0.95, 45, 800), 0.05 * size, 0.045 * size, 0.003)
    place(o, np.tanh(2.6 * tilt(low) + 2.0 * low), 0, 0.42 * size)
    thud = shape(take(THUD, 0.35, 0.75, 0.85, 45, 900), 0.06, 0.06 * size)
    place(o, np.tanh(3.4 * tilt(thud) + 1.8 * thud), 0, 0.65)
    place(o, shape(take(IRON, 0.05, 0.6, 0.8, 80, 2600), 0.05, 0.07 * size), 0, 1.1)
    place(o, shape(take(ANVIL, 0.0, 0.6, 0.4, 90, 1200), 0.02, 0.04 * size), 0, 1.0)
    place(o, shape(take(COLLIDE, 0.03, 0.6, 0.66, 150, 3400), 0.04, 0.055 * size), 0.002, 1.0)
    return clear(o, 0.55)


def grind(L, r, pitch=0.7, gain=1.0):
    """Iron and boots ploughing the stone."""
    o = np.zeros(N(L))
    place(o, take(SCRAPE, 0.1, 0.1 + min(1.0, L * pitch), pitch, 160, 3200, 0.03, L * 0.45), 0, 0.6 * gain)
    place(o, take(DEBRIS, 0.0, min(1.8, L), 1.0, 150, 3000, 0.04, L * 0.5), 0, 0.6 * gain)
    place(o, take(QUAKE, 1.0, 1.0 + L, 1.0, 45, 500, 0.03, L * 0.5), 0, 0.5 * gain)
    return o


def rumble(L, rise, a=1.0, hi=600):
    """The ground speaks: swells over `rise` seconds and goes."""
    x = take(QUAKE, a, a + L, 1.0, 40, hi, max(0.01, rise), max(0.05, (L - rise) * 0.8))
    return np.tanh(1.8 * tilt(x) + 1.5 * x)


def gathered(L, r, pitch=0.8):
    """Drawn in to him: wind that swells, and closes with a dull weight. Nothing glitters."""
    o = np.zeros(N(L))
    x = take(DEEP_WHOOSH, 0.0, 0.8, pitch, 80, 2200, 0.02, 0.05)[::-1]
    k = N(L * 0.62)
    x = x[-k:] if len(x) > k else x
    x = x * np.linspace(0.0, 1.0, len(x)) ** 1.6
    place(o, x, L * 0.62 - len(x) / SR, 1.0)
    place(o, shield(L * 0.38, r, 0.8), L * 0.62, 0.45)
    return o


# seconds a cue keeps its force, then how fast it dies (the owner: no echo behind a blow)
DRY = {"al_counter_hit": (0.11, 0.035), "al_thrust": (0.17, 0.045), "al_tear": (0.24, 0.05), "al_bash_big": (0.11, 0.06), "al_heave": (0.17, 0.07), "al_lance": (0.2, 0.08),
       "al_plough": (0.2, 0.06), "al_spears": (0.18, 0.055), "al_wall": (0.3, 0.09), "al_hammer": (0.26, 0.1), "al_crush": (0.22, 0.13), "al_heaven_blow": (0.2, 0.12),
       "al_tower": (0.28, 0.12), "al_ruin": (0.42, 0.16), "al_molten": (0.26, 0.14), "al_pillar": (0.34, 0.18), "al_verdict": (0.55, 0.2), "al_city": (0.36, 0.06), "al_fortress": (0.55, 0.12)}


def dried(x, hold, tau):
    t = np.arange(len(x)) / SR
    return x * np.exp(-np.maximum(t - hold, 0) / tau)


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "al_parry":   # the owner's shield parry as it is, without the silence before it
        x = _owner(PARRY)
        x = x[max(0, int(np.argmax(np.abs(x) > 0.08 * np.abs(x).max())) - N(0.004)):]
        place(o, x / np.abs(x).max(), 0)
        return soft_end(o)
    elif cid == "al_rush":   # the wind of a heavy run; no boots (the owner wants the steps hardly heard), only the last one, far below
        place(o, take(DEEP_WHOOSH, 0.0, 0.7, 1.0, 70, 1100, 0.14, 0.18), 0.0, 0.5)
        place(o, shape(take(IRON, 0.06, 0.3, 0.8, 90, 900), 0.02, 0.03, 0.006), 0.31, 0.12)
    elif cid == "al_cut":
        place(o, cut(L, r), 0)
    elif cid == "al_upcut":   # deeper, with more wind: the blade torn up from the floor
        place(o, cut(L, r, 0.68, 1.2), 0)
    elif cid == "al_hit":
        place(o, armour(L, r, 1.4), 0)
    elif cid == "al_counter_hit":   # on the frame of the blow: the cut itself, and steel into plate. No explosion in it: it sounded like a cannon
        place(o, cut(L, r, 0.8, 0.5, 0.12), 0, 1.0)
        place(o, armour(min(L, 0.4), r, 0.95, 0.3), 0, 0.85)
    elif cid == "al_drag":   # the point ploughs the stone behind him
        place(o, take(SCRAPE, 0.1, 0.9, 0.72, 180, 3800, 0.06, 0.12), 0, 0.7)
        place(o, take(FALL, 0.02, 0.6, 0.9, 120, 2500, 0.05, 0.15), 0.02, 0.45)
    elif cid == "al_rip_armour":   # plate torn off, the floor bursts under the enemy
        place(o, armour(L, r, 1.5), 0, 0.9)
        place(o, take(SCRAPE, 0.5, 0.95, 0.95, 300, 4200, 0.002, 0.15, 0.09), 0.01, 0.4)
        place(o, rock(L, r, 1.1), 0.02, 0.95)
    elif cid == "al_thrust":   # a straight, short rush of air, and the point goes through
        place(o, take(LOW_SWOOSH, 0.1, 0.5, 1.5, 120, 2600, 0.01, 0.1), 0, 0.7)
        place(o, armour(L - 0.07, r, 1.15, 0.6), 0.07, 0.95)
        place(o, shear(1.5), 0.07, 0.45)
    elif cid == "al_tear":   # the blade wrenched round and torn out
        place(o, cut(L, r, 0.84, 0.7), 0, 0.8)
        place(o, take(SCRAPE, 0.45, 0.9, 0.9, 350, 4200, 0.02, 0.15, 0.1), 0.08, 0.5)
        place(o, armour(0.4, r, 0.9, 0.3), 0.17, 0.6)
    elif cid == "al_bash":
        place(o, shield(L, r, 1.2), 0)
    elif cid == "al_bash_big":
        place(o, shield(L, r, 1.7), 0)
        place(o, rock(L, r, 0.8), 0.01, 0.5)
    elif cid == "al_heave":   # the shield swung up from the hip, the enemy with it, the floor after them
        place(o, take(LOW_SWOOSH, 0.05, 0.7, 0.9, 70, 1600, 0.02, 0.2), 0, 0.8)
        place(o, shield(L - 0.05, r, 1.2), 0.05, 0.8)
        place(o, rock(L - 0.07, r, 0.9), 0.07, 0.75)
    elif cid == "al_slam":   # the shield's point into the floor
        place(o, shield(L, r, 1.6), 0, 0.9)
        place(o, rock(L, r, 1.4), 0.008, 1.0)
    elif cid == "al_plough":
        place(o, grind(L, r), 0)
    elif cid == "al_land":   # a body in armour comes down
        place(o, shape(take(IRON, 0.05, 0.5, 0.72, 70, 1500), 0.04, 0.05), 0, 0.9)
        place(o, take(DEBRIS, 0.1, 0.6, 1.0, 200, 3000, 0.01, 0.2, 0.08), 0.01, 0.35)
    elif cid == "al_pommel":   # a knock on a helmet: hard, dull, short
        place(o, shield(L, r, 0.85), 0, 0.9)
        place(o, take(CLANK, 0.1, 0.4, 0.42, 220, 2600, 0.0008, 0.05, 0.035), 0, 0.7)
    elif cid == "al_lance":   # the last thrust: goes through, and the floor splits on behind the enemy
        place(o, take(LOW_SWOOSH, 0.1, 0.6, 1.2, 90, 2200, 0.01, 0.15), 0, 0.8)
        place(o, armour(L - 0.07, r, 1.6, 0.8), 0.07, 0.9)
        place(o, rock(L - 0.1, r, 1.5), 0.1, 0.9)
    elif cid == "al_peaks":   # the mountains push up out of the floor
        place(o, rumble(L, 0.1, 1.2, 700), 0, 0.5)
        for i in range(4):
            place(o, take([ROCK, FALL, ROCK, FALL][i], [0.0, 0.0, 0.2, 0.5][i], [0.7, 0.6, 0.8, 1.1][i], [0.7, 0.8, 0.6, 0.7][i], 80, 3000, 0.012, 0.25, 0.12), 0.02 + 0.08 * i, 0.75)
    elif cid == "al_crush":   # stone and man broken under one chop
        place(o, armour(L, r, 1.7, 0.7), 0, 0.7)
        place(o, rock(L, r, 2.0), 0, 1.1)
        place(o, take(COLLAPSE_B, 0.5, 0.5 + L, 1.0, 120, 4000, 0.03, 0.5, 0.35), 0.04, 0.55)
    elif cid in ("al_fortress", "al_city"):   # walls and towers rise and lock
        place(o, rumble(L, 0.2, 1.0, 700), 0, 0.6)
        place(o, take(COLLAPSE_B, 1.0, 1.0 + L, 0.8, 90, 2600, 0.06, L * 0.6), 0.02, 0.75)
        for t, g in ((0.03, 1.0), (0.2, 0.8), (0.38, 1.0))[:3 if L > 0.8 else 2]:   # al_city stops short: a beat of silence before the last blow
            place(o, shape(take(GATE_B, 0.0, 0.5, 0.8, 60, 1800), 0.05, 0.07), t, 0.7 * g)
            place(o, shape(take(ROCK, 0.0, 0.5, 0.6, 90, 2600), 0.03, 0.06), t, 0.6 * g)
    elif cid == "al_gather":
        place(o, gathered(L, r), 0)
    elif cid == "al_wall":   # the fallen stand up and stamp their iron shields down
        for t, g in ((0.0, 1.0), (0.055, 0.7), (0.11, 0.85), (0.17, 0.6)):
            place(o, shield(0.6, r, 1.1), t, 0.6 * g)
        place(o, rock(L, r, 1.5), 0.0, 0.8)
        place(o, shape(take(GATE, 0.0, 0.7, 0.8, 60, 1500), 0.08, 0.1), 0.0, 0.6)
    elif cid == "al_spears":   # six points out of the wall, all but together
        for i in range(6):
            t = [0.0, 0.018, 0.03, 0.05, 0.068, 0.09][i]
            place(o, take(LOW_SWOOSH, 0.12, 0.4, 1.5 + 0.08 * i, 150, 2800, 0.01, 0.08), t, 0.3)
            place(o, armour(0.4, r, 0.8, 0.2), t + 0.04, 0.42)
        place(o, armour(L - 0.05, r, 1.5, 0.6), 0.05, 0.6)
    elif cid == "al_roar":   # the order answers: men, deep and many, and the shields stamped down once
        x = take(CROWD, 0.55, 0.55 + L * 0.72, 0.72, 110, 3200, 0.05, L * 0.45)
        place(o, x, 0, 1.0)
        place(o, take(CROWD, 3.0, 3.0 + L * 0.6, 0.6, 90, 1800, 0.08, L * 0.5), 0.02, 0.8)
        place(o, rumble(L, 0.1, 2.0, 400), 0, 0.3)
        place(o, shield(0.6, r, 1.3), 0.0, 0.45)
    elif cid == "al_charge":   # the line runs: a rolling ground, voices in it, no single boots
        place(o, rumble(L, L * 0.6, 3.0, 700), 0, 0.7)
        place(o, take(CROWD, 5.0, 5.0 + L * 0.72, 0.72, 110, 2600, L * 0.4, L * 0.4), 0, 0.6)
    elif cid == "al_tower":   # the first tower falls on him
        place(o, shape(take(COLLAPSE_B, 0.3, 1.6, 0.85, 60, 3600), 0.18, 0.17, 0.004), 0, 1.2)
        place(o, rock(L, r, 1.5), 0, 0.95)
    elif cid == "al_ruin":   # the second one comes down floor by floor on his head
        place(o, rock(L, r, 2.0), 0, 1.0)
        for i, t in enumerate((0.0, 0.11, 0.23)):
            place(o, shape(take(COLLAPSE_B, 1.0 + i, 2.4 + i, 0.8, 60, 3400), 0.12, 0.16, 0.004), t, [1.1, 0.85, 0.7][i])
        place(o, take(COLLAPSE, 0.5, 1.9, 1.0, 45, 900, 0.01, 0.8, 0.4), 0, 0.5)
    elif cid == "al_forge":   # the furnace wakes behind them: a low, hot breath
        place(o, take(FIREBALL, 0.0, 1.0, 0.5, 60, 1100, 0.2, L * 0.5), 0, 0.7)
        place(o, rumble(L, 0.25, 1.5, 400), 0, 0.35)
    elif cid == "al_hammer":   # the great hammer on the anvil, with a man between: mass, not a bell. The mass comes down in three weights at once
        place(o, shield(L, r, 2.4), 0, 1.0)
        place(o, shape(take(ANVIL, 0.0, 0.9, 0.26, 60, 800), 0.1, 0.1), 0, 1.7)
        place(o, shape(take(COLLIDE, 0.03, 0.8, 0.42, 90, 1500), 0.12, 0.1), 0, 1.3)
        place(o, shape(take(GATE_B, 0.2, 1.4, 0.7, 50, 1100), 0.14, 0.12), 0.006, 1.2)
        low = shape(take(DEEP_EXPLOSION, 0.0, 1.0, 0.66, 40, 500), 0.16, 0.09, 0.003)
        place(o, np.tanh(3.0 * tilt(low) + 2.6 * low), 0, 0.9)
        place(o, rock(L, r, 1.6), 0.004, 0.7)
    elif cid == "al_molten":   # the anvil splits, molten iron goes up
        place(o, rock(L, r, 1.7), 0, 0.9)
        place(o, shape(take(FIREBALL, 0.0, 1.4, 0.7, 90, 4200), 0.16, 0.2, 0.012), 0.01, 1.0)
    elif cid == "al_blades":   # the swords of the fallen come up out of the floor round him: iron drawn along stone, deep, one after the other
        place(o, rumble(L, 0.18, 1.6, 500), 0, 0.55)
        for i in range(5):
            t = [0.0, 0.05, 0.09, 0.15, 0.2][i]
            place(o, take(SCRAPE, 0.12 + 0.13 * i, 0.42 + 0.13 * i, 0.5 + 0.05 * i, 140, 2600, 0.03, 0.12, 0.07), t, 0.55)
            place(o, shape(take(ROCK, 0.05 * i, 0.4 + 0.05 * i, 0.7, 110, 2600), 0.03, 0.05), t, 0.45)
        place(o, shape(take(IRON, 0.05, 0.5, 0.62, 80, 1400), 0.05, 0.06), 0.27, 0.7)
    elif cid == "al_heaven_blow":   # the great sword nails him to the ground
        place(o, armour(L, r, 1.9, 0.9), 0, 0.8)
        place(o, shape(take(THUNDER, 0.1, 1.4, 0.8, 60, 5200), 0.1, 0.14, 0.002), 0, 0.9)
        place(o, rock(L, r, 2.1), 0, 1.0)
    elif cid == "al_pillar":   # sword, wall and giant break into ash: one dull break, then a dry rush of grains drawn away to him. No light, no roar
        place(o, rock(L, r, 1.5), 0, 0.9)
        place(o, shape(take(COLLAPSE_B, 0.5, 0.5 + L, 0.9, 120, 5200), 0.12, 0.20, 0.004), 0.0, 0.9)
        place(o, take(DEBRIS, 0.1, 0.1 + L * 0.8, 1.15, 500, 6500, 0.06, L * 0.5, 0.3), 0.03, 0.45)
        place(o, take(DEEP_WHOOSH, 0.0, 0.8, 0.8, 80, 1800, 0.05, 0.3), 0.06, 0.6)
    elif cid == "al_dim":   # the sky darkens, the ash begins to fall
        place(o, rumble(L, L * 0.55, 1.0, 420), 0, 0.8)
        place(o, take(THUNDER, 1.0, 1.0 + L * 0.6, 0.6, 45, 500, L * 0.5, L * 0.4), 0, 0.5)
    elif cid == "al_giant_cut":   # the giant's sword: his own cut, an octave down
        place(o, cut(L, r, 0.5, 1.6), 0)
    elif cid == "al_verdict":   # the giant's blade through city, enemy and floor
        place(o, armour(L, r, 2.4, 1.0), 0, 0.9)
        low = shape(take(DEEP_EXPLOSION, 0.0, 1.4, 0.6, 38, 520), 0.28, 0.16, 0.003)
        place(o, np.tanh(3.0 * tilt(low) + 2.6 * low), 0, 1.0)
        place(o, rock(L, r, 2.6), 0, 1.2)
        place(o, shape(take(THUNDER, 0.1, 1.6, 0.66, 60, 4200), 0.16, 0.18, 0.002), 0, 0.8)
        for i, t in enumerate((0.02, 0.17)):
            place(o, shape(take(COLLAPSE_B, 0.3 + 1.4 * i, 2.0 + 1.4 * i, 0.72, 60, 3600), 0.2, 0.22, 0.004), t, 1.2 - 0.3 * i)
    else:
        raise SystemExit(f"no recipe for cue '{cid}'")
    return soft_end(dried(o, *DRY[cid]) if cid in DRY else o)


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[2:])
    done = 0
    for cue in json.loads((HERE / "aldric_cues.json").read_text(encoding="utf-8"))["cues"]:
        if only and cue["id"] not in only:
            continue
        r = np.random.default_rng(zlib.crc32(("aldric:" + cue["id"]).encode()))
        write_wav(out / f"{cue['id']}.wav", finish(build(cue["id"], length_of(cue), r), cue["id"], -8.0 if cue["id"] in HUGE else -16.0 if cue["id"] in QUIET else -11.0))
        done += 1
    print(f"mixed {done} cue(s) into {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
