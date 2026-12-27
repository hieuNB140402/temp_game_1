extends SceneTree
## Memory at fixed points of a game: splash, Home, its screens, a light run of several fights, Syzareth, and round after round of Home and a fight.
##   ... --path <copy> --resolution 540x960 -s tools/rig/mem_walk.gd -- [short|long]
## Columns: textures MB, video memory MB (textures, buffers), engine memory MB, app RSS MB (software Vulkan: the textures are in it), resources, objects, nodes, orphans;
## then the pictures held by AssetLoad.kept / run and by FxFlip in MB, and the number of effects and rigs kept.

func _tex(v: Variant, seen: Dictionary) -> float:
	var t: Texture2D = v as Texture2D
	if t is AtlasTexture: t = (t as AtlasTexture).atlas
	if t == null or seen.has(t.get_rid()): return 0.0
	seen[t.get_rid()] = true
	var img: float = float(t.get_width() * t.get_height())
	var f: int = RenderingServer.texture_get_format(t.get_rid())
	return img * (1.0 if f in [Image.FORMAT_R8, Image.FORMAT_L8] else (3.0 if f == Image.FORMAT_RGB8 else 4.0)) / 1048576.0


func _held(d: Dictionary) -> float:
	var s: float = 0.0
	var seen: Dictionary = {}
	for k: Variant in d: s += _tex(d[k], seen)
	return s


func _fx(part: String = "") -> float:
	var s: float = 0.0
	var seen: Dictionary = {}
	for id: String in FxFlip._cache:
		if part.is_empty() or id.contains(part) or id in _enter_ids: s += _tex((FxFlip._cache[id] as SpriteFrames).get_frame_texture("default", 0), seen)
	return s


var _enter_ids: Array[String] = []


func _rss() -> float:
	var out: Array = []
	OS.execute("grep", ["VmRSS", "/proc/%d/status" % OS.get_process_id()], out)
	for l: String in str(out[0]).split("\n"):
		if l.begins_with("VmRSS"): return float(l.split(":")[1].strip_edges().get_slice(" ", 0)) / 1024.0
	return 0.0


func mark(what: String) -> void:
	for i: int in range(20): await process_frame
	var m: Callable = func(k: int) -> float: return float(Performance.get_monitor(k))
	print("MEM|%-26s|%6.1f|%6.1f|%6.1f|%5.0f|%5d|%6d|%5d|%3d|kept %5.1f|run %5.1f|fx %5.1f (%d)|rigs %d" % [what, m.call(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, m.call(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
		m.call(Performance.MEMORY_STATIC) / 1048576.0, _rss(), m.call(Performance.OBJECT_RESOURCE_COUNT), m.call(Performance.OBJECT_COUNT), m.call(Performance.OBJECT_NODE_COUNT), m.call(Performance.OBJECT_ORPHAN_NODE_COUNT),
		_held(AssetLoad.kept), _held(AssetLoad.run), _fx(), FxFlip._cache.size(), RigFile._read.size()])


func _at(n: StringName) -> void:
	while current_scene == null or current_scene.name != n or bool(root.get_node("UiRouter").get("_busy")): await process_frame


func home(what: String) -> void:
	root.get_node("ExpeditionManager").set("active_run", false)
	root.get_node("UiRouter").call("go", "res://scenes/home/MainHome.tscn")
	await process_frame
	await _at(&"MainHome")
	await mark(what)


func fight(ch: int, st: int, hero: String, what: String) -> BattleHUD:
	((root.get_node("SaveManager").get("data") as Dictionary)["roster"] as Dictionary)["selectedHeroId"] = hero
	root.get_node("ExpeditionManager").call("start_stage_expedition", ch, st)
	root.get_node("UiRouter").call("go", "res://scenes/battle/BattleScene.tscn")
	var t0: int = Time.get_ticks_msec()
	await process_frame
	await _at(&"BattleScene")
	print("LOAD|%s|%d ms" % [what, Time.get_ticks_msec() - t0])
	var hud: BattleHUD = current_scene as BattleHUD
	if hud == null: hud = current_scene.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	await mark(what)
	while hud.fsm.current_state != BattleFSM.State.PLAYER_DECISION or UnitEntrance.busy(hud): await process_frame
	await mark(what + ", in place")
	return hud


## The foe falls to one basic blow; the next fight of the run is reached.
func win(hud: BattleHUD, what: String) -> void:
	hud.fsm.enemy_hp = 1
	hud.fsm.submit_player_action(str(hud.fsm.hero_data["basicAttackId"]))
	var t0: int = Time.get_ticks_msec()
	while hud._exp_overlay._blessing_choices.is_empty() and Time.get_ticks_msec() - t0 < 12000: await process_frame
	for i: int in range(60): await process_frame
	await mark(what + ", won")
	if hud._exp_overlay._blessing_choices.is_empty(): return
	hud._exp_overlay._on_pick_blessing(str(hud._exp_overlay._blessing_choices[0]["id"]))
	t0 = Time.get_ticks_msec()
	for i: int in range(30): await process_frame
	while (hud.fsm.current_state != BattleFSM.State.PLAYER_DECISION or UnitEntrance.busy(hud)) and Time.get_ticks_msec() - t0 < 15000: await process_frame
	await mark(what + ", next foe")


func _initialize() -> void:
	seed(7)
	var kind: String = (OS.get_cmdline_user_args() + PackedStringArray(["short"]))[0]
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.set("save_path", "user://mem_walk.dat"); sm.call("reset_save"); Loc.apply_env()
	var ros: Dictionary = (sm.get("data") as Dictionary)["roster"]
	ros["unlockedHeroes"] = ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]
	(sm.get("data") as Dictionary)["tutorial"] = {"step": "DONE", "seen": TutorialFlow.LOOKS.duplicate()}   # a new save would stay at the choice of the language
	await mark("engine up")
	change_scene_to_file("res://scenes/boot/Splash.tscn")
	await _at(&"MainHome")
	await mark("Home, first")
	if kind == "short":
		for t: String in ["SHOP", "HERO", "MODES", "ARCHIVE"]:
			current_scene.call("switch_tab", t)
			for i: int in range(20): await process_frame
			await mark("screen " + t)
		current_scene.call("switch_tab", "HOME")
		current_scene.call("_open_skill_tree")
		await mark("screen SKILLS")
		await home("Home again")
		var hud: BattleHUD = await fight(1, 5, "hero_aldric_veyr", "1-5 Aldric")
		await win(hud, "1-5 Aldric")
		await home("Home after 1-5")
		hud = await fight(5, 5, "hero_valeria_veyr", "5-5 Valeria")
		await home("Home after 5-5")
	elif kind == "boss": await boss()
	else:
		var who: Array = ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]
		for i: int in range(8):
			var hud2: BattleHUD = await fight(1 + i % 5, 1 + i % 4, who[i % 4], "round %d" % (i + 1))
			await home("Home, round %d" % (i + 1))
	print("WALK_DONE")
	quit()


## The last boss by himself: his first form, the change, his second form, his end.
func boss() -> void:
	((root.get_node("SaveManager").get("data") as Dictionary)["roster"] as Dictionary)["selectedHeroId"] = "hero_valeria_veyr"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 5, 5)
	var ns: Array = em.get("nodes") as Array
	var last: Dictionary = ns[-1] as Dictionary
	for n: Variant in ns: if n is Dictionary and (n as Dictionary).has("enemyId"): (n as Dictionary)["enemyId"] = last["enemyId"]
	print("BOSS ", last["enemyId"])
	root.get_node("UiRouter").call("go", "res://scenes/battle/BattleScene.tscn")
	var t0: int = Time.get_ticks_msec()
	await process_frame
	await _at(&"BattleScene")
	print("LOAD|boss|%d ms" % (Time.get_ticks_msec() - t0))
	var hud: BattleHUD = current_scene.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	await mark("boss, enters")
	while hud.fsm.current_state != BattleFSM.State.PLAYER_DECISION or UnitEntrance.busy(hud): await process_frame
	await mark("boss, first form")
	var worst: float = 0.0
	hud.fsm.enemy_hp = int(hud.fsm.enemy_max_hp * 0.5) + 1
	hud.fsm.submit_player_action(str(hud.fsm.hero_data["basicAttackId"]))
	t0 = Time.get_ticks_msec()
	var was: int = Time.get_ticks_usec()
	var changed: bool = false
	while Time.get_ticks_msec() - t0 < 9500:
		await process_frame
		var now: int = Time.get_ticks_usec()
		if float(now - was) / 1000.0 > worst: worst = float(now - was) / 1000.0
		if now - was > 45000: print("FORM|frame of %d ms at %d ms, to build %d, still reading %d" % [(now - was) / 1000, Time.get_ticks_msec() - t0, FxFlip.left(), FxFlip._coming.size()])
		was = now
		if not changed and hud.enemy_actor.rig_view() != null and not RigForm.worn(hud.enemy_actor.rig_view().rig).is_empty():
			changed = true
			print("FORM|second form %d ms after the blow, effects still to build %d" % [Time.get_ticks_msec() - t0, FxFlip.left()])
	print("FORM|longest frame %.0f ms" % worst)
	await mark("boss, second form")
	await home("Home after the boss")
	for i: int in range(150): await process_frame
	await mark("Home, 3 s later")
