extends SceneTree
## What the game holds and lets go (PLAN Task 20.152): the sheets of an entrance, the sounds of the fight at hand, the pictures of Home's pages; and that Syzareth finds back to his first form.
##   godot --headless --path . -s tests/test_memory.gd

var passed: int = 0
var failed: int = 0


func chk(what: String, ok: bool) -> void:
	if ok: passed += 1
	else: failed += 1; print("FAIL ", what)


func _initialize() -> void:
	await process_frame
	var dm: Node = root.get_node("DataManager")
	var u: UnitActor = (load("res://scenes/battle/UnitActor.tscn") as PackedScene).instantiate() as UnitActor
	root.add_child(u)
	u.setup_unit("enemy_syzareth", false, false)
	var rig: CutoutRig = u.rig_view().rig
	var home: String = rig.sprite("head").texture.resource_path
	var off: Vector2 = rig.sprite("head").offset
	for i: int in range(2):   # in practice he goes to and fro
		RigForm.wear(rig, "twin", ["head"])   # his change begins with a part of him
		RigForm.wear(rig, "twin")
		chk("Syzareth wears his second form whole", (rig.meta["parts"] as Array).all(func(p: Variant) -> bool: return rig.sprite(str((p as Dictionary)["name"])).texture.resource_path.contains("/twin/")))
		RigForm.wear(rig, "total")
		chk("... and his first one again", rig.sprite("head").texture.resource_path == home and rig.sprite("head").offset == off and (rig.meta["parts"] as Array).all(func(p: Variant) -> bool: return not rig.sprite(str((p as Dictionary)["name"])).texture.resource_path.contains("/twin/")))
	u.free()
	for id: String in ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]:
		FxWarm.hero(SkillEffects.hero_with_loadout(dm.call("get_hero", id) as Dictionary, id))
		var come: Array[String] = FxWarm._entrance(id)
		for s: String in come: FxFlip.frames(s)
		FxWarm.came_in(id, false)
		var left: Array[String] = come.filter(func(s: String) -> bool: return FxFlip._cache.has(s))
		chk("%s: his entrance is let go, but for what a skill shares" % id, left.size() < come.size() and left.all(func(s: String) -> bool: return FxWarm._uses.has(s)))
	for id: String in ["enemy_gargoyle", "enemy_spearman", "enemy_malvok", "enemy_vaelor", "enemy_veyrath", "enemy_azkarn", "enemy_sunpiercer", "enemy_skullbeak", "enemy_syzareth", "enemy_auremont"]:
		var named: Dictionary = FxWarm._named((dm.call("get_enemy", id) as Dictionary)["attacks"])
		for s: String in FxWarm._entrance(id): FxFlip.frames(s)
		FxWarm.came_in(id, true)
		chk("%s: what stays of his entrance belongs to an attack" % id, FxWarm._entrance(id).all(func(s: String) -> bool: return FxFlip._cache.has(s) == named.has(s)))
	FxFlip.release()
	var map: Dictionary = dm.call("get_audio_map") as Dictionary
	for group: String in ["heroes", "enemies"]:
		for id: String in map[group] as Dictionary:
			var files: Array[String] = AssetLoad.sounds(id)
			chk("%s: his sounds are found" % id, not files.is_empty() and files.all(func(f: String) -> bool: return ResourceLoader.exists(f)))
	var kept: Array[String] = root.get_node("AudioManager").call("sound_files") as Array[String]
	chk("the splash keeps no fighter's sounds", kept.size() > 5 and kept.all(func(f: String) -> bool: return not f.contains("/heroes/") and not f.contains("/enemies/")))
	for f: String in ["bg_home", "bg_battle"]: chk("%s is stored at its own pixels" % f, (load(BattleBackdrop.DIR + f + ".png") as Texture2D).get_size() == Vector2(270.0, 480.0))
	for p: String in ["skills/sk_aldric_ram.png", "archive_papers.png", "archive/card_heroes.png"]: chk("%s goes while he fights" % p, MenuPics._ours(MenuPics.UI + p))
	for p: String in ["skills/sk_aldric_ram_s.png", "skills/sk_aldric_execute_w.png", "stone_kit.png", "home_icons.png"]: chk("%s stays" % p, not MenuPics._ours(MenuPics.UI + p))
	AssetLoad.kept[MenuPics.UI + "archive_papers.png"] = load(MenuPics.UI + "archive_papers.png")
	MenuPics.away()
	chk("a fight begins: they go", not AssetLoad.kept.has(MenuPics.UI + "archive_papers.png"))
	MenuPics.back()
	for i: int in range(400): if MenuPics._job != null: await process_frame
	chk("Home again: they are back", MenuPics._job == null and AssetLoad.kept.has(MenuPics.UI + "archive_papers.png"))
	RigFile.trim()
	chk("Home holds one rig", RigFile._read.size() == 1)
	print("pass=%d fail=%d" % [passed, failed])
	quit(1 if failed > 0 else 0)
