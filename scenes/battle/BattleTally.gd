class_name BattleTally
extends Node
## Counts what happens in a fight for the ARCHIVE (its achievements and records): parries, dodges, Perfects, Staggers, Executions, the longest run of Perfects,
## the biggest hit, fights without a scratch. It listens to the EventBus and writes once, when the fight ends (ArchiveBook.note_stats). Not in practice.

var _adds: Dictionary = {}
var _bests: Dictionary = {}
var _run: int = 0   # Perfects since the last hit taken; it goes on from fight to fight within a run


static func attach(hud: BattleHUD) -> BattleTally:
	var t := BattleTally.new()
	t.name = "BattleTally"
	hud.add_child(t)
	return t


func _ready() -> void:
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("defense_resolved", _on_defense)
	bus.connect("player_action_impact", _on_impact)
	bus.connect("player_hit_landed", func(_d: int, _c: bool, _i: int, _n: int, total: int) -> void: _best("bestHit", total))   # a skill of several blows counts whole, as it always has
	bus.connect("enemy_staggered", _on_stagger)
	bus.connect("execution_landed", _on_execution)


func _add(key: String) -> void: _adds[key] = int(_adds.get(key, 0)) + 1
func _best(key: String, n: int) -> void: _bests[key] = maxi(int(_bests.get(key, 0)), n)


func _on_defense(result: String, _damage: int) -> void:
	match result:
		"PERFECT_PARRY", "PERFECT_DODGE":
			var parried: bool = result == "PERFECT_PARRY"
			_add("parry" if parried else "dodge"); _add("perfectParry" if parried else "perfectDodge")
			_run += 1
			_best("bestChain", _run)
		"PARRY": _add("parry")
		"DODGE": _add("dodge")
		"HIT":
			_add("hits")
			_run = 0


func _on_impact(_skill: String, damage: int, _crit: bool) -> void: _best("bestHit", damage)
func _on_stagger(on: bool) -> void: if on: _add("stagger")
func _on_execution(killed: bool) -> void: if killed: _add("execute")


## The fight is over; `role` is the beaten node's (NORMAL / ELITE / BOSS).
func finish(won: bool, role: String) -> void:
	if not won: _add("losses")
	elif int(_adds.get("hits", 0)) == 0:
		_add("flawless")
		if role in ["ELITE", "BOSS"]: _add("flawlessElite")
	DailyTasks.note_fight(won, role, _adds)
	ArchiveBook.note_stats(_adds, _bests)
	_adds = {}; _bests = {}
