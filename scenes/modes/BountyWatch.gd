class_name BountyWatch
extends RefCounted
## The conditions of one bounty fight (BountyRun), counted from the battle's signals: the hero's turns (a turn starts when the hero's
## turn begins; an extra action is not one), the hits taken (a dodge or a parry is not a hit; an eruption that lands is), the Perfect
## parries and dodges. `broken` fires the moment a condition can no longer be met: a turn past the limit (when that turn would begin),
## a hit past the limit. How the target died is checked on the kill (`kill_failure`: EXECUTE, enough Perfects). The sealed rules
## (No Skills, Dodge Only...) cannot be broken: the fight enforces them. Used by BountyOverlay and by the bounty sim.

signal changed(id: String)   # a count moved ("turns", "hits", "perfects")
signal broken(reason: String)
signal phase(state: int)   # the hero's decision or the enemy's telegraph began (after the HUD set its banner)

var conds: Array[Dictionary] = []
var turns: int = 0
var hits: int = 0
var perfects: int = 0
var failed: String = ""   # the reason, once broken
var _fsm: BattleFSM
var _bus: Node


func _init(conditions: Array, fsm: BattleFSM) -> void:
	for v: Variant in conditions: conds.append(v as Dictionary)
	_fsm = fsm


func attach(bus: Node) -> void:
	_bus = bus
	bus.connect("battle_state_changed", _on_state)
	bus.connect("defense_resolved", _on_defense)


func detach() -> void:
	if _bus == null or not is_instance_valid(_bus): return
	if _bus.is_connected("battle_state_changed", _on_state): _bus.disconnect("battle_state_changed", _on_state)
	if _bus.is_connected("defense_resolved", _on_defense): _bus.disconnect("defense_resolved", _on_defense)
	_bus = null


func cond(id: String) -> Dictionary:
	for c: Dictionary in conds:
		if str(c.get("id", "")) == id: return c
	return {}


func limit(id: String) -> int: return int(cond(id).get("n", 0))
func uses(id: String) -> bool: return not cond(id).is_empty()


func _on_state(state: int) -> void:
	if not failed.is_empty() or _fsm == null: return
	if state == BattleFSM.State.TURN_START and _fsm.is_player_turn and _fsm.enemy_hp > 0 and _fsm.player_hp > 0:
		turns += 1; changed.emit("turns")
	elif state == BattleFSM.State.PLAYER_DECISION and uses("turns") and turns > limit("turns"):   # the turn past the limit was about to begin
		_break(Loc.t("Out of time: %d turns were allowed.") % limit("turns"))
	if failed.is_empty() and state in [BattleFSM.State.PLAYER_DECISION, BattleFSM.State.ENEMY_TELEGRAPH]: phase.emit(state)


func _on_defense(result: String, _damage: int) -> void:
	if not failed.is_empty(): return
	if result == "HIT":
		hits += 1; changed.emit("hits")
		if uses("hits") and hits > limit("hits"): _break(Loc.t("Hit %d times: only %d hits were allowed.") % [hits, limit("hits")])
	elif result in ["PERFECT_PARRY", "PERFECT_DODGE"]:
		perfects += 1; changed.emit("perfects")


func _break(reason: String) -> void:
	failed = reason
	broken.emit(reason)


## The target is down: why the bounty still fails ("" when it is won). `execution_kills` is the fight's (CombatMech).
func kill_failure(execution_kills: int) -> String:
	if not failed.is_empty(): return failed
	if uses("execution") and execution_kills <= 0: failed = Loc.t("The target fell, but not to EXECUTE.")
	elif uses("perfects") and perfects < limit("perfects"): failed = Loc.t("Only %d of %d Perfects before the kill.") % [perfects, limit("perfects")]
	return failed


## How many more of `id` the bounty allows (turns, hits) or still needs (perfects); -1 when it has no such condition.
func left(id: String) -> int:
	if not uses(id): return -1
	match id:
		"turns": return limit("turns") - turns
		"hits": return limit("hits") - hits
		"perfects": return maxi(0, limit("perfects") - perfects)
	return -1


## The strip's line: "TURN 3/7  •  HITS 1/3  •  PERFECT 2/4  •  FINISH: EXECUTE  •  NO SKILLS".
func status_text() -> String:
	var parts: Array[String] = []
	for c: Dictionary in conds:
		match str(c.get("id", "")):
			"turns": parts.append(Loc.t("TURN %d/%d") % [mini(turns, limit("turns")), limit("turns")])
			"hits": parts.append(Loc.t("HITS %d/%d") % [hits, limit("hits")])
			"perfects": parts.append(Loc.t("PERFECT %d/%d") % [mini(perfects, limit("perfects")), limit("perfects")])
			"execution": parts.append(Loc.t("FINISH: EXECUTE"))
			_: parts.append(Loc.up(str(c.get("name", ""))))
	return "  •  ".join(parts)
