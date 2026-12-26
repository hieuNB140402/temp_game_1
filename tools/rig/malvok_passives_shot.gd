extends SceneTree
## Malvok's two passives in a real battle, for review: godot --path <proj> --resolution 540x960 --fixed-fps 30 -s malvok_passives_shot.gd -- <out dir> [scene...]
##   rust      one Bleed stack already on the hero; his Dash then Cleave both land (stack 2, stack 3: the burst and Rust); next turn the
##             hero's Phệ Hỏa Hồi Nguyên heals, halved
##   carapace  his Cleave, dodged: he braces (glowing spines, the call); next turn the hero's Khai Mở: A Tu La Giới glances off them
## Every frame is saved to <out>/<scene>/f_###.png.

const SCENES: Array = [
	["rust", "atk_malvok_dash_cleave", {"atk_malvok_dash_cleave": ["NONE", "NONE"]}, "sk_karma_absorb"],
	["carapace", "atk_malvok_cleave", {"atk_malvok_cleave": ["DODGE"]}, "sk_karma_realm"],
]

var fsm: BattleFSM


func _snap(path: String) -> void:
	root.get_viewport().get_texture().get_image().save_png(path)


func _wait_state(st: int, limit: int = 900) -> void:
	var g: int = 0
	while fsm.current_state != st and g < limit:
		await process_frame
		g += 1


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
	sm.save_path = "user://malvok_passives_tmp.dat"; sm.reset_save()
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
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://malvok_passives_tmp.dat"))
	print("ALL DONE")
	quit()


func _scene(out: String, spec: Array) -> void:
	var name: String = str(spec[0])
	var dir: String = out + "/" + name
	DirAccess.make_dir_recursive_absolute(dir)
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	for i: int in range(10): await process_frame
	fsm.player_hp = fsm.player_max_hp
	fsm.enemy_break = 0
	fsm.enemy_max_hp = 1400   # tough enough that the second action neither kills him nor sends him into Frenzy
	fsm.enemy_hp = 1400
	fsm._statuses["player"] = []
	fsm.enemy_shield = 0   # no shield layers soaking the blows: the numbers read as the passives make them
	fsm._autoload("EventBus").emit_signal("enemy_shield_changed", 0, fsm.enemy_max_shield)
	if name == "rust":
		(fsm._statuses["player"] as Array).append({"type": "BLEED", "src": EnemyPassives.SRC, "damagePerTurn": 7, "duration": 3})
	fsm.active_attack = _attack(str(spec[1]))
	var ids: Array = fsm.hero_data.get("skillIds", []) as Array
	if not ids.has(str(spec[3])): ids.append(str(spec[3]))   # a fresh save has not unlocked it in the tree
	for i: int in range(20): await process_frame   # the chips show the carried stack
	print("SCENE ", name, " basic ok ", fsm.submit_player_action(str(fsm.hero_data.get("basicAttackId", ""))))
	var plan: Dictionary = spec[2] as Dictionary
	var tapped: Dictionary = {}
	var f: int = 0
	var phase: int = 0   # 0 the hero's blow and his attack, 1 the hero's second action
	while f < 520:
		await process_frame
		_snap("%s/f_%03d.png" % [dir, f])
		f += 1
		var st: int = fsm.current_state
		if st == BattleFSM.State.PLAYER_DECISION and phase == 0 and tapped.size() > 0:   # his turn is over: the hero acts again
			phase = 1
			fsm.player_ap = 9
			if name == "rust": fsm.karma.stacks = 3   # Nghiệp Hỏa for Phệ Hỏa Hồi Nguyên to draw in: its heal
			print("  second action ", spec[3], " ok ", fsm.submit_player_action(str(spec[3])), " braced ", fsm.passives.braced, " at ", f)
			continue
		if phase == 1 and st == BattleFSM.State.ENEMY_TELEGRAPH: break
		if st != BattleFSM.State.ENEMY_HIT_RESOLVE or phase == 1: continue
		var id: String = str(fsm.active_attack.get("id", ""))
		var hits: Array = fsm.active_attack.get("hits", [])
		var i: int = fsm.hit_index
		var key: String = "%s/%d" % [id, i]
		if i >= hits.size() or tapped.has(key) or not plan.has(id): continue
		var want: String = str((plan[id] as Array)[mini(i, (plan[id] as Array).size() - 1)])
		if fsm._state_elapsed_ms >= int((hits[i] as Dictionary).get("impactTimeMs", 0)) - 20:
			tapped[key] = true
			if want != "NONE": print("  ", id, " hit ", i, " ", want, " -> ", fsm.submit_defense_tap(want).get("result"), " at ", f)
			else: print("  ", id, " hit ", i, " lands at ", f)
	print("  frames ", f, " hp ", fsm.player_hp, "/", fsm.player_max_hp, " stacks ", EnemyPassives.stacks(fsm._statuses["player"]), " rust ", EnemyPassives.rust_turns(fsm), " braced ", fsm.passives.braced)
