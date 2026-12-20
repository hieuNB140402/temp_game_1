extends SceneTree
## Thế Thủ Luyện Ngục in a battle: godot --path <proj> --resolution 540x960 --fixed-fps 30 -s guard_shot.gd -- <out dir> sk_karma_guard[@low]
## Casts the skill with full AP and records 60 frames; "@low" first takes the hero to 50% HP (the 2-layer case). A copy of shogun_shot.gd's skill mode.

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
func _skill(out: String, id_arg: String, frames: int) -> void:
	var id: String = id_arg.get_slice("@", 0)
	if not (_fsm.hero_data.get("skillIds", []) as Array).has(id):
		(_fsm.hero_data["skillIds"] as Array).append(id)
	_heal()
	_fsm._set_player_ap(9)
	if id_arg.ends_with("@low"):
		_fsm.player_hp = int(float(_fsm.player_max_hp) * 0.5)
		root.get_node("EventBus").emit_signal("unit_hp_changed", true, _fsm.player_hp, _fsm.player_max_hp)
	for i: int in range(6): await process_frame
	print("HP ", _fsm.player_hp, "/", _fsm.player_max_hp, " shield before ", _fsm.karma.shield if _fsm.karma != null else -1)
	print(id, " cast ", _fsm.submit_player_action(id))
	for f: int in range(frames):
		await process_frame
		_snap(out, "%s_%03d" % [id, f])
		if f == 40 and _fsm.karma != null: print("SHIELD ", _fsm.karma.shield, " ap ", _fsm.player_ap, " stance ", _fsm.karma.stance_name())
		var ha: Node2D = _hud.get("hero_actor") as Node2D
		var ea: Node2D = _hud.get("enemy_actor") as Node2D
		if ha != null and ea != null and f < 16: print("POS ", f, " ", ha.position.x, " ", ea.position.x, " st ", _fsm.current_state)
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	for i: int in range(10): await process_frame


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
	quit()
