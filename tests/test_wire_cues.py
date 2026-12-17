#!/usr/bin/env python3
"""tools/audio/wire_cues.py on a scratch copy of the project data: converts a few cue files, rebuilds the layers, leaves the basic attack alone, keeps data/audio.json valid.
  python3 tests/test_wire_cues.py
"""
import json
import math
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
ok = bad = 0


def chk(name, cond):
    global ok, bad
    if cond:
        ok += 1
    else:
        bad += 1
        print("FAIL", name)


def tone(path: Path) -> None:
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100)
        w.writeframes(b"".join(struct.pack("<h", int(8000 * math.sin(i * 0.05))) for i in range(4410)))


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / "root"; files = Path(tmp) / "files"; files.mkdir()
    shutil.copytree(PROJECT / "data", root / "data")
    shutil.copytree(PROJECT / "assets" / "audio" / "sfx", root / "assets" / "audio" / "sfx", ignore=shutil.ignore_patterns("*.import"))
    manifest = json.loads((PROJECT / "tools/audio/samurai_cues.json").read_text(encoding="utf-8"))
    scratch_audio = json.loads((root / "data" / "audio.json").read_text(encoding="utf-8"))   # start from the state before any cue was wired
    scratch_hero = scratch_audio["heroes"][manifest["hero"]]
    for cue in manifest["cues"]:
        scratch_audio["sounds"].pop("hs_" + cue["id"], None)
        (scratch_hero["skills"].get(cue["skill"], {}) if cue["skill"] else scratch_hero).pop(cue["event"], None)
        (root / "assets/audio/sfx/heroes" / manifest["hero"] / f"{cue['id']}.wav").unlink(missing_ok=True)
    (root / "data" / "audio.json").write_text(json.dumps(scratch_audio), encoding="utf-8")
    for name in ("chain_cut1.wav", "pyre_pillar.WAV", "stance_inferno.wav", "not_a_cue.wav"):
        tone(files / name)
    run = lambda *a: subprocess.run([sys.executable, "-I", str(PROJECT / "tools/audio/wire_cues.py"), *a, "--root", str(root)], capture_output=True, text=True)
    r = run("wire", str(files))
    chk("wire succeeds and reports 3 files", r.returncode == 0 and "converted 3 file(s)" in r.stdout)
    audio = json.loads((root / "data" / "audio.json").read_text(encoding="utf-8"))
    hero = audio["heroes"]["hero_hellfire_samurai"]
    chk("a cue with two delays becomes two layers of one sound", [l["delayMs"] for l in hero["skills"]["sk_karma_chain"]["start"]["layers"]] == [390, 500])
    chk("five pillars, one file", len(hero["skills"]["sk_karma_pyre"]["start"]["layers"]) == 5)
    chk("a hero-level cue lands on the hero", hero["stanceInferno"]["layers"][0]["key"] == "hs_stance_inferno")
    chk("the basic attack entry is untouched", hero["skills"]["sk_hellfire_basic"] == {"start": "samurai_basic_attack", "impact": "none"})
    chk("files that are not cues are ignored", not any("not_a_cue" in k for k in audio["sounds"]))
    chk("the wavs exist", all((root / "assets/audio/sfx/heroes/hero_hellfire_samurai" / f"{n}.wav").exists() for n in ("chain_cut1", "pyre_pillar", "stance_inferno")))
    v = subprocess.run([sys.executable, str(PROJECT / ".agents/skills/content-balancing/scripts/validate_data.py"), "--data-dir", str(root / "data")], capture_output=True, text=True)
    chk("the wired audio.json validates", "PASSED with 0 errors" in v.stdout)
    (files / "chain_cut1.wav").unlink()
    run("wire", str(files))
    again = json.loads((root / "data" / "audio.json").read_text(encoding="utf-8"))["heroes"]["hero_hellfire_samurai"]
    chk("wiring again keeps a converted sound whose source file is gone", len(again["skills"]["sk_karma_chain"]["start"]["layers"]) == 2)
    (root / "assets/audio/sfx/heroes/hero_hellfire_samurai/chain_cut1.wav").unlink()
    run("wire", str(files))
    gone = json.loads((root / "data" / "audio.json").read_text(encoding="utf-8"))["heroes"]["hero_hellfire_samurai"]
    chk("a cue without a sound is removed again", "sk_karma_chain" not in gone["skills"])
    st = run("status")
    chk("status lists the cues still missing", st.returncode == 0 and "2/48" in st.stdout)
print("WIRETEST pass=%d fail=%d" % (ok, bad))
sys.exit(1 if bad else 0)
