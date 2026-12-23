#!/usr/bin/env python3
"""Wires a hero's sound files into data/audio.json "heroes" from its cue manifest (default tools/audio/samurai_cues.json, the Hellfire Samurai).

  tools/audio/wire_cues.py wire <folder>   convert every <cue id>.<ext> found in the folder to wav (to_wav.sh) and (re)build the layers in data/audio.json
  tools/audio/wire_cues.py sheet           write docs/audio_cues_hellfire_samurai.md (the list of sounds to make: moment, time, length, feel)
  tools/audio/wire_cues.py status          which cues have a sound and which do not
  tools/audio/wire_cues.py preview <out>   mix each skill's layers on their timeline into <out>/<skill>.wav (+ all.wav, every skill in turn) to listen outside the game

--manifest <json> picks another hero (tools/audio/aldric_cues.json); --root <dir> works on another project root (tests). Layers are rebuilt from every cue that has a sound, so wiring is repeatable; entries that are not cues (the basic attack) are left alone.
"""
import argparse
import array
import json
import subprocess
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXTS = (".wav", ".m4a", ".mp3", ".ogg", ".flac", ".aac", ".opus")


MANIFEST = [HERE / "samurai_cues.json"]   # --manifest


def load(root: Path):
    manifest = json.loads(MANIFEST[0].read_text(encoding="utf-8"))
    audio = json.loads((root / "data" / "audio.json").read_text(encoding="utf-8"))
    return manifest, audio


def sound_dir(manifest) -> str:
    return f"assets/audio/sfx/heroes/{manifest['hero']}"


def sound_key(cue, manifest=None) -> str:
    """The samurai's keys are hs_<id>; another hero's ids carry their own prefix (manifest "prefix") and are used as they are."""
    return cue["id"] if manifest is not None and manifest.get("prefix") else "hs_" + cue["id"]


def uses(cue) -> list:
    """(skill, event, delays) of every place the cue's file plays: its own, plus "also" (the same file in other skills)."""
    return [(cue["skill"], cue["event"], cue["delays"])] + [(u["skill"], u["event"], u["delays"]) for u in cue.get("also", [])]


def find_source(folder: Path, cue_id: str):
    for p in sorted(folder.iterdir()):
        if p.stem.lower() == cue_id and p.suffix.lower() in EXTS:
            return p
    return None


def rebuild(manifest, audio, root: Path) -> int:
    """Declares a sound for every cue whose wav exists and rebuilds each event's layers from them."""
    hero = audio["heroes"].setdefault(manifest["hero"], {})
    sounds = audio["sounds"]
    layers = {}
    for cue in manifest["cues"]:
        rel = f"{sound_dir(manifest)}/{cue['id']}.wav"
        key = sound_key(cue, manifest)
        if not (root / rel).exists():
            sounds.pop(key, None)
            continue
        sounds[key] = {"file": f"res://{rel}", "volumeDb": cue["volumeDb"], "delayMs": 0, "pitchVariance": cue["pitchVariance"]}
        for skill, event, delays in uses(cue):
            use = next((u for u in cue.get("also", []) if u["skill"] == skill and u["event"] == event), cue)
            for i, delay in enumerate(delays):   # "minStacks" [1, 2, 3]: the i-th one plays only with that many stacks (Althea's Moonwick)
                layers.setdefault((skill, event), []).append({"key": key, "delayMs": int(delay)} | ({"minStacks": use["minStacks"][i]} if "minStacks" in use else {}))
    for cue in manifest["cues"]:   # clear events the manifest owns, then write the rebuilt ones
        for skill, event, _ in uses(cue):
            target = hero.setdefault("skills", {}).setdefault(skill, {}) if skill else hero
            target.pop(event, None)
    for (skill, event), items in layers.items():
        target = hero.setdefault("skills", {}).setdefault(skill, {}) if skill else hero
        target[event] = {"layers": sorted(items, key=lambda l: l["delayMs"])}
    for skill in [s for s, ev in hero.get("skills", {}).items() if not ev]:
        del hero["skills"][skill]
    return sum(len(v) for v in layers.values())


def cmd_wire(args, root: Path) -> None:
    manifest, audio = load(root)
    folder = Path(args.folder)
    dest = root / sound_dir(manifest)
    done, missing = [], []
    for cue in manifest["cues"]:
        src = find_source(folder, cue["id"])
        if src is None:
            missing.append(cue["id"])
            continue
        dest.mkdir(parents=True, exist_ok=True)
        subprocess.run([str(HERE / "to_wav.sh"), str(src), str(dest / f"{cue['id']}.wav")], check=True, stdout=subprocess.DEVNULL)
        done.append(cue["id"])
    count = rebuild(manifest, audio, root)
    (root / "data" / "audio.json").write_text(json.dumps(audio, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"converted {len(done)} file(s); audio.json now has {count} timed layer(s); no file yet for {len(missing)} cue(s)")


def cmd_status(root: Path) -> None:
    manifest, _ = load(root)
    have = [c["id"] for c in manifest["cues"] if (root / sound_dir(manifest) / f"{c['id']}.wav").exists()]
    todo = [c for c in manifest["cues"] if c["id"] not in have]
    print(f"{len(have)}/{len(manifest['cues'])} cues have a sound")
    for c in todo:
        print(f"  {'*' if c['priority'] == 1 else ' '} {c['id']}")


def _read(path: Path):
    with wave.open(str(path), "rb") as w:
        assert w.getsampwidth() == 2 and w.getframerate() == 44100, f"{path.name}: expected 16-bit 44.1 kHz (to_wav.sh output)"
        data = array.array("h", w.readframes(w.getnframes()))
        return data, w.getnchannels()


def _mix(items, tail=0.3):
    """items: [(wav path, delay s, gain)] -> stereo int16 samples of the whole timeline."""
    total = int((max(d + _len(p) for p, d, _ in items) + tail) * 44100)
    out = [0.0] * (total * 2)
    for path, delay, gain in items:
        data, ch = _read(path)
        base = int(delay * 44100) * 2
        for i in range(len(data) // ch):
            for c in range(2):
                j = base + i * 2 + c
                if j < len(out):
                    out[j] += data[i * ch + (c if ch == 2 else 0)] * gain
    peak = max(1.0, max(abs(v) for v in out) / 32000.0)   # no clipping when layers overlap
    return array.array("h", (int(v / peak) for v in out))


def _len(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def cmd_preview(args, root: Path) -> None:
    manifest, audio = load(root)
    hero = audio["heroes"].get(manifest["hero"], {})
    cues = {c["id"]: c for c in manifest["cues"]}
    wavs = root / sound_dir(manifest)
    out = Path(args.folder)
    out.mkdir(parents=True, exist_ok=True)
    groups = {}   # name -> items
    for cue in manifest["cues"]:
        path = wavs / f"{cue['id']}.wav"
        if path.exists():
            gain = 10 ** (cue["volumeDb"] / 20)
            for skill, event, delays in uses(cue):
                groups.setdefault(skill or event, []).extend((path, d / 1000.0, gain) for d in delays)
    order = list(dict.fromkeys(skill or event for c in manifest["cues"] for skill, event, _ in uses(c)))
    combined, marks, t = [], [], 0.0
    for name in order:
        if name not in groups:
            continue
        samples = _mix(groups[name])
        with wave.open(str(out / f"{name}.wav"), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100); w.writeframes(samples.tobytes())
        combined.append(samples + array.array("h", [0] * 88200))   # one second of silence (stereo) between skills
        marks.append((t, name))
        t += len(samples) / 2 / 44100 + 1.0
    if combined:
        allw = array.array("h")
        for c in combined:
            allw.extend(c)
        with wave.open(str(out / "all.wav"), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100); w.writeframes(allw.tobytes())
    print(f"wrote {len(marks)} preview(s) + all.wav ({t:.1f} s) into {out}")
    for start, name in marks:
        print(f"  {start:5.1f} s  {name}")


def cmd_sheet(root: Path) -> None:
    manifest, _ = load(root)
    names = json.loads((root / "data" / "skills.json").read_text(encoding="utf-8"))["skills"]
    skill_name = {s["id"]: s["name"] for s in names}
    title = manifest.get("title", "Hellfire Samurai")
    flag = "" if MANIFEST[0].name == "samurai_cues.json" else f" --manifest tools/audio/{MANIFEST[0].name}"
    lines = [f"# Âm thanh {title}: danh sách cần làm", "",
             f"Mỗi dòng là một file. Đặt tên file đúng **id** (đuôi tuỳ ý: wav, m4a, mp3, ogg, flac), bỏ vào một thư mục, rồi chạy `tools/audio/wire_cues.py wire <thư mục>{flag}`. Không cần đủ hết: thiếu file nào thì chiêu đó im lặng ở chỗ đó.", "",
             "- **★** = quan trọng nhất (làm trước). Còn lại là tuỳ chọn.",
             "- **Thời điểm** tính bằng ms từ lúc chiêu bắt đầu (sự kiện của hero tính từ lúc sự kiện xảy ra). Một file có thể phát nhiều lần (ví dụ 5 cột lửa).",
             "- Âm đòn trúng chung của game (hit nhẹ/nặng) vẫn phát như cũ; nếu muốn tắt cho chiêu nào thì báo.",
             "- Độ dài chỉ là gợi ý: file dài hơn vẫn phát hết.", ""]
    groups = {}
    for c in manifest["cues"]:
        groups.setdefault(c["skill"] or "", []).append(c)
    for sid, cues in groups.items():
        lines += [f"## {skill_name.get(sid, 'Sự kiện cơ chế (Thế, Nghiệp Hỏa, khiên, phản nổ)')}" + (f" (`{sid}`)" if sid else ""), "",
                  "| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |", "|---|---|---|---|---|---|"]
        for c in cues:
            more = "".join(f"; {skill_name.get(u['skill'], u['skill'])}: {', '.join(str(d) for d in u['delays'])}" for u in c.get("also", []))
            lines.append(f"| {'★' if c['priority'] == 1 else ''} | `{c['id']}` | {', '.join(str(d) for d in c['delays'])}{more} | {c['moment']} | {c['length']} | {c['feel']} |")
        lines.append("")
    out = root / "docs" / f"audio_cues_{manifest['hero'].replace('hero_', '')}.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {out.relative_to(root)} ({len(manifest['cues'])} cues)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["wire", "sheet", "status", "preview"])
    ap.add_argument("folder", nargs="?")
    ap.add_argument("--root", default=str(HERE.parent.parent))
    ap.add_argument("--manifest", default=str(HERE / "samurai_cues.json"))
    args = ap.parse_args()
    MANIFEST[0] = Path(args.manifest)
    root = Path(args.root)
    if args.command == "wire":
        if not args.folder:
            ap.error("wire needs a folder")
        cmd_wire(args, root)
    elif args.command == "sheet":
        cmd_sheet(root)
    elif args.command == "preview":
        if not args.folder:
            ap.error("preview needs an output folder")
        cmd_preview(args, root)
    else:
        cmd_status(root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
