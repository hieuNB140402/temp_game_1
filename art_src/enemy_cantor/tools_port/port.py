"""Puts the Eclipse Cantor into a project: python port.py <copy he was made in> <target project> [all|none]. "all": every normal node and the modes' NORMAL pools, "none": no pool.
Safe to run again; text edits only, so other people's changes stay. Effects must be packed in the copy first (fx/pack.py)."""
import json, re, shutil, sys
from pathlib import Path
SRC, DST = Path(sys.argv[1]), Path(sys.argv[2]); POOLS = sys.argv[3] if len(sys.argv) > 3 else "none"; ID = "enemy_eclipse_cantor"


def edit(rel, old, new):
    p = DST / rel; s = p.read_text()
    if new in s: return
    assert s.count(old) == 1, (rel, old, s.count(old)); p.write_text(s.replace(old, new))


F = "scenes/battle/EnemyMoveDirector.gd"
edit(F, '	if at.begins_with("hero"): return hero.global_position + (Vector2(0.0, -190.0) if at == "hero_chest" else Vector2.ZERO)\n', '	if at == "hero_home": return hero.global_position + hero._home_pos - hero.position   # where he stands, though a blow or a dodge has him elsewhere\n	if at.begins_with("hero"): return hero.global_position + (Vector2(0.0, -190.0) if at == "hero_chest" else Vector2.ZERO)\n')
edit(F, '	if d.has("flare"): VfxKit', '	if d.has("dim"): FxLayers._dim(hud.enemy_actor.get_parent(), d["dim"] as Array)   # [alpha, in, hold, out]: the background goes dark behind the fighters\n	if d.has("flare"): VfxKit')
edit(F, '	if bool(d.get("behind", false)):   # the far layer of an effect with depth: drawn behind the hero\n		opts["behind"] = hero\n', '	if d.has("behind"):   # the far layer of an effect with depth: drawn behind the hero, or behind the "enemy"\n		opts["behind"] = hud.enemy_actor if str(d["behind"]) == "enemy" else hero\n')
edit(F, '	var pos: Vector2 = hero.global_position + (Vector2(0.0, -190.0) if at == "hero_chest" else Vector2.ZERO)\n	if at == "hero_home": pos += hero._home_pos - hero.position   # where he stands, though a blow is still driving him back\n	if not at.begins_with("hero"):\n		pos = hud.enemy_actor.rig_view().point_world(at)\n	pos += Vector2(', '	var pos: Vector2 = _place(at) + Vector2(')
edit("scenes/battle/HudStyle.gd", '	var row: Node = (hud.get("enemy_name_lbl") as Label).get_parent()\n	var old:', '	UiKit.fit_font(hud.get("enemy_name_lbl") as Label, NAME_ROOM, 38, 30)   # a long name (the Eclipse Cantor in Vietnamese) gets a smaller face, never an ellipsis\n	var row: Node = (hud.get("enemy_name_lbl") as Label).get_parent()\n	var old:')
if "const NAME_ROOM" not in (DST / "scenes/battle/HudStyle.gd").read_text(): edit("scenes/battle/HudStyle.gd", "const HP_H", "const NAME_ROOM: float = 420.0   # the enemy's name beside its rank badge\nconst HP_H")
e = next(x for x in json.loads((SRC / "data/enemies.json").read_text())["enemies"] if x["id"] == ID); e["baseStats"].update(maxHp=230, attack=38, defense=10, maxBreakGauge=80)
p = DST / "data/enemies.json"; s = p.read_text(); block = "    " + json.dumps(e, ensure_ascii=False, indent=2).replace("\n", "\n    ")
if f'"id": "{ID}"' in s: a = s.index("    {\n      \"id\": \"%s\"" % ID); b = s.index("\n    }", a) + 6; s = s[:a] + block + s[b:]
else: m = re.search(r"\n    \}\n  \]", s); s = s[: m.start()] + "\n    },\n" + block + s[m.start() + 6:]
json.loads(s); p.write_text(s)
if POOLS == "all":
    for rel in ("data/stages.json", "data/modes.json"):
        p = DST / rel; s = p.read_text()
        if ID not in s: s = re.sub(r'"enemy_lantern_warlock"(?=\]|, "enemy_eclipsed_knight")', '"enemy_lantern_warlock", "%s"' % ID, s)
        if rel.endswith("stages.json"):   # he leads chapter 4: the first normal fight of every stage and the last one of 4-5 are his alone
            i = s.index('"chapter": 4,'); j = s.index('"chapter": 5,'); c = s[i:j]; pool = r',\n          "enemyPool": \[[^\]]*\]'
            c = re.sub(r'"enemyId": "enemy_lantern_warlock"' + pool, '"enemyId": "%s"' % ID, c); c = re.sub(r'"enemyId": "enemy_kobold_mage"' + pool, '"enemyId": "%s"' % ID, c); s = s[:i] + c + s[j:]
            print("chapter 4:", c.count(ID))
        json.loads(s); p.write_text(s); print(rel, s.count(ID))
for a, b, skip in ((f"assets/sprites/units/{ID}", None, ("_rest*",)), (f"assets/sprites/vfx/{ID}", None, ()), (f"assets/audio/sfx/enemies/{ID}", None, ()), ("../art", "art_src/enemy_cantor", ())):
    shutil.copytree(SRC / a, DST / (b or a), dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.import", *skip))
for f in (SRC / "tools/rig").glob("cantor_*_shot.gd"): shutil.copy2(f, DST / "tools/rig" / f.name)
for n in ("cantor_cues.json", "synth_cantor.py"): shutil.copy2(SRC / "tools/audio" / n, DST / "tools/audio" / n)
p = DST / "data/audio.json"; s = p.read_text()
edit("art_src/ui_archive/make_portraits.py", '"enemy_lantern_warlock": 6,', '"enemy_lantern_warlock": 6, "enemy_eclipse_cantor": 6,')
print("ported", len(e["attacks"]), "attacks, pools:", POOLS)
