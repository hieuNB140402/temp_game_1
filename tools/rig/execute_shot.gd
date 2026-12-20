extends "res://tools/rig/shogun_shot.gd"
## shogun_shot.gd's skill mode for Diêm La Trảm (EXECUTE): the same command line with the skill id sk_hellfire_execute. Before the cast the enemy's
## Break gauge is filled (Guard Break: it is staggered, STAGGERED shows), its HP set, and the action goes through CombatMech.try_execute like the
## EXECUTE button. Environment: EXEC_HP (default 1.0) = the enemy's HP share before the blow (0.3 on Malvok, an elite at a 25 % threshold, dies to
## it; 1.0 stands), EXEC_FRAMES (default 60) = frames recorded, EXEC_FX (optional) = JSON keys laid over the skill's "executeFx" for this run
## (the colour options of the flash and the dim).


func _skill(out: String, id: String, frames: int) -> void:
	var bus: Node = root.get_node("EventBus")
	_fsm.player_hp = _fsm.player_max_hp
	bus.emit_signal("unit_hp_changed", true, _fsm.player_hp, _fsm.player_max_hp)
	var share: float = float(OS.get_environment("EXEC_HP")) if OS.has_environment("EXEC_HP") else 1.0
	_fsm.enemy_hp = maxi(1, roundi(float(_fsm.enemy_max_hp) * share))
	bus.emit_signal("unit_hp_changed", false, _fsm.enemy_hp, _fsm.enemy_max_hp)
	_fsm.enemy_break = _fsm.enemy_max_break
	bus.emit_signal("enemy_break_changed", _fsm.enemy_break, _fsm.enemy_max_break)
	_fsm.mech.stagger(_fsm)   # Guard Break: staggered through this turn
	_fsm.mech.on_player_turn(_fsm)
	for i: int in range(50): await process_frame   # GUARD BREAK and the HP numbers float off before the cast
	var ha: Node2D = _hud.get("hero_actor") as Node2D
	var ea: Node2D = _hud.get("enemy_actor") as Node2D
	print("hero at ", ha.global_position, " enemy at ", ea.global_position, " enemy hp ", _fsm.enemy_hp, "/", _fsm.enemy_max_hp, " can execute ", _fsm.mech.can_execute(_fsm))
	bus.connect("execution_landed", func(killed: bool) -> void: print("execution landed killed ", killed, " hp ", _fsm.enemy_hp))
	if OS.has_environment("EXEC_FX"):
		var over: Variant = JSON.parse_string(OS.get_environment("EXEC_FX"))
		var efx: Dictionary = _fsm.mech.execution_skill(_fsm).get("executeFx", {}) as Dictionary
		if over is Dictionary:
			efx.merge(over as Dictionary, true)
			print("executeFx over ", (over as Dictionary).keys())
	var n: int = int(OS.get_environment("EXEC_FRAMES")) if OS.has_environment("EXEC_FRAMES") else frames
	print(id, " cast ", _fsm.mech.try_execute(_fsm))
	for f: int in range(n):
		await process_frame
		_snap(out, "%s_%03d" % [id, f])
		if f < 40: print("POS ", f, " ", ha.position, " ", ea.position.x, " st ", _fsm.current_state)
	print("END hp ", _fsm.enemy_hp, " state ", _fsm.current_state)
