extends SceneTree
## The HP a rule of the place takes (StageToll), filmed from the enemy's last blow to the skills: a real stage run, the hero passes his turns.
## godot --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/toll_shot.gd -- <out dir> <chapter> <stage> <hero id> <turns> [first turn filmed]
## Prints every HP change and state with its frame. FOE=<enemy id>, SHOT=0 (prints only), HP=<share of Max HP kept>, LEAVE=<BLEED,DAZE,FEAR>: the enemy leaves these on him.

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
	var more: Array[String] = []
	for n: String in ["bleed_wound", "energy_leak", "fear_back", "fear_front"]: more.append("res://assets/sprites/vfx/rules/" + n)
	FxFlip.warm(more)
	var turn: int = 0
	var ready: int = 0
	var first: int = int(a[5]) if a.size() > 5 else 0
	var shown: int = 0
	var left: bool = true
	while turn <= int(a[4]) and _f < 2400:
		await process_frame
		_f += 1
		if not left and _fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE:
			left = true
			var l: Array = _fsm._statuses["player"] as Array
			for k: String in OS.get_environment("LEAVE").split(",", false):
				match k:
					"BLEED": l.append({"type": "BLEED", "src": "rend", "damagePerTurn": 38, "duration": 1})
					"DAZE": l.append({"type": "DAZE", "apLoss": 1, "damagePerTurn": 0, "duration": 2})
					"FEAR": l.append({"type": VeyrathNightfall.FEAR, "src": str(_fsm.enemy_data["id"]), "vuln": 0.0, "ap": 1, "apDue": true, "damagePerTurn": 0, "duration": 2})
		if OS.get_environment("SHOT") != "0" and turn >= first:
			root.get_viewport().get_texture().get_image().save_png("%s/f_%04d.png" % [a[0], shown]); shown += 1
		if _hud.decision_box.visible and _fsm.current_state == BattleFSM.State.PLAYER_DECISION:
			ready += 1
			if ready == 1: print("  %5d SKILLS" % _f)
			if ready == 14:
				turn += 1
				if OS.get_environment("HP") != "": _fsm.player_hp = roundi(float(_fsm.player_max_hp) * float(OS.get_environment("HP")))
				_fsm._set_player_ap(5); _fsm.skip_turn(); left = false
		else: ready = 0
	print("DONE ", shown)
	quit()
