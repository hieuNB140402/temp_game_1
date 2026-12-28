class_name HeroTrial
extends RefCounted
## A hero the player does not own, played for a while after an ad (roster.heroTrial; economy.json `heroTrialSeconds`). Home offers one (HeroTrialBtn,
## HeroTrialBoard), the list of heroes any of them (HeroCard). SaveManager.expire_hero_trial ends it.

const PLACEMENT: String = "hero_trial_home"   # the ad of Home's board; the list of heroes asks for "hero_trial"


## The heroes sold for Gems that the player does not own yet, the one whose day it is first.
static func offers() -> Array[Dictionary]:
	var all: Array[Dictionary] = []
	for h: Dictionary in _root("DataManager").call("get_all_heroes"):
		if HeroUnlock.for_sale(h): all.append(h)
	if all.is_empty(): return all
	var first: int = posmod(GameClock.day_index(_now()), all.size())
	return all.slice(first) + all.slice(0, first)


## The hero on trial now, {} without one (or once he has been bought).
static func running() -> Dictionary:
	if left() <= 0: return {}
	var h: Dictionary = _root("DataManager").call("get_hero", str(_record().get("heroId", "")))
	return {} if h.is_empty() or HeroUnlock.is_open(h) else h


## Seconds until the trial ends, by the latest time the save has seen, as expire_trial counts.
static func left() -> int:
	if str(_record().get("heroId", "")).is_empty(): return 0
	var seen: int = int((_data().get("antiCheat", {}) as Dictionary).get("maxTimestampEverSeen", 0))
	return maxi(0, int(_record().get("expiresAt", 0)) - maxi(_now(), seen))


## Home offers it once the stage of `heroTrialFrom` is won, while there is a hero left to own.
static func shown() -> bool:
	if not running().is_empty(): return true
	var won: Dictionary = (_data().get("progression", {}) as Dictionary).get("clearedStages", {})
	var from: Array = Economy.cfg().get("heroTrialFrom", [1, 1])
	return won.has("%d:%d" % [int(from[0]), int(from[1])]) and not offers().is_empty()


## The ad has been seen: he is the hero of the next run until his time is up.
static func start(hero_id: String) -> void:
	(_data()["roster"] as Dictionary)["heroTrial"] = {"heroId": hero_id, "expiresAt": _now() + Economy.hero_trial_seconds()}
	HeroUnlock.select(hero_id)


static func _record() -> Dictionary: return (_data().get("roster", {}) as Dictionary).get("heroTrial", {}) as Dictionary
static func _data() -> Dictionary: return _root("SaveManager").get("data") as Dictionary
static func _now() -> int: return int(_root("SaveManager").call("get_now_unix"))
static func _root(node: String) -> Node: return (Engine.get_main_loop() as SceneTree).root.get_node(node)
