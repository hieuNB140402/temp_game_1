"""Has Godot import as mono every wav whose two channels are the same (the mixes come out of make_* / wire_* as two equal channels): the same sound in half the memory and half the APK.
A sound with a real left and right stays stereo. Run it after adding sounds: python -I tools/audio/mono_import.py [--check]   (numpy not needed). Godot must import once after it."""
import re
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "assets" / "audio"


def same(p: Path) -> bool:
    with wave.open(str(p)) as w:
        if w.getnchannels() != 2: return False
        n, b = w.getsampwidth(), w.readframes(w.getnframes())
    return all(b[i::2 * n] == b[n + i::2 * n] for i in range(n))


def main() -> int:
    todo = kept = done = 0
    for p in sorted(ROOT.rglob("*.wav")):
        f = p.with_name(p.name + ".import")
        if not f.exists(): continue
        s = f.read_text()
        want = same(p)
        if not want: kept += 1; continue
        if "force/mono=true" in s: done += 1; continue
        todo += 1
        if "--check" in sys.argv: print("not mono yet:", p.relative_to(ROOT)); continue
        f.write_text(re.sub(r"force/mono=false", "force/mono=true", s))
    print("two equal channels: %d set now, %d already; %d left as they are (mono, or a real left and right)" % (todo, done, kept))
    return 1 if todo and "--check" in sys.argv else 0


if __name__ == "__main__": sys.exit(main())
