class_name StagePay
extends RefCounted
## What a campaign stage pays (2026-12-26, data/economy.json `stageRun`): the first win pays much (`firstWin`: the stage's Gold, Stones and Hell Ember times their
## multipliers, a sure piece of gear, at the end of a chapter a sure Relic, and the stage's first-clear Gems); every win after it only a little Gold (`repeat.goldPct`)
## and the hero's experience: no Stones, Hell Ember, gear, keys or Relics. What a run adds on its way (elites, EXECUTE, Gilded Hand, a Blood Pact, Curses) follows
## the same rule. `data/stages.json` keeps the base numbers, the modes read them.

static func _run() -> Dictionary: return Economy.cfg().get("stageRun", {}) as Dictionary
static func first_cfg() -> Dictionary: return _run().get("firstWin", {}) as Dictionary
static func key(stage: Dictionary) -> String: return "%d:%d" % [int(stage.get("chapter", 1)), int(stage.get("stage", 1))]


## Whether a win of this stage would be its first.
static func is_first(stage: Dictionary) -> bool:
	var sm: Node = (Engine.get_main_loop() as SceneTree).root.get_node("SaveManager")
	return not (((sm.get("data") as Dictionary)["progression"] as Dictionary)["clearedStages"] as Dictionary).has(key(stage))


## The multiplier on a stage's "gold", "stones" or "ember".
static func mult(what: String, first: bool) -> float:
	if first: return float(first_cfg().get(what + "Mult", 1.0))
	return float((_run().get("repeat", {}) as Dictionary).get("goldPct", 0.0)) if what == "gold" else 0.0


## {gold, upgradeStones} of the stage itself, before what the run adds.
static func base(stage: Dictionary, first: bool) -> Dictionary:
	var r: Dictionary = stage.get("rewards", {}) as Dictionary
	return {"gold": float(r.get("gold", 0)) * mult("gold", first), "upgradeStones": float(r.get("upgradeStones", 0)) * mult("stones", first)}


## The pieces of gear a win drops; the double-loot ad adds one to a first win.
static func gear(first: bool, double_loot: bool) -> int:
	return int(first_cfg().get("gear", 1)) + (1 if double_loot else 0) if first else 0


## The Relic a won node gives: none in a stage won before; the first win of a chapter's last stage gives one for sure.
static func relic(role: String, stage: Dictionary, first: bool) -> String:
	if not first: return ""
	var got: String = RelicVault.roll_for_node(role, stage)
	if got.is_empty() and role == "BOSS" and bool(stage.get("isBoss", false)) and int(first_cfg().get("bossRelic", 0)) > 0 and ends_chapter(stage): got = RelicVault.roll_drop("CHAPTER_BOSS", null, true)
	return got


static func ends_chapter(stage: Dictionary) -> bool:
	var dm: Node = (Engine.get_main_loop() as SceneTree).root.get_node("DataManager")
	return (dm.call("get_stage", int(stage.get("chapter", 0)), int(stage.get("stage", 0)) + 1) as Dictionary).is_empty()


## The Blood Contracts a run can be offered, without what a stage won before would not pay (their keys and Stones).
static func contracts(list: Array, first: bool) -> Array:
	if first: return list
	return list.map(func(c: Variant) -> Dictionary: return (c as Dictionary).merged({"bonusKeys": 0, "stoneMult": 1.0}, true))
