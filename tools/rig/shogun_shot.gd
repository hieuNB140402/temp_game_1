extends SceneTree
## The pixel samurai demo in a battle: godot --path <proj> --resolution 540x960 --fixed-fps 30 -s shogun_shot.gd -- <out dir>
## idle -> basic attack, Malvok's turn parried (counter) and dodged -> Xích Ngục Liên Trảm, Malvok's turn taken (hurt).

var _hud: Node
var _fsm: BattleFSM


func _snap(out: String, name: String) -> void:
	root.get_viewport().get_texture().get_image().save_png(out + "/" + name + ".png")


func _wait_state(st: int, limit: int = 900) -> void:
	var g: int = 0
	while _fsm.current_state != st and g < limit:
		await process_frame
		g += 1


func _heal() -> void:
	_fsm.player_hp = _fsm.player_max_hp
	root.get_node("EventBus").emit_signal("unit_hp_changed", true, _fsm.player_hp, _fsm.player_max_hp)
	_fsm.enemy_hp = _fsm.enemy_max_hp   # the demo's counters would otherwise end the fight before the last turn
	root.get_node("EventBus").emit_signal("unit_hp_changed", false, _fsm.enemy_hp, _fsm.enemy_max_hp)


## Line up one of the enemy's attacks by id (the demo shows a set of defences, not a random roll).
func _force(id: String) -> void:
	for atk: Variant in _fsm.enemy_data.get("attacks", []):
		if str((atk as Dictionary).get("id", "")) == id:
			_fsm.active_attack = _fsm.moves.shaped(_fsm, (atk as Dictionary).duplicate(true))


## One skill on its own (args after the out dir): cast it with full AP, record `frames` frames, then let the enemy turn pass unrecorded.
func _skill(out: String, id: String, frames: int) -> void:
	if not (_fsm.hero_data.get("skillIds", []) as Array).has(id):
		(_fsm.hero_data["skillIds"] as Array).append(id)
	_heal()
	_fsm._set_player_ap(9)
	for i: int in range(6): await process_frame
	print(id, " cast ", _fsm.submit_player_action(id))
	for f: int in range(frames):
		await process_frame
		_snap(out, "%s_%03d" % [id, f])
		var ha: Node2D = _hud.get("hero_actor") as Node2D
		var ea: Node2D = _hud.get("enemy_actor") as Node2D
		if ha != null and ea != null and f < 16: print("POS ", f, " ", ha.position.x, " ", ea.position.x, " st ", _fsm.current_state)
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	for i: int in range(10): await process_frame


## The hero's basic attack, then the enemy's whole turn, frame by frame; `plan` per hit: "" takes it, "parry", "dodge".
func _turn(out: String, prefix: String, plan: Array, frames: int = 420, skill: String = "") -> void:
	_fsm.submit_player_action(skill if skill != "" else str(_fsm.hero_data.get("basicAttackId", "")))
	var f: int = 0
	var seen: bool = false
	var done: Array = []
	while f < frames:
		await process_frame
		var st: int = _fsm.current_state
		if st == BattleFSM.State.ENEMY_TELEGRAPH or st == BattleFSM.State.ENEMY_HIT_RESOLVE: seen = true
		if st == BattleFSM.State.ENEMY_HIT_RESOLVE and _fsm.hit_index < plan.size() and not done.has(_fsm.hit_index):
			var how: String = str(plan[_fsm.hit_index])
			var imp: int = int((_fsm.active_attack["hits"][_fsm.hit_index] as Dictionary)["impactTimeMs"])
			var lead: int = 100 if how == "parry" else (30 if how == "perfect" else 150)
			if how != "" and _fsm._state_elapsed_ms >= imp - lead:
				done.append(_fsm.hit_index)
				print(prefix, " hit ", _fsm.hit_index, " ", how, " at ", _fsm._state_elapsed_ms, " / ", imp, " ap ", _fsm.player_ap)
				_hud.call("_submit_defense", "DODGE" if how == "dodge" else "PARRY")
			elif how == "":
				done.append(_fsm.hit_index)
				print(prefix, " hit ", _fsm.hit_index, " taken, ap ", _fsm.player_ap)
		_snap(out, "%s_%03d" % [prefix, f])
		if seen and st == BattleFSM.State.PLAYER_DECISION: break
		f += 1
	for i: int in range(48):   # the clip plays on into the hero's turn
		await process_frame
		_snap(out, "%s_%03d" % [prefix, f + 1 + i])
	print(prefix, " frames ", f, " hp ", _fsm.player_hp, "/", _fsm.player_max_hp, " ap ", _fsm.player_ap)


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0]
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://shogun_demo_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	sm.data["progression"]["selectedChapter"] = 1; sm.data["progression"]["selectedStage"] = 1
	var em: Node = root.get_node("ExpeditionManager")   # chapter 1-1's ELITE node (node 3): Malvok, no shields
	em.call("start_stage_expedition", 1, 1)
	var nodes: Array = em.get("nodes")
	(nodes[2] as Dictionary)["shieldLayers"] = 0
	em.set("node_index", 2); em.set("contract_prompted_for_node", 2); em.set("battles_cleared", 2)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	for n: Node in sc.find_children("*", "BattleFSM", true, false): _fsm = n as BattleFSM
	for n: Node in sc.find_children("*", "BattleHUD", true, false): _hud = n
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	for i: int in range(20): await process_frame
	print("ENEMY ", _fsm.enemy_data.get("id"), " hp ", _fsm.enemy_hp, " attack ", _fsm.active_attack.get("id"))
	var bus: Node = root.get_node("EventBus")
	bus.connect("defense_resolved", func(o: String, d: int) -> void: print("  resolved ", o, " ", d, " ap ", _fsm.player_ap))
	if args.size() > 1:   # skill mode
		for id: String in args.slice(1):
			await _skill(out, id, 60)
		print("END state ", _fsm.current_state)
		quit()
		return
	for i: int in range(60):
		await process_frame
		_snap(out, "a_idle_%03d" % i)
	_force("atk_malvok_ripper")
	await _turn(out, "b_basic", ["parry", "dodge", "parry"])
	_heal()
	_fsm._set_player_ap(6)
	for i: int in range(10): await process_frame
	_force("atk_malvok_horn")
	await _turn(out, "c_chain", ["", "dodge"], 480, "sk_karma_chain")
	print("END state ", _fsm.current_state)
	quit()
