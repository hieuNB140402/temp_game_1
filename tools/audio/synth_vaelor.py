#!/usr/bin/env python3
"""Placeholder sounds for Vaelor, Kẻ Canh Giữ Vết Nứt, synthesised by code (numpy only): one wav per cue of tools/audio/vaelor_cues.json.

  python3 tools/audio/synth_vaelor.py <out folder> [cue id ...]
  then  python3 tools/audio/wire_enemy_cues.py wire <out folder> --manifest tools/audio/vaelor_cues.json

Built on synth_cues.py and synth_malvok.py (voice, creak, scrape, rubble, wet). A greatsword: heavy, low whooshes and iron on stone;
lava hisses and crackles; a dragon's roar. Stand-ins until real recordings with the same cue ids replace them. Deterministic.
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

LOUD: set = {"cleave_impact", "flurry_thrust", "roar_roar"}   # cue ids mixed hotter than the rest (the big blows)


def build(cid: str, L: float, r) -> np.ndarray:
    o = np.zeros(N(L))
    # each skill adds its recipes here: `elif cid.startswith("<slug>_"): <slug>(o, cid, L, r)` with the function below build()
    if cid.startswith("cleave_"):
        cleave(o, cid, L, r)
    elif cid.startswith("flurry_"):
        flurry(o, cid, L, r)
    elif cid.startswith("rift_"):
        rift(o, cid, L, r)
    elif cid.startswith("roar_"):
        roar(o, cid, L, r)
    else:
        raise SystemExit(f"no synth recipe for cue '{cid}'")
    return o



def cleave(o: np.ndarray, cid: str, L: float, r) -> None:
    """Trảm Trọng Lực (skill 1): the greatsword set down and ploughed along the stone, a held glint, a rising cut, a lava burst."""
    if cid == "cleave_lower":   # the edge bites the stone: a dull, heavy iron clank and some grit
        place(o, metal(L, 330, 0.11, r, (1, 2.13, 3.4, 5.1), (1, .55, .3, .15)) * 0.55, 0.08)
        place(o, band(noise(0.03, r), 250, 4000) * ad(0.03, 0.0005, 0.012) * 0.9, 0.08)
        place(o, rumble(L - 0.08, 160, r) * ad(L - 0.08, 0.004, 0.12) * 0.6, 0.08); place(o, rubble(L - 0.1, r, 7, 140, 1100) * 0.35, 0.1)
    elif cid == "cleave_plough":   # iron ploughing stone: a long grinding scrape, rough and juddering, sparks crackling, heavier toward the end
        t = tt(L)
        grind = scrape(L, r, 450, 5200, 1300) * (0.72 + 0.28 * np.sin(2 * np.pi * 13 * t)) * ad(L, 0.05, L * 0.9, 0.5)
        place(o, grind * np.linspace(0.75, 1.0, N(L)) * 0.8, 0)
        place(o, crackle(L, 70, r, 1600, bright=1.2) * ad(L, 0.08, L, 0.6) * 0.7, 0)
        place(o, rumble(L, 120, r) * ad(L, 0.1, L * 0.7, 0.7) * 0.5, 0)
    elif cid == "cleave_glint":   # the held peak: a taut ringing of the blade over a low in-drawn rush
        place(o, metal(L, 1250, 0.18, r, (1, 2.4, 3.9, 5.6), (1, .45, .25, .1)) * 0.35, 0.0)
        e = np.linspace(0, 1, N(L)) ** 1.5
        place(o, band(noise(L, r), 120, 900) * e * 0.5, 0)
    elif cid == "cleave_swing":   # torn out of the stone (a short crack), then a huge, low rising whoosh peaking on the blow (0.14 s)
        place(o, band(noise(0.04, r), 300, 5000) * ad(0.04, 0.0005, 0.015) * 0.9, 0.02); place(o, rubble(0.15, r, 6, 150, 1400) * 0.4, 0.03)
        place(o, whoosh(L, 140, 2600, r, peak=0.4, width=0.18, bw=1.5) * 1.1, 0)
        place(o, rumble(L, 200, r) * bell(L, L * 0.4, L * 0.15) * 0.6, 0)
    elif cid == "cleave_impact":   # the lava burst: a deep boom, a fat thump, then lava hissing and crackling away
        place(o, boom(L, 95, 34, 0.24, r, thump=1.0) * 1.0, 0.02)
        place(o, band(noise(0.05, r), 150, 3500) * ad(0.05, 0.0005, 0.02) * 0.9, 0.02)
        place(o, fire_roar(L - 0.06, 300, 3200, 14, r) * ad(L - 0.06, 0.02, 0.3, 0.8) * 0.45, 0.06)
        place(o, crackle(L - 0.05, 110, r, 900, bright=1.3) * ad(L - 0.05, 0.005, 0.35, 0.8) * 0.8, 0.05)


def flurry(o: np.ndarray, cid: str, L: float, r) -> None:
    """Mưa Lưỡi Kiếm Đỏ (skill 2): two heavy red cuts (the second bites the floor), a claw rake, a thrust with a shockwave, the Bleed."""
    if cid == "flurry_raise":   # the greatsword drawn up overhead: a low rising whoosh, the armour straining, a hot blade's hum
        place(o, whoosh(L, 120, 900, r, peak=0.6, width=0.4) * 0.6, 0); place(o, creak(L * 0.7, r, 800, (30, 80)) * 0.4, 0.02)
        place(o, metal(L * 0.8, 1450, 0.25, r, (1, 1.5, 2.6, 3.9), (1, .5, .3, .15)) * ad(L * 0.8, 0.1, 0.3, 0.8) * 0.18, 0.15)
    elif cid == "flurry_cut1":   # a heavy blade falling through the air, a hiss of hot iron as it cuts
        place(o, whoosh(L, 260, 3600, r, peak=0.45, width=0.22, bw=1.3) * 1.0, 0)
        place(o, band(noise(0.16, r), 2500, 9000) * ad(0.16, 0.002, 0.07) * 0.45, 0.13)
        place(o, band(noise(0.025, r), 1200, 8000) * ad(0.025, 0.0003, 0.008) * 0.9, 0.13)
    elif cid == "flurry_cut2":   # the second cut, then the blade bites the floor: iron on stone, chips falling
        place(o, whoosh(0.26, 220, 3200, r, peak=0.5, width=0.24, bw=1.3) * 0.95, 0)
        place(o, band(noise(0.025, r), 1200, 8000) * ad(0.025, 0.0003, 0.008) * 0.8, 0.12)
        place(o, metal(0.28, 880, 0.09, r, (1, 1.6, 2.7, 4.1), (1, .6, .4, .2)) * 0.45, 0.21)
        place(o, boom(0.2, 140, 60, 0.06, r, 0.6) * 0.6, 0.21); place(o, rubble(L - 0.22, r, 12, 120, 1400) * 0.5, 0.22)
    elif cid == "flurry_coil":   # the free claw drawn back: gauntlet plates creak, a low growl
        place(o, creak(L * 0.8, r, 1100, (40, 100)) * 0.45, 0); place(o, voice(L, 62, r, (380, 820, 2100), rough=0.6, drop=0.92) * ad(L, 0.08, 0.3, 1.2) * 0.4, 0)
    elif cid == "flurry_claw":   # a short sharp rake, three claws tearing
        place(o, whoosh(L, 900, 6500, r, peak=0.3, width=0.16, bw=1.2) * 0.85, 0)
        for k in range(3): place(o, band(noise(0.03, r), 1800, 9000) * ad(0.03, 0.0005, 0.01) * (0.7 - 0.15 * k), 0.095 + 0.018 * k)
        place(o, wet(0.18, r, 1000) * ad(0.18, 0.002, 0.07) * 0.7, 0.1)
    elif cid == "flurry_draw":   # the tip dragged off the floor, the blade drawn back, it rings
        place(o, scrape(0.18, r, 700, 6000, 1700) * ad(0.18, 0.003, 0.08) * 0.55, 0)
        place(o, whoosh(L - 0.1, 200, 1400, r, peak=0.5, width=0.35) * 0.5, 0.1)
        place(o, metal(L - 0.15, 1300, 0.22, r, (1, 1.5, 2.6, 3.9), (1, .5, .3, .15)) * 0.25, 0.15)
    elif cid == "flurry_thrust":   # a fast piercing rush, then the shockwave: a deep thump and a sharp crack
        e = np.linspace(0, 1, N(0.12)) ** 2
        place(o, sweep(0.12, 700, 6000, r, bw=1.1) * e * 0.9, 0)
        place(o, band(noise(0.03, r), 1500, 9000) * ad(0.03, 0.0003, 0.01) * 1.0, 0.12)
        place(o, boom(L - 0.12, 120, 45, 0.16, r, thump=0.8) * 1.0, 0.12)
        place(o, rumble(L - 0.14, 220, r) * ad(L - 0.14, 0.005, 0.25) * 0.5, 0.13)
    elif cid == "flurry_bleed":   # the Bleed takes hold: a wet spurt, drops
        place(o, wet(0.25, r, 850) * ad(0.25, 0.003, 0.1) * 0.8, 0)
        for k, t0 in enumerate((0.12, 0.2, 0.3)): place(o, band(noise(0.02, r), 600, 2400) * ad(0.02, 0.001, 0.008) * (0.5 - 0.1 * k), t0)


def rift(o: np.ndarray, cid: str, L: float, r) -> None:
    """Sóng Hư Không (skill 3): the greatsword raised and slammed into stone, a fissure tearing to the hero, stone columns bursting up."""
    if cid == "rift_raise":
        place(o, whoosh(L, 90, 650, r, peak=0.45, width=0.22, bw=1.6) * 1.0, 0); place(o, creak(L * 0.7, r, 650) * 0.25, 0.04)
        place(o, rumble(L, 120, r) * ad(L, 0.08, 0.25) * 0.4, 0)
    elif cid == "rift_charge":
        e = np.linspace(0.1, 1, N(L)) ** 1.6
        place(o, band(noise(L, r), 300, 2400) * e * 0.45, 0); place(o, sine(np.geomspace(110, 220, N(L))) * e * 0.35, 0)
        place(o, crackle(L, 60, r, 900) * e * 0.6, 0); place(o, metal(0.3, 2400, 0.09, r, (1, 2.4, 4.1, 6.3), (1, .5, .3, .15)) * 0.35, L * 0.45)
    elif cid == "rift_slam":
        place(o, whoosh(0.09, 400, 160, r, peak=0.6, width=0.3, bw=1.4) * 0.8, 0)
        place(o, boom(L - 0.06, 95, 34, 0.24, r, thump=1.0) * 1.0, 0.06); place(o, metal(0.4, 520, 0.12, r, (1, 2.3, 3.9, 5.7), (1, .6, .35, .2)) * 0.35, 0.06)
        place(o, band(noise(0.04, r), 300, 6000) * ad(0.04, 0.0005, 0.01) * 1.0, 0.06)
        place(o, rubble(L - 0.1, r, 24, 90, 1100) * 0.7, 0.1); place(o, rumble(L, 110, r) * ad(L, 0.06, 0.4) * 0.7, 0.05)
    elif cid == "rift_crack":
        e = np.linspace(0.3, 1, N(L)) ** 1.2 * ad(L, 0.02, 0.5, 0.6)
        place(o, crackle(L, 160, r, 600, bright=1.3) * e * 0.9, 0); place(o, rumble(L, 130, r) * e * 0.9, 0)
        place(o, band(noise(L, r), 2500, 7000) * e * 0.12, 0.05); place(o, sine(48, L) * e * 0.25, 0)
    elif cid in ("rift_spike", "rift_spike_big"):
        big = cid == "rift_spike_big"
        place(o, boom(L, 130 if not big else 100, 40, 0.16 if not big else 0.26, r, thump=0.9) * (0.75 if not big else 0.95), 0.06)
        place(o, band(noise(0.06, r), 500, 7000) * ad(0.06, 0.0005, 0.016) * 1.0, 0.06)
        place(o, shatter(L * 0.6, r, 900, 4200, 10 if big else 6) * 0.35, 0.065)
        place(o, rubble(L - 0.1, r, 30 if big else 18, 100, 1200) * 0.8, 0.1); place(o, crackle(0.12, 200, r, 800) * 0.6, 0.0)
    elif cid == "rift_drive":
        place(o, boom(L, 80, 40, 0.12, r, thump=0.9) * 0.85, 0); place(o, scrape(L * 0.8, r, 500, 4200, 900) * ad(L * 0.8, 0.005, 0.12) * 0.5, 0.02)
        place(o, rubble(L * 0.8, r, 10, 90, 900) * 0.5, 0.04)
    elif cid == "rift_wrench":
        place(o, scrape(L, r, 700, 5200, 1500) * ad(L, 0.01, 0.16, 0.8) * 0.7, 0); place(o, rubble(L, r, 12, 300, 2200) * 0.45, 0.06)


def roar(o, cid: str, L: float, r) -> None:
    """Gầm Thét Long Tộc: a breath drawn in, a dragon's roar and two shorter ones, each throwing a sonic ring; a ring that lands tears the
    hero's picture (a digital crackle); all three Daze him (ears ringing)."""
    t = tt(L)
    if cid == "roar_breath":
        e = np.linspace(0, 1, N(L)) ** 1.6 * np.clip((L - t) / 0.08, 0, 1)
        place(o, band(noise(L, r), 300, 2600) * e * (0.7 + 0.3 * np.sin(2 * np.pi * 11 * t)) * 0.7, 0)   # the rasping in-breath
        place(o, voice(L, 46, r, (300, 700, 1800), rough=0.8, drop=1.15, vib=3) * e * 0.35, 0)
        place(o, creak(L * 0.8, r, 700, (30, 70)) * 0.35, 0.1); place(o, crackle(L, 40, r, 1400, bright=0.8) * 0.25, 0)
    elif cid == "roar_roar":
        env = ad(L, 0.06, 0.8, 0.6) * (0.8 + 0.2 * np.sin(2 * np.pi * 4.5 * t))
        place(o, voice(L, 62, r, (420, 980, 2300), rough=0.75, drop=0.78, vib=4.5) * env * 1.0, 0)
        place(o, voice(L, 124, r, (600, 1300, 2800), rough=0.4, drop=0.8, vib=5.5) * env * 0.35, 0.015)
        place(o, rumble(L, 110, r) * env * 0.7, 0); place(o, boom(0.5, 80, 36, 0.18, r, 0.8) * 0.6, 0.0)
    elif cid == "roar_bark":
        env = ad(L, 0.04, 0.4, 0.8) * (0.8 + 0.2 * np.sin(2 * np.pi * 6 * t))
        place(o, voice(L, 70, r, (450, 1050, 2400), rough=0.7, drop=0.82, vib=5) * env * 0.95, 0)
        place(o, rumble(L, 120, r) * env * 0.55, 0); place(o, boom(0.35, 90, 40, 0.12, r, 0.7) * 0.45, 0.0)
    elif cid == "roar_ring":
        wub = sine(glide(70, 46, L)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * t))) * ad(L, 0.01, 0.3, 0.9)
        place(o, lp(wub, 400) * 0.9, 0)   # the air pressed in pulses
        place(o, sweep(L, 2600, 500, r, bw=1.2) * ad(L, 0.03, 0.3, 0.8) * 0.45, 0)   # the whistle falling as it flies
    elif cid == "roar_glitch":
        x = band(noise(L, r), 600, 7000) * 0.6 + np.sign(sine(glide(1400, 260, L))) * 0.35
        hold = 24 + (np.arange(N(L)) // 900 % 3) * 18   # sample-and-hold in steps: a crushed, stuttering tear
        idx = (np.arange(N(L)) // hold) * hold
        x = x[np.minimum(idx, N(L) - 1)] * (np.sin(2 * np.pi * 38 * t) > -0.2)
        place(o, x * ad(L, 0.002, 0.12, 1.0) * 0.8, 0); place(o, boom(0.18, 120, 60, 0.05, r, 0.5) * 0.5, 0)
    elif cid == "roar_daze":
        place(o, sine(2100, L) * (0.5 + 0.5 * np.sin(2 * np.pi * 6 * t)) * ad(L, 0.02, 0.35, 0.8) * 0.16, 0)   # the ears ring
        place(o, lp(sine(glide(180, 120, L)) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t)), 600) * ad(L, 0.03, 0.3) * 0.4, 0)
        for k, t0 in enumerate((0.0, 0.13, 0.27)): place(o, chime(0.3, 1180 * (1.0, 0.89, 1.06)[k], 0.12, r) * 0.22, t0)
    elif cid == "roar_settle":
        place(o, voice(L, 52, r, (360, 820, 2000), rough=0.7, drop=0.85, vib=3.5) * ad(L, 0.08, 0.35, 1.0) * 0.6, 0)
        place(o, creak(0.4, r, 800, (40, 90)) * 0.4, 0.05); place(o, metal(0.4, 520, 0.12, r, (1, 2.3, 3.7, 5.9), (1, .6, .4, .2)) * 0.2, 0.12)
    else:
        raise SystemExit(f"no synth recipe for cue '{cid}'")


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[2:])
    cues = json.loads((HERE / "vaelor_cues.json").read_text(encoding="utf-8"))["cues"]
    done = 0
    for cue in cues:
        if only and cue["id"] not in only:
            continue
        r = np.random.default_rng(zlib.crc32(("vaelor:" + cue["id"]).encode()))
        x = build(cue["id"], length_of(cue), r)
        write_wav(out / f"{cue['id']}.wav", finish(x, cue["id"], -13.0 if cue["id"] in LOUD else -15.0))
        done += 1
    print(f"synthesised {done} cue(s) into {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
