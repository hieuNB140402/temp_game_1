extends SceneTree
## The splash screen (what it reads and keeps), the Loading screen before a fight in every mode, and the engine's own first picture.

var ok: int = 0
var bad: int = 0


func chk(what: String, yes: bool) -> void:
	if yes: ok += 1
	else:
		bad += 1
		print("  FAIL " + what)


func _until(done: Callable, frames: int = 900) -> bool:
	for _i: int in frames:
		if bool(done.call()): return true
		await process_frame
	return false


func _initialize() -> void:
	await process_frame
	root.get_node("SaveManager").set("save_path", "user://test_boot.dat")
	await _splash()
	await _runs()
	_settings()
	chk("FightState has the numbers of BattleFSM.State", [FightState.BATTLE_INIT, FightState.BATTLE_VICTORY, FightState.BATTLE_DEFEAT] == [int(BattleFSM.State.BATTLE_INIT), int(BattleFSM.State.BATTLE_VICTORY), int(BattleFSM.State.BATTLE_DEFEAT)])
	print("test_boot: %d passed, %d failed" % [ok, bad])
	quit(1 if bad > 0 else 0)


func _splash() -> void:
	var am: Node = root.get_node("AudioManager")
	chk("a test loads its sounds at once", bool(am.get("_loaded")))
	chk("every sound file is there", (am.call("sound_files") as Array).all(func(p: String) -> bool: return p.is_empty() or ResourceLoader.exists(p)))
	((root.get_node("SaveManager").get("data") as Dictionary)["tutorial"] as Dictionary)["step"] = "DONE"   # a new player goes to the tutorial: test_tutorial_flow
	change_scene_to_file("res://scenes/boot/Splash.tscn")
	await _until(func() -> bool: return current_scene != null and current_scene.name == &"Splash")
	var sp: Splash = current_scene as Splash
	chk("the splash screen opens", sp != null)
	if sp == null: return
	var last: Array = [0.0, true]
	var home: bool = await _until(func() -> bool:
		if current_scene is Splash:
			var v: float = (current_scene as Splash)._bar.value
			if v < float(last[0]) - 0.0001: last[1] = false
			last[0] = v
		return current_scene != null and current_scene.name == &"MainHome")
	chk("it ends at Home", home)
	chk("the bar never goes back", bool(last[1]))
	chk("the bar gets full", float(last[0]) > 0.999)
	await _until(func() -> bool: return not bool(root.get_node("UiRouter").get("_busy")))
	await process_frame
	var kept: Dictionary = AssetLoad.kept
	for p: String in ["res://assets/sprites/ui/stone_kit.png", "res://assets/sprites/ui/home_icons.png", "res://assets/sprites/ui/skills/sk_aldric_rend.png", "res://assets/sprites/ui/skills/sk_althea_lash_s.png", LoadingScreen.BATTLE, Splash.HOME]:
		chk("it keeps " + p.get_file(), kept.has(p))
	for p: String in ["res://assets/sprites/ui/skills/sk_althea_lash.png", Splash.PICTURE, Splash.GROUND]:
		chk("it does not keep " + p.get_file(), not kept.has(p))
	chk("the hero's rig is read", RigFile.has("res://assets/sprites/units/%s/rig/rig.json" % SaveMigration.DEFAULT_HERO))


func _runs() -> void:
	var em: Node = root.get_node("ExpeditionManager")
	var ways: Array = [["start_stage_expedition", [1, 1]], ["start_stage_expedition", [5, 5]], ["start_abyss", []], ["start_survival", []], ["start_bossrush", ["NORMAL"]], ["start_bounty", [1]], ["start_trial", [1]], ["start_treasure", [1]]]
	for w: Array in ways:
		var tag: String = "%s %s" % [w[0], w[1]]
		em.callv(str(w[0]), w[1] as Array)
		root.get_node("UiRouter").call("go", LoadingScreen.BATTLE)
		var seen: Array = [null, "", 0]
		var there: bool = await _until(func() -> bool:
			for c: Node in root.get_node("UiRouter").get_children():
				if c is LoadingScreen and seen[0] == null:
					seen[0] = c
					seen[1] = (c as LoadingScreen)._name.text
					seen[2] = (c as LoadingScreen).foes().size()
			return current_scene != null and current_scene.name == &"BattleScene")
		chk(tag + ": the fight opens", there)
		chk(tag + ": the Loading screen stood before it", seen[0] != null)
		chk(tag + ": it names the place", not str(seen[1]).is_empty())
		chk(tag + ": it knows who waits there", int(seen[2]) > 0 or str(w[0]) == "start_treasure")
		chk(tag + ": it leaves", await _until(func() -> bool: return not is_instance_valid(seen[0]) and not bool(root.get_node("UiRouter").get("_busy"))))
		chk(tag + ": nothing is left to build", FxFlip.left() == 0 and not FxFlip.hurry)
		var ids: Array = (em.get("nodes") as Array).map(func(n: Dictionary) -> String: return str(n.get("enemyId", "")))
		chk(tag + ": every enemy is held", _held(ids))
		em.set("active_run", false)
		change_scene_to_file(Splash.HOME)
		await _until(func() -> bool: return current_scene != null and current_scene.name == &"MainHome")
		chk(tag + ": Home lets them go", AssetLoad.run.is_empty())
	Loc.set_language("vi")
	for t: String in LoadingScreen.TIPS: chk("a Vietnamese tip: " + t, Loc.t(t) != t)
	Loc.set_language("en")


func _settings() -> void:
	chk("the game starts with the splash screen", str(ProjectSettings.get_setting("application/run/main_scene")) == "res://scenes/boot/Splash.tscn")
	chk("no Godot logo", not bool(ProjectSettings.get_setting("application/boot_splash/show_image")))
	chk("the engine's first picture has the splash's ground", (ProjectSettings.get_setting("application/boot_splash/bg_color") as Color).is_equal_approx(LoadBar.DARK) or (ProjectSettings.get_setting("application/boot_splash/bg_color") as Color).to_html() == LoadBar.DARK.to_html())


## Every enemy of the run is in memory as the fight opens: from one to the next nothing is read (RunFoes, FxWarm.run).
func _held(ids: Array) -> bool:
	return ids.all(func(id: String) -> bool: return id.is_empty() or (id in FxWarm._kept and AssetLoad.run.keys().any(func(p: String) -> bool: return p.contains("/%s/" % id))))
