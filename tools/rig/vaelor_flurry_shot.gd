extends SceneTree
## Mưa Lưỡi Kiếm Đỏ demo capture (copy of vaelor_attack_shot.gd that saves little: the scratch disk is small). Every 2nd frame as the GIF crop
## (0, 470, 1080, 790) at 486 x 356 in <out>/g_NNN.png; the frames named in the env var FLURRY_KEEP (comma separated) at full size in <out>/k_NNN.png.
## Demo capture (copy only): chapter 1-6, the ELITE node forced to Vaelor. The hero skips his turns; each enemy turn Vaelor is forced
## to use `attack` and the hero answers its hits by the plan of that turn (NONE / PARRY / DODGE per hit, comma separated). One frame per
## tick from the first skip to the end, plus a log of every hit, defence result and status.
## godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s res://tools/rig/vaelor_attack_shot.gd -- <out dir> <attack id> <plan1> [plan2 ...]
## An <out dir> of "-" saves no frames (a movie run with --write-movie, or a log-only run).

var _keep: PackedStringArray = OS.get_environment("FLURRY_KEEP").split(",")


func _snap(out: String, f: int) -> void:
	if out == "-" or (f % 2 != 0 and not _keep.has(str(f))): return
	var img: Image = root.get_viewport().get_texture().get_image().get_region(Rect2i(0, 470, 1080, 790))
	if _keep.has(str(f)): img.save_png(out + "/k_%03d.png" % f)
	if f % 2 == 0:
		img.resize(486, 356, Image.INTERPOLATE_LANCZOS)
		img.save_png(out + "/g_%03d.png" % f)


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0]
	var attack_id: String = args[1]
	var plans: Array = []
	for i: int in range(2, args.size()): plans.append(args[i].split(","))
	if out != "-": DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://vaelor_attack_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 6)
	em.set("node_index", 3); em.set("contract_prompted_for_node", 3); em.set("battles_cleared", 2)
	(em.get("nodes") as Array)[3]["enemyId"] = "enemy_vaelor"
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	var fsm: BattleFSM = null
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var atk: Dictionary = {}
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary).get("id", "")) == attack_id: atk = a as Dictionary
	if atk.is_empty():
		print("NO ATTACK ", attack_id); quit(); return
	var f: int = 0
	for turn: int in range(plans.size()):
		var g: int = 0
		while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 900:
			await process_frame
			if turn > 0: _snap(out, f); f += 1
			g += 1
		for i: int in range(12): await process_frame; _snap(out, f); f += 1
		fsm.moves.pending = {}
		fsm.active_attack = fsm.moves.shaped(fsm, atk)
		print("turn ", turn, " hp ", fsm.player_hp, " ap ", fsm.player_ap, " statuses ", JSON.stringify(fsm._statuses["player"]), " skip ", fsm.skip_turn())
		var tapped: Dictionary = {}
		var started: bool = false
		var hp: int = fsm.player_hp
		while f < 900:
			await process_frame
			_snap(out, f); f += 1
			var st: int = fsm.current_state
			if st == BattleFSM.State.ENEMY_TELEGRAPH: started = true
			if started and st == BattleFSM.State.PLAYER_DECISION: break
			if fsm.player_hp != hp: print("  f ", f, " hero hp ", hp, " -> ", fsm.player_hp); hp = fsm.player_hp
			if st != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
			var hits: Array = fsm.active_attack.get("hits", [])
			var i: int = fsm.hit_index
			if i >= hits.size() or tapped.has(i): continue
			if fsm._state_elapsed_ms >= int((hits[i] as Dictionary).get("impactTimeMs", 0)) - 20:
				tapped[i] = true
				var plan: PackedStringArray = plans[turn]
				var want: String = plan[mini(i, plan.size() - 1)]
				print("  hit ", i, " ", want, " at f ", f, (" -> " + str(fsm.submit_defense_tap(want).get("result"))) if want != "NONE" else "")
	for k: int in range(24): await process_frame; _snap(out, f); f += 1
	print("frames ", f, " hero ", fsm.player_hp, "/", fsm.player_max_hp, " ap ", fsm.player_ap, " enemy ", fsm.enemy_hp, " statuses ", JSON.stringify(fsm._statuses["player"]))
	print("DONE")
	quit()
