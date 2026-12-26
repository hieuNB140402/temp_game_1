extends SceneTree
## The other way round (contact_probe.gd): when does a hero's skill first touch the enemy's outline, and when does the enemy's HP go? One line a skill.
##   xvfb-run ... godot --path . --fixed-fps 60 -s tools/rig/contact_probe_hero.gd -- <hero id> <enemy id>
const S: float = 0.5
var hud: BattleHUD
var fsm: BattleFSM
var views: Array[SubViewport] = []
var hits: Array[float] = []
var t: float = 0.0


func _layer(n: Node, bit: int) -> void:
	if n is CanvasItem: (n as CanvasItem).visibility_layer = bit
	for c: Node in n.get_children(): _layer(c, bit)


func _initialize() -> void:
	await process_frame
	var a: PackedStringArray = OS.get_cmdline_user_args()
	var sm: Node = root.get_node("SaveManager"); sm.save_path = "user://contact_h_%s.dat" % a[0]; sm.reset_save()
	sm.data["tutorial"] = {"step": "DONE", "seen": TutorialFlow.LOOKS.duplicate()}
	root.size = Vector2i(1080, 2160)
	var em: Node = root.get_node("ExpeditionManager"); em.call("start_stage_expedition", 1, 1); em.set("node_index", 0); em.set("contract_prompted_for_node", 0)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate(); root.add_child(sc); current_scene = sc
	for i: int in range(20): await process_frame
	hud = sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	fsm = hud.fsm
	hud.hero_actor.setup_unit(a[0], true)
	(sc as CanvasItem).visibility_layer = 7
	for n: Node in sc.get_children():
		if str(n.name) in ["Background", "ArenaBackdrop", "BgTexture", "ArenaFloor", "BattleAtmosphere"]: (n as CanvasItem).visibility_layer = 8
	for bit: int in [2, 4, 1]:
		var v := SubViewport.new()
		v.size = Vector2i(300, 330); v.transparent_bg = true; v.world_2d = root.world_2d; v.canvas_cull_mask = bit; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		root.add_child(v); views.append(v)
	fsm.start_expedition_node(a[0], {"chapter": 0, "stage": 0, "rewards": {}}, {"type": "BATTLE", "role": "NORMAL", "enemyId": a[1]}, RunEffects.build([], {}, "NONE"), {})
	hud.sync_combat_actors()
	for i: int in range(200): await process_frame
	while UnitEntrance.busy(hud): await process_frame
	var home: Vector2 = hud.enemy_actor.global_position
	for v: SubViewport in views: v.canvas_transform = Transform2D(0.0, Vector2(S, S), 0.0, -(home + Vector2(-300, -520)) * S)
	for sk: Dictionary in (JSON.parse_string(FileAccess.get_file_as_string("res://data/skills.json")) as Dictionary)["skills"]:
		if not (fsm.hero_data["skillIds"] as Array).has(sk["id"]) and str(sk["id"]) != str(fsm.hero_data["basicAttackId"]) and str(sk["id"]) != str(fsm.hero_data["counterAttackId"]): continue
		await _film(sk)
	quit()


func _film(sk: Dictionary) -> void:
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION: await process_frame
	for i: int in range(60): await process_frame
	fsm.player_max_hp = 9000000; fsm.player_hp = 9000000; fsm.enemy_max_hp = 9000000; fsm.enemy_hp = 9000000; fsm.enemy_max_break = 9000000; fsm.enemy_break = 0; fsm.enemy_phase = 1
	hits.clear(); t = 0.0
	fsm._active_skill = root.get_node("DataManager").call("get_skill", str(sk["id"])); fsm._flags["impactDone"] = false
	fsm.change_state(BattleFSM.State.PLAYER_ACTION); root.get_node("EventBus").emit_signal("player_action_started", str(sk["name"]), false)
	var body: float = -1.0
	var fx: float = -1.0
	while t < 4000.0 and hits.is_empty():
		await process_frame
		t += 1000.0 / 60.0
		if fsm.enemy_hp < 9000000: hits.append(t)
		if fsm.current_state != BattleFSM.State.PLAYER_ACTION and hits.is_empty(): break
		_layer(hud.hero_actor, 4); _layer(hud.enemy_actor, 2)
		for n: Node in current_scene.get_children(): if n is ColorRect: (n as CanvasItem).visibility_layer = 8
		await RenderingServer.frame_post_draw
		var m: Array[PackedByteArray] = []
		for v: SubViewport in views:
			var im: Image = v.get_texture().get_image(); im.convert(Image.FORMAT_LA8); m.append(im.get_data())
		var b: int = 0
		var f: int = 0
		for q: int in range(1, m[0].size(), 6):   # every third pixel
			if m[0][q] < 110: continue
			b += int(m[1][q] > 110); f += int(m[2][q] > 110)
		if body < 0.0 and b >= 10: body = t
		if fx < 0.0 and f >= 10: fx = t
	print("SKILL ", sk["id"], " hp ", roundi(hits[0]) if not hits.is_empty() else -1, " body ", roundi(body), " fx ", roundi(fx))
