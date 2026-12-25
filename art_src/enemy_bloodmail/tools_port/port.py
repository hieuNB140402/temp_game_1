"""Puts Bloodmail into a project: its own files are copied, every shared file gets only its lines, at an anchor that must be there exactly once (nothing is written over). Safe to run twice.
Usage: python -I port.py <the merged copy it was tested in> <project> <folder with the mixed sounds (synth_bloodmail.py)>"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SRC, DST = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
ID, KN, SP = "enemy_bloodmail", "enemy_eclipsed_knight", "enemy_sunpiercer"
HERE = Path(__file__).resolve().parent
OWN = ["art_src/enemy_bloodmail", "assets/sprites/units/" + ID, "assets/sprites/vfx/" + ID, "assets/audio/sfx/enemies/" + ID, "tools/audio/synth_bloodmail.py", "tools/audio/bloodmail_cues.json",
       "assets/sprites/ui/archive/%s.png" % ID, "assets/sprites/ui/archive/%s.png.import" % ID, "tests/test_bloodmail.gd", "tests/test_bloodmail.gd.uid"]


ENGINE = [('\tview.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST\n', '\tview.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST\n\tif bool(rig.meta.get("snap", false)):   # the whole figure on one pixel grid (rig.json "grid"), however its parts are turned (telegraph_glow.gdshader)\n\t\tview.set_instance_shader_parameter("cells", float(px) / float(rig.meta.get("grid", 6)))\n'),
          ('void fragment() {', '// RigView "snap": over 0, the picture is shown on one grid of so many cells a side, so the turned parts of a rig keep the pixels of one drawing.\ninstance uniform float cells = 0.0;\n\nvoid fragment() {'),
          ('\tvec4 base = texture(TEXTURE, UV);\n\tvec2 px = TEXTURE_PIXEL_SIZE * outline_width;\n', '\tvec2 at = cells > 0.5 ? (floor(UV * cells) + 0.501) / cells : UV;\n\tvec4 base = texture(TEXTURE, at);\n\tvec2 px = cells > 0.5 ? vec2(step(0.01, outline_width) / cells) : TEXTURE_PIXEL_SIZE * outline_width;\n')]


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
        for o in OWN + [str(f.relative_to(SRC)) for f in SRC.glob("tools/rig/bm_*")]:
            a, b = SRC / o, DST / o
            if not a.exists(): print("not there yet:", o); continue
            if a.is_dir():
                if b.exists(): shutil.rmtree(b)   # only its own folders
                shutil.copytree(a, b, ignore=shutil.ignore_patterns("__pycache__"))
            else: shutil.copy2(a, b)
    subprocess.run([sys.executable, "-I", str(HERE / "wire.py"), str(DST)], check=True)
    if ID not in json.loads((DST / "data/audio.json").read_text())["enemies"]:
        subprocess.run([sys.executable, str(DST / "tools/audio/wire_enemy_cues.py"), "wire", sys.argv[3], "--manifest", str(DST / "tools/audio/bloodmail_cues.json"), "--root", str(DST)], check=True)
    sub("tools/audio/beast_kit.py", '"enemy_cantor/sound", ', '"enemy_cantor/sound", "enemy_bloodmail/sound", ')
    # the engine: a rig drawn on one pixel grid
    sub("scenes/battle/RigView.gd", ENGINE[0][0], ENGINE[0][1], 1, 'rig.meta.get("snap"')
    sh = "assets/shaders/telegraph_glow.gdshader"; s = (DST / sh).read_text()
    if "uniform float cells" not in s:
        for old, new in ENGINE[1:]: assert s.count(old) == 1, old; s = s.replace(old, new)
        assert s.count("texture(TEXTURE, UV + vec2(") == 8; (DST / sh).write_text(s.replace("texture(TEXTURE, UV + vec2(", "texture(TEXTURE, at + vec2(")); print("edited", sh)
    sub("autoload/EnemySfx.gd", '"sun_burst": "sunBurst"}   # the Sunpiercer, the line', '"sun_burst": "sunBurst",\n\t"blood_cut": "bloodCut", "blood_through": "bloodThrough"}   # Bloodmail; the Sunpiercer before it, the line', done='"blood_cut"')
    p = DST / ".agents/skills/content-balancing/scripts/validate_data.py"; s = p.read_text()
    if '"bloodCut"' not in s: assert s.count('"sunBurst"') == 1; p.write_text(s.replace('"sunBurst"', '"sunBurst", "bloodCut", "bloodThrough"')); print("edited validate_data.py")
    # places: chapter 5's own normal fights, the modes' normal pools
    sub("data/stages.json", '"enemyPool": ["%s", "%s"]' % (KN, SP), '"enemyPool": ["%s", "%s", "%s"]' % (KN, SP, ID), 6)
    sub("data/modes.json", '"%s", "%s"]' % (KN, SP), '"%s", "%s", "%s"]' % (KN, SP, ID), 5)
    # the ARCHIVE and the language
    st = json.loads((HERE / "story.json").read_text())["parts"]; p = DST / "data/archive.json"; s = p.read_text()
    if '"id": "%s"' % ID not in s:
        row = json.dumps({"id": ID, "show": 1.0, "parts": [{"title": x["title"], "text": x["text"]} for x in st]}, ensure_ascii=False, indent=1).replace("\n", "\n  ")
        m = '  {\n   "id": "enemy_malvok",'; assert s.count(m) == 1; s = s.replace(m, "  " + row + ",\n" + m); json.loads(s); p.write_text(s); print("edited data/archive.json")
    after("data/i18n/vi_data_b.json", ' "Sunpiercer":', ' "Bloodmail": "Huyết Giáp Vô Chủ"')
    prev = ' "Shoot Down the Sun":'
    for en, vi in (("The Loose Arm", "Cánh Tay Lìa"), ("A Fitting", "Ướm Thử"), ("Night of the Filling", "Đêm Rót Đầy")):
        after("data/i18n/vi_battle.json", prev, " %s: %s" % (json.dumps(en), json.dumps(vi, ensure_ascii=False))); prev = " %s:" % json.dumps(en)
    p = DST / "data/i18n/vi_archive.json"; t = json.loads(p.read_text()); last = [r for r in json.loads((DST / "data/archive.json").read_text())["monsters"] if r["id"] == SP][0]["parts"][2]["text"]; prev = " " + json.dumps(last, ensure_ascii=False) + ":"
    for x in st:
        for en, vi in ((x["title"], x["vi_title"]), (x["text"], x["vi"])):
            if en not in t: after("data/i18n/vi_archive.json", prev, " %s: %s" % (json.dumps(en), json.dumps(vi, ensure_ascii=False)))
            prev = " " + json.dumps(en) + ":"
    p = DST / "art_src/ui_archive/make_portraits.py"; s = p.read_text()
    if ID not in s: assert s.count('"%s": 4,' % SP) == 1; p.write_text(s.replace('"%s": 4,' % SP, '"%s": 4, "%s": 6,' % (SP, ID))); print("edited make_portraits.py")
    # the tests that list the normal enemies
    for f in ("test_trial", "test_treasure", "test_abyss", "test_gargoyle"):
        p = DST / ("tests/%s.gd" % f); s = p.read_text()
        if ID not in s: s = re.sub(r'("%s", "%s")(\]|, "enemy_malvok")' % (KN, SP), r'\1, "%s"\2' % ID, s); assert ID in s; p.write_text(s.replace("the eight B enemies", "the nine B enemies").replace("Eclipsed Knight, Sunpiercer)", "Eclipsed Knight, Sunpiercer, Bloodmail)")); print("edited", f)
    for f in ("test_warlock", "test_skullbeak", "test_spearman"): sub("tests/%s.gd" % f, 'six + ["%s", "%s"]' % (KN, SP), 'six + ["%s", "%s", "%s"]' % (KN, SP, ID))
    sub("tests/test_redesign.gd", '"%s": "B",' % SP, '"%s": "B", "%s": "B",' % (SP, ID)); sub("tests/test_redesign.gd", 'pool == ["%s", "%s"]' % (KN, SP), 'pool == ["%s", "%s", "%s"]' % (KN, SP, ID))
    sub("tests/test_eclipsed.gd", '== [ID, "%s"]' % SP, '== [ID, "%s", "%s"]' % (SP, ID)); sub("tests/test_eclipsed.gd", "draws him or the Sunpiercer (%d)", "draws him, the Sunpiercer or Bloodmail (%d)")
    sub("tests/test_eclipsed.gd", 'draw him with the other seven", lists.size() == 5 and lists.all(func(l: Variant) -> bool: return (l as Array).size() == 8', 'draw him with the other eight", lists.size() == 5 and lists.all(func(l: Variant) -> bool: return (l as Array).size() == 9')
    sub("tests/test_sunpiercer.gd", 'nd.get("enemyPool", []) == [KNIGHT, ID]', 'nd.get("enemyPool", []) == [KNIGHT, ID, "%s"]' % ID); sub("tests/test_sunpiercer.gd", "draw him or the Eclipsed Knight (%d)", "draw him, the Eclipsed Knight or Bloodmail (%d)")
    sub("tests/test_sunpiercer.gd", 'draw him with the other seven", lists.size() == 5 and lists.all(func(l: Variant) -> bool: return (l as Array).size() == 8', 'draw him with the other eight", lists.size() == 5 and lists.all(func(l: Variant) -> bool: return (l as Array).size() == 9')


if __name__ == "__main__": main()
