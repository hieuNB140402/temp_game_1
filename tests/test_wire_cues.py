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
    shutil.copytree(PROJECT / "assets" / "audio" / "bgm", root / "assets" / "audio" / "bgm", ignore=shutil.ignore_patterns("*.import"))   # the validator checks the music files
    for eid in json.loads((PROJECT / "data" / "audio.json").read_text(encoding="utf-8")).get("enemies", {}):   # the validator checks an enemy's
        RIG = f"assets/sprites/units/{eid}/rig/rig.json"                                                     # sound clips against its rig
        (root / RIG).parent.mkdir(parents=True); shutil.copy(PROJECT / RIG, root / RIG)
    manifest = json.loads((PROJECT / "tools/audio/samurai_cues.json").read_text(encoding="utf-8"))
    scratch_audio = json.loads((root / "data" / "audio.json").read_text(encoding="utf-8"))   # start from the state before any cue was wired
    scratch_hero = scratch_audio["heroes"][manifest["hero"]]
    scratch_hero.pop("enter", None)   # his entrance borrows the sounds of the cues taken out below
    for cue in manifest["cues"]:
        scratch_audio["sounds"].pop("hs_" + cue["id"], None)
        (scratch_hero["skills"].get(cue["skill"], {}) if cue["skill"] else scratch_hero).pop(cue["event"], None)
        (root / "assets/audio/sfx/heroes" / manifest["hero"] / f"{cue['id']}.wav").unlink(missing_ok=True)
    for key, entry in list(scratch_audio["sounds"].items()):   # a sound of something else that borrows one of those files (rule_flame_bite)
        name = str(entry.get("file", "")).removeprefix("res://")
        if name.startswith("assets/audio/sfx/heroes/" + manifest["hero"]) and not (root / name).exists():
            del scratch_audio["sounds"][key]
    (root / "data" / "audio.json").write_text(json.dumps(scratch_audio), encoding="utf-8")
    for name in ("step_pop2.wav", "pyre_burst2.WAV", "stance_inferno.wav", "not_a_cue.wav"):
        tone(files / name)
    run = lambda *a: subprocess.run([sys.executable, "-I", str(PROJECT / "tools/audio/wire_cues.py"), *a, "--root", str(root)], capture_output=True, text=True)
    r = run("wire", str(files))
    chk("wire succeeds and reports 3 files", r.returncode == 0 and "converted 3 file(s)" in r.stdout)
    audio = json.loads((root / "data" / "audio.json").read_text(encoding="utf-8"))
    hero = audio["heroes"]["hero_hellfire_samurai"]
    chk("a cue with two delays becomes two layers of one sound", [l["delayMs"] for l in hero["skills"]["sk_karma_step"]["start"]["layers"]] == [675, 805])
    chk("a pillar of Heavenfire Descent has a file of its own", [l["key"] for l in hero["skills"]["sk_karma_pyre"]["start"]["layers"]] == ["hs_pyre_burst2"])
    chk("a hero-level cue lands on the hero", hero["stanceInferno"]["layers"][0]["key"] == "hs_stance_inferno")
    chk("the basic attack entry is untouched", [l["key"] for l in hero["skills"]["sk_hellfire_basic"]["start"]["layers"]] == ["hs_hit_slash", "hs_hit_slash", "hs_sheathe"])
    chk("files that are not cues are ignored", not any("not_a_cue" in k for k in audio["sounds"]))
    chk("the wavs exist", all((root / "assets/audio/sfx/heroes/hero_hellfire_samurai" / f"{n}.wav").exists() for n in ("step_pop2", "pyre_burst2", "stance_inferno")))
    v = subprocess.run([sys.executable, str(PROJECT / ".agents/skills/content-balancing/scripts/validate_data.py"), "--data-dir", str(root / "data")], capture_output=True, text=True)
    chk("the wired audio.json validates", "PASSED with 0 errors" in v.stdout)
    (files / "step_pop2.wav").unlink()
    run("wire", str(files))
    again = json.loads((root / "data" / "audio.json").read_text(encoding="utf-8"))["heroes"]["hero_hellfire_samurai"]
    chk("wiring again keeps a converted sound whose source file is gone", len(again["skills"]["sk_karma_step"]["start"]["layers"]) == 2)
    (root / "assets/audio/sfx/heroes/hero_hellfire_samurai/step_pop2.wav").unlink()
    run("wire", str(files))
    gone = json.loads((root / "data" / "audio.json").read_text(encoding="utf-8"))["heroes"]["hero_hellfire_samurai"]
    chk("a cue without a sound is removed again", "start" not in gone["skills"].get("sk_karma_step", {}))
    st = run("status")
    chk("status lists the cues still missing", st.returncode == 0 and "2/57" in st.stdout)
    # --- an enemy's cues (wire_enemy_cues.py, Malvok's manifest)
    emv = json.loads((PROJECT / "tools/audio/malvok_cues.json").read_text(encoding="utf-8"))
    a2 = json.loads((root / "data" / "audio.json").read_text(encoding="utf-8"))
    a2.get("enemies", {}).pop("enemy_malvok", None)
    for cue in emv["cues"]:
        a2["sounds"].pop("malvok_" + cue["id"], None)
    (root / "data" / "audio.json").write_text(json.dumps(a2), encoding="utf-8")
    shutil.rmtree(root / "assets/audio/sfx/enemies/enemy_malvok", ignore_errors=True)
    efiles = Path(tmp) / "efiles"; efiles.mkdir()
    for name in ("cleave_slam.wav", "claw_rake.ogg.wav", "rust_bleed.wav", "claw_rake.wav"):
        tone(efiles / name)
    erun = lambda *a: subprocess.run([sys.executable, "-I", str(PROJECT / "tools/audio/wire_enemy_cues.py"), *a, "--root", str(root)], capture_output=True, text=True)
    r = erun("wire", str(efiles))
    chk("enemy wire succeeds and reports 3 files", r.returncode == 0 and "converted 3 file(s)" in r.stdout)
    mv = json.loads((root / "data" / "audio.json").read_text(encoding="utf-8"))["enemies"]["enemy_malvok"]
    chk("a cue on two clips lands on both, in clip time", mv["clips"]["atk_cleave"]["layers"] == [{"key": "malvok_cleave_slam", "delayMs": 1650}]
        and mv["clips"]["atk_cleave_chain"]["layers"] == [{"key": "malvok_cleave_slam", "delayMs": 800}])
    chk("the rake on Claw and the first Ripper hit", mv["clips"]["atk_claw"]["layers"][0]["delayMs"] == 1060 and mv["clips"]["atk_ripper_1"]["layers"][0]["delayMs"] == 1320)
    chk("an event cue lands in events", mv["events"] == {"bleed": {"layers": [{"key": "malvok_rust_bleed", "delayMs": 0}]}})
    chk("only clips with a sound are listed", set(mv["clips"]) == {"atk_cleave", "atk_cleave_chain", "atk_claw", "atk_ripper_1", "atk_ripper_3"})
    v = subprocess.run([sys.executable, str(PROJECT / ".agents/skills/content-balancing/scripts/validate_data.py"), "--data-dir", str(root / "data")], capture_output=True, text=True)
    chk("the wired enemy entry validates", "PASSED with 0 errors" in v.stdout)
    (root / "assets/audio/sfx/enemies/enemy_malvok/cleave_slam.wav").unlink(); (efiles / "cleave_slam.wav").unlink()
    erun("wire", str(efiles))
    mv = json.loads((root / "data" / "audio.json").read_text(encoding="utf-8"))["enemies"]["enemy_malvok"]
    chk("an enemy cue without a sound is removed again", "atk_cleave" not in mv["clips"] and "atk_claw" in mv["clips"])
    chk("enemy status counts the cues with a sound", "2/31" in erun("status").stdout)
print("WIRETEST pass=%d fail=%d" % (ok, bad))
sys.exit(1 if bad else 0)
