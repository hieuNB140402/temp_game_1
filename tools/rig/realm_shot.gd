extends SceneTree
## Khai Mở: A Tu La Giới in a battle: godot --path <proj> --resolution 540x960 --fixed-fps 30 -s realm_shot.gd -- <out dir> [frames] [turns]
## Casts the realm with full AP and records `frames` frames (sk_karma_realm_NNN); with turns, then plays the turns it lasts with basic attacks (the
## enemy's turns taken), recording every 3rd frame while it lasts (realm_turn_NNN) and every frame from the turn it ends (realm_end_NNN).
## A copy of shogun_shot.gd's skill mode.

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
	_fsm.enemy_hp = _fsm.enemy_max_hp
	root.get_node("EventBus").emit_signal("unit_hp_changed", false, _fsm.enemy_hp, _fsm.enemy_max_hp)


func _cast(out: String, frames: int) -> void:
	var id: String = "sk_karma_realm"
	if not (_fsm.hero_data.get("skillIds", []) as Array).has(id):
		(_fsm.hero_data["skillIds"] as Array).append(id)
	_heal()
	_fsm._set_player_ap(9)
	for i: int in range(6): await process_frame
	print(id, " cast ", _fsm.submit_player_action(id))
	var ha: Node2D = _hud.get("hero_actor") as Node2D
	for f: int in range(frames):
		await process_frame
		_snap(out, "%s_%03d" % [id, f])
		if ha != null and f % 3 == 0: print("POS ", f, " ", snappedf(ha.position.x, 0.1), " ", snappedf(ha.position.y, 0.1), " st ", _fsm.current_state, " realm ", _fsm.karma.realm_turns, " ts ", Engine.time_scale)


func _turns(out: String) -> void:
	var n: int = 0
	var e: int = 0
	var ended: int = -1
	var g: int = 0
	while g < 6000:
		g += 1
		await process_frame
		if _fsm.current_state == BattleFSM.State.PLAYER_DECISION and _fsm.karma.realm_turns > 0 and ended < 0:
			_heal()
			for i: int in range(4): await process_frame
			print("turn, realm ", _fsm.karma.realm_turns, " basic ", _fsm.submit_player_action(str(_fsm.hero_data.get("basicAttackId", ""))))
		if _fsm.karma.realm_turns <= 0 and ended < 0:
			ended = 0
			print("realm ended, stance ", _fsm.karma.stance_name())
		if ended >= 0:
			_snap(out, "realm_end_%03d" % e)
			e += 1
			ended += 1
			if ended > 45:
				break
		elif g % 3 == 0:
			_snap(out, "realm_turn_%03d" % n)
			n += 1
	print("turn frames ", n, " end frames ", e)


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0]
	var frames: int = int(args[1]) if args.size() > 1 else 90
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
	print("ENEMY ", _fsm.enemy_data.get("id"), " hp ", _fsm.enemy_hp)
	await _cast(out, frames)
	if args.size() > 2:
		await _turns(out)
	print("END state ", _fsm.current_state)
	quit()
