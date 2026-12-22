#!/usr/bin/env python3
"""Cuts the background music into an intro + a seamless loop body, levels it and writes OGG Vorbis (needs numpy and scipy).

  python -I tools/audio/make_music.py <folder with theme.mp3 and play.mp3> <out folder> [--wav]

The file starts with the intro and ends at E; the game jumps from E back to S (data/audio.json "music" `loopStartSec`), a whole number of
bars earlier, at the same place of the same phrase. The last beat before E is faded into the beat that leads into S, so sample E-1 is
followed by sample S exactly as in the recording: no click, no gap, no lost beat. GStreamer decodes and encodes.
"""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
LUFS = -17.0        # both tracks; the game plays them at data/audio.json `volumeDb` on top
CEILING = 10 ** (-1.5 / 20)
QUALITY = 0.3
# beat: seconds, phase: time of beat 0, s: the downbeat the loop starts on, beats: length of the loop, fade: crossfade in beats
TRACKS = {
    "bgm_theme": {"src": "theme.mp3", "beat": 0.49995, "phase": 0.0938, "s": 88, "beats": 176, "fade": 1.0},
    "bgm_battle": {"src": "play.mp3", "beat": 0.400048, "phase": 0.0674, "s": 112, "beats": 224, "fade": 1.0},
}


def gst(*args): subprocess.run(["gst-launch-1.0", "-q", *args], check=True)


def decode(src, tmp):
    out = Path(tmp) / "in.wav"
    gst("filesrc", f"location={src}", "!", "decodebin", "!", "audioconvert", "!", "audioresample", "!",
        f"audio/x-raw,format=S16LE,rate={SR},channels=2", "!", "wavenc", "!", "filesink", f"location={out}")
    return wavfile.read(out)[1].astype(np.float64) / 32768


def onsets(m, t0, t1, hop=32):
    s = m[int(t0 * SR):int(t1 * SR)]
    _, _, z = signal.stft(s, SR, nperseg=1024, noverlap=1024 - hop)
    f = np.maximum(np.diff(np.log1p(1000 * np.abs(z)), axis=1), 0).sum(0)
    return f - f.mean(), SR / hop


def align(m, ts, te, span, reach=0.03):
    """How far (s) the music at E really sits from the grid, from the note onsets around both points; and how alike they are (0..1)."""
    (u, fr), (v, _) = onsets(m, ts - span, ts + span), onsets(m, te - span, te + span)
    n = min(len(u), len(v)); u, v = u[:n], v[:n]
    c = signal.correlate(v, u, "full") / np.sqrt((u @ u) * (v @ v)); w = int(reach * fr); z = c[n - 1 - w:n + w]
    return (int(z.argmax()) - w) / fr, float(z.max())


def lufs(x):
    """Integrated loudness, ITU-R BS.1770 (K weighting for 44.1 kHz by the usual analogue prototypes, gated)."""
    def shelf(f0, g, q):
        k = np.tan(np.pi * f0 / SR); vh = 10 ** (g / 20); vb = vh ** 0.4996667741545416; a0 = 1 + k / q + k * k
        return [(vh + vb * k / q + k * k) / a0, 2 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0], [1, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0]
    b, a = shelf(1681.974450955533, 3.999843853973347, 0.7071752369554196); y = signal.lfilter(b, a, x, axis=0)
    k = np.tan(np.pi * 38.13547087602444 / SR); q = 0.5003270373238773; a0 = 1 + k / q + k * k
    y = signal.lfilter([1, -2, 1], [1, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0], y, axis=0)
    n, h = int(0.4 * SR), int(0.1 * SR)
    p = np.array([(y[i:i + n] ** 2).mean(0).sum() for i in range(0, max(1, len(y) - n), h)]) + 1e-12
    l = -0.691 + 10 * np.log10(p); g = p[l > -70]; g = g[-0.691 + 10 * np.log10(g) > -0.691 + 10 * np.log10(g.mean()) - 10]
    return float(-0.691 + 10 * np.log10(g.mean()))


def limit(x):
    """A look-ahead limiter: 5 ms ahead, a smooth gain; only the few peaks over the ceiling are touched."""
    pk = np.abs(x).max(1); need = np.minimum(1, CEILING / np.maximum(pk, 1e-9)); w = int(0.005 * SR)
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    return x * uniform_filter1d(minimum_filter1d(need, 2 * w + 1), 2 * w + 1)[:, None]


def cut(x, t):
    m = x.mean(1); b = t["beat"]; ts = t["phase"] + t["s"] * b; te = ts + t["beats"] * b
    off, like = align(m, ts, te, 4 * b); te += off
    lead = int(0.012 * SR)   # the cut sits 12 ms before the beat, ahead of the attack
    s, e, n = round(ts * SR) - lead, round(te * SR) - lead, int(t["fade"] * b * SR)
    a, c = x[e - n:e], x[s - n:s]; k = np.linspace(0, 1, n)[:, None]
    fo, fi = np.cos(k * np.pi / 2), np.sin(k * np.pi / 2)
    r = float((a * c).sum() / np.sqrt((a * a).sum() * (c * c).sum()))   # equal power, corrected for how alike the two waves are
    y = x[:e].copy(); y[e - n:] = (a * fo + c * fi) / np.sqrt(1 + 2 * r * fo * fi)
    return y, s, {"loopStartSec": s / SR, "lengthSec": e / SR, "offsetMs": round(off * 1000, 1), "onsetLikeness": round(like, 2), "waveCorr": round(r, 2)}


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); info = {}
    for name, t in TRACKS.items():
        with tempfile.TemporaryDirectory() as tmp:
            y, s, d = cut(decode(src / t["src"], tmp), t)
            before = lufs(y); y = limit(y * 10 ** ((LUFS - before) / 20)); wav = Path(tmp) / "o.wav"
            wavfile.write(wav, SR, np.round(np.clip(y, -1, 1) * 32767).astype(np.int16))
            if "--wav" in sys.argv: (out / f"{name}.wav").write_bytes(wav.read_bytes())
            ogg = out / f"{name}.ogg"
            gst("filesrc", f"location={wav}", "!", "wavparse", "!", "audioconvert", "!", "vorbisenc", f"quality={QUALITY}", "!", "oggmux", "!", "filesink", f"location={ogg}")
            d.update(loopStartSample=s, samples=len(y), sourceLufs=round(before, 1), lufs=round(lufs(y), 1), bytes=ogg.stat().st_size, kbps=round(ogg.stat().st_size * 8 / d["lengthSec"] / 1000)); info[name] = d
    print(json.dumps(info, indent=1))


main()
