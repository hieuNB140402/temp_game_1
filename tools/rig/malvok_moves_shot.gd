extends SceneTree
## Malvok's moves in a real battle, for review: godot --path <proj> --resolution 540x960 --fixed-fps 30 -s malvok_moves_shot.gd -- <out dir> [scene...]
## Each scene forces one of his attacks on his next turn and answers every hit as planned (PARRY / DODGE / NONE, tapped on the impact, so
## a parry is perfect), saving every frame to <out>/<scene>/f_###.png. The hero is healed and the Break gauge emptied before each scene.

const SCENES: Array = [
	["claw", "atk_malvok_claw", "basic", {"atk_malvok_claw": ["PARRY"]}],
	["ripper", "atk_malvok_ripper", "basic", {"atk_malvok_ripper": ["PARRY", "PARRY", "DODGE"]}],
	["dash_hit", "atk_malvok_dash", "basic", {"atk_malvok_dash": ["NONE"]}],
	["feint", "atk_malvok_dash_feint", "basic", {"atk_malvok_dash_feint": ["PARRY"]}],
	["horn", "atk_malvok_horn", "basic", {"atk_malvok_horn": ["PARRY", "DODGE"]}],
	["tailwhip", "atk_malvok_claw", "sk_karma_step", {"atk_malvok_tailwhip": ["DODGE"], "atk_malvok_claw": ["PARRY"]}],
	["roar", "", "frenzy", {"atk_malvok_roar": ["NONE"]}],
	["frenzy_dash", "atk_malvok_dash_cleave", "basic", {"atk_malvok_dash_cleave": ["PARRY", "DODGE"]}],
]

var fsm: BattleFSM


func _snap(path: String) -> void:
	root.get_viewport().get_texture().get_image().save_png(path)


func _wait_state(st: int, limit: int = 900) -> void:
	var g: int = 0
	while fsm.current_state != st and g < limit:
		await process_frame
		g += 1


func sc_hud() -> Node:
	for n: Node in current_scene.find_children("*", "BattleHUD", true, false): return n
	return current_scene if current_scene is BattleHUD else null


func _attack(id: String) -> Dictionary:
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary).get("id", "")) == id: return (a as Dictionary).duplicate(true)
	return {}


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0]
	var only: PackedStringArray = args.slice(1)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://malvok_moves_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	sm.data["progression"]["selectedChapter"] = 1; sm.data["progression"]["selectedStage"] = 1
	var em: Node = root.get_node("ExpeditionManager")   # chapter 1-1, node 3 is the ELITE node: Malvok
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 2); em.set("contract_prompted_for_node", 2); em.set("battles_cleared", 2)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	print("ENEMY ", fsm.enemy_data.get("id"), " hp ", fsm.enemy_hp)
	for s: Variant in SCENES:
		var spec: Array = s as Array
		if not only.is_empty() and not only.has(str(spec[0])): continue
		await _scene(out, spec)
	print("ALL DONE")
	quit()


func _scene(out: String, spec: Array) -> void:
	var name: String = str(spec[0])
	var dir: String = out + "/" + name
	DirAccess.make_dir_recursive_absolute(dir)
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	for i: int in range(15): await process_frame
	fsm.player_hp = fsm.player_max_hp
	fsm.enemy_break = 0
	if not name.begins_with("frenzy"):   # every scene but the Frenzy one starts him fresh and in phase 1 (counters wear him down)
		fsm.enemy_hp = fsm.enemy_max_hp
		fsm.enemy_phase = 1
		fsm.moves.pending = {}
		var rv: RigView = (sc_hud() as BattleHUD).enemy_actor.rig_view()
		if rv != null and rv.rig.efx != null: rv.rig.efx.frenzy = false
	var action: String = str(spec[2])
	if action == "frenzy":   # the hero's blow takes him under half: Frenzy, and the Roar opens it
		fsm.enemy_hp = int(fsm.enemy_max_hp * 0.52)
		action = "basic"
	elif not str(spec[1]).is_empty():
		fsm.active_attack = fsm.moves.shaped(fsm, _attack(str(spec[1])))
	if action == "basic": action = str(fsm.hero_data.get("basicAttackId", ""))
	else:
		fsm.player_ap = 9
		var ids: Array = fsm.hero_data.get("skillIds", []) as Array
		if not ids.has(action): ids.append(action)   # a fresh save has not unlocked it in the tree
	print("SCENE ", name, " action ", action, " ok ", fsm.submit_player_action(action))
	var plan: Dictionary = spec[3] as Dictionary
	var tapped: Dictionary = {}
	var turns: int = 0
	var prev: int = -1
	var f: int = 0
	while f < 420:
		await process_frame
		_snap("%s/f_%03d.png" % [dir, f])
		f += 1
		var st: int = fsm.current_state
		if st == BattleFSM.State.ENEMY_TELEGRAPH and prev != st: turns += 1; print("  telegraph ", fsm.active_attack.get("id"), " at ", f)
		prev = st
		if st == BattleFSM.State.PLAYER_DECISION and turns > 0 and not fsm.moves.reacting: break
		if st != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
		var id: String = str(fsm.active_attack.get("id", ""))
		var hits: Array = fsm.active_attack.get("hits", [])
		var i: int = fsm.hit_index
		var key: String = "%d/%s/%d" % [turns, id, i]
		if i >= hits.size() or tapped.has(key) or not plan.has(id): continue
		var want: String = str((plan[id] as Array)[mini(i, (plan[id] as Array).size() - 1)])
		if fsm._state_elapsed_ms >= int((hits[i] as Dictionary).get("impactTimeMs", 0)) - 20:
			tapped[key] = true
			if want != "NONE": print("  ", id, " hit ", i, " ", want, " -> ", fsm.submit_defense_tap(want).get("result"), " at ", f)
	for k: int in range(36):   # the end of the clip, the hero's push back, the reaction's trip home
		await process_frame
		_snap("%s/f_%03d.png" % [dir, f + k])
	print("  frames ", f, " hp ", fsm.player_hp, "/", fsm.player_max_hp, " enemy ", fsm.enemy_hp, " phase ", fsm.enemy_phase)
