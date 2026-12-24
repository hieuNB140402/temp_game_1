"""Valeria Veyr, everything from the owner's pictures to the game's files (needs numpy, scipy and Pillow):
<venv python> -I build.py <work dir> <project dir> [rig|fx]
rig: both forms from source/ > one rig.json; the Corrupted form keeps only its own pictures (rig/dark/) and origins ("forms", RigForm.gd).
fx: the 60 fps sheets (fx/states.py, fx/cuts.py, fx/rim.py, fx/abyss.py), then packed (art_src/enemy_veyrath/fx/pack.py)."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RIM = "harvest_rim blood_harvest 1.00 1.40"


def run(script, *args):
    subprocess.run([sys.executable, "-I", str(HERE / script), *map(str, args)], check=True, cwd=HERE)


def rig(work, game):
    run("rig/tools/build_valeria.py", "source", work / "rig")
    run("rig/tools/build_valeria.py", "source", work / "rig_dark", "dark")
    out = game / "assets/sprites/units/hero_valeria_veyr/rig"
    (out / "dark").mkdir(parents=True, exist_ok=True)
    one, two = (json.loads((work / d / "rig.json").read_text()) for d in ("rig", "rig_dark"))
    at = {p["name"]: p["origin"] for p in one["parts"]}
    for src, dst in (("rig", out), ("rig_dark", out / "dark")):
        for f in (work / src).glob("*.png"):
            if not f.name.startswith("_") and f.name != "portrait.png":
                shutil.copy(f, dst / f.name)
    one["forms"] = {"dark": {"aura": ["#0E0718", "#2A1048", "#5A2288", "#A01E3C"], "dir": "dark/", "ash": two["ash"], "origins": {p["name"]: p["origin"] for p in two["parts"] if p["origin"] != at[p["name"]]}}}
    (out / "rig.json").write_text(json.dumps(one, separators=(",", ":")))


def fx(work, game):
    raw = work / "fx"
    shutil.rmtree(raw, ignore_errors=True)
    raw.mkdir(parents=True)
    run("fx/states.py", raw)
    run("fx/cuts.py", raw)
    run("fx/rim.py", work / "rig", raw, *RIM.split())
    run("fx/abyss.py", work / "rig", raw)
    shutil.rmtree(raw / "mask")
    out = game / "assets/sprites/vfx/hero_valeria"
    for d in raw.iterdir():
        (out / d.name).mkdir(parents=True, exist_ok=True)
        for f in d.iterdir():
            shutil.copy(f, out / d.name / f.name)
    subprocess.run([sys.executable, "-I", str(HERE.parent / "enemy_veyrath/fx/pack.py"), str(out)], check=True)


if __name__ == "__main__":
    w, g = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    w.mkdir(parents=True, exist_ok=True)
    what = sys.argv[3] if len(sys.argv) > 3 else ""
    if what != "fx":
        rig(w, g)
    if what != "rig":
        fx(w, g)
