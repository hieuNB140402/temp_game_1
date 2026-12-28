extends SceneTree
## The HP a rule of the place takes (StageToll), filmed from the enemy's last blow to the skills: a real stage run, the hero passes his turns.
## godot --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/toll_shot.gd -- <out dir> <chapter> <stage> <hero id> <turns> [first turn filmed]
## Prints every HP change and state with its frame. FOE=<enemy id>, SHOT=0 (prints only), HP=<share of Max HP kept>.

var _hud: BattleHUD
var _fsm: BattleFSM
var _f: int = 0


func _initialize() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(a[0])
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://toll_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = a[3]
	Loc.apply_env()
	for s: Dictionary in root.get_node("DataManager").call("get_all_stages"): sm.data["progression"]["clearedStages"]["%d:%d" % [int(s["chapter"]), int(s["stage"])]] = true
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", int(a[1]), int(a[2]))
	var node: Dictionary = (em.get("nodes") as Array)[0] as Dictionary
	if OS.get_environment("FOE") != "": node["enemyId"] = OS.get_environment("FOE")
	node["hpScale"] = 60.0; node["atkScale"] = 0.3
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	_fsm = sc.find_children("*", "BattleFSM", true, false)[0]; _hud = sc.find_children("*", "BattleHUD", true, false)[0]
	var bus: Node = root.get_node("EventBus")
	var was: Array[int] = [_fsm.player_hp]
	bus.connect("unit_hp_changed", func(me: bool, hp: int, _m: int) -> void:
		if me and hp != was[0]: print("  %5d HP %d > %d  (%s)" % [_f, was[0], hp, BattleFSM.State.keys()[_fsm.current_state]]); was[0] = hp)
	bus.connect("battle_state_changed", func(s: int) -> void: print("  %5d %s%s" % [_f, BattleFSM.State.keys()[s], " hero" if _fsm.is_player_turn else ""]))
	var turn: int = 0
	var ready: int = 0
	var first: int = int(a[5]) if a.size() > 5 else 0
	var shown: int = 0
	while turn <= int(a[4]) and _f < 2400:
		await process_frame
		_f += 1
		if OS.get_environment("SHOT") != "0" and turn >= first:
			root.get_viewport().get_texture().get_image().save_png("%s/f_%04d.png" % [a[0], shown]); shown += 1
		if _hud.decision_box.visible and _fsm.current_state == BattleFSM.State.PLAYER_DECISION:
			ready += 1
			if ready == 1: print("  %5d SKILLS" % _f)
			if ready == 14:
				turn += 1
				if OS.get_environment("HP") != "": _fsm.player_hp = roundi(float(_fsm.player_max_hp) * float(OS.get_environment("HP")))
				_fsm.skip_turn()
		else: ready = 0
	print("DONE ", shown)
	quit()
