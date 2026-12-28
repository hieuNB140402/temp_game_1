class_name ArchiveBook
extends RefCounted
## The save side of the ARCHIVE tab (data/archive.json): which enemies were met and how often each was beaten, how many fights each hero won, and
## which milestones were claimed. Save: data["archive"] = {"met": [enemy ids], "kills": {id: n}, "wins": {hero id: n}, "claimed": {id: [goal indexes]},
## "stats": {name: n}} (the counts of BattleTally: parries, perfects, staggers... for the achievements and the records).
## A milestone reached opens its story part at once; its Gold and Gems wait until they are claimed. The screens are in scenes/archive/.

const PATH: String = "res://data/archive.json"

static var _cfg: Dictionary = {}


static func _node(node_name: String) -> Node: return (Engine.get_main_loop() as SceneTree).root.get_node(node_name)


static func cfg() -> Dictionary:
	if _cfg.is_empty():
		var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH))
		if raw is Dictionary: _cfg = raw as Dictionary
		else:
			push_error("ArchiveBook: cannot read %s" % PATH)
	return _cfg


static func _store() -> Dictionary:
	var data: Dictionary = _node("SaveManager").get("data") as Dictionary
	if not data.has("archive"): data["archive"] = {}
	var s: Dictionary = data["archive"] as Dictionary
	if not s.has("met"): s["met"] = []
	for k: String in ["kills", "wins", "claimed", "stats"]:
		if not s.has(k): s[k] = {}
	return s


# --- What the battles report ---------------------------------------------------------------------------------------------------

## A fight against `enemy_id` begins.
static func note_met(enemy_id: String) -> void:
	var met: Array = _store()["met"] as Array
	if monster(enemy_id).is_empty() or met.has(enemy_id): return   # a vault trap is no monster
	met.append(enemy_id)
	_node("SaveManager").call("save_game")


## A fight is won: once more for the enemy and for the hero.
static func note_win(enemy_id: String, hero_id: String) -> void:
	if monster(enemy_id).is_empty(): return
	var s: Dictionary = _store()
	if not (s["met"] as Array).has(enemy_id): (s["met"] as Array).append(enemy_id)
	(s["kills"] as Dictionary)[enemy_id] = kills(enemy_id) + 1
	if not hero_id.is_empty(): (s["wins"] as Dictionary)[hero_id] = wins(hero_id) + 1
	_node("SaveManager").call("save_game")


## What BattleTally counted in a fight: `adds` are summed, `bests` keep the higher one.
static func note_stats(adds: Dictionary, bests: Dictionary) -> void:
	var st: Dictionary = _store()["stats"] as Dictionary
	for k: String in adds: st[k] = int(st.get(k, 0)) + int(adds[k])
	for k: String in bests: st[k] = maxi(int(st.get(k, 0)), int(bests[k]))
	_node("SaveManager").call("save_game")


# --- What the screens ask ------------------------------------------------------------------------------------------------------

static func is_met(enemy_id: String) -> bool: return (_store()["met"] as Array).has(enemy_id)
static func kills(enemy_id: String) -> int: return int((_store()["kills"] as Dictionary).get(enemy_id, 0))
static func wins(hero_id: String) -> int: return int((_store()["wins"] as Dictionary).get(hero_id, 0))


## A lifetime number: a count of BattleTally, or one the save keeps elsewhere.
static func stat(key: String) -> int:
	var data: Dictionary = _node("SaveManager").get("data") as Dictionary
	match key:
		"wins":
			var n: int = 0
			for v: Variant in (_store()["wins"] as Dictionary).values(): n += int(v)
			return n
		"stages": return ((data.get("progression", {}) as Dictionary).get("clearedStages", {}) as Dictionary).size()
		"abyss": return AbyssRun.best_floor()
		"trial": return int((data.get("trial", {}) as Dictionary).get("best", 0))
		"survival": return SurvivalRun.best_wave()
		"relics": return RelicVault.owned_ids().size()
	return int((_store()["stats"] as Dictionary).get(key, 0))


static func is_unlocked(hero_id: String) -> bool:
	var roster: Dictionary = (_node("SaveManager").get("data") as Dictionary).get("roster", {}) as Dictionary
	return (roster.get("unlockedHeroes", []) as Array).has(hero_id)


## The ids of a section, in the order of its shelf.
static func ids(section: String) -> Array[String]:
	var out: Array[String] = []
	if section == "MONSTERS":
		for m: Variant in cfg().get("monsters", []) as Array: out.append(str((m as Dictionary)["id"]))
	elif section == "HEROES":
		for h: Dictionary in _node("DataManager").call("get_all_heroes"): out.append(str(h["id"]))
	elif section == "FEATS":
		for f: Variant in cfg().get("feats", []) as Array: out.append(str((f as Dictionary)["id"]))
	elif section == "RELICS":
		for r: Variant in _node("DataManager").call("get_all_relics"): out.append(str((r as Dictionary)["id"]))
	return out


static func relic_story(id: String) -> String: return str((cfg().get("relics", {}) as Dictionary).get(id, ""))


## A passage of the chronicle is told once its stage is cleared; the prologue always is.
static func is_told(part: Dictionary) -> bool:
	var stage: String = str(part.get("stage", ""))
	var data: Dictionary = _node("SaveManager").get("data") as Dictionary
	return stage.is_empty() or ((data.get("progression", {}) as Dictionary).get("clearedStages", {}) as Dictionary).has(stage.replace("-", ":"))


static func feat(id: String) -> Dictionary:
	for f: Variant in cfg().get("feats", []) as Array:
		if str((f as Dictionary)["id"]) == id: return f as Dictionary
	return {}


## The entry can be opened: the enemy was met / the hero is unlocked.
static func is_open(section: String, id: String) -> bool:
	if section == "RELICS": return RelicVault.level(id) > 0
	return section == "FEATS" or (is_met(id) if section == "MONSTERS" else is_unlocked(id))


static func open_count(section: String) -> int:
	return ids(section).filter(func(id: String) -> bool: return is_open(section, id)).size()


static func unit(section: String, id: String) -> Dictionary:
	return _node("DataManager").call("get_enemy" if section == "MONSTERS" else "get_hero", id) as Dictionary


## The archive's own row of an enemy: its size on the dais ("show") and its story parts.
static func monster(id: String) -> Dictionary:
	for m: Variant in cfg().get("monsters", []) as Array:
		if str((m as Dictionary)["id"]) == id: return m as Dictionary
	return {}


static func parts(section: String, id: String) -> Array:
	if section == "MONSTERS": return monster(id).get("parts", []) as Array
	return (unit(section, id).get("story", {}) as Dictionary).get("parts", []) as Array


static func goals(section: String, id: String) -> Array:
	if section == "HEROES": return cfg().get("heroGoals", []) as Array
	if section == "FEATS": return feat(id).get("goals", []) as Array
	return (cfg().get("monsterGoals", {}) as Dictionary).get(str(unit(section, id).get("rank", "B")), []) as Array


## How far a goal is: 0 up to its `need`.
static func progress(id: String, goal: Dictionary) -> int:
	var n: int = 0
	match str(goal.get("type", "")):
		"met": n = 1 if is_met(id) else 0
		"kills": n = kills(id)
		"open": n = 1 if is_unlocked(id) else 0
		"wins": n = wins(id) if feat(id).is_empty() else stat("wins")
		"skills": n = (_node("SkillTreeManager").call("get_unlocked_skill_ids", id) as Array).size() if is_unlocked(id) else 0
		_: n = stat(str(goal.get("type", "")))
	return mini(n, int(goal.get("need", 1)))


static func is_reached(id: String, goal: Dictionary) -> bool: return progress(id, goal) >= int(goal.get("need", 1))
static func is_claimed(id: String, index: int) -> bool: return ((_store()["claimed"] as Dictionary).get(id, []) as Array).any(func(v: Variant) -> bool: return int(v) == index)


## The goals of an entry that are reached and not claimed yet.
static func waiting(section: String, id: String) -> Array[int]:
	var out: Array[int] = []
	var list: Array = goals(section, id)
	for i: int in range(list.size()):
		if is_reached(id, list[i] as Dictionary) and not is_claimed(id, i): out.append(i)
	return out


## The entry has something to claim: a goal, or for a hero the gift of a level (HeroLevels).
static func is_waiting(section: String, id: String) -> bool: return not waiting(section, id).is_empty() or (section == "HEROES" and HeroLevels.gift_waits(id))


## A reward waits somewhere in the section ("" = anywhere in the ARCHIVE).
static func has_waiting(section: String = "") -> bool:
	for s: String in (["MONSTERS", "HEROES", "FEATS"] if section.is_empty() else [section]):
		for id: String in ids(s):
			if is_waiting(s, id): return true
	return false


## Pays what waits in an entry: {"gold", "gems"}. All of it, or only `one`: {"goal": index} or {"level": the level of a hero's gift}.
static func claim(section: String, id: String, one: Dictionary = {}) -> Dictionary:
	var paid: Dictionary = {"gold": 0, "gems": 0}
	var taken: Array[Dictionary] = []
	var done: Array = (_store()["claimed"] as Dictionary).get(id, []) as Array
	for i: int in waiting(section, id):
		if not one.is_empty() and int(one.get("goal", -1)) != i: continue
		done.append(i)
		taken.append(goals(section, id)[i] as Dictionary)
	if section == "HEROES" and (one.is_empty() or one.has("level")): taken.append_array(HeroLevels.take_gifts(id, int(one.get("level", 0))))
	if taken.is_empty(): return paid
	(_store()["claimed"] as Dictionary)[id] = done
	for g: Dictionary in taken:
		for c: String in paid.keys(): paid[c] = int(paid[c]) + int(g.get(c, 0))
	for c: String in paid.keys(): _node("SaveManager").call("add_currency", c, int(paid[c]), false)
	_node("SaveManager").call("save_game")
	return paid


## What a goal asks for, in words: "DEFEAT 5".
static func goal_text(goal: Dictionary) -> String:
	var n: int = int(goal.get("need", 1))
	match str(goal.get("type", "")):
		"met": return Loc.t("FIRST MEETING")
		"kills": return Loc.t("DEFEAT %d") % n
		"wins": return Loc.t("WIN %d FIGHTS") % n
		"skills": return Loc.t("OPEN %d SKILLS") % n
	return Loc.t("UNLOCK")
