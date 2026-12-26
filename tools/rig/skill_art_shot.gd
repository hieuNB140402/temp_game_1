extends SceneTree
## Raw frames for the skill pictures (assets/sprites/ui/skills): one clean fight per skill, no HUD, no enemy, on a plain dark ground (SOLO=1: no hero either). Then art_src/ui_skill_tree/calm.py.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s res://tools/rig/skill_art_shot.gd -- <out dir> <hero id> [skill ids...]
## Every second frame of the skill goes to <out>/<skill id>/f_###.png (the arena band only), with `homes.txt` (the two fighters' places).

const BAND := Rect2i(0, 330, 1080, 900)


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	await process_frame
	await process_frame
	var hero: String = args[1]
	root.get_node("SaveManager").save_path = "user://skill_art_%s.dat" % hero
	var tree: Dictionary = root.get_node("DataManager").call("get_skill_tree", hero)
	for n: Dictionary in tree["nodes"]:
		if args.size() > 2 and not args.slice(2).has(str(n["skillId"])): continue
		var tint := Color.WHITE
		for b: Dictionary in tree["branches"]:
			if b["id"] == n["branch"]: tint = Color(str(b["color"]))
		await _shoot(args[0] + "/" + str(n["skillId"]), hero, str(n["skillId"]), tint)
	for i: int in range(2, args.size()):   # a skill outside the tree (the basic attack)
		if not (tree["nodes"] as Array).any(func(n: Dictionary) -> bool: return str(n["skillId"]) == args[i]): await _shoot(args[0] + "/" + args[i], hero, args[i], Color(str((tree["branches"] as Array)[0]["color"])))
	print("ALL DONE")
	quit()


## A plain dark ground: the calm picture's own ground is laid in by art_src/ui_skill_tree/calm.py.
func _backdrop(_tint: Color) -> Texture2D:
	var img := Image.create_empty(4, 4, false, Image.FORMAT_RGB8)
	img.fill(Color8(12, 10, 14))
	return ImageTexture.create_from_image(img)


func _shoot(dir: String, hero: String, sid: String, tint: Color) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var sm: Node = root.get_node("SaveManager")
	sm.call("reset_save")
	sm.data["roster"]["selectedHeroId"] = hero
	if not (sm.data["roster"]["unlockedHeroes"] as Array).has(hero): (sm.data["roster"]["unlockedHeroes"] as Array).append(hero)
	SaveMigration.sync_roster(sm.data, root.get_node("DataManager"))
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	(em.get("nodes") as Array)[0]["enemyId"] = "enemy_gargoyle"
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	var fsm: BattleFSM = sc.get_node("BattleFSM") as BattleFSM
	fsm.hero_data["skillIds"] = [sid]
	fsm.enemy_max_hp = 9000; fsm.enemy_hp = 9000
	fsm.force_crit_override = 0   # a critical blow holds the fight for 0.1 s: the frames of calm_spec.py would drift
	var g: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 600: await process_frame; g += 1
	for n: String in ["Background", "ArenaBackdrop", "ArenaFloor", "BattleAtmosphere"]: (sc.get_node(n) as CanvasItem).visible = false
	var bg: TextureRect = sc.get_node("BgTexture") as TextureRect
	bg.visible = true; bg.material = null; bg.modulate = Color.WHITE; bg.texture = _backdrop(tint); bg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	for n: Node in sc.find_children("*", "CanvasLayer", true, false): (n as CanvasLayer).visible = false
	if fsm.karma != null:
		fsm.karma.engrave(5); fsm.player_hp = int(fsm.player_max_hp * 0.5)
	g = 0
	while g < 400 and (UnitEntrance.of(sc.get_node("HeroActor")) != null or UnitEntrance.of(sc.get_node("EnemyActor")) != null): await process_frame; g += 1
	for i: int in range(120): await process_frame   # past "YOUR TURN" and the stones and dust of the enemy's entrance
	fsm._set_player_ap(fsm.player_max_ap)
	var ha: Node2D = sc.get_node("HeroActor") as Node2D
	var ea: Node2D = sc.get_node("EnemyActor") as Node2D
	if hero == "hero_althea_cineris" or sid in ["sk_valeria_nib", "sk_valeria_wave", "sk_valeria_lance", "sk_karma_mark", "sk_karma_pyre", "sk_karma_wave"]:   # the far skills: the enemy stands nearer, so one picture holds both
		ea.position.x -= 200.0; ea.call("update_home_position", ea.position)
	var ok: bool = fsm.submit_player_action(sid)
	print(sid, " ", ok, " ", ha.global_position, " ", ea.global_position)
	var solo: bool = OS.get_environment("SOLO") == "1"   # the effects alone, without the hero
	for i: int in range(150):
		if ea.call("rig_view") != null: (ea.call("rig_view") as CanvasItem).visible = false   # one figure at most in a picture
		if solo and ha.call("rig_view") != null: (ha.call("rig_view") as CanvasItem).visible = false
		await process_frame
		if fsm.current_state == BattleFSM.State.ENEMY_TELEGRAPH: break
		for l: Node in sc.find_children("*", "Label", true, false): (l as Label).visible = false
		root.get_viewport().get_texture().get_image().get_region(BAND).save_png("%s/f_%03d.png" % [dir, i])
	sc.queue_free(); current_scene = null
	for i: int in range(5): await process_frame
