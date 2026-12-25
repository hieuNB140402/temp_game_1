"""Puts the Sunpiercer into a project: his own files are copied, every shared file gets only his lines, at an anchor that must be there exactly once (nothing is written over). Safe to run twice.
Usage: python -I port.py <the copy he was built in> <project> <folder with the mixed sounds (synth_sunpiercer.py)>"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SRC, DST = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
ID, KN = "enemy_sunpiercer", "enemy_eclipsed_knight"
HERE = Path(__file__).resolve().parent
OWN = ["art_src/enemy_sunpiercer", "assets/sprites/units/" + ID, "assets/sprites/vfx/" + ID, "assets/audio/sfx/enemies/" + ID, "tools/audio/synth_sunpiercer.py", "tools/audio/sunpiercer_cues.json",
       "assets/sprites/ui/archive/%s.png" % ID, "assets/sprites/ui/archive/%s.png.import" % ID, "tests/test_sunpiercer.gd", "tests/test_sunpiercer.gd.uid"]


def sub(path: str, old: str, new: str, count: int = 1, done: str = "") -> None:
    p = DST / path; s = p.read_text()
    if (done or new) in s: return
    n = s.count(old)
    if n != count: sys.exit("%s: the anchor is there %d times, not %d: %s" % (path, n, count, old[:90]))
    p.write_text(s.replace(old, new)); print("edited", path)


def after(path: str, anchor: str, line: str) -> None:
    """a line of a JSON table after the line that starts with `anchor`"""
    p = DST / path; s = p.read_text()
    if line in s: return
    m = re.findall(r"^%s.*\n" % re.escape(anchor), s, re.M)
    if len(m) != 1: sys.exit("%s: %d lines start with %s" % (path, len(m), anchor))
    t = m[0] if m[0].rstrip().endswith(",") else m[0].rstrip("\n") + ",\n"; add = line + (",\n" if m[0].rstrip().endswith(",") else "\n"); s = s.replace(m[0], t + add); json.loads(s); p.write_text(s); print("edited", path)


def main() -> None:
    if SRC != DST:
        for o in OWN + [str(f.relative_to(SRC)) for f in SRC.glob("tools/rig/archer_*")]:
            a, b = SRC / o, DST / o
            if not a.exists(): print("not there yet:", o); continue
            if a.is_dir():
                if b.exists(): shutil.rmtree(b)   # only his own folders
                shutil.copytree(a, b, ignore=shutil.ignore_patterns("__pycache__"))
            else: shutil.copy2(a, b)
    subprocess.run([sys.executable, "-I", str(HERE / "wire.py"), str(DST)], check=True)
    # sounds: the project's own tool wires data/audio.json from the files in his folder (they are already converted, so they go through unchanged in level)
    if ID not in json.loads((DST / "data/audio.json").read_text())["enemies"]:
        subprocess.run([sys.executable, str(DST / "tools/audio/wire_enemy_cues.py"), "wire", sys.argv[3], "--manifest", str(DST / "tools/audio/sunpiercer_cues.json"), "--root", str(DST)], check=True)
    sub("autoload/EnemySfx.gd", '"wave_break_big": "waveBreakBig"}   # the Black Tide Caller', '"wave_break_big": "waveBreakBig",\n\t"arrow_burst": "arrowBurst", "arrow_stone": "arrowStone", "sun_burst": "sunBurst"}   # the Sunpiercer, the line above the Black Tide Caller', done='"arrow_burst"')
    p = DST / ".agents/skills/content-balancing/scripts/validate_data.py"; s = p.read_text()
    if '"arrowBurst"' not in s: assert s.count('"waveBreakBig"') == 1; p.write_text(s.replace('"waveBreakBig"', '"waveBreakBig", "arrowBurst", "arrowStone", "sunBurst"'))
    # places: chapter 5's own normal fights draw the Knight or him; the modes' normal pools
    e = '          "enemyId": "%s",\n' % KN; sub("data/stages.json", e, e + '          "enemyPool": ["%s", "%s"],\n' % (KN, ID), 6, '"enemyPool": ["%s", "%s"]' % (KN, ID))
    sub("data/modes.json", '"%s"]' % KN, '"%s", "%s"]' % (KN, ID), 5, '"%s"]' % ID)
    # the ARCHIVE and the language
    st = json.loads((HERE / "story.json").read_text())["parts"]; p = DST / "data/archive.json"; s = p.read_text()
    if '"id": "%s"' % ID not in s:
        row = json.dumps({"id": ID, "show": 1.0, "parts": [{"title": x["title"], "text": x["text"]} for x in st]}, ensure_ascii=False, indent=1).replace("\n", "\n  ")
        m = '  {\n   "id": "enemy_malvok",'; assert s.count(m) == 1; s = s.replace(m, "  " + row + ",\n" + m); json.loads(s); p.write_text(s); print("edited data/archive.json")
    after("data/i18n/vi_data_b.json", ' "Eclipsed Knight":', ' "Sunpiercer": "Kẻ Bắn Mặt Trời"')
    prev = ' "Eclipse Fall":'
    for en, vi in (("Emberstring Shot", "Tên Dây Lửa"), ("Homing Shaft", "Mũi Tên Tìm Về"), ("Shoot Down the Sun", "Bắn Rơi Mặt Trời")):
        after("data/i18n/vi_battle.json", prev, " %s: %s" % (json.dumps(en), json.dumps(vi, ensure_ascii=False))); prev = " %s:" % json.dumps(en)
    p = DST / "data/i18n/vi_archive.json"; t = json.loads(p.read_text()); knight = [r for r in json.loads((DST / "data/archive.json").read_text())["monsters"] if r["id"] == "enemy_eclipse_cantor"][0]["parts"][2]["text"]; prev = " " + json.dumps(knight, ensure_ascii=False) + ":"
    for x in st:
        for en, vi in ((x["title"], x["vi_title"]), (x["text"], x["vi"])):
            if en not in t: after("data/i18n/vi_archive.json", prev, " %s: %s" % (json.dumps(en), json.dumps(vi, ensure_ascii=False)))
            prev = " " + json.dumps(en) + ":"
    p = DST / "art_src/ui_archive/make_portraits.py"; s = p.read_text()
    if ID not in s: p.write_text(s.replace('"%s": 4,' % KN, '"%s": 4, "%s": 4,' % (KN, ID))); print("edited make_portraits.py")
    # the tests that list the normal enemies
    for f in ("test_trial", "test_treasure", "test_abyss", "test_gargoyle"):
        p = DST / ("tests/%s.gd" % f); s = p.read_text()
        if ID not in s: s = re.sub(r'("enemy_eclipse_cantor", "%s")(\]|, "enemy_malvok")' % KN, r'\1, "%s"\2' % ID, s); assert ID in s; p.write_text(s.replace("the seven B enemies", "the eight B enemies").replace("Black Tide Caller, Eclipsed Knight)", "Black Tide Caller, Eclipsed Knight, Sunpiercer)")); print("edited", f)
    for f in ("test_warlock", "test_skullbeak", "test_spearman"): sub("tests/%s.gd" % f, 'six + ["%s"]' % KN, 'six + ["%s", "%s"]' % (KN, ID))
    sub("tests/test_redesign.gd", '"%s": "B",' % KN, '"%s": "B", "%s": "B",' % (KN, ID)); sub("tests/test_redesign.gd", 'pool == ["%s"]' % KN, 'pool == ["%s", "%s"]' % (KN, ID))
    sub("tests/test_eclipsed.gd", 'str((normals[0] as Dictionary)["enemyId"]) == ID and not (normals[0] as Dictionary).has("enemyPool")', '(normals[0] as Dictionary).get("enemyPool", []) == [ID, "%s"]' % ID)
    sub("tests/test_eclipsed.gd", 'chk("the modes\' normal pools draw him with the other six", lists.size() == 5 and lists.all(func(l: Variant) -> bool: return (l as Array).size() == 7', 'chk("the modes\' normal pools draw him with the other seven", lists.size() == 5 and lists.all(func(l: Variant) -> bool: return (l as Array).size() == 8')
    sub("tests/test_eclipsed.gd", 'he leads chapter 5: the first normal fight of all five stages is his (%d)', 'he leads chapter 5: the first normal fight of all five stages draws him or the Sunpiercer (%d)')


if __name__ == "__main__": main()
