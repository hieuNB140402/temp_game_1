#!/usr/bin/env python3
"""Sounds of the Kobold Mage: a small, spiteful throat with something large behind it, and a fire that is alive. He mutters, the flame is drawn into the staff out of a
hole in the world, leaves with a rush and opens on the hero with a growl (never struck like a drum, never swelling again like a bubble).
His two spells (Task 20.182) are coal from the burner: the draught of a furnace, coal ground together, coal that breaks with fire opening in it and drops. Little above 3 kHz.
Recordings and tools: beast_kit.py.

  python3 tools/audio/synth_kobold.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/kobold_cues.json
"""
import sys

import numpy as np
import synth_althea as mix
from beast_kit import N, back, bare, bloom, cross, darken, dried, edge, fit, grain, haunt, level, main, place, rock, shape, swell, take, throat, under, weight

MUTTER, SHRIEK, DEATH, SNARL = 442817, 202100, 249813, 442815
SHORT_FIRE, FLASH, LIT, FIRE_WALL = 267887, 539972, 260555, 186932
WHISPER, ROCK, DEBRIS, CLANK, WOOD = 438989, 524312, 703247, 616492, 385966
LEAD = 0.09   # a burst is drawn in this long before it opens: its cues start that much earlier


def voice(L, r, rec=SNARL, a=0.0, pitch=(0.8, 0.7), rough=0.6, dark=0.5):
    """A goblin's rasp, whispered over, and the thing that lends him the fire underneath."""
    v = throat(rec, a, L, r, pitch, rough, 130, 3400, (26, 70), 2.2)
    w = level(fit(take(WHISPER, 0.5 + a, 0.5 + a + L, 0.85, 500, 5000, 0.02, 0.08), L))
    return v + 0.22 * w + dark * level(under(L, r, 58, 0.85, 0.5))


def flame(L, a=0.1, pitch=0.8, hi=5200):
    """Fire that speaks: a torn flame with the whispers in it."""
    f = fit(mix.voidfire(a, a + L * pitch + 0.1, pitch, 0.02, 0.12), L)
    return level(cross(f, take(WHISPER, 0.4, 2.0, 0.7, 150, 6000), 0.6, 30)) if hi > 3000 else level(darken(f, hi, hi * 0.5, 0.3))


def crackle(L, r, rate=60):
    """Sparks and splinters: short dry ticks out of the falling debris, thinning out."""
    x = fit(take(DEBRIS, 0.1, 0.1 + L, 1.25, 900, 7000, 0.005, L * 0.6), L)
    return level(x) * np.exp(-np.arange(N(L)) / 44100 / (L * 0.4))


def burst(L, r, size):
    """The ball opens on him: drawn in, a hard torn front, the growl, the fire going dark."""
    o = np.zeros(N(L))
    place(o, mix.voidblast(L, r, size, LEAD), 0, 1.0)
    place(o, bloom(fit(take(SHORT_FIRE, 0.04, 0.9, 0.8, 80, 6000, 0.002, 0.1), L - LEAD), 0.008, 0.07 * size, 0.09 * size), LEAD, 0.8)
    place(o, weight(L - LEAD, 0.9 * size), LEAD, 0.35)
    place(o, edge(0.25, 0.8, 0.85), LEAD, 0.6)
    place(o, crackle(L - LEAD, r), LEAD + 0.02, 0.4)
    return bare(o, 3.2, 0.6)


def draught(L, r, a=0.1, pitch=0.7, hi=2600):
    """The breath of a furnace: a broad, low fire that pulls, uneven, without hiss."""
    f = fit(np.concatenate([take(157616, a, a + 1.0, pitch, 240, hi, 0.05, 0.15), take(260555, 0.1, 0.9, pitch, 220, hi, 0.05, 0.15)]), L)
    low = fit(take(186932, 0.2, 1.4, pitch, 60, 240, 0.05, 0.2), L); return level(level(level(f) + 0.45 * level(low)) * grain(L, r, 6, 19, 0.45))


def coals(L, r, tau=0.2, a=0.6, pitch=0.7):
    """Pieces of coal dropping and rolling: thick, dry, many, never one clean knock."""
    x = level(fit(take(DEBRIS, a, a + L * pitch + 0.05, pitch, 160, 3400, 0.01, 0.1), L)) + 0.7 * level(fit(take(109360, 0.9 + a * 0.3, 0.9 + a * 0.3 + L * 0.6 + 0.05, 0.62, 110, 2600, 0.01, 0.1), L))
    return level(x) * np.exp(-np.arange(N(L)) / 44100 / tau)


def breaks(L, r, size=1.0):
    """A coal bursts on him: it is crushed (a broad, crumbling stroke, some 0.05 s long), the fire that was in it opens, the pieces drop."""
    o = np.zeros(N(L)); c = np.zeros(N(0.6)); place(c, shape(take(524312, 0.0, 0.7, 0.82, 180, 3800, 0.003), 0.045 * size, 0.045 * size, 0.003), 0, 1.0); place(c, shape(take(166118, 2.86, 3.3, 0.7, 150, 3200, 0.003), 0.04 * size, 0.05 * size, 0.004), 0, 0.8)
    place(o, np.tanh(2.0 * c) * 0.7, 0, 1.1); place(o, bloom(fit(take(539972, 0.02, 0.9, 0.62, 70, 3200, 0.004, 0.1), L), 0.03, 0.09 * size, 0.09 * size), 0.012, 1.0); place(o, weight(min(L, 0.5), 1.0 * size), 0.002, 0.55); place(o, coals(L - 0.1, r, 0.16 * size), 0.1, 0.5 * size ** 0.5); return o


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    if cid == "kob_chant":   # he mutters to the staff
        place(o, voice(L, r, MUTTER, 0.05, (0.72, 0.82), 0.7, 0.6) * swell(L, 0.08, 0.2), 0)
    elif cid == "kob_charge":   # the flame drawn out of the air into the staff
        place(o, back(flame(L, 0.1, 1.0)) * swell(L, L * 0.9, 0.03, 1.8), 0, 1.0)
        place(o, back(under(L, r, 60, 0.7, 0.8)) * swell(L, L * 0.9, 0.04, 1.4), 0, 0.5)
    elif cid == "kob_cast":   # the draught pulls once and throws: a gulp of fire with soot in it, its body where a phone can still play it
        f = fit(take(260555, 0.05, 0.75, 0.72, 260, 3000, 0.01, 0.12), L); g = fit(take(539972, 0.02, 0.8, 0.6, 240, 2600, 0.01, 0.12), L)
        place(o, bloom(level(f) + 0.7 * level(g), 0.03, 0.09, 0.08), 0, 1.4)
        place(o, take(475135, 0.05, 0.6, 0.85, 220, 2600, 0.015, 0.2), 0, 0.9)
        place(o, mix.push(L, r, 1.0), 0, 0.16)
    elif cid == "kob_orb":   # coal and soot are wound together out of the air, faster and thicker for 0.55 s; the mass closes with one soft crush, and the seams begin to burn
        t = np.arange(N(0.62)) / 44100; up = np.clip(t / 0.52, 0, 1) ** 1.8 * np.clip((0.62 - t) / 0.1, 0, 1)
        grind = level(fit(take(DEBRIS, 0.5, 1.1, 0.85, 200, 3200, 0.02, 0.05), 0.62)) + 0.8 * level(fit(take(222521, 1.4, 2.0, 0.9, 180, 2600, 0.02, 0.05), 0.62))
        place(o, grind * up, 0, 0.75); place(o, draught(0.62, r, 0.1, 0.8, 2400) * up, 0, 0.55)
        c = np.zeros(N(0.6)); place(c, shape(take(524312, 0.0, 0.6, 0.6, 130, 2400, 0.02), 0.07, 0.09, 0.02), 0, 1.0); place(c, shape(take(109360, 0.0, 0.8, 0.55, 80, 1900, 0.02), 0.07, 0.1, 0.02), 0, 0.9)
        place(o, c, 0.5, 0.75)
        place(o, draught(L - 0.5, r, 0.1, 0.6) * swell(L - 0.5, 0.18, 0.4), 0.5, 0.7)
    elif cid == "kob_burst":   # the coal meets him LEAD s in
        place(o, swell(LEAD, LEAD * 0.9, 0.008, 1.6) * draught(LEAD, r, 0.3, 0.9), 0, 0.35)
        place(o, breaks(L - LEAD, r, 1.0), LEAD, 1.0)
        o = dried(o, LEAD + 0.3, 0.12)
    elif cid == "kob_burst_big":   # the whole load: crushed, a wall of fire, and coals that go on dropping and rolling
        place(o, swell(LEAD, LEAD * 0.9, 0.008, 1.6) * draught(LEAD, r, 0.3, 0.8), 0, 0.4)
        place(o, breaks(L - LEAD, r, 1.7), LEAD, 1.0)
        place(o, rock(L - LEAD, r, 1.3), LEAD, 0.45)
        place(o, breaks(L - LEAD - 0.07, r, 0.9), LEAD + 0.07, 0.5)
        place(o, coals(L - LEAD - 0.14, r, 0.34, 0.2, 0.6), LEAD + 0.14, 0.75)
    elif cid == "kob_comet":   # he shrieks it on: the mass cracks through, tears loose 0.1 s in and comes down with all its fire behind it
        place(o, shape(take(222521, 1.6, 2.2, 0.85, 160, 3000, 0.004), 0.08, 0.07, 0.004), 0.0, 0.9)
        place(o, shape(take(524312, 0.0, 0.6, 0.7, 160, 3000, 0.003), 0.05, 0.06, 0.003), 0.09, 0.8)
        x = draught(L - 0.08, r, 0.2, 0.62, 3000); t = np.arange(len(x)) / 44100; place(o, x * (t / t[-1]) ** 0.7 * np.where(t > t[-1] - 0.04, (t[-1] - t) / 0.04, 1), 0.08, 1.2)
        place(o, voice(0.3, r, SHRIEK, 0.62, (0.8, 0.95), 0.4, 0.3) * swell(0.3, 0.02, 0.15), 0.0, 0.4)
    elif cid == "kob_hurt":
        place(o, voice(L, r, SHRIEK, 0.62, (1.0, 0.72), 0.4, 0.4) * swell(L, 0.01, L * 0.75), 0, 1.0)
        place(o, shape(take(WOOD, 0.18, 0.5, 0.85, 150, 3000), 0.015, 0.03), 0, 0.4)
    elif cid == "kob_groan":   # Break: he totters, his legs go (0.6 s), he hangs on the staff
        place(o, voice(0.75, r, SNARL, 0.1, (0.85, 0.55), 0.8, 0.8) * swell(0.75, 0.03, 0.4), 0.03, 1.0)
        place(o, weight(L - 0.55, 0.8), 0.56, 0.7)
        place(o, shape(take(CLANK, 0.1, 0.4, 0.5, 200, 2800), 0.012, 0.025), 0.57, 0.3)
        place(o, take(DEBRIS, 0.1, 0.5, 1.0, 200, 3000, 0.01, 0.2, 0.08), 0.58, 0.3)
    elif cid == "kob_rise":   # up the staff, a snap of the jaws, the staff thumped down (0.62 s): the flame flares up
        place(o, voice(0.55, r, MUTTER, 0.1, (0.65, 0.95), 0.7, 0.7) * swell(0.55, 0.25, 0.1), 0, 0.8)
        place(o, shape(take(CLANK, 0.1, 0.4, 0.45, 160, 2400), 0.02, 0.03), 0.6, 0.6)
        place(o, weight(0.3, 0.7), 0.6, 0.5)
        place(o, bloom(flame(L - 0.6, 0.2, 0.9), 0.03, 0.08, 0.09), 0.6, 0.9)
    elif cid == "kob_shriek":   # the last of him: a shriek that falls into the other voice
        place(o, voice(0.7, r, DEATH, 0.45, (0.85, 0.5), 0.5, 0.5) * swell(0.7, 0.01, 0.35), 0, 1.0)
        place(o, under(L - 0.15, r, 54, 0.6, 0.9) * swell(L - 0.15, 0.15, 0.4), 0.15, 0.7)
    elif cid == "kob_douse":   # the staff goes over; its flame dies in smoke
        place(o, shape(take(CLANK, 0.1, 0.45, 0.48, 180, 2800), 0.012, 0.03), 0, 0.8)
        place(o, shape(take(WOOD, 0.18, 0.5, 0.6, 120, 2400), 0.02, 0.03), 0.1, 0.5)
        x = take(438989, 0.6, 0.6 + L, 0.6, 1200, 7000, 0.05, L * 0.6)
        place(o, x * np.exp(-np.arange(len(x)) / 44100 / 0.16), 0.06, 0.45)
    elif cid == "kob_ash":   # his own fire comes out from under the robe and burns him down
        place(o, bloom(flame(L, 0.0, 0.62), 0.12, 0.5, 0.3), 0, 1.0)
        place(o, mix.voidblast(0.9, r, 1.2, 0.0), 0.04, 0.5)
        place(o, under(L, r, 46, 0.65, 1.0) * swell(L, 0.2, 0.7), 0, 0.7)
        place(o, crackle(L, r), 0.1, 0.6)
        o = bare(o, 1.8, 0.75)
        place(o, haunt(L, 0.5, r, 0.6, 0.35, 1.2), 0, 0.4)
    else:
        raise SystemExit(f"no recipe for cue '{cid}'")
    return o


if __name__ == "__main__":
    sys.exit(main("kobold", "kobold_cues.json", build, {"kob_burst", "kob_burst_big"}, {"kob_chant", "kob_charge", "kob_orb", "kob_hurt", "kob_douse"}))
