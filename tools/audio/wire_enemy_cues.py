#!/usr/bin/env python3
"""Wires an enemy's sound files into data/audio.json "enemies" from its cue manifest (default tools/audio/malvok_cues.json).

  tools/audio/wire_enemy_cues.py wire <folder>    convert every <cue id>.<ext> in the folder to wav (to_wav.sh) and rebuild the enemy's clips and events
  tools/audio/wire_enemy_cues.py sheet            write docs/audio_cues_<enemy>.md (the list of sounds to make: clip, time, length, feel)
  tools/audio/wire_enemy_cues.py status           which cues have a sound and which do not
  tools/audio/wire_enemy_cues.py preview <out>    mix each clip's layers on its timeline into <out>/<clip>.wav (+ all.wav, everything in turn)

--manifest <json> picks another enemy; --root <dir> works on another project root (tests). The enemy's entry is rebuilt from every cue that has a
sound, so wiring is repeatable. A clip's delays are clip time in ms (the game scales them with the clip's speed); an event plays when it happens.
"""
import argparse
import array
import json
import subprocess
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from wire_cues import _mix, find_source  # noqa: E402


def load(args):
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    audio = json.loads((Path(args.root) / "data" / "audio.json").read_text(encoding="utf-8"))
    return manifest, audio


def sound_dir(manifest) -> str:
    return f"assets/audio/sfx/enemies/{manifest['enemy']}"


def sound_key(manifest, cue) -> str:
    return manifest["enemy"].removeprefix("enemy_") + "_" + cue["id"]


def places(cue):
    """[(group, name, delay ms)]: every clip time of the cue, or its event."""
    if "event" in cue:
        return [("events", cue["event"], 0)]
    return [("clips", clip, int(ms)) for clip, delays in cue["clips"].items() for ms in delays]


def rebuild(manifest, audio, root: Path) -> int:
    sounds = audio["sounds"]
    entry = {"clips": {}, "events": {}}
    count = 0
    for cue in manifest["cues"]:
        rel = f"{sound_dir(manifest)}/{cue['id']}.wav"
        key = sound_key(manifest, cue)
        if not (root / rel).exists():
            sounds.pop(key, None)
            continue
        sounds[key] = {"file": f"res://{rel}", "volumeDb": cue["volumeDb"], "delayMs": 0, "pitchVariance": cue["pitchVariance"]}
        for group, name, ms in places(cue):
            entry[group].setdefault(name, {"layers": []})["layers"].append({"key": key, "delayMs": ms})
            count += 1
    for clip, spans in manifest.get("hush", {}).items():   # clip -> [[ms from its start, how long], ...]: the music falls silent
        for ms, hold in spans:
            entry["clips"].setdefault(clip, {"layers": []})["layers"].append({"key": f"hush:{hold}", "delayMs": ms})
    for group in entry.values():
        for value in group.values():
            value["layers"].sort(key=lambda layer: layer["delayMs"])
    audio.setdefault("enemies", {})[manifest["enemy"]] = {g: v for g, v in entry.items() if v}
    if manifest.get("silences"):      # the game's shared sounds this enemy does without
        audio["enemies"][manifest["enemy"]]["silences"] = manifest["silences"]
    if not audio["enemies"][manifest["enemy"]]:
        del audio["enemies"][manifest["enemy"]]
    return count


def cmd_wire(args, root: Path) -> None:
    manifest, audio = load(args)
    dest = root / sound_dir(manifest)
    done, missing = 0, []
    for cue in manifest["cues"]:
        src = find_source(Path(args.folder), cue["id"])
        if src is None:
            missing.append(cue["id"])
            continue
        dest.mkdir(parents=True, exist_ok=True)
        subprocess.run([str(HERE / "to_wav.sh"), str(src), str(dest / f"{cue['id']}.wav")], check=True, stdout=subprocess.DEVNULL)
        done += 1
    count = rebuild(manifest, audio, root)
    (root / "data" / "audio.json").write_text(json.dumps(audio, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"converted {done} file(s); {manifest['enemy']} now has {count} timed layer(s); no file yet for {len(missing)} cue(s)")


def cmd_status(args, root: Path) -> None:
    manifest, _ = load(args)
    todo = [c for c in manifest["cues"] if not (root / sound_dir(manifest) / f"{c['id']}.wav").exists()]
    print(f"{len(manifest['cues']) - len(todo)}/{len(manifest['cues'])} cues have a sound")
    for c in todo:
        print(f"  {'*' if c['priority'] == 1 else ' '} {c['id']}")


def cmd_preview(args, root: Path) -> None:
    manifest, _ = load(args)
    wavs = root / sound_dir(manifest)
    out = Path(args.folder)
    out.mkdir(parents=True, exist_ok=True)
    groups = {}
    for cue in manifest["cues"]:
        path = wavs / f"{cue['id']}.wav"
        if path.exists():
            for group, name, ms in places(cue):
                groups.setdefault(name, []).append((path, ms / 1000.0, 10 ** (cue["volumeDb"] / 20)))
    allw, t, marks = array.array("h"), 0.0, []
    for name, items in groups.items():
        samples = _mix(items)
        with wave.open(str(out / f"{name}.wav"), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100); w.writeframes(samples.tobytes())
        allw.extend(samples); allw.extend(array.array("h", [0] * 88200))
        marks.append((t, name))
        t += len(samples) / 2 / 44100 + 1.0
    with wave.open(str(out / "all.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100); w.writeframes(allw.tobytes())
    print(f"wrote {len(marks)} preview(s) + all.wav ({t:.1f} s) into {out}")
    for start, name in marks:
        print(f"  {start:5.1f} s  {name}")


def cmd_sheet(args, root: Path) -> None:
    manifest, _ = load(args)
    name = manifest["enemy"].removeprefix("enemy_")
    lines = [f"# Âm thanh {name.capitalize()}: danh sách cần làm", "",
             f"Mỗi dòng là một file. Đặt tên file đúng **id** (đuôi tuỳ ý: wav, m4a, mp3, ogg, flac), bỏ vào một thư mục, rồi chạy `tools/audio/wire_enemy_cues.py wire <thư mục>`. Mỗi id đã có tiếng trong game (Task 20.47); file cùng id sẽ thay nó.", "",
             "- **★** = quan trọng nhất (làm trước). Còn lại là tuỳ chọn.",
             "- **Lúc phát**: tên clip của Malvok và số ms tính từ lúc clip bắt đầu (game tự nhanh lên khi Malvok vào Cuồng Nộ), hoặc sự kiện trong trận.",
             "- Âm cảnh báo đòn, đỡ, né, trúng đòn chung của game vẫn phát như cũ.", "",
             "| | id | Lúc phát | Khoảnh khắc | Dài | Cảm giác |", "|---|---|---|---|---|---|"]
    for c in manifest["cues"]:
        when = f"sự kiện `{c['event']}`" if "event" in c else ", ".join(f"`{clip}` {', '.join(str(d) for d in ds)}" for clip, ds in c["clips"].items())
        lines.append(f"| {'★' if c['priority'] == 1 else ''} | `{c['id']}` | {when} | {c['moment']} | {c['length']} | {c['feel']} |")
    out = root / "docs" / f"audio_cues_{name}.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(root)} ({len(manifest['cues'])} cues)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["wire", "sheet", "status", "preview"])
    ap.add_argument("folder", nargs="?")
    ap.add_argument("--manifest", default=str(HERE / "malvok_cues.json"))
    ap.add_argument("--root", default=str(HERE.parent.parent))
    args = ap.parse_args()
    root = Path(args.root)
    if args.command in ("wire", "preview") and not args.folder:
        ap.error(f"{args.command} needs a folder")
    {"wire": cmd_wire, "sheet": cmd_sheet, "status": cmd_status, "preview": cmd_preview}[args.command](args, root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
