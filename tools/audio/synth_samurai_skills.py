#!/usr/bin/env python3
"""What the Hellfire Samurai's skills sound like around the owner's own slash (hs_hit_slash) and sheathe (hs_sheathe), which stay as they are: fire, chains, the
pit and its hands, mixed from the CC0 recordings already in the project (beast_kit.py finds them). The ultimate and Heavenfire Descent are in synth_samurai.py.

  <venv python> -I tools/audio/synth_samurai_skills.py <out folder> [cue id ...]     (needs numpy and GStreamer)

Each file starts at its "delayMs" (AT below, seconds of the action) and its beats are written as moments of the action, as the picture has them: S(x) is second x of the action.
Dry, deep, sucked in before a blow; nothing rings, nothing pops, and the band of the slash is left free while it cuts."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beast_kit as kit  # noqa: E402
from beast_kit import N, SR, back, band, bend, bloom, clear, cross, darken, edge, fit, grain, level, noise, place, rock, shape, swell, take, throat, tilt, under, weight  # noqa: E402
from synth_cues import crackle, write_wav  # noqa: E402
from synth_samurai import BLAST, BREATHFIRE, COMBUST, DEBRIS, FIRE, FIREBALL, GROUND, LIT, SUCK, TORCH, VORTEX, open_up, roar  # noqa: E402

CHAIN, CHAINDROP, DRAG, BEND, SLAM, WHIP = 536737, 167917, 871033, 556714, 591380, 529925
WHISPER, SCREAM, GROAN, SOULS, PORTAL, GATES, BONES, IMPLODE, ICE = 234044, 469141, 414136, 211872, 657653, 528264, 215140, 693655, 268862
SEISMIC, WORLDEND, BRAAM, WET, SHARDS, STAB = 531862, 814057, 275192, 521958, 802591, 385966
SWOOSH, DEEP, FIREWHOOSH, SCRAPE, TEAR, STONE = 475135, 523978, 244926, 530075, 234236, 347149

AT = {"chain_wind": 0.0, "chain_lash1": 0.40, "chain_lash2": 0.58, "chain_lash3": 0.78, "chain_snap": 0.84, "wave_charge": 0.0, "wave_burn": 0.30, "wave_fly": 0.56,
      "rush_draw": 0.0, "rush_dash": 0.12, "rush_tear": 0.93, "rush_pit": 1.27, "rush_rise": 1.93, "guard_raise": 0.12, "guard_stroke": 0.30, "guard_oni": 0.68,
      "mark_fling": 0.05, "mark_sear": 0.38, "mark_stamp": 0.76, "step_pit": 0.0, "step_pop1": 0.61, "step_pop2": 0.675, "step_pop3": 0.74, "step_big": 0.93, "step_back": 0.83,
      "absorb_pull": 0.16, "absorb_heal": 0.60, "riposte_sink": 0.0, "riposte_burst": 0.42,
      "body_plant": 0.4, "body_rise": 0.47, "body_oni": 0.87, "sever_leap": 0.28, "sever_draw": 0.62, "sever_souls": 1.01, "sever_gate": 1.27, "realm_gather": 0, "realm_leap": 0.37, "realm_oni": 0.45, "realm_slam": 1.01, "realm_rift": 1.36, "stance_ash": 0, "stance_inferno": 0, "stance_purgatory": 0, "stance_realm": 0, "karma_burn": 0, "shield_block": 0, "shield_break": 0, "body_reflect": 0}
HELD = {"sever_gate": 0.15}               # hit-stops before it: the sounds' clock runs on, so its delayMs in data/audio.json is AT plus this
LEN = {"chain_wind": 0.44, "chain_lash1": 0.27, "chain_lash2": 0.30, "chain_lash3": 0.34, "chain_snap": 0.95, "wave_charge": 0.34, "wave_burn": 0.40, "wave_fly": 1.05,
       "rush_draw": 0.20, "rush_dash": 0.62, "rush_tear": 1.10, "rush_pit": 0.72, "rush_rise": 0.50, "guard_raise": 0.34, "guard_stroke": 0.50, "guard_oni": 1.05,
       "mark_fling": 0.34, "mark_sear": 0.42, "mark_stamp": 0.80, "step_pit": 0.36, "step_pop1": 0.30, "step_pop2": 0.32, "step_pop3": 0.36, "step_big": 0.90, "step_back": 0.46,
       "absorb_pull": 0.52, "absorb_heal": 1.00, "riposte_sink": 0.42, "riposte_burst": 0.95,
      "body_plant": 0.5, "body_rise": 0.45, "body_oni": 1.15, "sever_leap": 0.5, "sever_draw": 0.35, "sever_souls": 1.1, "sever_gate": 0.7, "realm_gather": 0.4, "realm_leap": 0.36, "realm_oni": 0.5, "realm_slam": 1.1, "realm_rift": 1.05, "stance_ash": 0.5, "stance_inferno": 0.5, "stance_purgatory": 0.55, "stance_realm": 0.9, "karma_burn": 0.5, "shield_block": 0.45, "shield_break": 0.7, "body_reflect": 0.6}
PEAK = {"chain_wind": 0.42, "chain_lash1": 0.66, "chain_lash2": 0.74, "chain_lash3": 0.82, "chain_snap": 0.86, "wave_charge": 0.42, "wave_burn": 0.36, "wave_fly": 0.93,
        "rush_draw": 0.40, "rush_dash": 0.66, "rush_tear": 0.95, "rush_pit": 0.74, "rush_rise": 0.40, "guard_raise": 0.36, "guard_stroke": 0.48, "guard_oni": 0.84,
        "mark_fling": 0.60, "mark_sear": 0.66, "mark_stamp": 0.88, "step_pit": 0.72, "step_pop1": 0.74, "step_pop2": 0.80, "step_pop3": 0.86, "step_big": 0.95, "step_back": 0.60,
        "absorb_pull": 0.72, "absorb_heal": 0.84, "riposte_sink": 0.50, "riposte_burst": 0.95,
      "body_plant": 0.84, "body_rise": 0.66, "body_oni": 0.95, "sever_leap": 0.7, "sever_draw": 0.62, "sever_souls": 0.92, "sever_gate": 0.68, "realm_gather": 0.62, "realm_leap": 0.62, "realm_oni": 0.8, "realm_slam": 0.95, "realm_rift": 0.8, "stance_ash": 0.36, "stance_inferno": 0.5, "stance_purgatory": 0.46, "stance_realm": 0.6, "karma_burn": 0.56, "shield_block": 0.8, "shield_break": 0.9, "body_reflect": 0.86}


def rec(i, a, L, pitch=1.0, lo=100, hi=6000, up=0.02, down=0.06):
    """L seconds of a recording from second a, whatever its pitch."""
    a = max(0.0, min(a, len(kit.recording(i)) / SR - L * pitch - 0.02))
    return fit(take(i, a, a + L * pitch + 0.02, pitch, lo, hi, up, down), L)


def curve(L, *pts):
    """A volume drawn by hand: (second, level) points."""
    return np.interp(np.arange(N(L)) / SR, [p[0] for p in pts], [p[1] for p in pts])


def flame(L, r, a=1.0, pitch=0.85, lo=250, hi=6500):
    """Fire that burns, close by: no blow in it."""
    return level(rec(TORCH, a, L, pitch, lo, hi)) + 0.6 * level(rec(FIRE, a + 1.0, L, pitch, lo, hi)) + 0.18 * level(band(crackle(L, 24, r), 700, 5000))


def drawn(L, r, power=2.2, low=0.8):
    """Air and fire sucked in: it grows until the end and stops dead."""
    s = np.arange(N(L)) / N(L)
    x = level(rec(SUCK, 0.0, L, 1.1, 150, 5000)) + low * level(rec(VORTEX, 0.3, L, 0.75, 70, 3000)) + 0.5 * level(back(rec(FIRE, 1.2, L, 0.9, 120, 6000)))
    return x * s ** power * np.clip((1 - s) * L / 0.012, 0, 1)


def force(L, r, size=1.0, hold=0.09, tau=0.09, pitch=0.8):
    """The mass behind a great blow: a blast and a slam an octave down, driven until a phone speaks them at 150 to 500 Hz. It opens in a hundredth of a second and is let go."""
    n = N(L)
    x = level(shape(rec(BLAST, 0.0, L, 0.75 * pitch, 40, 900, 0.003), hold * size, tau * size, 0.010)) + 0.8 * level(shape(rec(SEISMIC, 0.0, L, pitch, 50, 1400, 0.003), hold * size, tau * size, 0.008))
    x += 0.7 * level(shape(rec(WORLDEND, 0.05, L, pitch, 60, 2000, 0.003), hold * size, 1.2 * tau * size, 0.012))
    y = np.tanh(3.4 * (tilt(x) + 0.8 * x))
    return fit(level(y), n / SR)


def die(x, at, hold, tau):
    """From `hold` seconds after the blow at `at` it only burns down."""
    return x * np.exp(-np.maximum(np.arange(len(x)) / SR - at - hold, 0) / tau)


def dense(x, drive=2.2):
    """Everything pressed together: thicker, not louder at its peak."""
    return np.tanh(drive * level(x, 0.45))


def chain_wind(L, r):
    """The blade catches fire and he runs in: wind with fire in it, swallowed by the first cut."""
    x = level(rec(DEEP, 0.0, L, 1.25, 220, 6000, 0.004)) + 0.9 * level(rec(FIRE, 1.4, L, 1.05, 300, 7000))
    x = x * curve(L, (0, 0), (0.12, 0.45), (0.30, 0.85), (0.37, 1), (0.43, 0), (L, 0))
    return x + 0.8 * level(rec(LIT, 0.0, L, 1.1, 250, 7000)) * curve(L, (0, 0), (0.04, 0.8), (0.2, 0.4), (0.42, 0))


def lash(k):
    """A burning iron chain dragged out by the cut and thrown round him: heavy links that run and slam shut on him, each heavier than the last."""
    def make(L, r):
        g = 0.90 - 0.08 * k
        run = level(rec(CHAIN if k != 1 else CHAINDROP, 0.05 + 0.35 * k, L, g, 180, 8000, 0.004)) + 0.8 * level(rec(CHAINDROP if k != 1 else CHAIN, 0.02 + 0.2 * k, L, 0.8 * g, 140, 6000, 0.004))
        x = run * curve(L, (0, 0.1), (0.045, 0.5), (0.09, 1), (0.17, 0.8), (L - 0.03, 0.2), (L, 0))
        place(x, shape(rec(SLAM, 0.0, 0.2, 0.75 - 0.05 * k, 130, 5000, 0.001), 0.018, 0.035), 0.13, 0.9 + 0.2 * k)     # it closes
        x += 0.45 * level(rec(FIREWHOOSH, 0.0, L, 1.1 - 0.1 * k, 180, 5000)) * curve(L, (0, 0.2), (0.10, 1), (L, 0))
        return clear(x, 0.8)
    return make


def chain_snap(L, r):
    """The three chains pull tight (links grind, iron groans, higher and higher), a moment without breath, then they burst (1.00) and the links rain down and go out."""
    b = 1.00 - AT["chain_snap"]
    o = np.zeros(N(L))
    s = np.arange(N(b)) / N(b)
    place(o, (level(fit(bend(rec(DRAG, 0.6, 0.4, 1.0, 250, 7000), 0.8, 1.7), b)) + 0.7 * level(fit(bend(rec(BEND, 0.3, 0.4, 1.0, 150, 4000), 0.7, 1.3), b))) * (0.25 + 0.75 * s ** 1.5) * np.clip((1 - s) * b / 0.022, 0, 1), 0, 0.55)
    n = L - b
    place(o, roar(n, r, 1.02, 1.0, 1.3), b, 1.0)
    place(o, force(0.5, r, 0.9), b, 0.55)
    place(o, shape(rec(SLAM, 0.0, 0.4, 0.8, 180, 6500, 0.0008), 0.02, 0.05), b, 1.4)
    place(o, shape(rec(CHAINDROP, 0.0, 0.3, 0.95, 400, 8000, 0.0008), 0.03, 0.05), b + 0.004, 1.0)
    place(o, level(rec(CHAIN, 0.6, n - 0.08, 1.1, 600, 8000, 0.03, 0.2)) * np.exp(-np.arange(N(n - 0.08)) / SR / 0.20), b + 0.08, 0.62)
    return open_up(o, 2.6)


def wave_charge(L, r):
    """The fire of the ground goes into the blade."""
    return drawn(L, r, 1.8, 1.0) + 0.5 * level(under(L, r, 52)) * curve(L, (0, 0), (L * 0.9, 0.7), (L, 0))


def wave_burn(L, r):
    """The two strokes hang in the air and burn, until they leave."""
    a = AT["wave_burn"]
    return flame(L, r, 0.8, 0.8) * curve(L, (0, 0), (0.33 - a, 0.5), (0.40 - a, 0.35), (0.53 - a, 0.45), (0.56 - a, 1.0), (0.64 - a, 0.8), (L, 0)) + 0.6 * level(rec(PORTAL, 0.8, L, 0.8, 80, 1500)) * curve(L, (0, 0), (0.2, 0.4), (0.33, 1), (L, 0))


def wave_fly(L, r):
    """The burning cross goes off (0.65), tears through him (0.70) and on out of the picture: the air sucked after it, all its mass at him, a torn roar whose pitch falls away as it passes."""
    at = 0.70 - AT["wave_fly"]
    o = np.zeros(N(L))
    place(o, drawn(at, r, 2.0), 0, 0.6)
    n = L - at
    pass_ = fit(bend(level(rec(BREATHFIRE, 0.9, n * 1.2, 0.85, 90, 5000, 0.004)) + 0.8 * level(rec(FIRE, 1.3, n * 1.2, 0.75, 90, 5000, 0.004)), 1.15, 0.62), n)
    place(o, pass_ * curve(n, (0, 0), (0.012, 1), (0.16, 1), (0.36, 0.45), (n, 0)), at, 1.1)
    place(o, force(n, r, 1.15), at, 0.95)
    place(o, roar(n, r, 0.76, 1.6, 1.2), at, 1.0)
    place(o, shape(rec(TEAR, 0.1, 0.3, 0.65, 220, 4500, 0.001), 0.06, 0.05), at + 0.003, 0.7)
    place(o, throat(515856, 0.3, 0.5, r, (0.7, 0.45), 0.7, 90, 2400), at + 0.01, 0.55)
    return die(dense(open_up(o, 1.9)), at, 0.13, 0.20)


def rush_draw(L, r):
    """The hand on the hilt, a breath: steel barely moves in the scabbard."""
    return level(rec(SCRAPE, 0.6, L, 0.75, 500, 6000)) * curve(L, (0, 0), (0.06, 0.6), (0.13, 1), (0.17, 0)) + 0.8 * level(rec(SUCK, 0.0, L, 1.3, 200, 4000)) * curve(L, (0, 0), (0.14, 1), (0.17, 0))


def rush_dash(L, r):
    """Low over the stones and through him (0.34): the air torn open, the fire dragged behind, and the ground burning after he has passed."""
    at = 0.33 - AT["rush_dash"]
    x = level(cross(rec(DEEP, 0.0, L, 0.95, 90, 5000, 0.004), rec(FIRE, 1.2, L, 1.0, 120, 6500), 0.6)) * curve(L, (0, 0), (at * 0.5, 0.15), (at, 1), (at + 0.06, 0.55), (at + 0.16, 0.12), (L, 0))
    x += 0.7 * level(rec(FIREWHOOSH, 0.0, L, 0.9, 200, 6000)) * curve(L, (0, 0), (at, 1), (at + 0.12, 0.2), (L, 0))
    return open_up(x, 3.2) + 0.45 * flame(L, r, 1.4, 0.9) * curve(L, (0, 0), (at, 0.2), (at + 0.08, 0.9), (L - 0.1, 0.35), (L, 0))


def rush_tear(L, r):
    """The cut hangs half open and all stands still: stone that ticks and strains, the air drawn into it. Then it gapes (1.09) and hell comes up through it with all its weight."""
    b = 1.09 - AT["rush_tear"]
    o = np.zeros(N(L))
    n = L - b
    place(o, force(n, r, 1.5, 0.10, 0.11, 0.7), b, 1.3)
    place(o, roar(n, r, 0.70, 2.3, 1.1), b, 1.25)
    place(o, level(bloom(rec(COMBUST, 0.2, n, 0.62, 60, 4000, 0.002), 0.016, 0.14, 0.18)), b, 0.6)
    place(o, level(shape(rec(BRAAM, 0.0, n, 0.62, 60, 2600, 0.002), 0.16, 0.12, 0.010)), b, 0.55)
    place(o, shape(rec(TEAR, 0.2, 0.45, 0.55, 180, 4500, 0.001), 0.12, 0.08), b, 0.9)
    place(o, rock(n, r, 1.6), b + 0.005, 0.8)
    place(o, throat(SCREAM, 2.0, 0.6, r, (0.55, 0.36), 0.6, 200, 2800), b + 0.03, 0.35)     # what is down there
    o = dense(open_up(o, 1.9), 2.6)
    q = np.zeros(N(L))                                    # before it: almost nothing, so that it comes out of silence
    for i, at in enumerate((0.0, 0.034, 0.082, 0.112, 0.130)):
        place(q, shape(take(GROUND, 0.6 + 1.37 * i, 0.76 + 1.37 * i, 0.95 + 0.06 * i, 250, 7000, 0.0006, 0.03), 0.006, 0.014, 0.0006), at, 0.35 + 0.08 * i)
    place(q, drawn(b, r, 3.0), 0, 0.4)
    t = np.arange(N(L)) / SR - b
    return o * np.where(t < 0.16, 1, np.exp(-np.maximum(t - 0.16, 0) / 0.24)) + 0.8 * q


def pull(L, r, op, reach, hold, gone, cold=False):
    """The gate of hell: the floor gives way (op), hands come up out of it whispering (reach), close with a creak of bone and drag at him (hold), and all of it is swallowed (gone)."""
    o = np.zeros(N(L))
    t = np.arange(N(L)) / SR
    depth = level(rec(GATES, 1.0, L, 0.8, 60, 2200)) + 0.8 * level(rec(PORTAL, 0.6, L, 0.62, 70, 1800)) + 0.35 * level(rec(STONE, 0.6, L, 0.7, 90, 2500))
    o += np.tanh(1.8 * tilt(depth) + depth) * curve(L, (0, 0), (op, 0.25), (op + 0.10, 0.75), (hold, 0.6), (gone - 0.02, 1.0), (gone + 0.03, 0.15), (L, 0)) * 0.8
    place(o, rock(0.4, r, 0.7), op, 0.40)
    souls = level(cross(rec(SOULS, 1.2, L, 0.62, 200, 4500), rec(WHISPER, 0.8, L, 0.72, 250, 6000), 0.8, 18))
    o += souls * grain(L, r, 10, 30, 0.6) * curve(L, (0, 0), (reach - 0.04, 0), (reach + 0.10, 0.8), (hold, 0.7), (gone, 1.0), (gone + 0.04, 0), (L, 0)) * 0.75
    for i, q in enumerate((0.0, 0.045, 0.085)):
        place(o, shape(rec(BONES, 0.4 + 0.5 * i, 0.12, 0.7, 250, 6000, 0.001), 0.012, 0.025), hold - 0.09 + q, 0.55)
    g = gone - hold
    place(o, drawn(g, r, 1.4, 1.2), hold, 0.75)
    return clear(o, 0.7) if not cold else clear(band(o, 160, 9000), 0.7)


def rush_pit(L, r):
    a = AT["rush_pit"]
    return pull(L, r, 0.0, 1.36 - a, 1.58 - a, 1.84 - a)


def rush_rise(L, r):
    """He comes up out of the other gate: the same depth breathing out, short, and embers."""
    x = level(rec(GATES, 2.0, L, 0.9, 80, 2500)) + 0.7 * level(rec(FIREWHOOSH, 0.0, L, 0.7, 150, 4500))
    return x * curve(L, (0, 0), (0.12, 1), (0.22, 0.6), (L, 0)) + 0.25 * flame(L, r, 2.0) * curve(L, (0, 0), (0.15, 1), (L, 0))


def cold(L, r, a=0.0):
    """Soul fire: fire with the voice of whispers and no warmth in it."""
    return level(cross(rec(TORCH, 0.8 + a, L, 0.95, 500, 9000), rec(WHISPER, 0.8 + a, L, 0.8, 400, 8000), 1.0, 18)) + 0.35 * level(rec(SOULS, 1.4 + a, L, 0.55, 250, 3500))


def guard_raise(L, r):
    """The katana comes up before him: a low wind, steel that only whispers."""
    return level(rec(SWOOSH, 0.0, L, 0.7, 150, 3500)) * curve(L, (0, 0), (0.12, 1), (0.2, 0.5), (L, 0)) + 0.4 * level(rec(SCRAPE, 0.6, L, 0.7, 700, 6000)) * curve(L, (0, 0), (0.1, 1), (0.22, 0.2), (L, 0))


def guard_stroke(L, r):
    """The hand goes down the blade (0.33 to 0.745) and cold fire is born under it, runs with it and leaps off the point."""
    a = AT["guard_stroke"]
    e = curve(L, (0, 0), (0.05, 0.35), (0.70 - a, 0.8), (0.745 - a, 1.0), (0.765 - a, 0.25), (L, 0))
    x = cold(L, r) * e + 0.35 * level(fit(bend(rec(SCRAPE, 0.4, L * 1.2, 1.0, 900, 7000), 0.6, 1.0), L)) * e ** 1.5
    return x + 0.5 * level(under(L, r, 50)) * e


def guard_oni(L, r):
    """The Oni of soul fire stands up behind him with the air drawn into it, opens its eyes (0.89) and breathes out over him, deep and close; the ring of ink runs round his feet and burns away."""
    a = AT["guard_oni"]; b = 0.89 - a; n = L - b
    o = np.zeros(N(L))
    place(o, drawn(b, r, 1.8), 0, 0.5)
    v = kit.torn(throat(515856, 0.25, n, r, (0.55, 0.42), 0.7, 60, 2200, (14, 40)), n, r, 0.4, 0.22, 0.8, 0.5, 0.42)
    place(o, level(v) * curve(n, (0, 0), (0.05, 0.8), (0.12, 1), (0.32, 0.55), (n, 0)), b - 0.01, 1.0)
    place(o, cold(n, r, 0.4) * curve(n, (0, 0.3), (0.03, 1), (0.16, 0.55), (n, 0)), b, 0.75)
    place(o, np.tanh(3 * tilt(bloom(rec(BLAST, 0.0, n, 0.6, 50, 600, 0.004), 0.02, 0.08, 0.10))), b, 0.40)
    return clear(o, 0.7)


def mark_fling(L, r):
    """Fire gathers on the point, and a flick throws it at him (0.30): it flies for a tenth of a second."""
    f = 0.30 - AT["mark_fling"]
    o = np.zeros(N(L))
    place(o, drawn(f, r, 2.0), 0, 0.5)
    place(o, level(shape(rec(WHIP, 0.0, 0.1, 0.8, 500, 7000, 0.001), 0.008, 0.02)), f, 0.7)
    place(o, level(rec(FIREWHOOSH, 0.0, L - f, 1.2, 200, 6000, 0.004)), f, 0.9)
    place(o, level(rec(TORCH, 0.5, L - f, 1.3, 500, 8000, 0.003)) * curve(L - f, (0, 1), (L - f, 0)), f, 0.6)
    return open_up(o, 4.0, 0.4)


def mark_sear(L, r):
    """The burning ink bursts on his chest (0.40), is drawn together into the seal and eats into him, hissing."""
    b = 0.40 - AT["mark_sear"]
    o = np.zeros(N(L))
    place(o, force(0.3, r, 0.5), b, 0.6)
    place(o, shape(rec(WET, 0.0, 0.25, 0.75, 200, 5000, 0.001), 0.03, 0.04), b, 1.0)
    place(o, level(rec(TORCH, 0.6, L - b, 1.1, 800, 9000)) * grain(L - b, r, 20, 70, 0.6) * curve(L - b, (0, 0.3), (0.05, 1), (L - b - 0.05, 0.55), (L - b, 0)), b, 0.55)
    place(o, drawn(0.24, r, 1.6), b + 0.12, 0.45)
    return clear(o, 0.75)


def mark_stamp(L, r):
    """At the click of the guard the seal takes fire (0.80): a brand of iron pressed down with a man's weight, the fire opening out of it, a voice under it that says his guilt."""
    b = 0.80 - AT["mark_stamp"]; n = L - b
    o = np.zeros(N(L))
    place(o, force(n, r, 0.95), b, 1.0)
    place(o, roar(n, r, 0.85, 1.3, 1.25), b, 1.0)
    place(o, shape(rec(SLAM, 0.0, 0.3, 0.55, 90, 2600, 0.001), 0.03, 0.05), b, 0.8)
    place(o, throat(GROAN, 0.4, 0.6, r, (0.62, 0.48), 0.6, 100, 2400), b + 0.02, 0.5)
    place(o, flame(n, r, 1.6) * curve(n, (0, 0), (0.08, 1), (0.3, 0.4), (n, 0)), b, 0.35)
    return die(dense(open_up(o, 2.0), 1.8), b, 0.10, 0.22)


def step_pit(L, r):
    """The gate of hell in a blink: it opens under him, the hands are there at once and he is gone (0.19)."""
    x = pull(L, r, 0.0, 0.05, 0.10, 0.19)
    place(x, back(rec(IMPLODE, 0.0, 0.18, 1.2, 80, 4000)), 0.01, 0.5)
    return x


def step_pop(k):
    """One of the karma fires in him goes off (its blow 0.02 s into the file): small, torn, over before the next."""
    def make(L, r):
        o = np.zeros(N(L))
        place(o, level(roar(L - 0.02, r, 1.10 - 0.07 * k, 0.85 + 0.12 * k, 1.2 + 0.4 * k)), 0.02, 0.8)
        place(o, force(0.25, r, 0.55 + 0.08 * k), 0.02, 0.6)
        return die(dense(open_up(o, 1.9), 2.0), 0.02, 0.05, 0.06)
    return make


def step_big(L, r):
    """The sixth takes them all with it, and an Oni's roar (0.955)."""
    b = 0.955 - AT["step_big"]; n = L - b
    o = np.zeros(N(L))
    place(o, force(n, r, 1.5, 0.10, 0.11, 0.7), b, 1.4)
    place(o, level(roar(n, r, 0.72, 2.0, 1.1)), b, 1.3)
    place(o, throat(515856, 0.25, 0.7, r, (0.6, 0.42), 0.8, 70, 2400), b + 0.01, 0.9)
    return die(dense(open_up(o, 1.9), 2.2), b, 0.14, 0.2)


def step_back(L, r):
    """Down through the gate again behind him (0.96) and up out of the other (1.05)."""
    a = AT["step_back"]
    x = pull(L, r, 0.0, 0.88 - a, 0.92 - a, 1.00 - a)
    return x + 0.6 * level(rec(FIREWHOOSH, 0.0, L, 0.75, 150, 4500)) * curve(L, (0, 0), (1.03 - a, 0), (1.09 - a, 1), (L, 0))


def absorb_pull(L, r):
    """His fire is torn out of him by the ropes (0.27, 0.32, 0.37): it holds, strains, gives way and rushes into the blade (0.605), where it is swallowed."""
    a = AT["absorb_pull"]; e = 0.605 - a
    o = np.zeros(N(L))
    for i, q in enumerate((0.27, 0.32, 0.37)):
        place(o, shape(rec(TEAR, 0.15 + 0.3 * i, 0.2, 0.8 - 0.05 * i, 250, 5000, 0.002), 0.03, 0.04, 0.004), q - a, 0.7 + 0.12 * i)
        place(o, force(0.2, r, 0.35), q - a, 0.35)
    place(o, drawn(e, r, 1.5, 1.2), 0, 1.0)
    place(o, level(cross(back(rec(FIRE, 1.4, e, 0.8, 120, 6000)), rec(SOULS, 1.2, e, 0.6, 200, 4000), 0.7)) * np.linspace(0.2, 1, N(e)) ** 1.6, 0, 0.8)
    return clear(o, 0.75)


def absorb_heal(L, r):
    """The blade stands burning, the fire sinks into him, a beat of nothing, and it opens again out of him (0.86), deep and warm, ash turning in it."""
    b = 0.86 - AT["absorb_heal"]; n = L - b
    o = np.zeros(N(L))
    place(o, flame(b, r, 0.9, 0.8) * curve(b, (0, 0.8), (0.08, 1), (0.2, 0.35), (b - 0.015, 0)), 0, 0.5)
    place(o, level(bloom(rec(COMBUST, 0.2, n, 0.7, 70, 5000, 0.004), 0.05, 0.14, 0.16)), b, 1.0)
    place(o, level(bloom(rec(FIRE, 1.2, n, 0.72, 80, 5500, 0.004), 0.05, 0.14, 0.18)), b, 0.9)
    place(o, force(n, r, 0.9, 0.09, 0.12, 0.7), b, 0.55)
    place(o, flame(n, r, 1.6, 0.75) * curve(n, (0, 0), (0.15, 1), (0.4, 0.5), (n, 0)), b, 0.35)
    return open_up(o, 2.0)


def riposte_sink(L, r):
    """He sinks and the plates of his armour press together, then the stones take fire under his foot (0.26) and he is off."""
    o = np.zeros(N(L))
    place(o, kit.armour(0.3, r, 0.7, 0.5), 0.05, 0.4)
    place(o, drawn(0.26, r, 2.0), 0, 0.5)
    place(o, level(rec(FIREWHOOSH, 0.0, L - 0.26, 0.95, 180, 6000, 0.004)), 0.26, 0.8)
    place(o, shape(rec(GROUND, 0.6, 0.12, 0.8, 120, 4000, 0.001), 0.02, 0.03), 0.26, 0.6)
    return open_up(o, 3.2, 0.5)


def riposte_burst(L, r):
    """The cut goes up through him and a pillar of fire follows it out of the ground (0.445); scales of iron are torn off and thrown at the sky."""
    b = 0.445 - AT["riposte_burst"]; n = L - b
    o = np.zeros(N(L))
    place(o, force(n, r, 1.2), b, 1.1)
    up = fit(bend(level(rec(FIRE, 1.2, n * 1.2, 0.8, 80, 6500, 0.003)), 0.75, 1.15), n)       # it climbs: the only fire of his that rises
    place(o, up * curve(n, (0, 0), (0.014, 1), (0.16, 0.9), (0.4, 0.3), (n, 0)), b, 1.0)
    place(o, roar(n, r, 0.82, 1.6, 1.3), b, 1.0)
    place(o, shape(rec(SLAM, 0.0, 0.3, 0.8, 200, 6000, 0.001), 0.02, 0.05), b + 0.004, 0.9)
    place(o, level(rec(SHARDS, 0.3, n - 0.1, 0.6, 500, 6000, 0.03, 0.2)) * np.exp(-np.arange(N(n - 0.1)) / SR / 0.16), b + 0.1, 0.35)
    return dense(open_up(o, 1.9), 2.2)


ONI = 515856


def body_plant(L, r):
    """The katana goes into the stones before him (0.43)."""
    b = 0.43 - AT["body_plant"]
    o = np.zeros(N(L))
    place(o, rock(L - b, r, 1.1), b, 1.0)
    place(o, force(L - b, r, 0.8), b, 0.6)
    place(o, edge(0.2, 0.7, 0.62), b, 0.5)
    return clear(np.tanh(1.6 * level(o, 0.45)), 0.7)


def body_rise(L, r):
    """The fire climbs over him until nothing of him is seen, and the Oni behind him draws its breath in; at 0.90 all of it stops."""
    e = 0.895 - AT["body_rise"]
    o = np.zeros(N(L))
    ramp = np.linspace(0, 1, N(e)) ** 1.5
    place(o, (level(rec(FIRE, 1.2, e, 0.75, 90, 6500)) + 0.6 * flame(e, r, 1.0, 0.8)) * (0.25 + 0.75 * ramp), 0, 0.8)
    place(o, level(back(throat(ONI, 0.25, e, r, (0.42, 0.55), 0.7, 70, 2000))) * ramp, 0, 0.9)
    place(o, drawn(e, r, 2.2), 0, 0.7)
    return open_up(o, 2.0)


def body_oni(L, r):
    """The Oni comes down into him (0.90): its roar is his, the fire bursts off him and burns on."""
    b = 0.90 - AT["body_oni"]; n = L - b
    o = np.zeros(N(L))
    place(o, force(n, r, 1.5, 0.10, 0.11, 0.7), b, 1.2)
    place(o, level(kit.torn(throat(ONI, 0.25, n, r, (0.62, 0.40), 0.7, 60, 2600, (14, 44)), n, r, 0.6, 0.35, 0.9, 0.3, 0.45)) * curve(n, (0, 0), (0.03, 1), (0.34, 0.8), (0.7, 0.15), (n, 0)), b, 1.3)
    place(o, level(roar(n, r, 0.76, 1.9, 1.2)), b, 1.0)
    place(o, flame(n, r, 1.3, 0.75) * curve(n, (0, 0), (0.15, 1), (0.6, 0.6), (n, 0)), b, 0.3)
    return die(dense(open_up(o, 1.8), 2.0), b, 0.20, 0.24)


def sever_leap(L, r):
    """Cold fire breaks out under his feet and throws him straight up (0.30)."""
    b = 0.30 - AT["sever_leap"]; n = L - b
    o = np.zeros(N(L))
    place(o, force(0.3, r, 0.7), b, 0.6)
    place(o, cold(n, r) * curve(n, (0, 0.4), (0.02, 1), (0.14, 0.5), (n, 0)), b, 0.8)
    place(o, level(fit(bend(rec(DEEP, 0.0, n * 1.3, 1.0, 120, 5000, 0.004), 0.8, 1.25), n)) * curve(n, (0, 0.3), (0.05, 1), (0.22, 0.3), (n, 0)), b, 0.8)
    return open_up(o, 2.4, 0.5)


def sever_draw(L, r):
    """Up there everything holds its breath; the thumb shows two fingers of steel (0.77), it flashes, and the light is drawn into one line. Silence before the cut."""
    f = 0.77 - AT["sever_draw"]; e = 0.935 - AT["sever_draw"]
    o = np.zeros(N(L))
    place(o, level(back(rec(WHISPER, 0.8, f, 0.7, 300, 5000))) * np.linspace(0, 1, N(f)) ** 2, 0, 0.35)
    place(o, level(shape(rec(SCRAPE, 0.55, 0.12, 1.0, 900, 8000, 0.001), 0.035, 0.02)), f, 0.8)
    place(o, drawn(e - f, r, 0.9), f + 0.01, 0.9)
    return o


def sever_souls(L, r):
    """The line has gone through him (1.04): a cold weight with no fire in it, and what it cut loose is torn out of him and goes up, crying."""
    b = 1.04 - AT["sever_souls"]; n = L - b
    o = np.zeros(N(L))
    place(o, force(n, r, 1.25, 0.09, 0.10, 0.75), b, 1.2)
    place(o, level(bloom(rec(PORTAL, 0.8, n, 0.6, 70, 2500, 0.002), 0.012, 0.10, 0.14)), b, 0.8)
    place(o, shape(rec(TEAR, 0.4, 0.4, 0.7, 250, 5500, 0.001), 0.08, 0.06), b, 0.7)
    cry = fit(bend(level(rec(SCREAM, 1.8, n * 1.2, 0.72, 250, 4500, 0.01)), 0.62, 0.95), n)
    souls = level(cross(rec(SOULS, 1.2, n, 0.6, 200, 5000), rec(WHISPER, 0.8, n, 0.75, 250, 7000), 0.7, 18))
    place(o, (0.8 * cry * grain(n, r, 10, 30, 0.6) + souls) * curve(n, (0, 0), (0.06, 0.5), (0.16, 1), (0.45, 0.6), (n, 0)), b, 0.62)
    o = open_up(o, 1.9)
    return dense(o, 1.8) * curve(L, (0, 1), (b + 0.12, 1), (b + 0.35, 0.55), (L, 0))


def sever_gate(L, r):
    """The blue gate behind him: down (1.40 to 1.50) and up again at home (1.56), the same hands, colder."""
    a = AT["sever_gate"]
    x = pull(L, r, 0.0, 1.32 - a, 1.38 - a, 1.50 - a, True)
    return x + 0.55 * cold(L, r, 0.5) * curve(L, (0, 0), (1.53 - a, 0), (1.62 - a, 1), (1.72 - a, 0.5), (L, 0))


def realm_gather(L, r):
    """He sinks, and the fire of the whole field comes to him; the stones begin to shake."""
    e = 0.38
    o = np.zeros(N(L))
    place(o, drawn(e, r, 1.6, 1.2), 0, 1.0)
    place(o, level(fit(take(GROUND, 2.2, 2.7, 0.8, 90, 3500, 0.02, 0.03), e)) * np.linspace(0.1, 1, N(e)), 0, 0.6)
    return open_up(o, 1.8, 0.6)


def realm_leap(L, r):
    o = np.zeros(N(L))
    place(o, force(0.25, r, 0.7), 0.01, 0.6)
    place(o, level(rec(DEEP, 0.0, L, 1.05, 120, 5000, 0.004)) * curve(L, (0, 0.4), (0.05, 1), (L, 0)), 0, 0.9)
    place(o, level(rec(FIREWHOOSH, 0.0, L, 1.0, 200, 6000, 0.004)) * curve(L, (0, 0.6), (0.05, 1), (L, 0)), 0, 0.6)
    return open_up(o, 2.2, 0.6)


def realm_oni(L, r):
    """The giant stands up behind him while he hangs there: a chest that fills, sinew and bone that creak as the great blade is lifted; its breath stops before it strikes."""
    e = 0.94 - AT["realm_oni"]
    ramp = np.linspace(0, 1, N(e))
    o = np.zeros(N(L))
    place(o, level(throat(ONI, 0.25, e, r, (0.36, 0.50), 0.9, 55, 1900, (10, 26), 3.0)) * (0.2 + 0.8 * ramp ** 1.2), 0, 1.0)
    place(o, level(under(e, r, 44)) * ramp, 0, 0.6)
    place(o, level(rec(BEND, 0.3, e, 0.55, 90, 2600)) * ramp ** 1.5, 0, 0.45)
    place(o, drawn(e, r, 2.6), 0, 0.6)
    return clear(open_up(o, 1.8), 0.7)


def realm_slam(L, r):
    """The great katana comes down (1.04), the heaviest blow of his skills: the giant's whole weight, the stones, fire and its roar at once."""
    b = 1.04 - AT["realm_slam"]; n = L - b
    o = np.zeros(N(L))
    place(o, force(n, r, 1.9, 0.11, 0.13, 0.62), b, 1.6)
    place(o, rock(n, r, 2.0), b, 1.0)
    place(o, level(roar(n, r, 0.66, 2.6, 1.1)), b, 1.2)
    place(o, level(shape(rec(BRAAM, 0.0, n, 0.55, 55, 2400, 0.002), 0.18, 0.14, 0.010)), b, 0.6)
    place(o, throat(ONI, 0.25, min(n, 0.9), r, (0.52, 0.34), 0.8, 60, 2200, (12, 36), 3.0), b + 0.01, 0.9)
    return die(dense(open_up(o, 1.7), 2.6), b, 0.20, 0.24)


def realm_rift(L, r):
    """The air stays torn: hell breathes through it, and the cracks run out over the whole floor, one after the other, and glow."""
    o = np.zeros(N(L))
    depth = level(rec(GATES, 1.0, L, 0.7, 60, 2200)) + 0.8 * level(rec(PORTAL, 0.6, L, 0.55, 70, 1800))
    place(o, np.tanh(1.8 * tilt(depth) + depth) * curve(L, (0, 0), (0.08, 1), (0.4, 0.7), (L, 0)), 0, 0.8)
    q = 0.0
    for i in range(12):
        place(o, shape(take(GROUND, 0.6 + 0.71 * i, 0.8 + 0.71 * i, 0.75 + 0.04 * (i % 4), 150, 6000, 0.0006, 0.03), 0.012, 0.022, 0.0008), q, 0.75 - 0.045 * i)
        q += 0.030 + 0.005 * i
    place(o, level(cross(rec(SOULS, 1.2, L, 0.55, 180, 4000), rec(SCREAM, 1.8, L, 0.5, 200, 3000), 0.7)) * curve(L, (0, 0), (0.15, 0.8), (L, 0)), 0, 0.4)
    place(o, flame(L, r, 1.2, 0.7) * curve(L, (0, 0), (0.25, 0.8), (L, 0)), 0, 0.35)
    return clear(open_up(o, 1.7), 0.7)


def stance_ash(L, r):
    """Fire goes out of the blade: a breath let go, ash falling."""
    return (level(rec(SUCK, 0.0, L, 0.8, 200, 4500)) + 0.5 * level(rec(TORCH, 0.4, L, 0.7, 500, 6000))) * curve(L, (0, 0), (0.06, 1), (0.2, 0.4), (L, 0))


def stance_inferno(L, r):
    """It takes fire again, all at once."""
    return open_up(level(bloom(rec(COMBUST, 0.2, L, 0.95, 90, 6000, 0.004), 0.03, 0.06, 0.09)) + 0.8 * flame(L, r, 0.9) * curve(L, (0, 0), (0.06, 1), (0.25, 0.4), (L, 0)), 2.4)


def stance_purgatory(L, r):
    """It turns cold."""
    return cold(L, r, 0.2) * curve(L, (0, 0), (0.07, 1), (0.25, 0.45), (L, 0)) + 0.5 * level(under(L, r, 48)) * curve(L, (0, 0), (0.1, 1), (L, 0))


def stance_realm(L, r):
    """The field is hell from now on: something very large lets its breath go."""
    return clear(open_up(level(throat(ONI, 0.3, L, r, (0.36, 0.28), 0.9, 55, 1600, (8, 22), 3.0)) + 0.7 * level(rec(GATES, 1.4, L, 0.65, 60, 2000)), 1.8) * curve(L, (0, 0), (0.12, 1), (0.4, 0.6), (L, 0)), 0.7)


def karma_burn(L, r):
    """The karma fire on the enemy bites: it flares, hisses in him, and sinks again."""
    x = level(bloom(rec(FIRE, 1.3, L, 1.0, 180, 7000, 0.003), 0.015, 0.05, 0.07)) + 0.5 * level(rec(TORCH, 0.6, L, 1.2, 900, 9000)) * grain(L, r, 20, 70, 0.6) * curve(L, (0, 0.5), (0.05, 1), (L, 0))
    return open_up(x, 2.2)


def shield_block(L, r):
    """The blow goes into the wall of cold fire and is swallowed: dull, deep, and the fire closes over it."""
    o = np.zeros(N(L))
    place(o, force(L, r, 0.9), 0, 1.0)
    place(o, kit.armour(0.3, r, 0.8, 0.4), 0, 0.5)
    place(o, cold(L, r, 0.3) * curve(L, (0, 0.3), (0.05, 1), (0.18, 0.4), (L, 0)), 0, 0.6)
    return open_up(o, 1.8)


def shield_break(L, r):
    """This time it gives way: the same blow, torn through, and the cold fire flies apart and is gone."""
    o = np.zeros(N(L))
    place(o, force(L, r, 1.2), 0, 1.1)
    place(o, shape(rec(TEAR, 0.2, 0.35, 0.7, 250, 6000, 0.001), 0.06, 0.05), 0, 0.9)
    place(o, shape(rec(ICE, 0.5, 0.4, 0.75, 300, 6500, 0.001), 0.05, 0.07), 0.01, 0.7)
    place(o, cold(L, r, 0.6) * curve(L, (0, 1), (0.10, 0.9), (0.3, 0.3), (L, 0)), 0, 0.7)
    return die(dense(open_up(o, 1.9), 1.8), 0, 0.12, 0.16)


def body_reflect(L, r):
    """The fire of his body lashes back along the blow (0.20 to 0.27) and goes up on the enemy."""
    b = 0.12
    o = np.zeros(N(L))
    place(o, drawn(b, r, 1.6), 0, 0.5)
    place(o, level(shape(rec(WHIP, 0.0, 0.12, 0.7, 400, 6000, 0.001), 0.012, 0.025)), b - 0.01, 0.6)
    place(o, force(L - b, r, 0.9), b, 0.9)
    place(o, level(roar(L - b, r, 0.9, 1.2, 1.3)), b, 1.0)
    return die(dense(open_up(o, 1.9), 2.0), b, 0.08, 0.13)


CUES = {k: globals()[k] for k in AT if k[:-1] not in ("chain_lash", "step_pop")} | {f"step_pop{k + 1}": step_pop(k) for k in range(3)} | {f"chain_lash{k + 1}": lash(k) for k in range(3)}

if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for cid in sys.argv[2:] or list(AT):
        x = fit(CUES[cid](LEN[cid], np.random.default_rng(sum(map(ord, cid)))), LEN[cid])
        x = np.tanh(1.5 * level(x - x.mean(), 0.36))
        x[:N(0.002)] *= np.linspace(0, 1, N(0.002)); x[-N(0.04):] *= np.linspace(1, 0, N(0.04))
        write_wav(out / f"{cid}.wav", x * PEAK[cid] / np.abs(x).max())
        print(cid, "at %.2f, %.2f s" % (AT[cid], len(x) / SR))
