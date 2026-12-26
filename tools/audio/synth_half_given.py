#!/usr/bin/env python3
"""Sounds of the Half-Given, a normal enemy: a man cut half way through who will not let it be finished. No iron rings and no fire: he is flesh, breath and black blood. What is his alone is `rend`: something wet and strong torn open, with the air
sucked into it the moment before; the cut on his chest sounds so, the doors of Finish It, and the one that takes him at the end. His blood gets up with a surge and a stab (`stand`). The sword goes through in one even glide with the weight behind it
(Azkarn's cut, the owner's "sweet" one). His voice is a man's groan under a beast's growl, always short of breath. Tools: beast_kit.py; every recording is CC0 and was in the project already.

  python3 tools/audio/synth_half_given.py <out folder> [cue id ...]     (needs numpy and GStreamer)
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/half_given_cues.json
"""
import sys

import numpy as np
import beast_kit as kit
from beast_kit import N, SR, back, band, bare, bend, fit, grain, level, main, noise, place, shape, swell
from synth_azkarn import dull, glide, halves, heavy

HUFF, GROWL, GROAN, GASP = 867549, 368255, 594010, 798649
ANVIL, THUD, SLAM, BEND, SCRAPE = 841804, 640204, 591380, 556714, 530075
FIRE, WALL, FLASH, BALL, TORCH, SNUFF, HISS = 157616, 186932, 539972, 431174, 249809, 491178, 412558
QUAKE, CRACK, DEBRIS, STONE, GRIND = 531862, 222521, 703247, 524312, 347149
AIR, DEEPAIR, SUCK, STAB, GUT, WET, STEP = 475135, 523978, 453850, 385966, 530919, 521958, 813056


def real(i, a, L, pitch=1.0, lo=60, hi=8000):
    """Seconds a.. of a recording at `pitch`, L long; a cut past its end slides back into it."""
    n = len(kit.recording(i)) / SR; w = min(L * pitch + 0.02, n - 0.01); a = max(0.0, min(a, n - w - 0.005)); return level(fit(kit.take(i, a, a + w, pitch, lo, hi, 0.0008, 0.03), L))


def t_(L): return np.arange(N(L)) / SR
def huff(L, a=0.0, p0=0.72, p1=0.6): return level(fit(bend(real(HUFF, a, L * max(p0, p1) + 0.1, 1.0, 70, 5200), p0, p1), L))          # his breath: bellows
def voice(L, r, a=0.3, p0=0.95, p1=0.72):
    """His throat, that has breathed smoke for a life: a deep growl torn open, a man's groan in it."""
    m = max(p0, p1); x = level(fit(bend(real(GROWL, a, L * m + 0.1, 1.0, 45, 4000), p0, p1), L)); y = level(fit(bend(real(GROAN, 0.0, L * m + 0.1, 0.8, 70, 4000), p0, p1), L)); return level((x + 0.75 * y + 0.5 * level(band(np.tanh(4.5 * (x + y)), 320, 2400))) * grain(L, r, 16, 42, 0.4))


def quake(L, size=1.0): return level(shape(real(QUAKE, 0.0, L, 0.95, 48, 4800), 0.09 * size, 0.12 * size, 0.0015) + 0.6 * real(CRACK, 1.4, L, 1.0, 80, 5500) * swell(L, 0.004, L * 0.8))
def rubble(L, a=0.0, pitch=0.8): return level(real(DEBRIS, a, L, pitch, 140, 5000) + 0.5 * real(STONE, 0.1, L, 0.7, 90, 3200))
def tread(pitch=0.8): return shape(real(STEP, 0.52, 0.4, pitch, 50, 2400), 0.10, 0.09, 0.004)
def wind(at, pitch=0.7, power=2.4): return level(real(AIR, 0.0, at, pitch, 90, 3400) + 0.8 * real(DEEPAIR, max(0.0, 0.72 - at * pitch), at, pitch, 60, 3000)) * swell(at, at * 0.95, 0.01, power)


def pant(L, a=0.5, pitch=0.8): return level(real(GASP, a, L, pitch, 100, 4600) + 0.5 * real(HUFF, a, L, 0.8, 90, 4000))


def suck(at, pitch=0.8, power=2.6):
    """The air goes to the place where it will open: nothing, then all of it, and a blink of silence."""
    return level(real(SUCK, 0.6, at, pitch, 80, 3200) + 0.6 * back(real(GUT, 0.0, at, 0.6, 120, 3000))) * swell(at, at * 0.94, 0.008, power)


def rend(L, r, size=1.0, pitch=0.62):
    """Hide and flesh torn along a line: wet, thick, quick to begin with and slower at the end; a hollow behind it as large as `size`."""
    w = 0.10 + 0.07 * size; a = shape(real(GUT, 0.0, L, pitch, 80, 3600), w, 0.09 * size, 0.003); b = shape(real(GUT, 0.35, L, pitch * 1.25, 160, 4600) * grain(L, r, 26, 70, 0.8), w * 0.8, 0.08, 0.003); c = shape(real(WET, 0.0, L, 0.5, 70, 2200), w, 0.10 * size, 0.004)
    return level(np.tanh(1.8 * (level(a) + 0.7 * level(b) + 0.6 * level(c) + 0.55 * size * level(heavy(L, size)))))


def patter(L, r, n=9, pitch=0.7, first=0.0, over=0.22):
    """Heavy drops, and more of them together, coming down on stone."""
    o = np.zeros(N(L))
    for k in range(n): q = first + over * (k / n) ** 1.3 + r.uniform(0, 0.012); q < L - 0.15 and place(o, shape(real(WET, r.uniform(0, 0.12), 0.14, pitch * r.uniform(0.8, 1.3), 110, 3400), 0.018, 0.03, 0.002), q, r.uniform(0.5, 1.0) * (1.0 if k < 5 else 0.6))
    return o


def cut(L, r, at, size=1.0, pitch=0.8, lead=0.9):
    """The sword through him at second `at`: the wind leans in, the edge glides, the halves and the weight drop behind it."""
    B = L - at; o = np.zeros(N(L)); b = np.zeros(N(B)); g = 0.10 + 0.03 * size; d = 0.055 + 0.015 * size; place(o, wind(at + 0.003, 0.5 + 0.3 * pitch), 0, lead)
    place(b, heavy(B - d, size), d, 1.25); place(b, halves(B - d, 0.7 + 0.2 * size, pitch), d, 1.6); place(b, shape(real(GUT, 0.1, B, 0.7, 90, 3000), 0.05, 0.06, 0.003), d, 0.5); place(b, glide(B, pitch, g), 0, 1.7); place(o, b, at); return np.tanh(1.25 * o / max(1e-6, float(np.abs(o).max())))


def stand(L, r, at, n=5, size=1.0, pitch=0.8):
    """Blood gets up at second `at`: it draws itself together, surges, and every blade of it stabs."""
    B = L - at; o = np.zeros(N(L)); place(o, suck(at, 0.9, 2.0), 0, 0.7); place(o, level(back(real(WET, 0.0, at, 0.5, 80, 2600))) * swell(at, at * 0.95, 0.01, 1.8), 0, 0.7)
    place(o, rend(B, r, 0.7 * size, pitch * 0.85), at, 0.95); place(o, heavy(B, size), at + 0.004, 1.0)
    for k in range(n): place(o, shape(real(STAB, 0.2, 0.3, pitch * (0.8 + 0.09 * (k * 2 % 5)), 90, 3600), 0.035, 0.05, 0.002), at + 0.018 * k, 0.8 if k else 1.0)
    return np.tanh(1.2 * o / max(1e-6, float(np.abs(o).max())))


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L)); full = lambda x, g=1.0, at=0.0: place(o, x, at, g)
    if cid == "hg_sink":        # he goes down under the sword, short of breath; the bound at 0.40
        full(pant(0.4) * swell(0.4, 0.2, 0.12), 0.9); full(voice(0.3, r, 0.4, 0.7, 0.95) * swell(0.3, 0.2, 0.04), 0.7, 0.14); full(tread(0.8), 0.9, 0.40); full(shape(real(GRIND, 0.2, 0.25, 0.8, 110, 2800), 0.05, 0.05, 0.003), 0.4, 0.40); full(wind(0.28, 0.65, 1.2), 0.55, 0.42)
    elif cid == "hg_hew":       # 160 ms in: out of the air, through him and into the stone
        full(cut(L, r, 0.16, 1.6, 0.72, 1.1), 1.3); R = L - 0.21; full(quake(R, 1.2), 0.9, 0.21); full(level(heavy(R, 1.4)), 0.8, 0.21); full(rubble(R, 0.0, 0.85) * swell(R, 0.05, R * 0.7), 0.4, 0.23); full(voice(0.5, r, 1.4, 1.1, 0.75) * swell(0.5, 0.03, 0.34), 0.7, 0.10)
    elif cid == "hg_wrench":    # both hands, the blade fast in the stone
        full(voice(L, r, 0.5, 0.75, 1.05) * swell(L, L * 0.85, 0.04, 1.2), 0.9); full(level(real(GRIND, 0.15, L, 0.62, 80, 2800)) * swell(L, L * 0.85, 0.03), 0.6)
    elif cid == "hg_rip":       # 50 ms in it leaves the stone, at 140 ms it is through him again
        full(quake(L - 0.05, 0.6), 0.6, 0.05); full(rubble(L - 0.06, 0.3) * swell(L - 0.06, 0.02, L * 0.6), 0.4, 0.06); full(cut(L, r, 0.14, 1.2, 0.92), 1.2); full(voice(0.45, r, 2.2, 1.1, 0.85) * swell(0.45, 0.02, 0.3), 0.55, 0.08)
    elif cid == "hg_land":      # back on his place, on bent legs
        full(tread(0.75), 1.0); full(tread(0.88), 0.7, 0.05); full(pant(0.4, 1.0) * swell(0.4, 0.1, 0.2), 0.45, 0.10)
    elif cid == "hg_draw":      # the edge drawn along his own cut
        full(level(real(GUT, 0.1, L, 0.5, 90, 3000) * grain(L, r, 14, 40, 0.6)) * swell(L, L * 0.5, 0.12), 0.9); full(level(dull(real(SCRAPE, 0.1, L, 0.4, 130, 2600), 1700, 0.12)) * swell(L, 0.1, 0.12), 0.35); full(voice(L, r, 1.0, 0.8, 1.1) * swell(L, L * 0.75, 0.05), 0.9)
    elif cid == "hg_fling":     # 120 ms in it leaves the blade, and comes down all round the hero
        full(wind(0.123, 0.9), 1.0); full(shape(real(WET, 0.0, L - 0.12, 0.6, 80, 3400), 0.07, 0.08, 0.003), 1.0, 0.12); full(level(heavy(0.4, 0.7)), 0.5, 0.12); full(patter(L - 0.30, r, 13), 1.1, 0.30)
    elif cid == "hg_rise":      # 130 ms in: from before him
        full(stand(L, r, 0.13, 5, 1.0, 0.92), 1.2); full(voice(0.35, r, 1.0, 0.95, 0.8) * swell(0.35, 0.05, 0.2), 0.45, 0.04)
    elif cid == "hg_turn_up":   # 130 ms in: from behind
        full(stand(L, r, 0.13, 5, 1.1, 0.78), 1.2); full(wind(0.14, 0.8), 0.4)
    elif cid == "hg_gather":    # he goes down; what is left on the floor runs together under the hero
        full(voice(L, r, 0.4, 0.6, 0.95) * swell(L, L * 0.9, 0.012, 1.3), 0.8); full(level(back(real(WET, 0.0, L, 0.42, 80, 2400))) * swell(L, L * 0.95, 0.01, 1.8), 0.9); full(suck(L, 0.7), 0.7)
    elif cid == "hg_great":     # 140 ms in: the great one
        full(stand(L, r, 0.14, 7, 1.9, 0.66), 1.3); R = L - 0.14; full(quake(R, 1.2), 0.8, 0.14); full(level(heavy(R, 1.9)), 0.8, 0.15); full(patter(R - 0.34, r, 11, 0.65, 0.0, 0.3), 0.6, 0.48); full(voice(0.6, r, 1.4, 1.1, 0.75) * swell(0.6, 0.02, 0.4), 0.8, 0.08)
    elif cid == "hg_whirl":     # the point comes round to his own chest; he breathes in
        full(wind(0.24, 0.8, 1.6), 0.8); full(pant(L - 0.1, 0.3) * swell(L - 0.1, (L - 0.1) * 0.7, 0.05), 0.9, 0.1)
    elif cid == "hg_scratch":   # a thread of the air gives, fibre by fibre
        full(level(real(GUT, 0.3, L, 0.9, 260, 4200) * grain(L, r, 18, 60, 0.95)) * swell(L, L * 0.8, 0.03), 0.8); full(suck(L, 0.7, 2.0), 0.6)
    elif cid in ("hg_in", "hg_in_again"):      # 70 ms in the blade is in him, at 140 ms it is out by the hero
        p = 0.95 if cid == "hg_in" else 0.78; full(wind(0.073, 0.9), 0.7); full(shape(real(STAB, 0.2, 0.4, 0.6, 80, 3000), 0.05, 0.05, 0.002), 0.9, 0.07); full(voice(0.45, r, 1.8 if p > 0.9 else 0.8, 1.15, 0.8) * swell(0.45, 0.02, 0.3), 0.8, 0.07)
        full(rend(L - 0.12, r, 1.0, 0.7 * p), 1.0, 0.12); full(cut(L - 0.06, r, 0.08, 1.2, p), 1.0, 0.06)
    elif cid == "hg_out_half":  # half of it comes out again
        full(level(real(GUT, 0.2, L, 0.6, 90, 3200)) * swell(L, L * 0.7, 0.05), 0.9); full(voice(L, r, 0.6, 0.8, 1.05) * swell(L, L * 0.8, 0.04), 0.7)
    elif cid == "hg_bow":       # bent over the grip; the greatest door draws its breath
        full(voice(L, r, 0.3, 0.65, 0.9) * swell(L, L * 0.75, 0.04), 0.8); full(suck(L, 0.6, 2.2), 1.0); full(level(back(rend(L, r, 1.4, 0.5))) * swell(L, L * 0.96, 0.01, 2.0), 0.6)
    elif cid == "hg_sever":     # 50 ms in he tears it out of himself, at 180 ms the whole blade comes through
        full(rend(0.4, r, 0.8, 0.8), 0.8, 0.04); full(cut(L, r, 0.18, 2.0, 0.62, 1.2), 1.3); R = L - 0.18; full(rend(R, r, 1.8, 0.48), 0.8, 0.18); full(level(heavy(R, 2.0)), 0.9, 0.24); full(quake(R - 0.05, 0.9), 0.5, 0.25); full(voice(0.7, r, 1.4, 1.2, 0.75) * swell(0.7, 0.03, 0.45), 0.9, 0.05)
    elif cid == "hg_shut":      # a door goes to: the air back in, and the lips meet
        full(suck(L * 0.6, 0.8, 1.8), 0.8); full(shape(real(WET, 0.0, L * 0.4, 0.5, 70, 2400), 0.04, 0.05, 0.002), 1.0, L * 0.6); full(level(heavy(L * 0.4, 0.6)), 0.6, L * 0.6)
    elif cid == "hg_hurt":      # struck on the cut
        full(shape(real(GUT, 0.0, L, 0.75, 90, 3400), 0.06, 0.07, 0.002), 0.8); full(voice(L, r, 1.8, 1.25, 0.85) * swell(L, 0.01, L * 0.7), 1.0); full(pant(L, 1.2) * swell(L, 0.02, L * 0.6), 0.5); full(patter(L - 0.2, r, 4), 0.35, 0.2)
    elif cid == "hg_fall":      # Break: it tears open and takes him by the chest; at 410 ms he is down on both hands
        full(rend(0.5, r, 1.0, 0.6), 0.9); full(voice(0.5, r, 1.4, 1.2, 0.7) * swell(0.5, 0.01, 0.34), 1.0); R = L - 0.41; full(quake(R, 0.9), 0.9, 0.41); full(tread(0.65), 0.9, 0.41); full(patter(R - 0.05, r, 7), 0.5, 0.45); full(pant(R - 0.1, 0.9, 0.72) * swell(R - 0.1, 0.12, 0.2), 0.8, 0.50)
    elif cid == "hg_stand":     # the claw in the cut, up on that; at 520 ms he tears the hand out and roars
        full(voice(0.52, r, 0.4, 0.65, 0.95) * swell(0.52, 0.42, 0.06, 1.2), 0.8); full(level(real(GUT, 0.1, 0.5, 0.5, 90, 2800)) * swell(0.5, 0.4, 0.05), 0.5); R = L - 0.52; full(rend(R, r, 0.7, 0.8), 0.8, 0.52); full(voice(R, r, 1.4, 1.25, 0.9) * swell(R, 0.03, R * 0.6), 1.2, 0.53)
    elif cid == "hg_let_go":    # the last blow; then only breath, and no more holding on
        full(shape(real(GUT, 0.0, 0.4, 0.7, 90, 3200), 0.07, 0.08, 0.002), 0.8); full(voice(0.5, r, 1.4, 1.15, 0.6) * swell(0.5, 0.01, 0.36), 1.0); full(pant(L - 0.28, 0.5, 0.62) * swell(L - 0.28, 0.08, 0.25), 0.9, 0.28)
    elif cid == "hg_taken":     # the door as tall as he is: it opens (0.10 to 0.45), hauls (to 0.55), shuts (0.67)
        full(rend(0.6, r, 1.6, 0.46), 1.0, 0.08); full(level(real(SUCK, 0.4, 0.66, 0.6, 70, 2600)) * swell(0.66, 0.6, 0.012, 1.6), 1.0); full(voice(0.45, r, 1.0, 0.9, 0.5) * swell(0.45, 0.2, 0.05), 0.6, 0.20); R = L - 0.67; full(level(heavy(R, 1.5)), 1.1, 0.67); full(shape(real(WET, 0.0, R, 0.45, 60, 2200), 0.06, 0.07, 0.002), 0.9, 0.67); full(patter(R - 0.12, r, 8, 0.7, 0.0, 0.18), 0.5, 0.80)
    elif cid == "hg_burst":     # the entrance: the scratch gives (0.03), he throws himself out of it (0.13) and is on the floor at 0.32
        full(rend(0.5, r, 1.5, 0.55), 1.1, 0.02); full(voice(0.45, r, 1.4, 1.0, 1.2) * swell(0.45, 0.04, 0.28), 1.0, 0.12); full(wind(0.2, 0.7), 0.5, 0.12); full(tread(0.75), 0.9, 0.31)
    elif cid == "hg_taut":      # the threads run out: hide drawn to its limit, and his heels over the stone
        full(level(real(GUT, 0.2, L, 0.42, 100, 2600) * grain(L, r, 10, 26, 0.7)) * swell(L, 0.06, 0.06), 0.8); full(level(real(GRIND, 0.2, L, 0.75, 110, 3000)) * swell(L, 0.08, 0.10), 0.6); full(voice(L, r, 0.8, 1.05, 0.8) * swell(L, 0.03, 0.12), 0.7)
    elif cid == "hg_loose":     # 150 ms in: cut through, all at once; the door goes to behind him (0.21 to 0.34), he comes down at 0.33
        full(cut(L, r, 0.15, 1.1, 0.9), 1.2); full(rend(0.35, r, 0.6, 0.95), 0.7, 0.16); full(suck(0.18, 0.8, 1.6), 0.6, 0.18); full(level(heavy(L - 0.35, 1.0)), 0.7, 0.35); full(tread(0.7), 1.0, 0.33); full(patter(L - 0.40, r, 6), 0.4, 0.40); full(pant(L - 0.45, 0.6) * swell(L - 0.45, 0.12, 0.2), 0.6, 0.45)
    else:
        raise SystemExit(f"no recipe for cue '{cid}'")
    if cid in ("hg_wrench", "hg_gather", "hg_bow", "hg_scratch"): o *= np.clip((L - 0.045 - t_(L)) / 0.03, 0, 1)      # a blink of nothing before the blow
    return bare(o, 1.6 if cid in SOFT else 1.4, 0.88)


SOFT = {"hg_sink", "hg_wrench", "hg_land", "hg_whirl", "hg_scratch", "hg_out_half", "hg_draw"}
LOUD = {"hg_hew", "hg_great", "hg_sever", "hg_in", "hg_in_again"}
if __name__ == "__main__": sys.exit(main("half_given", "half_given_cues.json", build, LOUD, SOFT))
