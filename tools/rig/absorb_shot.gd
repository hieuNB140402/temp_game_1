extends "res://tools/rig/shogun_shot.gd"
## shogun_shot.gd's skill mode for Phệ Hỏa Hồi Nguyên: the same command line, with Nghiệp Hỏa already on the enemy and the hero hurt, so the
## absorb and the heal show. Environment: ABSORB_STACKS (default 3) = stacks put on the enemy before the cast, ABSORB_HP (default 0.5) = the
## hero's HP share, ABSORB_STANCE (ASH, INFERNO, PURGATORY) = his stance before the cast, ABSORB_FRAMES (default 60) = frames recorded.


func _heal() -> void:
	var share: float = float(OS.get_environment("ABSORB_HP")) if OS.has_environment("ABSORB_HP") else 0.5
	_fsm.player_hp = maxi(1, roundi(float(_fsm.player_max_hp) * share))
	root.get_node("EventBus").emit_signal("unit_hp_changed", true, _fsm.player_hp, _fsm.player_max_hp)
	_fsm.enemy_hp = _fsm.enemy_max_hp
	root.get_node("EventBus").emit_signal("unit_hp_changed", false, _fsm.enemy_hp, _fsm.enemy_max_hp)


func _skill(out: String, id: String, frames: int) -> void:
	_heal()
	for i: int in range(50): await process_frame   # the HP set above floats its own number: let it go before the cast
	var k: KarmaCombat = _fsm.karma
	if k != null:
		k.stacks = clampi(int(OS.get_environment("ABSORB_STACKS")) if OS.has_environment("ABSORB_STACKS") else 3, 0, k.max_stacks())
		var st: String = OS.get_environment("ABSORB_STANCE")
		if st != "" and KarmaCombat.NAMES.has(st):
			k.stance = KarmaCombat.NAMES.find(st) as KarmaCombat.Stance
		k.notify()
		print("stacks on the enemy ", k.stacks, " stance ", k.stance)
	var ha: Node2D = _hud.get("hero_actor") as Node2D
	var ea: Node2D = _hud.get("enemy_actor") as Node2D
	print("hero at ", ha.global_position, " enemy at ", ea.global_position)
	var n: int = int(OS.get_environment("ABSORB_FRAMES")) if OS.has_environment("ABSORB_FRAMES") else frames
	await super(out, id, n)
	if k != null:
		print("absorbed: stacks left ", k.stacks, " hp ", _fsm.player_hp, "/", _fsm.player_max_hp, " ap ", _fsm.player_ap, " stance ", k.stance)
