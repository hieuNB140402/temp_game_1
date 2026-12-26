"""Puts the Gravelayer's data into a project: every shared file gets only his lines, at an anchor that must be there exactly once. Safe to run twice; his own files are copied beforehand.
Usage: python3 -I port.py <project> <rig.json> <folder with the mixed sounds>"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DST, RIG, SND = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3]
sys.path[:0] = [str(HERE), str(HERE.parent / "fx")]
import story  # noqa: E402
import wire  # noqa: E402

ID = "enemy_gravelayer"


def sub(path: str, old: str, new: str) -> None:
    p = DST / path; s = p.read_text()
    if new in s: return
    assert s.count(old) == 1, (path, s.count(old), old[:80]); s = s.replace(old, new); p.write_text(s); print("edited", path)
    if path.endswith(".json"): json.loads(s)


def after(path: str, key: str, en: str, vi: str) -> None:
    """a pair of a language table after the line of `key`"""
    p = DST / path; s = p.read_text()
    if json.loads(s).get(en) == vi: return
    m = re.findall(r"^ %s:.*\n" % re.escape(json.dumps(key, ensure_ascii=False)), s, re.M); assert len(m) == 1, (path, key, len(m))
    last = not m[0].rstrip().endswith(","); add = " %s: %s" % (json.dumps(en, ensure_ascii=False), json.dumps(vi, ensure_ascii=False))
    s = s.replace(m[0], (m[0].rstrip("\n") + ",\n" if last else m[0]) + add + ("\n" if last else ",\n")); json.loads(s); p.write_text(s)


def block(o, pad: str, step: int) -> str: return json.dumps(o, ensure_ascii=False, indent=step).replace("\n", "\n" + pad)


sub("data/enemies.json", '    {\n      "id": "enemy_azkarn",', "    " + block(wire.ENTRY, "    ", 2) + ',\n    {\n      "id": "enemy_azkarn",')
sub("data/karma_fx.json", '  "state_enemy_bloodmail_enter": [', '  "state_%s_enter": [\n' % ID + ",\n".join("   " + json.dumps(r) for r in wire.ENTER) + '\n  ],\n  "state_enemy_bloodmail_enter": [')
row = {"id": ID, "show": 1.0, "parts": [{"title": e, "text": t} for e, _, t, _ in story.PARTS]}
sub("data/archive.json", '  {\n   "id": "enemy_malvok",', "  " + block(row, "  ", 1) + ',\n  {\n   "id": "enemy_malvok",')
subprocess.run([sys.executable, str(HERE / "pools.py"), str(DST)], check=True)
after("data/i18n/vi_data_b.json", "Bloodmail", "Gravelayer", story.WORDS["Gravelayer"]); k = "Night of the Filling"
for w in ("Lay to Rest", "Tamp the Earth", "Headstone"): after("data/i18n/vi_battle.json", k, w, story.WORDS[w]); k = w
k = [r for r in json.loads((DST / "data/archive.json").read_text())["monsters"] if r["id"] == "enemy_bloodmail"][0]["parts"][2]["text"]
for te, tv, en, vi in story.PARTS:
    after("data/i18n/vi_archive.json", k, te, tv); after("data/i18n/vi_archive.json", te, en, vi); k = en
sub("autoload/EnemySfx.gd", '"blood_cut": "bloodCut", "blood_through": "bloodThrough"}   # Bloodmail; the Sunpiercer before it,', '"blood_cut": "bloodCut", "blood_through": "bloodThrough",   # Bloodmail\n\t"stone_break": "stoneBreak", "stone_split": "stoneSplit", "stone_past_by": "stonePast"}   # the Gravelayer; the Sunpiercer in the line above Bloodmail,')
sub(".agents/skills/content-balancing/scripts/validate_data.py", '"bloodCut", "bloodThrough"', '"bloodCut", "bloodThrough", "stoneBreak", "stoneSplit", "stonePast"')
sub("scenes/battle/EnemyMoveDirector.gd", 'opts["travel"] = float(d.get("travel", 0.3))\n', 'opts["travel"] = float(d.get("travel", 0.3)); opts["arc"] = float(d.get("arc", 0.0))   # "arc": the way bends so far up in its middle (pt)\n')
sub("scenes/battle/HitNumbers.gd", '"enemy_bloodmail": 284,', '"enemy_bloodmail": 284, "enemy_gravelayer": HEAD_PT,'.replace("HEAD_PT", "357"))
sub("art_src/ui_archive/make_portraits.py", '"enemy_bloodmail": 6,', '"enemy_bloodmail": 6, "enemy_gravelayer": 6,')
if ID not in json.loads((DST / "data/audio.json").read_text())["enemies"]:
    subprocess.run([sys.executable, str(DST / "tools/audio/wire_enemy_cues.py"), "wire", SND, "--manifest", str(DST / "tools/audio/gravelayer_cues.json"), "--root", str(DST)], check=True)
