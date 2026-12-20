extends "res://tools/rig/shogun_shot.gd"
## shogun_shot.gd's skill mode for Bất Diệt Hỏa Thân: the same command line; the cast and then the enemy's whole turn are recorded frame by frame
## (one numbering, <id>_000 ...), the hero parrying the hits, so the lasting fire and the burn a parry sets off (EventBus.karma_reflect) show.
## Environment: BODY_ATTACK (default atk_malvok_claw) = the enemy's next attack, BODY_PLAN (default "parry", comma separated per hit: parry,
## perfect, dodge, or empty = taken).

var _frame: int = 0


func _skill(out: String, id: String, _frames: int) -> void:
	if not (_fsm.hero_data.get("skillIds", []) as Array).has(id):
		(_fsm.hero_data["skillIds"] as Array).append(id)
	_heal()
	_fsm._set_player_ap(9)
	for i: int in range(6): await process_frame
	var atk: String = OS.get_environment("BODY_ATTACK") if OS.has_environment("BODY_ATTACK") else "atk_malvok_claw"
	_force(atk)
	var plan: Array = (OS.get_environment("BODY_PLAN") if OS.has_environment("BODY_PLAN") else "parry").split(",")
	var bus: Node = root.get_node("EventBus")
	bus.connect("karma_reflect", func(dmg: int) -> void:
		var ha: Node2D = _hud.get("hero_actor") as Node2D
		var ea: Node2D = _hud.get("enemy_actor") as Node2D
		print("REFLECT ", dmg, " hero ", ha.global_position, " enemy ", ea.global_position, " tip ", KarmaVfx.blade_point(ha.get_parent().get_node("BattleJuiceController"), 1.0)))
	bus.connect("karma_changed", func(s: Dictionary) -> void: print("KARMA stance ", s.get("stance"), " body ", s.get("body_turns"), " stacks ", s.get("stacks")))
	print(id, " attack ", atk, " plan ", plan)
	await _turn(out, id, plan, 600, id)
