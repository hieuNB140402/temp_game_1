#!/usr/bin/env python3
"""Render pixelfx effects into assets/sprites/vfx/karma/<name>/ (sheet.png + sheet.json + fx.json + CREDITS.txt) for FxFlip.

pixelfx (https://github.com/patch-gg/pixelfx, MIT, third-party) is NOT part of this project: clone it yourself and pass the checkout:
    git clone https://github.com/patch-gg/pixelfx ~/pixelfx
    python tools/fx/render_karma_fx.py list ~/pixelfx [words...]        # effect ids (filter by words: fire, slash, impact ...)
    python tools/fx/render_karma_fx.py render ~/pixelfx                 # everything in tools/fx/karma_fx_map.json
    python tools/fx/render_karma_fx.py render ~/pixelfx --only wave_hit
Needs numpy + Pillow (a venv is fine) and Node 18+. It drives the generate2dsprite skill's fx_pixelfx.py (the one place that knows pixelfx's command line, recolour and QA), then
crops every frame to the union of the effect's pixels and repacks them tightly (a pixelfx frame is the whole scene box, mostly empty: a game would keep tens of MB of nothing in memory),
writing the effect's pivot (where it is placed: the floor point, the hand, the target) in sheet.json's meta so FxFlip can put it on a point of the scene.
Ship the CREDITS.txt next to every effect and say in the game credits that these effects are code-drawn by pixelfx. The map's effects were chosen without rings, domes or halos (project rule).
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / ".claude" / "skills" / "generate2dsprite" / "scripts" / "fx_pixelfx.py"
OUT = ROOT / "assets" / "sprites" / "vfx" / "karma"
MAP = Path(__file__).with_name("karma_fx_map.json")


def run(args: list[str]) -> int:
    if not SKILL.exists():
        print("error: generate2dsprite's fx_pixelfx.py not found at", SKILL)
        return 1
    return subprocess.call([sys.executable, str(SKILL)] + args)


def patched_checkout(pixelfx: str, patches: list, into: Path) -> str:
    """A small copy of the checkout with some lines removed or replaced (e.g. the floor shock ring of flame-pillar: the project draws no rings); the original is never touched. MIT: the copy keeps LICENSE and NOTICE."""
    for d in ("src", "tools"):
        shutil.copytree(Path(pixelfx) / d, into / d)
    for f in ("package.json", "LICENSE", "NOTICE.md"):
        shutil.copy(Path(pixelfx) / f, into / f)
    for p in patches:
        file = into / p["file"]
        text = file.read_text(encoding="utf-8")
        lines = text.split("\n")
        keep = [ln for ln in lines if not any(w in ln for w in p.get("drop_lines_containing", []))]
        if p.get("drop_lines_containing") and len(keep) == len(lines):
            raise SystemExit("error: patch matched nothing in " + p["file"])
        text = "\n".join(keep)
        for r in p.get("replace", []):   # {"find": ..., "with": ...}: an exact, single replacement (e.g. `if (A && x) {` -> `if (false) {`)
            if text.count(r["find"]) != 1:
                raise SystemExit("error: patch text must occur exactly once in %s: %r" % (p["file"], r["find"]))
            text = text.replace(r["find"], r["with"])
        file.write_text(text, encoding="utf-8")
    return str(into)


def repack(tmp: Path, out: Path, seconds: float = 0.0, loop_from: float = 0.0) -> dict:
    """Crop every frame to the union bounding box of the effect and lay them out in a tight grid; returns a short report."""
    sheet = json.loads((tmp / "sheet.json").read_text(encoding="utf-8"))
    fx = json.loads((tmp / "fx.json").read_text(encoding="utf-8"))
    img = Image.open(tmp / "sheet.png").convert("RGBA")
    frames = []
    for f in sheet["frames"]:
        r = f["frame"]
        frames.append((img.crop((r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"])), int(f.get("duration", 33))))
    if seconds > 0.0:   # keep only the first `seconds` of the effect (the tail of a long one is smoke nobody sees)
        kept, t = [], 0.0
        for im, d in frames:
            if t >= seconds * 1000.0:
                break
            kept.append((im, d))
            t += d
        frames = kept
    looped = False
    if loop_from > 0.0:   # keep only the sustained part of a one-shot effect and play it round (a buff aura made from an eruption)
        t, kept = 0.0, []
        for im, d in frames:
            if t >= loop_from * 1000.0:
                kept.append((im, d))
            t += d
        frames, looped = kept, True
    box = None
    for im, _ in frames:
        a = np.asarray(im)[:, :, 3]
        ys, xs = np.where(a > 0)
        if len(xs):
            b = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
            box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    if box is None:
        raise SystemExit("error: the effect rendered nothing")
    box = tuple(int(v) for v in box)
    w, h = box[2] - box[0], box[3] - box[1]
    n = len(frames)
    cols = max(1, min(n, int(4096 // w)))
    rows = math.ceil(n / cols)
    packed = Image.new("RGBA", (cols * w, rows * h), (0, 0, 0, 0))
    meta_frames = []
    for i, (im, dur) in enumerate(frames):
        x, y = (i % cols) * w, (i // cols) * h
        packed.paste(im.crop(box), (x, y))
        meta_frames.append({"filename": f"{out.name} {i}", "frame": {"x": x, "y": y, "w": w, "h": h}, "duration": dur})
    pv = fx["effect"]["pivot"]
    out.mkdir(parents=True, exist_ok=True)
    packed.save(out / "sheet.png", optimize=True)
    meta = {"app": "karma render_karma_fx.py (pixelfx frames, cropped)", "image": "sheet.png", "size": {"w": packed.width, "h": packed.height},
            "pivot": [pv[0] - box[0], pv[1] - box[1]], "loop": bool(fx["effect"]["loop"]) or looped, "fps": fx["effect"]["fps"], "source": fx["effect"]["id"], "cropped_from": fx["effect"]["frameSize"]}
    (out / "sheet.json").write_text(json.dumps({"frames": meta_frames, "meta": meta}, indent=1), encoding="utf-8")
    fx["engine"] = {"sampling": "nearest", "pixelArt": True, "pivot": meta["pivot"], "cropped": list(box)}
    (out / "fx.json").write_text(json.dumps(fx, indent=1), encoding="utf-8")
    shutil.copy(tmp / "CREDITS.txt", out / "CREDITS.txt")
    return {"frames": n, "size": [w, h], "bytes": (out / "sheet.png").stat().st_size, "gpu_mb": round(packed.width * packed.height * 4 / 1e6, 1)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["list", "render"])
    ap.add_argument("pixelfx", help="path of your pixelfx checkout")
    ap.add_argument("words", nargs="*", help="list: filter words")
    ap.add_argument("--only", help="render: one effect name from the map")
    ap.add_argument("--out", default=str(OUT), help="render: output folder (default assets/sprites/vfx/karma)")
    a = ap.parse_args()
    if a.cmd == "list":
        return run(["list"] + a.words + ["--pixelfx", a.pixelfx])
    spec = json.loads(MAP.read_text(encoding="utf-8"))
    bad = 0
    for e in spec.get("effects", []):
        if a.only and e["name"] != a.only:
            continue
        out = Path(a.out) / e["name"]
        if out.exists():
            print("skip (exists, delete the folder to render again):", out)
            continue
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td) / "r"
            checkout = patched_checkout(a.pixelfx, e["patch"], Path(td) / "pixelfx") if e.get("patch") else a.pixelfx
            cmd = ["render", "--pixelfx", checkout, "--id", e["id"], "--output-dir", str(tmp), "--fps", str(e.get("fps", 15))]
            if e.get("ramp"):
                cmd += ["--ramp", ",".join(e["ramp"])]
            if e.get("opts"):
                cmd += ["--opts", json.dumps(e["opts"])]
            if run(cmd) != 0:
                bad += 1
                continue
            print(e["name"], json.dumps(repack(tmp, out, float(e.get("seconds", 0.0)), float(e.get("loop_from", 0.0)))))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
