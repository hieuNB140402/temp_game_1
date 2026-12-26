extends SceneTree
## When does an enemy's blow really touch the hero, and when does his HP go? Plays every attack of an enemy against a hero who does nothing and films three masks round him
## (the hero, the enemy's body and weapon, the effects) at half size, from 0.45 s before each impact to 0.35 s after it. tools/rig/contact_table.py reads them.
##   xvfb-run ... godot --path . --fixed-fps 60 -s tools/rig/contact_probe.gd -- <out dir> <hero id> <enemy id,...>
const BEFORE: int = 450
const AFTER: int = 350
const S: float = 0.5
var hud: BattleHUD
var fsm: BattleFSM
var views: Array[SubViewport] = []
var out: FileAccess


func _layer(n: Node, bit: int) -> void:
	if n is CanvasItem: (n as CanvasItem).visibility_layer = bit
	for c: Node in n.get_children(): _layer(c, bit)


func _initialize() -> void:
	await process_frame
	var a: PackedStringArray = OS.get_cmdline_user_args()
	var sm: Node = root.get_node("SaveManager"); sm.save_path = "user://contact_%s.dat" % (a[1] + a[2]).md5_text().left(6); sm.reset_save()
	sm.data["tutorial"] = {"step": "DONE", "seen": TutorialFlow.LOOKS.duplicate()}
	root.size = Vector2i(1080, 2160)
	var em: Node = root.get_node("ExpeditionManager"); em.call("start_stage_expedition", 1, 1); em.set("node_index", 0); em.set("contract_prompted_for_node", 0)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate(); root.add_child(sc); current_scene = sc
	for i: int in range(20): await process_frame
	hud = sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	fsm = hud.fsm
	hud.hero_actor.setup_unit(a[1], true)
	(sc as CanvasItem).visibility_layer = 7
	for n: Node in sc.get_children():
		if str(n.name) in ["Background", "ArenaBackdrop", "BgTexture", "ArenaFloor", "BattleAtmosphere"]: (n as CanvasItem).visibility_layer = 8
	for bit: int in [2, 4, 1]:
		var v := SubViewport.new()
		v.size = Vector2i(300, 330); v.transparent_bg = true; v.world_2d = root.world_2d; v.canvas_cull_mask = bit; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		root.add_child(v); views.append(v)
	DirAccess.make_dir_recursive_absolute(a[0])
	for e: Dictionary in (JSON.parse_string(FileAccess.get_file_as_string("res://data/enemies.json")) as Dictionary)["enemies"]:
		if not a[2].split(",").has(str(e["id"])): continue
		fsm.start_expedition_node(a[1], {"chapter": 0, "stage": 0, "rewards": {}}, {"type": "BATTLE", "role": "NORMAL", "enemyId": str(e["id"])}, RunEffects.build([], {}, "NONE"), {})
		hud.sync_combat_actors()
		for i: int in range(100): await process_frame
		for i: int in range(600):
			if UnitEntrance.of(hud.enemy_actor) == null: break
			await process_frame
		for atk: Dictionary in e["attacks"] as Array:
			if atk.has("reactTo"): continue
			out = FileAccess.open("%s/%s.bin" % [a[0], atk["id"]], FileAccess.WRITE)
			await _film(atk)
			out.close()
			print("DONE ", atk["id"])
	quit()


func _film(atk: Dictionary) -> void:
	fsm.player_max_hp = 9000000; fsm.player_hp = 9000000; fsm.enemy_max_hp = 9000000; fsm.enemy_hp = 9000000; fsm.enemy_max_break = 9000000; fsm.enemy_break = 0; fsm.enemy_phase = 1
	fsm.active_attack = atk.duplicate(true)
	fsm.skip_turn()
	var hits: Array = atk["hits"] as Array
	var home: Vector2 = hud.hero_actor.get_parent().get_global_transform() * hud.hero_actor._home_pos
	for v: SubViewport in views: v.canvas_transform = Transform2D(0.0, Vector2(S, S), 0.0, -(home + Vector2(-240, -520)) * S)
	var g: int = 0
	var t0: float = -1.0
	var hp: int = fsm.player_hp
	var frame: float = 0.0
	while g < 2400:
		await process_frame; g += 1
		if g > 1200 and t0 < 0.0: return
		if t0 >= 0.0 and frame > float((hits[-1] as Dictionary)["impactTimeMs"]) + AFTER: break
		if fsm.current_state == BattleFSM.State.PLAYER_DECISION and t0 < 0.0: fsm.skip_turn()
		if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and t0 < 0.0 and str(fsm.active_attack.get("id", "")) == str(atk["id"]):
			t0 = 0.0; frame = float(fsm._state_elapsed_ms) - 1000.0 / 60.0
		if t0 < 0.0: continue
		frame += 1000.0 / 60.0
		if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and absf(frame - float(fsm._state_elapsed_ms)) > 1.0: frame = float(fsm._state_elapsed_ms)
		var lost: int = hp - fsm.player_hp
		hp = fsm.player_hp
		_layer(hud.hero_actor, 2); _layer(hud.enemy_actor, 4)
		for n: Node in current_scene.get_children(): if n is ColorRect: (n as CanvasItem).visibility_layer = 8
		var near: bool = false
		for h: Variant in hits:
			var d: float = frame - float((h as Dictionary)["impactTimeMs"])
			near = near or d > -BEFORE and d < AFTER
		if not near: continue
		await RenderingServer.frame_post_draw
		out.store_float(frame); out.store_32(lost); out.store_float(hud.enemy_actor.position.x - hud.hero_actor._home_pos.x); out.store_float(hud.hero_actor.position.x - hud.hero_actor._home_pos.x)
		for v: SubViewport in views:
			var im: Image = v.get_texture().get_image(); im.convert(Image.FORMAT_LA8)
			var z: PackedByteArray = im.get_data().compress(FileAccess.COMPRESSION_DEFLATE)
			out.store_32(z.size()); out.store_buffer(z)
