"""Literal sounds for an enemy's attacks (Task 20.183): whole recordings, hardly processed, placed on the clip's own clock. A synth_<enemy>_skills.py lists its cues and calls run().
  CLIPS   {rig clip: (function(t), ms at which its second file begins or None)}: file `<prefix>_<clip>a` leads up to the blow, `b` is the blow
  EVENTS  {event: function(t)}: a file that plays the moment a hit is settled (EnemySfx)
In a function t(ms, sound, gain) puts a sound at ms, t(-ms, ...) lets it end there."""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402
import beast_kit as bk  # noqa: E402
from beast_kit import N, SR, take, write_wav  # noqa: E402,F401

bk.FOLDERS += [ROOT / "art_src" / h / "sound/mixkit" for h in ("hero_aldric", "hero_althea")]
CURVE = ([30, 55, 100, 170, 240, 420, 700, 2500, 6000, 12000], [.2, .7, 1.05, 1.0, .8, .78, 1.1, 1.2, .85, .45])


def add(*xs):
    o = np.zeros(max(len(x) for x, _ in xs))
    for x, g in xs: o[:len(x)] += x * g
    return o


def rise(x, p=1.4): return x * np.linspace(0, 1, len(x)) ** p
def fade(x, p=1.4): return x * np.linspace(1, 0, len(x)) ** p
def plate(p=.8, a=.14): return take(443746, a, a + .22 * p, p, 90, 9000, .004, .08)   # armour shifts
def boom(d=.45, p=.9, tau=.13): return take(1690, .33, .33 + d * p, p, 40, 1500, .002, d * .4, tau)
def step(p=.8): return take(3127, 7.55, 7.8, p, 60, 4000, .002, .1, .09)   # a weight on stone


def soft(x, k=.5):
    """the glare above 2.5 kHz taken down to k"""
    f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x) * np.interp(f, [1800, 3500], [1, k]), len(x))


def colour(x, curve):
    n = len(x) + N(.05); f = np.maximum(np.fft.rfftfreq(n, 1 / SR), 1); return np.fft.irfft(np.fft.rfft(x, n) * np.interp(np.log2(f), np.log2(curve[0]), curve[1]), n)[:len(x)]


def make(fn, cut, curve, drive):
    items = []
    def t(ms, x, g=1.0): k = 0 if ms < 0 else int(cut is not None and ms >= cut); items.append((k, -ms - len(x) * 1000 / SR if ms < 0 else ms, x * g))
    fn(t); items = [(k, m, x) if m >= 0 else (k, 0, x[int(-m * SR / 1000):]) for k, m, x in items]; L = max(int(m * SR / 1000) + len(x) for _, m, x in items); W = [np.zeros(L), np.zeros(L)]
    for k, m, x in items: i = int(m * SR / 1000); W[k][i:i + len(x)] += x
    w = colour(W[0] + W[1], curve); e = np.sqrt(np.convolve(w ** 2, np.ones(N(.05)) / N(.05), "same")).max(); out = []
    for k in sorted({k for k, _, _ in items}):
        a = min(int(m * SR / 1000) for q, m, _ in items if q == k); o = np.tanh(colour(W[k][a:], curve) * (.42 / e) * drive); o *= min(1, .89 / np.abs(o).max()); loud = np.nonzero(np.abs(o) > .004)[0]; o = o[:loud[-1] + 1]; m = min(len(o) // 3, N(.1)); o[-m:] *= np.linspace(1, 0, m) ** 2; o[:N(.002)] *= np.linspace(0, 1, N(.002)); out.append((round(a * 1000 / SR), o))
    return out


def run(doc, enemy, short, prefix, clips, events=None, volume=None, curve=CURVE, drive=1.95):
    if len(sys.argv) < 2: print(doc); return 2
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); plan, ev = {}, {}
    for c, (fn, cut) in clips.items():
        plan[c] = []
        for q, (ms, x) in zip("ab", make(fn, cut, curve, drive)): f = f"{prefix}_{c.replace('atk_', '')}{q}"; write_wav(out / (f + ".wav"), x); plan[c].append((f, ms))
    for e, fn in (events or {}).items(): f = f"{prefix}_{e.lower()}"; write_wav(out / (f + ".wav"), make(fn, None, curve, drive)[0][1]); ev[e] = f
    print(plan, ev)
    if "wire" in sys.argv:
        pr = Path(sys.argv[sys.argv.index("wire") + 1]); p = pr / "data/audio.json"; a = json.loads(p.read_text()); D = f"assets/audio/sfx/enemies/{enemy}/"; E = a["enemies"][enemy]
        for f in [f for v in plan.values() for f, _ in v] + list(ev.values()): shutil.copy(out / (f + ".wav"), pr / D); a["sounds"][f"{short}_{f}"] = {"file": "res://" + D + f + ".wav", "volumeDb": (volume or {}).get(f, 0), "delayMs": 0, "pitchVariance": .03}
        for c, v in plan.items(): E["clips"][c] = {"layers": [{"key": f"{short}_{f}", "delayMs": max(0, ms - 15)} for f, ms in v]}
        for e, f in ev.items(): E.setdefault("events", {})[e] = {"layers": [{"key": f"{short}_{f}", "delayMs": 0}]}
        p.write_text(json.dumps(a, ensure_ascii=False, indent=2) + "\n")
    return 0
