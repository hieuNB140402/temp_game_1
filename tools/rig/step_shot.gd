extends "res://tools/rig/shogun_shot.gd"
## shogun_shot.gd's skill mode with Nghiệp Hỏa already on the enemy (U Minh Bộ blasts them): the same command line, plus the environment
## STEP_STACKS (default 6) = the stacks put on the enemy before the cast, STEP_FRAMES (default 60) = frames recorded,
## STEP_NO_REACT=1 = the enemy does not answer at once (Malvok's tail reacts to U Minh Bộ), so he steps home through the shadow.


func _skill(out: String, id: String, frames: int) -> void:
	var k: KarmaCombat = _fsm.karma
	if k != null:
		k.stacks = clampi(int(OS.get_environment("STEP_STACKS")) if OS.has_environment("STEP_STACKS") else 6, 0, k.max_stacks())
		k.notify()
		print("stacks on the enemy ", k.stacks)
	if OS.get_environment("STEP_NO_REACT") == "1":
		for atk: Variant in _fsm.enemy_data.get("attacks", []):
			(atk as Dictionary).erase("reactTo")
	var ha: Node2D = _hud.get("hero_actor") as Node2D
	var ea: Node2D = _hud.get("enemy_actor") as Node2D
	print("hero at ", ha.global_position, " enemy at ", ea.global_position)
	var n: int = int(OS.get_environment("STEP_FRAMES")) if OS.has_environment("STEP_FRAMES") else frames
	await super(out, id, n)
	if k != null:
		print("blasted ", k.last_blast, " left ", k.stacks, " mark ", k.mark_turns, " ap ", _fsm.player_ap)
