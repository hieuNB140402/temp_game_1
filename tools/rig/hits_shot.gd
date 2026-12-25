extends "res://tools/rig/battle_read_shot.gd"
## The blows of a skill as they land (HitChain, HitNumbers).  HERO=<hero id> FOE=<enemy id> SKILLS=<skill id,...>  -- <out dir>
## With QUIET=1 nothing is filmed: it prints, for each skill, when each number came and when the effects shook the screen (real seconds, both from the start of the action).

var _t0: int = 0
var _log: Array[String] = []


func _groups() -> Array[String]: return ["hits"]


func g_hits() -> void:
	var quiet: bool = OS.has_environment("QUIET")
	var hud: BattleHUD = await _fight(OS.get_environment("HERO"), OS.get_environment("FOE"))
	var shot: int = 0
	bus.connect("player_hit_landed", func(d: int, c: bool, i: int, _n: int, _t: int) -> void: _log.append("hit%d %.3f (%d%s)" % [i + 1, _now(), d, "!" if c else ""]))
	if OS.has_environment("TAKEN"):   # an enemy's string of blows taken
		var f0: BattleFSM = hud.fsm
		for atk: Dictionary in f0.enemy_data["attacks"]:
			if str(atk["id"]) == OS.get_environment("TAKEN"): f0.active_attack = atk
		f0.skip_turn()
		while f0.current_state != BattleFSM.State.PLAYER_DECISION and f0.current_state != BattleFSM.State.BATTLE_DEFEAT:
			await process_frame
			if f0.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and not quiet: root.get_viewport().get_texture().get_image().save_png("%s/f_%04d.png" % [out, shot]); shot += 1
		return
	for id: String in OS.get_environment("SKILLS").split(","):
		var f: BattleFSM = hud.fsm
		while f.current_state != BattleFSM.State.PLAYER_DECISION: await process_frame
		await _wait(30)
		f.enemy_max_hp = 5000; f.enemy_hp = 4600; hud._prev_enemy_hp = 4600; f.player_hp = f.player_max_hp; f.enemy_max_break = 9999; f.enemy_break = 0
		f._set_player_ap(9); f.force_crit_override = 0 if quiet else -1; seed(7)
		if OS.has_environment("CRIT"): f.player_stats["critRate"] = float(OS.get_environment("CRIT"))
		var sk: Dictionary = root.get_node("DataManager").call("get_skill", id)
		f._active_skill = sk; f._flags["impactDone"] = false; _log.clear(); _t0 = Engine.get_process_frames()
		f.change_state(BattleFSM.State.PLAYER_ACTION); bus.emit_signal("player_action_started", str(sk["name"]), false)
		while f.current_state == BattleFSM.State.PLAYER_ACTION or _now() < 1.0:
			await process_frame
			if not quiet: root.get_viewport().get_texture().get_image().save_png("%s/f_%04d.png" % [out, shot]); shot += 1
		var shakes: Array = []
		for l: Variant in FxLayers.layers(str(sk.get("vfxId", ""))):
			if (l as Dictionary).has("shake"): shakes.append(float((l as Dictionary).get("shakeT", (l as Dictionary).get("t", 0.0))))
		shakes.sort()
		print(id, " | ", ", ".join(_log), " | shakes ", shakes, " | turn over ", "%.2f" % _now())


func _now() -> float: return float(Engine.get_process_frames() - _t0) / 60.0
