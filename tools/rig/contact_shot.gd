extends SceneTree
## PRESS=PARRY:-200 (or DODGE:...) presses once, so many ms from the impact.
## Pictures of single blows on a hero who does nothing, each 1/60 s from 0.25 s before the impact to 0.4 s after it: <attack>_<hit>_<ms from the impact>_<1 once the HP is gone>.png
##   xvfb-run ... --resolution 540x960 --fixed-fps 60 -s tools/rig/contact_shot.gd -- <out dir> <hero id> <enemy id>:<attack id>:<hit, from 0> ...
var hud: BattleHUD
var fsm: BattleFSM


func _initialize() -> void:
	await process_frame
	var a: PackedStringArray = OS.get_cmdline_user_args()
	var sm: Node = root.get_node("SaveManager"); sm.save_path = "user://contact_shot.dat"; sm.reset_save()
	sm.data["tutorial"] = {"step": "DONE", "seen": TutorialFlow.LOOKS.duplicate()}
	var em: Node = root.get_node("ExpeditionManager"); em.call("start_stage_expedition", 1, 1); em.set("node_index", 0); em.set("contract_prompted_for_node", 0)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate(); root.add_child(sc); current_scene = sc
	for i: int in range(20): await process_frame
	hud = sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	fsm = hud.fsm
	hud.hero_actor.setup_unit(a[1], true)
	DirAccess.make_dir_recursive_absolute(a[0])
	var foes: Array = (JSON.parse_string(FileAccess.get_file_as_string("res://data/enemies.json")) as Dictionary)["enemies"]
	for job: String in a.slice(2):
		var w: PackedStringArray = job.split(":")
		var foe: Dictionary = foes.filter(func(e: Variant) -> bool: return str((e as Dictionary)["id"]) == w[0])[0]
		var atk: Dictionary = (foe["attacks"] as Array).filter(func(e: Variant) -> bool: return str((e as Dictionary)["id"]) == w[1])[0]
		fsm.start_expedition_node(a[1], {"chapter": 0, "stage": 0, "rewards": {}}, {"type": "BATTLE", "role": "NORMAL", "enemyId": w[0]}, RunEffects.build([], {}, "NONE"), {})
		hud.sync_combat_actors()
		for i: int in range(100): await process_frame
		while UnitEntrance.of(hud.enemy_actor) != null: await process_frame
		fsm.player_max_hp = 4000; fsm.player_hp = 4000; fsm.enemy_max_hp = 9000000; fsm.enemy_hp = 9000000; fsm.enemy_phase = 1
		fsm.active_attack = atk.duplicate(true)
		fsm.skip_turn()
		await _film(a[0], w[1], int(w[2]), float(((atk["hits"] as Array)[int(w[2])] as Dictionary)["impactTimeMs"]))
		for i: int in range(200): await process_frame
	quit()


func _film(out: String, id: String, k: int, imp: float) -> void:
	var t: float = -1.0
	var before: int = fsm.player_hp
	var press: PackedStringArray = OS.get_environment("PRESS").split(":", false)
	for g: int in range(1500):
		await process_frame
		if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE: t = float(fsm._state_elapsed_ms)
		elif t >= 0.0: t += 1000.0 / 60.0
		if t < 0.0: continue
		if t < imp - 60.0: before = fsm.player_hp
		if not press.is_empty() and t >= imp + float(press[1]): hud._submit_defense(press[0]); press = []
		if t < imp - 260.0: continue
		if t > imp + 400.0: return
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%s_%d_%04d_%d.png" % [out, id, k, roundi(t - imp) + 1000, int(fsm.player_hp < before)])
