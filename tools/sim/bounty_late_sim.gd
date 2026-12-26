extends "res://tools/sim/combat_sim.gd"
## The Hard bounty in the gear of the player who meets it (bounty_sim.gd's bots wear none): a late target (data `bounty.late`; env LATE=<enemy id>) beside the usual ones, each with the day's
## trait and conditions, at a level (the highest stage cleared). Full HP, no sky, as in the mode.
##   godot --headless --path . -s tools/sim/bounty_late_sim.gd -- <days> <sigma ms> <hero> <late|usual> [level 5:5] [late statScale]
var fx: Array[Dictionary] = []
var kills: int = 0


func _fight(stage: Dictionary, node: Dictionary, sigma: float) -> Dictionary:
	var fsm := BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_expedition_node(hero_id, stage, node, RunEffects.build([], {}, "NONE", fx), {})   # the skies of chapters 4 and 5 count; miasma and fog never did
	fsm.hero_data["skillIds"] = ({"aldric": ALDRIC_BUILD, "samurai": SAMURAI_BUILD, "althea": ALTHEA_BURST if OS.get_environment("ALTHEA") == "burst" else ALTHEA_BUILD, "valeria": VALERIA_STORM if OS.get_environment("VALERIA") == "storm" else VALERIA_BUILD}[HEROES.find_key(hero_id)] as Array).duplicate()
	if OS.get_environment("BUILD") == "starter": fsm.hero_data["skillIds"] = _starter_build()
	staggers = 0; kills = 0
	var actions: int = 0
	var turns: int = 0
	var prev: int = -1
	var steps: int = 0
	var tapped: int = -1
	var offset: float = 0.0
	var act: String = "PARRY"
	while steps < 60000 and turns < max_turns:
		steps += 1
		var s: int = fsm.current_state
		if s == BattleFSM.State.BATTLE_VICTORY or s == BattleFSM.State.BATTLE_DEFEAT or s == BattleFSM.State.REVIVE_PROMPT:
			break
		if s == BattleFSM.State.PLAYER_DECISION and fsm.mech.can_execute(fsm):
			fsm.mech.try_execute(fsm)
			actions += 1
		elif s == BattleFSM.State.PLAYER_DECISION:
			if not fsm.submit_player_action(_choose(fsm)): fsm.submit_player_action(str(fsm.hero_data.get("basicAttackId", "")))
			actions += 1
		elif s == BattleFSM.State.ENEMY_HIT_RESOLVE:
			var hits: Array = fsm.active_attack.get("hits", []) as Array
			if fsm.hit_index < hits.size():
				var hit: Dictionary = hits[fsm.hit_index]
				if tapped != fsm.hit_index:
					tapped = fsm.hit_index
					offset = _gauss(sigma)
					act = "PARRY" if bool(hit.get("canParry", true)) and not dodge_only else "DODGE"
				if float(fsm._state_elapsed_ms) >= float(hit.get("impactTimeMs", 0)) + float(TimingController.AIM_MS[act]) + offset and offset > -9999.0:
					fsm.submit_defense_tap(act)
					offset = -99999.0
		else:
			tapped = -1
		if s == BattleFSM.State.ENEMY_TELEGRAPH and prev != s: turns += 1
		prev = s
		fsm.step_combat(20)
	var out: Dictionary = {"won": fsm.current_state == BattleFSM.State.BATTLE_VICTORY, "actions": actions, "turns": turns, "hp": float(fsm.player_hp) / float(fsm.player_max_hp), "staggers": staggers}
	kills = fsm.mech.execution_kills
	fsm.queue_free()
	return out


func _initialize() -> void:
	await process_frame
	await process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	hero_id = str(HEROES[args[2]])
	dm = root.get_node("DataManager"); im = root.get_node("InventoryManager"); sm = root.get_node("SaveManager")
	bal = JSON.parse_string(FileAccess.get_file_as_string("res://data/balance.json")) as Dictionary
	root.get_node("EventBus").connect("enemy_staggered", func(on: bool) -> void: if on: staggers += 1)
	sm.save_path = "user://sim_late_tmp.dat"; sm.reset_save(); seed(11)
	var at: String = args[4] if args.size() > 4 else "5:5"
	var lv: Dictionary = dm.get_stage(int(at.get_slice(":", 0)), int(at.get_slice(":", 1)))
	_set_gear(int((bal["gearLevels"] as Array)[ModeScale.stage_index(at)]))
	var late: Dictionary = {}   # LATE=<enemy id> picks the target (default Syzareth); the others stay away
	for v: Variant in BountyRun.cfg().get("late", []) as Array:
		(v as Dictionary)["chance"] = 0.0
		if str((v as Dictionary)["enemyId"]) == (OS.get_environment("LATE") if OS.get_environment("LATE") != "" else "enemy_syzareth"): late = v as Dictionary
	late["chance"] = 1.0 if args[3] == "late" else 0.0
	if args.size() > 5: late["statScale"] = float(args[5])
	var won: int = 0; var claimed: int = 0; var acts: Array = []; var by: Dictionary = {}
	for d: int in int(args[0]):
		var b: Dictionary = BountyRun.board("late%d" % d, lv)[2]
		fx = BountyRun.effects_of(b)
		var w := BountyWatch.new([], null)
		w.attach(root.get_node("EventBus"))
		root.child_entered_tree.connect(func(n: Node) -> void: if n is BattleFSM: w._fsm = n as BattleFSM, CONNECT_ONE_SHOT)
		var r: Dictionary = _fight(lv, BountyRun.node_of(b), float(args[1]))
		w.detach()
		await process_frame
		var ok: bool = bool(r["won"])
		if ok: won += 1; acts.append(int(r["actions"]))
		for v: Variant in b["conditions"] as Array:
			var c: Dictionary = v as Dictionary; var n: int = int(c.get("n", 0)); var met: bool = bool(r["won"])
			match str(c["id"]):
				"turns": met = met and w.turns <= n
				"hits": met = met and w.hits <= n
				"perfects": met = met and w.perfects >= n
				"execution": met = met and kills > 0
			var e: Array = by.get(str(c["id"]), [0, 0]) as Array
			by[str(c["id"])] = [int(e[0]) + 1, int(e[1]) + (1 if met else 0)]
			ok = ok and met
		claimed += 1 if ok else 0
	acts.sort()
	print("%s %s s%s x%s | won %d%% claimed %d%% | actions median %s | %s" % [args[2], args[3], args[1], str(late.get("statScale", 1.0)), roundi(100.0 * won / int(args[0])), roundi(100.0 * claimed / int(args[0])),
		str(acts[acts.size() / 2]) if not acts.is_empty() else "-", JSON.stringify(by)])
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	quit()
