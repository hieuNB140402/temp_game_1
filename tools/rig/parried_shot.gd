extends SceneTree
## What a parried (or dodged) blow looks like: one hit of an attack answered with a press, every other hit answered too. It saves the MOMENTS (FILM=1: a film too).
##   xvfb-run ... --resolution 540x960 --fixed-fps 60 -s tools/rig/parried_shot.gd -- <out dir> <hero id> <enemy id>:<attack id>:<hit, from 0> ...   (ANSWER=DODGE: the hit is dodged; TWIN=1: in his second form)
const MOMENTS: Array[int] = [-120, 0, 120, 300, 600]   # ms from the impact
var hud: BattleHUD
var fsm: BattleFSM


func _initialize() -> void:
	await process_frame
	var a: PackedStringArray = OS.get_cmdline_user_args()
	var sm: Node = root.get_node("SaveManager"); sm.save_path = "user://parried_%s.dat" % " ".join(a).md5_text().left(8); sm.reset_save()
	sm.data["tutorial"] = {"step": "DONE", "seen": TutorialFlow.LOOKS.duplicate()}
	var em: Node = root.get_node("ExpeditionManager"); em.call("start_stage_expedition", 1, 1); em.set("node_index", 0); em.set("contract_prompted_for_node", 0)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate(); root.add_child(sc); current_scene = sc
	for i: int in range(20): await process_frame
	hud = sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	fsm = hud.fsm
	hud.hero_actor.setup_unit(a[1], true)
	DirAccess.make_dir_recursive_absolute(a[0])
	root.get_node("EventBus").connect("defense_resolved", func(_h: Variant = null, r: Variant = null, _c: Variant = null, _d: Variant = null) -> void: print("ANSWERED ", _h, " ", r))
	for job: String in a.slice(2): await _job(a[0], a[1], job.split(":"))
	quit()


func _job(out: String, hero: String, w: PackedStringArray) -> void:
	fsm.start_expedition_node(hero, {"chapter": 0, "stage": 0, "rewards": {}}, {"type": "BATTLE", "role": "NORMAL", "enemyId": w[0]}, RunEffects.build([], {}, "NONE"), {})
	hud.sync_combat_actors()
	for i: int in range(100): await process_frame
	while UnitEntrance.of(hud.enemy_actor) != null: await process_frame
	fsm.player_max_hp = 40000; fsm.player_hp = 40000; fsm.enemy_max_hp = 9000000; fsm.enemy_hp = 9000000; fsm.enemy_max_break = 9000000
	var atk: Dictionary = (fsm.enemy_data["attacks"] as Array).filter(func(e: Variant) -> bool: return str((e as Dictionary)["id"]) == w[1])[0]
	fsm.active_attack = fsm.moves.shaped(fsm, atk.duplicate(true))
	fsm.skip_turn()
	var k: int = int(w[2]); var hits: Array = fsm.active_attack["hits"]
	var film: bool = OS.get_environment("FILM") == "1"   # every fourth picture from 0.7 s before the blow to 1 s after it as well
	var done: int = -1; var next: int = 0; var t: float = -1.0; var hp: int = fsm.player_hp
	for g: int in range(1800):
		await process_frame
		if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE:
			hits = fsm.active_attack["hits"]
			var i: int = fsm.hit_index
			if i < hits.size():
				var left: float = float((hits[i] as Dictionary)["impactTimeMs"]) - float(fsm._state_elapsed_ms)
				if i != done and left <= 25.0:
					done = i
					hud._submit_defense("PARRY" if bool((hits[i] as Dictionary)["canParry"]) and not (i == k and OS.get_environment("ANSWER") == "DODGE") else "DODGE")
				if i == k and t < -900.0 or (i == k and left < (700.0 if film else 200.0) and next == 0): t = -left
		if next > 0 or t > (-700.0 if film else -200.0) and done >= k - 1 and t != -1.0:
			while next < MOMENTS.size() and t >= float(MOMENTS[next]):
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().get_region(Rect2i(0, 60, 540, 470)).save_png("%s/%s_%d_%d.png" % [out, w[1], k + 1, next]); next += 1
			if film and Engine.get_process_frames() % 4 == 0 and t < 1000.0:
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().get_region(Rect2i(0, 60, 540, 470)).save_jpg("%s/film_%s_%d_%04d.jpg" % [out, w[1], k + 1, roundi(t) + 5000], 0.92)
			t += 1000.0 / 60.0
		if next >= MOMENTS.size() and t > 1200.0: break
	print("SHOT ", w, " pictures ", next, " hp lost ", hp - fsm.player_hp)
	for i: int in range(150): await process_frame
