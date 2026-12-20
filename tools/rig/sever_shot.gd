extends "res://tools/rig/shogun_shot.gd"
## shogun_shot.gd's skill mode for Đoạn Hồn Trảm: the same command line, with the enemy hurt and Nghiệp Hỏa on it, so the cut that grows
## with the HP it has lost shows. Environment: SEVER_HP (default 1.0) = the enemy's HP share before the cast, SEVER_STACKS (default 3) =
## stacks put on the enemy, SEVER_STANCE (ASH, INFERNO, PURGATORY) = his stance before the cast, SEVER_FRAMES (default 60) = frames recorded,
## SEVER_MAXHP (default 1) = the enemy's max HP multiplied, so a hurt enemy lives through the cut in the demo.


func _heal() -> void:
	_fsm.player_hp = _fsm.player_max_hp
	root.get_node("EventBus").emit_signal("unit_hp_changed", true, _fsm.player_hp, _fsm.player_max_hp)
	var share: float = float(OS.get_environment("SEVER_HP")) if OS.has_environment("SEVER_HP") else 1.0
	if OS.has_environment("SEVER_MAXHP") and not has_meta("maxed"):
		set_meta("maxed", true)
		_fsm.enemy_max_hp = roundi(float(_fsm.enemy_max_hp) * float(OS.get_environment("SEVER_MAXHP")))
	_fsm.enemy_hp = maxi(1, roundi(float(_fsm.enemy_max_hp) * share))
	root.get_node("EventBus").emit_signal("unit_hp_changed", false, _fsm.enemy_hp, _fsm.enemy_max_hp)


func _skill(out: String, id: String, frames: int) -> void:
	_heal()
	for i: int in range(50): await process_frame   # the HP set above floats its own number: let it go before the cast
	var k: KarmaCombat = _fsm.karma
	if k != null:
		k.stacks = clampi(int(OS.get_environment("SEVER_STACKS")) if OS.has_environment("SEVER_STACKS") else 3, 0, k.max_stacks())
		var st: String = OS.get_environment("SEVER_STANCE")
		if st != "" and KarmaCombat.NAMES.has(st):
			k.stance = KarmaCombat.NAMES.find(st) as KarmaCombat.Stance
		k.notify()
		print("stacks on the enemy ", k.stacks, " stance ", k.stance, " enemy hp ", _fsm.enemy_hp, "/", _fsm.enemy_max_hp)
	var ha: Node2D = _hud.get("hero_actor") as Node2D
	var ea: Node2D = _hud.get("enemy_actor") as Node2D
	print("hero at ", ha.global_position, " enemy at ", ea.global_position)
	var n: int = int(OS.get_environment("SEVER_FRAMES")) if OS.has_environment("SEVER_FRAMES") else frames
	await super(out, id, n)
	print("after: enemy hp ", _fsm.enemy_hp, "/", _fsm.enemy_max_hp, " stance ", k.stance if k != null else -1)
