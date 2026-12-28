class_name HeroLevels
extends RefCounted
## Hero levels (data/hero_levels.json, docs/ai_specs/14_hero_levels.md): the experience each hero earns by winning fights, the points a level gives, where they
## were put, the reset and the gifts. Save: roster["levels"][hero id] = {"xp": n, "spent": {stat: points}, "resets": n, "gifts": [levels paid]}.
## A hero without an entry yet is credited for the fights the ARCHIVE counted before levels existed. The points are placed on
## scenes/home/StatsDialog.gd, the gifts are taken on the hero's page in the ARCHIVE (ArchiveEntry), the run's sum is shown by ExpCard.

const PATH: String = "res://data/hero_levels.json"

static var _cfg: Dictionary = {}
static var _run: Dictionary = {}   # what the hero earned since the run began: {"hero", "from", "to", "gain"}; the card at its end (ExpCard) takes it


static func _node(node_name: String) -> Node: return (Engine.get_main_loop() as SceneTree).root.get_node(node_name)


static func cfg() -> Dictionary:
	if _cfg.is_empty():
		var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH))
		if raw is Dictionary: _cfg = raw as Dictionary
		else: push_error("HeroLevels: cannot read %s" % PATH)
	return _cfg


static func max_level() -> int: return int(cfg().get("maxLevel", 30))
static func point_kinds() -> Array: return cfg().get("points", []) as Array


# --- The save ------------------------------------------------------------------------------------------------------------------

static func _all() -> Dictionary:
	var roster: Dictionary = (_node("SaveManager").get("data") as Dictionary).get("roster", {}) as Dictionary
	if not roster.has("levels"): roster["levels"] = {}
	return roster["levels"] as Dictionary


## What is saved for the hero, or what he starts with (read only: `_write` puts it in the save).
static func _entry(hero_id: String) -> Dictionary:
	var all: Dictionary = _all()
	if all.has(hero_id): return all[hero_id] as Dictionary
	return {"xp": mini(ArchiveBook.wins(hero_id) * int(cfg().get("creditXp", 0)), xp_at(max_level())), "spent": {}, "resets": 0, "gifts": []}


static func _write(hero_id: String, e: Dictionary) -> void:
	_all()[hero_id] = e
	_node("SaveManager").call("save_game")


# --- Experience and level --------------------------------------------------------------------------------------------------------

## The experience from `level` to the next one.
static func need(level: int) -> int: return int(cfg().get("needBase", 60)) + int(cfg().get("needStep", 40)) * (level - 1)


## All the experience it takes to stand at `level`.
static func xp_at(level: int) -> int:
	var n: int = 0
	for l: int in range(1, level): n += need(l)
	return n


static func level_of(xp: int) -> int:
	var l: int = 1
	while l < max_level() and xp >= need(l):
		xp -= need(l)
		l += 1
	return l


static func level(hero_id: String) -> int: return level_of(int(_entry(hero_id)["xp"]))


## {"level", "have", "need"}: how far the hero is into his level (at the last one both are 0).
static func progress(hero_id: String) -> Dictionary: return progress_at(int(_entry(hero_id)["xp"]))


static func progress_at(xp: int) -> Dictionary:
	var l: int = level_of(xp)
	if l >= max_level(): return {"level": l, "have": 0, "need": 0}
	return {"level": l, "have": xp - xp_at(l), "need": need(l)}


## What a won fight is worth: the enemy's role and how far along the fight is.
static func fight_xp(role: String, position: int) -> int:
	var base: float = float((cfg().get("roleXp", {}) as Dictionary).get(role, 10))
	return roundi(base * (1.0 + float(cfg().get("perStage", 0.0)) * float(maxi(1, position) - 1)))


## How far along the run's current fight is: the stage's place in the campaign, the Abyss floor or the Arena wave, else the player's progress.
static func position_of(em: Node) -> int:
	var prog: Dictionary = (_node("SaveManager").get("data") as Dictionary).get("progression", {}) as Dictionary
	var last: int = Economy.stage_position(99, 99)
	match str(em.get("mode")):
		"STAGE": return Economy.stage_position(int(em.get("chapter")), int(em.get("stage")))
		"ABYSS", "SURVIVAL": return mini(last, int(em.get("battles_cleared")) + 1)
	return Economy.stage_position(maxi(1, int(prog.get("highestChapter", 1))), maxi(1, int(prog.get("highestStage", 1))))


## The hero won a fight: {"gain", "from", "to"} (experience before and after). The last level takes no more.
static func grant(hero_id: String, amount: int) -> Dictionary:
	var e: Dictionary = _entry(hero_id)
	var from: int = int(e["xp"])
	e["xp"] = mini(from + maxi(0, amount), xp_at(max_level()))
	_write(hero_id, e)
	return {"gain": int(e["xp"]) - from, "from": from, "to": int(e["xp"])}


## The run's current fight is won: the hero who fought earns it at once (a vault trap is no fight), and the run's own sum grows.
static func win(em: Node, hero_id: String) -> void:
	var node: Dictionary = em.call("get_current_node") as Dictionary
	if hero_id.is_empty() or ArchiveBook.monster(str(node.get("enemyId", ""))).is_empty(): return
	var got: Dictionary = grant(hero_id, fight_xp(str(node.get("role", "NORMAL")), position_of(em)))
	if str(_run.get("hero", "")) != hero_id: _run = {"hero": hero_id, "from": got["from"], "gain": 0}
	_run["to"] = got["to"]
	_run["gain"] = int(_run["gain"]) + int(got["gain"])


static func begin_run() -> void: _run = {}


static func take_run() -> Dictionary:
	var r: Dictionary = _run
	_run = {}
	return r


# --- Points --------------------------------------------------------------------------------------------------------------------

static func spent(hero_id: String) -> Dictionary: return (_entry(hero_id)["spent"] as Dictionary).duplicate()


static func _sum(points: Dictionary) -> int:
	var n: int = 0
	for k: Variant in points: n += int(points[k])
	return n


static func free_points(hero_id: String) -> int: return maxi(0, level(hero_id) - 1 - _sum(_entry(hero_id)["spent"] as Dictionary))


## Puts `adds` {stat: points} for good; false (and nothing changes) when there are not that many.
static func spend(hero_id: String, adds: Dictionary) -> bool:
	var n: int = _sum(adds)
	if n <= 0 or n > free_points(hero_id): return false
	for k: Variant in adds:
		if int(adds[k]) < 0 or not point_kinds().any(func(p: Variant) -> bool: return str((p as Dictionary)["stat"]) == str(k)): return false
	var e: Dictionary = _entry(hero_id)
	var s: Dictionary = e["spent"] as Dictionary
	for k: Variant in adds: s[k] = int(s.get(k, 0)) + int(adds[k])
	_write(hero_id, e)
	return true


## The Gold the next reset costs (0: a free one is left).
static func reset_cost(hero_id: String) -> int:
	var r: Dictionary = cfg().get("reset", {}) as Dictionary
	return 0 if int(_entry(hero_id)["resets"]) < int(r.get("free", 0)) else int(r.get("gold", 0))


static func can_reset(hero_id: String) -> bool:
	return _sum(_entry(hero_id)["spent"] as Dictionary) > 0 and int(_node("SaveManager").call("get_currency", "gold")) >= reset_cost(hero_id)


static func reset(hero_id: String) -> bool:
	if not can_reset(hero_id): return false
	var cost: int = reset_cost(hero_id)
	if cost > 0 and not bool(_node("SaveManager").call("spend_currency", "gold", cost, false)): return false
	var e: Dictionary = _entry(hero_id)
	e["spent"] = {}
	e["resets"] = int(e["resets"]) + 1
	_write(hero_id, e)
	return true


## `stats` (CombatFormula.aggregate_hero_stats, gear in) with the hero's points on top; `more` are points not confirmed yet (the screen's preview).
static func apply(hero_id: String, stats: Dictionary, more: Dictionary = {}) -> Dictionary:
	var pts: Dictionary = _entry(hero_id)["spent"] as Dictionary
	var out: Dictionary = stats.duplicate(true)
	for p: Variant in point_kinds():
		var kind: Dictionary = p as Dictionary
		var stat: String = str(kind["stat"])
		var n: int = int(pts.get(stat, 0)) + int(more.get(stat, 0))
		if n <= 0: continue
		if kind.has("add"):
			var raw: float = float(stats[stat]) + float(kind["add"]) * float(n)
			out[stat] = minf(1.0, raw)
			out["critDamage"] = float(out["critDamage"]) + maxf(0.0, raw - 1.0)
		else:
			out[stat] = int(stats[stat]) + maxi(roundi(float(stats[stat]) * float(kind["pct"]) * float(n)), int(kind["least"]) * n)
	return out


# --- Gifts ---------------------------------------------------------------------------------------------------------------------

static func gifts() -> Array: return cfg().get("gifts", []) as Array


static func is_paid(hero_id: String, gift: Dictionary) -> bool:
	return (_entry(hero_id)["gifts"] as Array).any(func(v: Variant) -> bool: return int(v) == int(gift["level"]))


static func is_ready(hero_id: String, gift: Dictionary) -> bool: return level(hero_id) >= int(gift["level"]) and not is_paid(hero_id, gift)


## Marks the waiting gifts as taken and returns them, all or only that of the level `only`; ArchiveBook.claim pays and saves.
static func take_gifts(hero_id: String, only: int = 0) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for g: Variant in gifts():
		if is_ready(hero_id, g as Dictionary) and only in [0, int((g as Dictionary)["level"])]: out.append(g as Dictionary)
	if out.is_empty(): return out
	var e: Dictionary = _entry(hero_id)
	for g: Dictionary in out: (e["gifts"] as Array).append(int(g["level"]))
	_all()[hero_id] = e
	return out


## A gift to take on his page in the ARCHIVE.
static func gift_waits(hero_id: String) -> bool:
	return gifts().any(func(g: Variant) -> bool: return is_ready(hero_id, g as Dictionary))
