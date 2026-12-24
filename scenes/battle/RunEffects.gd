class_name RunEffects
extends RefCounted
## Everything that changes a fight from outside the hero, in one list: the expedition's Blessings and Blood Contract and the stage's mutator.
## An effect is data. `bonuses` are stat changes (folded by `mods()` and applied by CombatFormula.apply_blessing_modifiers); `triggers` are
## actions on a battle event (run by `fire`). Relics, Curses and new mutators plug in by adding an entry with their own `source`; the FSM and
## the resolver only call `fire`. Data: data/expedition.json (`blessings`, `mutators`); spec: docs/ai_specs/06_run_effects.md.

const EVENTS: Array[String] = ["turn_start", "parry"]
const INT_KEYS: Array[String] = ["parryWindowMs"]

var effects: Array[Dictionary] = []   # each: the source data plus "source" = BLESSING | CONTRACT | MUTATOR
var mutator: String = "NONE"
var sky: SkyRule   # chapters 4 and 5: the moon's phases, the black flames (null elsewhere)


## `extra`: more effects from the mode (Endless Abyss: its ladder of rules and the Curses taken), each a def with its own "source".
static func build(blessings: Array, contract: Dictionary, mutator_id: String, extra: Array = []) -> RunEffects:
	var fx := RunEffects.new()
	fx.mutator = mutator_id
	for bl: Variant in blessings:
		if typeof(bl) == TYPE_DICTIONARY:
			fx.add("BLESSING", bl as Dictionary)
	if not contract.is_empty():
		fx.add("CONTRACT", {
			"id": str(contract.get("id", "")),
			"bonuses": {"parryWindowMs": -int(contract.get("parryPenaltyMs", 0))},
			"enemyAtkMult": float(contract.get("enemyAtkMult", 1.0)),
		})
	var dm: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("DataManager")
	var def: Dictionary = dm.call("get_mutator", mutator_id) if dm != null else {}
	if not def.is_empty():
		fx.add("MUTATOR", def)
	for ex: Variant in extra:
		if typeof(ex) == TYPE_DICTIONARY: fx.add(str((ex as Dictionary).get("source", "RULE")), ex as Dictionary)
	fx.sky = SkyRule.create(fx.first("sky"))
	return fx


func add(source: String, def: Dictionary) -> void:
	var e: Dictionary = def.duplicate(true)
	e["source"] = source
	effects.append(e)


## The stat changes of every effect, summed (the keys CombatFormula.apply_blessing_modifiers reads). `goldPct` (Gilded Hand) is no stat:
## ExpeditionManager.record_battle_clear reads it for the gold a stage run's battle adds to the bag.
func mods() -> Dictionary:
	var out: Dictionary = {"atkPct": 0.0, "defPct": 0.0, "maxHpPct": 0.0, "critRate": 0.0, "critDamage": 0.0, "parryWindowMs": 0, "breakMult": 0.0, "lifestealRatio": 0.0, "goldPct": 0.0}
	for e: Dictionary in effects:
		var b: Dictionary = e.get("bonuses", {}) as Dictionary
		for k: Variant in b:
			var ks: String = str(k)
			if ks in INT_KEYS:
				out[ks] = int(out.get(ks, 0)) + int(b[k])
			else:
				out[ks] = float(out.get(ks, 0.0)) + float(b[k])
	return out


## Strike-cue timing (fog): `cueLeadMult` multiplies the warning before each hit (1 = the data's own), `hideCueType` = the cue
## no longer shows whether the hit can be parried (a sound tells it instead). Folded over every effect's `timing`.
func timing() -> Dictionary:
	var out: Dictionary = {"cueLeadMult": 1.0, "hideCueType": false}
	for e: Dictionary in effects:
		var t: Dictionary = e.get("timing", {}) as Dictionary
		out["cueLeadMult"] = float(out["cueLeadMult"]) * float(t.get("cueLeadMult", 1.0))
		out["hideCueType"] = bool(out["hideCueType"]) or bool(t.get("hideCueType", false))
	return out


## The dark moon: what the enemy's hits are multiplied by right now.
func foe_mult() -> float: return sky.foe_mult() if sky != null else 1.0


func enemy_atk_mult() -> float:
	return product("enemyAtkMult")


## Rules folded over every effect (data/modes.json `curses`, expedition.json `mutators`): `product` for multipliers (enemyTempo,
## enemyHpMult, healMult), `total` for amounts (skillHpCostPct, skillDmgPct, apGainDelta, parryApDelta, perfectParryApDelta),
## `total_in` for a nested amount (variants.feintChance / echoChance), `first` for a block (hazard: Infernal Ground).
func product(key: String) -> float:
	var m: float = 1.0
	for e: Dictionary in effects: m *= float(e.get(key, 1.0))
	return m


func total(key: String) -> float:
	var t: float = 0.0
	for e: Dictionary in effects: t += float(e.get(key, 0.0))
	return t


func total_in(block: String, key: String) -> float:
	var t: float = 0.0
	for e: Dictionary in effects: t += float((e.get(block, {}) as Dictionary).get(key, 0.0))
	return t


func first(block: String) -> Dictionary:
	for e: Dictionary in effects:
		if e.has(block): return e[block] as Dictionary
	return {}


## Runs every trigger listening to `event`. Info: turn_start {"player": bool}; parry {"perfect": bool}.
## A trigger can ask for `side` ("player" / "enemy", turn_start) or `perfect` (parry). Its actions are summed over all
## matching triggers and applied once, so two heals show as one number: loseMaxHpPct, healMaxHpPct, gainAp, cleanse.
func fire(event: String, fsm: BattleFSM, info: Dictionary = {}) -> Dictionary:
	var sum: Dictionary = {"loseMaxHpPct": 0.0, "healMaxHpPct": 0.0, "gainAp": 0, "cleanse": false, "fired": []}
	if sky != null and event == "turn_start": sky.on_turn_start(fsm, bool(info.get("player", true)))
	for e: Dictionary in effects:
		for t: Variant in e.get("triggers", []) as Array:
			var tr: Dictionary = t as Dictionary
			if not _matches(tr, event, info):
				continue
			sum["loseMaxHpPct"] = float(sum["loseMaxHpPct"]) + float(tr.get("loseMaxHpPct", 0.0))
			sum["healMaxHpPct"] = float(sum["healMaxHpPct"]) + float(tr.get("healMaxHpPct", 0.0))
			sum["gainAp"] = int(sum["gainAp"]) + int(tr.get("gainAp", 0))
			sum["cleanse"] = bool(sum["cleanse"]) or bool(tr.get("cleanse", false))
			(sum["fired"] as Array).append("%s:%s" % [str(e.get("source", "")), str(e.get("id", ""))])
	if (sum["fired"] as Array).is_empty():
		return sum
	_apply(sum, fsm)
	return sum


static func _matches(tr: Dictionary, event: String, info: Dictionary) -> bool:
	if str(tr.get("on", "")) != event:
		return false
	if tr.has("side") and (str(tr["side"]) == "player") != bool(info.get("player", true)):
		return false
	return not bool(tr.get("perfect", false)) or bool(info.get("perfect", false))


static func _apply(sum: Dictionary, fsm: BattleFSM) -> void:
	var bus: Node = fsm._autoload("EventBus")
	var lose: float = float(sum["loseMaxHpPct"])
	if lose > 0.0 and fsm.player_hp > 1:   # a drain never kills: it stops at 1 HP
		fsm.player_hp = maxi(1, fsm.player_hp - maxi(1, roundi(float(fsm.player_max_hp) * lose)))
		bus.emit_signal("unit_hp_changed", true, fsm.player_hp, fsm.player_max_hp)
	if bool(sum["cleanse"]):
		(fsm._statuses["player"] as Array).clear()
	var heal: float = float(sum["healMaxHpPct"])
	if heal > 0.0:
		fsm._heal_player(maxi(1, roundi(float(fsm.player_max_hp) * heal)))
	if int(sum["gainAp"]) > 0:
		fsm._set_player_ap(fsm.player_ap + int(sum["gainAp"]))
