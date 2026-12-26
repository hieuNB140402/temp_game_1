"""Puts the Welltaster's data into a project: every shared file gets only his lines, at an anchor that must be there exactly once. Safe to run twice; his own files are copied beforehand.
Usage: python3 -I port.py <project> <folder with the mixed sounds>"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; DST, SND = Path(sys.argv[1]).resolve(), sys.argv[2]
sys.path.insert(0, str(HERE.parent / "fx")); import wire  # noqa: E402

ID, NAME, VI = "enemy_welltaster", "Welltaster", "Kẻ Thử Nước"
MOVES = (("A Sip", "Một Ngụm"), ("The Well Rope", "Dây Gàu"), ("The Bottom of the Well", "Đáy Giếng")); STORY = json.loads((HERE / "story.json").read_text()); LAST = "enemy_pyre_eater"      # he stands after it in every list


def sub(path: str, old: str, new: str) -> None:
    p = DST / path; s = p.read_text()
    if new in s: return
    assert s.count(old) == 1, (path, s.count(old), old[:80]); s = s.replace(old, new)
    if path.endswith(".json"): json.loads(s)
    p.write_text(s); print("edited", path)


def after(path: str, key: str, en: str, vi: str) -> None:
    """a pair of a language table after the line of `key`"""
    p = DST / path; s = p.read_text()
    if json.loads(s).get(en) == vi: return
    m = re.findall(r"^ %s:.*\n" % re.escape(json.dumps(key, ensure_ascii=False)), s, re.M); assert len(m) == 1, (path, key, len(m))
    last = not m[0].rstrip().endswith(","); add = " %s: %s" % (json.dumps(en, ensure_ascii=False), json.dumps(vi, ensure_ascii=False))
    s = s.replace(m[0], (m[0].rstrip("\n") + ",\n" if last else m[0]) + add + ("\n" if last else ",\n")); json.loads(s); p.write_text(s)


def block(o, pad: str, step: int) -> str: return json.dumps(o, ensure_ascii=False, indent=step).replace("\n", "\n" + pad)


def pools() -> None:
    """the normal nodes of chapters 2 and 3, and the NORMAL pool of every mode"""
    p = DST / "data/stages.json"; s = p.read_text(); have = list(re.finditer(r'"enemyPool": \[[^\]]*\]', s)); own = [st["chapter"] for st in json.loads(s)["stages"] for n in st["nodes"] if "enemyPool" in n]; assert len(have) == len(own); o, q, n = "", 0, 0
    for m, ch in zip(have, own):
        b = m[0]
        if ch in (2, 3) and f'"{LAST}"' in b and ID not in b: b = b.replace(f'"{LAST}"', f'"{LAST}", "{ID}"'); n += 1
        o += s[q:m.start()] + b; q = m.end()
    if n: s = o + s[q:]; json.loads(s); p.write_text(s); print("stage pools", n)
    p = DST / "data/modes.json"; s = p.read_text()
    if ID not in s: s = s.replace(f'"{LAST}", ', f'"{LAST}", "{ID}", '); json.loads(s); assert s.count(ID) == 5, s.count(ID); p.write_text(s); print("mode pools 5")


sub("data/enemies.json", '    {\n      "id": "enemy_azkarn",', "    " + block(wire.ENTRY, "    ", 2) + ',\n    {\n      "id": "enemy_azkarn",')
sub("data/karma_fx.json", '  "state_enemy_bloodmail_enter": [', '  "state_%s_enter": [\n' % ID + ",\n".join("   " + json.dumps(r) for r in wire.ENTER) + '\n  ],\n  "state_enemy_bloodmail_enter": [')
row = {"id": ID, "show": 1.0, "parts": [{"title": p["title"], "text": p["text"]} for p in STORY]}
sub("data/archive.json", '  {\n   "id": "enemy_malvok",', "  " + block(row, "  ", 1) + ',\n  {\n   "id": "enemy_malvok",')
pools(); after("data/i18n/vi_data_b.json", "Pyre Eater", NAME, VI); k = "Rake the Coals"
for en, vi in MOVES: after("data/i18n/vi_battle.json", k, en, vi); k = en
k = next(r for r in json.loads((DST / "data/archive.json").read_text())["monsters"] if r["id"] == LAST)["parts"][2]["text"]
for p in STORY: after("data/i18n/vi_archive.json", k, p["title"], p["vtitle"]); after("data/i18n/vi_archive.json", p["title"], p["text"], p["vtext"]); k = p["text"]
sub("scenes/battle/HitNumbers.gd", '"enemy_pyre_eater": 356,', '"enemy_pyre_eater": 356, "enemy_welltaster": 378,')
if ID not in json.loads((DST / "data/audio.json").read_text())["enemies"]:
    subprocess.run([sys.executable, str(DST / "tools/audio/wire_enemy_cues.py"), "wire", SND, "--manifest", str(DST / "tools/audio/welltaster_cues.json"), "--root", str(DST)], check=True)
