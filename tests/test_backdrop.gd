extends SceneTree
## Headless tests for the battle backgrounds (BattleBackdrop): every stage's and every mode's place, the pictures, the lamps on several screens.
##   godot --headless --path . -s tests/test_backdrop.gd        (prints BACKDROPTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func _initialize() -> void:
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	var em: Node = root.get_node("ExpeditionManager")
	sm.save_path = "user://test_backdrop_tmp.dat"; sm.reset_save()
	em.set("active_run", false)
	chk("no run: the bridge", BattleBackdrop.name_for(em) == "bg_battle" and BattleBackdrop.name_for(null) == "bg_battle")
	var want: Dictionary = {1: "bg_battle", 2: "bg_ch2", 3: "bg_ch3", 4: "bg_ch4_sky", 5: "bg_ch5_sky"}
	for s: Dictionary in root.get_node("DataManager").call("get_all_stages"):
		em.call("start_stage_expedition", int(s["chapter"]), int(s["stage"]))
		chk("%d-%d is fought in its chapter's place" % [int(s["chapter"]), int(s["stage"])], BattleBackdrop.name_for(em) == str(want[int(s["chapter"])]))
	for id: String in BattleBackdrop.PLACES + ["bg_ch4_sky", "bg_ch5_sky"] as Array[String]:
		var t: Texture2D = load(BattleBackdrop.DIR + id + ".png") as Texture2D
		chk(id + " is a 9:16 picture", t != null and t.get_width() * 16 == t.get_height() * 9)
		chk(id + " has its lamps", id == "bg_battle" or BattleBackdrop.LAMPS.has(id.trim_suffix("_sky")))
	em.call("start_abyss", 5)
	for f: Array in [[1, 0], [10, 0], [11, 1], [21, 2], [31, 3], [41, 4], [99, 4]]:
		(em.get("abyss") as AbyssRun).floor_num = int(f[0])
		chk("Abyss floor %d" % int(f[0]), BattleBackdrop.name_for(em) == BattleBackdrop.PLACES[int(f[1])])
	for f: Array in [[1, 0], [2, 1], [6, 1], [7, 2], [10, 2]]:
		em.call("start_trial", int(f[0]))
		chk("Trial floor %d" % int(f[0]), BattleBackdrop.name_for(em) == BattleBackdrop.PLACES[int(f[1])])
	for i: int in range(3):
		em.call("start_bounty", i)
		chk("bounty %d" % i, BattleBackdrop.name_for(em) == BattleBackdrop.PLACES[i])
		em.call("start_treasure", i + 1, 5)
		chk("Treasure tier %d" % (i + 1), BattleBackdrop.name_for(em) == BattleBackdrop.PLACES[i])
	em.call("start_bossrush", "NORMAL", 5); chk("Boss Rush under the blood moon", BattleBackdrop.name_for(em) == "bg_ch4")
	em.call("start_bossrush", "BRUTAL", 5); chk("Brutal under the black sun", BattleBackdrop.name_for(em) == "bg_ch5")
	em.call("start_survival", 5); chk("Survival under the black sun", BattleBackdrop.name_for(em) == "bg_ch5")
	var world := Node2D.new()
	var bg := TextureRect.new(); bg.name = "BgTexture"; bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; bg.position = Vector2(-40.0, -40.0); world.add_child(bg)
	var atmo := BattleAtmosphere.new(); atmo.name = "BattleAtmosphere"; world.add_child(atmo)
	root.add_child(world)
	bg.size = Vector2(1160.0, 2000.0)
	em.call("start_abyss", 5)
	BattleBackdrop.dress(world, em)
	chk("the bridge has its mist and no lamps", atmo._lamps.is_empty() and (atmo._mist_bands[0]["node"] as Node2D).visible)
	(em.get("abyss") as AbyssRun).floor_num = 11
	BattleBackdrop.dress(world, em)
	chk("the Abyss walks on into the swamp: two lamps, no mist bands", atmo._lamps.size() == 2 and not (atmo._mist_bands[0]["node"] as Node2D).visible)
	for size: Vector2 in [Vector2(1160.0, 2000.0), Vector2(1160.0, 2240.0), Vector2(1160.0, 2480.0), Vector2(1520.0, 2000.0)]:
		bg.size = size
		BattleBackdrop.place_lamps(world)
		var k: float = maxf(size.x / 1080.0, size.y / 1920.0)
		var a: Vector2 = atmo._lamps[atmo._lamps.size() - 2].position; var b: Vector2 = atmo._lamps[atmo._lamps.size() - 1].position
		chk("the lamps follow the picture on %s" % str(size), is_equal_approx(b.x - a.x, 782.0 * k) and absf((a.y + 40.0 - size.y * 0.5) - (716.0 - 960.0) * k) < 0.5)
	(em.get("abyss") as AbyssRun).floor_num = 1
	BattleBackdrop.dress(world, em)
	chk("back on the bridge the mist drifts", atmo._lamps.is_empty() and (atmo._mist_bands[0]["node"] as Node2D).visible)
	em.set("active_run", false)
	world.queue_free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_backdrop_tmp.dat"))
	print("BACKDROPTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)
