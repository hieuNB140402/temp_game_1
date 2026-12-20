extends "res://tools/rig/shogun_shot.gd"
## shogun_shot.gd's skill mode for Hỏa Ngục Dấu Ấn: the same command line. Environment: MARK_STACKS (default 0) = Nghiệp Hỏa put on the enemy
## before the cast (0 = a clean target: the extra action), MARK_FRAMES (default 75) = frames recorded.


func _skill(out: String, id: String, frames: int) -> void:
	_heal()
	for i: int in range(20): await process_frame
	var k: KarmaCombat = _fsm.karma
	if k != null:
		k.stacks = clampi(int(OS.get_environment("MARK_STACKS")) if OS.has_environment("MARK_STACKS") else 0, 0, k.max_stacks())
		k.notify()
		print("stacks on the enemy ", k.stacks)
	var n: int = int(OS.get_environment("MARK_FRAMES")) if OS.has_environment("MARK_FRAMES") else 75
	await super(out, id, n)
	if k != null:
		print("marked: mark_turns ", k.mark_turns, " extra_ready ", k.extra_ready, " state ", _fsm.current_state, " player turn ", _fsm.is_player_turn, " ap ", _fsm.player_ap)
