extends "res://tools/modes/abyss_shot.gd"
## Treasure Hunt on screen, for review: godot --path <proj> --resolution 540x960 --fixed-fps 30 -s tools/modes/treasure_shot.gd -- <out dir> [scene...]
## Every scene plays the real game on a temp save and saves each frame to <out>/<scene>/f_###.png:
##   modes    the Modes tab before 1-5 (the card locked), then open (maps left today)
##   sheet    HUNT tapped: the tier picker (tier 3 locked), tier 2 picked, START HUNT: the map opens in the battle scene
##   trap     the map, a TRAPS node tapped: the helm walks there, the gauntlet (fire and blade traps; one hit taken), back to the map
##   chest    a cursed chest: its offer, the chains broken (x2 loot, the Curse called), the loot flies into the bag
##   merchant the merchant with gold in the bag: a healing draught bought; the altar: blood for a Blessing
##   boss     the keeper beaten: his chest, MAP CLEARED with the whole bag
##   fall     a fall mid-map: half the bag kept

const T_SCENES: PackedStringArray = ["modes", "sheet", "trap", "chest", "merchant", "boss", "fall"]
var seed_used: int = 0


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	var only: PackedStringArray = args.slice(1)
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager")
	em = root.get_node("ExpeditionManager")
	sm.save_path = "user://treasure_shot_tmp.dat"
	seed_used = _pick_seed()
	for s: String in T_SCENES:
		if not only.is_empty() and not only.has(s): continue
		var dir: String = out + "/" + s
		DirAccess.make_dir_recursive_absolute(dir)
		print("SCENE ", s)
		await call("_tt_" + s, dir)
		if current_scene != null: current_scene.queue_free(); current_scene = null
		for i: int in range(5): await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("ALL DONE")
	quit()


## A map seed with every node type and a cursed chest, for the review.
func _pick_seed() -> int:
	_t_save(10)
	for sd: int in range(1, 400):
		var tr: TreasureRun = TreasureRun.begin(2, sd)
		var types: Array[String] = []
		var cursed: bool = false
		for row: Variant in tr.rows():
			for nd: Variant in row as Array:
				types.append(str((nd as Dictionary)["type"]))
				if str((nd as Dictionary)["type"]) == "CHEST" and bool(TreasureEvents.chest_info(tr, str((nd as Dictionary)["id"]))["cursed"]): cursed = true
		TreasureRun.store()["run"] = {}
		if cursed and types.has("TRAP") and types.has("MERCHANT") and types.has("ALTAR") and types.has("ELITE"):
			print("  seed ", sd); return sd
	return 7


func _t_save(cleared_to: int) -> void:
	_save(false)
	for i: int in range(1, cleared_to + 1): sm.data["progression"]["clearedStages"]["1:%d" % i] = true


func _t_battle(tier: int = 2) -> TreasureRun:
	_t_save(10)
	em.call("start_treasure", tier, seed_used)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(40): await process_frame
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	return em.get("treasure") as TreasureRun


func _first(tr: TreasureRun, type: String) -> String:
	for row: Variant in tr.rows():
		for nd: Variant in row as Array:
			if str((nd as Dictionary)["type"]) == type: return str((nd as Dictionary)["id"])
	return ""


## Puts the hero on a node of the row below `id` that leads to it, shows the map, then taps `id`.
func _walk_to(dir: String, tr: TreasureRun, id: String, f: int, shot: String = "") -> int:
	for row: Variant in tr.rows():
		for nd: Variant in row as Array:
			if ((nd as Dictionary)["links"] as Array).has(id):
				tr.run["pos"] = str((nd as Dictionary)["id"]); tr.run["pending"] = ""
				if not tr.visited(tr.pos()): (tr.run["visited"] as Array).append(tr.pos())
	TreasureOverlay.show_map(_overlay())
	f = await _frames(dir, 24, f)
	if not shot.is_empty(): _snap(dir + "/" + shot)
	(current_scene.find_child("MapNode_" + id.replace(":", "_"), true, false) as Button).pressed.emit()
	return await _frames(dir, 24, f)


func _tt_modes(dir: String) -> void:
	_t_save(4)
	var home: Node = load("res://scenes/home/MainHome.tscn").instantiate()
	root.add_child(home); current_scene = home
	for i: int in range(30): await process_frame
	home.call("switch_tab", "MODES")
	await _frames(dir, 20, 0)
	_snap(dir + "/shut.png")
	sm.data["progression"]["clearedStages"]["1:5"] = true
	(home.get("modes_view") as ModesTab).refresh()
	await _frames(dir, 20, 20)
	_snap(dir + "/open.png")


func _tt_sheet(dir: String) -> void:
	_t_save(10)
	var home: Node = load("res://scenes/home/MainHome.tscn").instantiate()
	root.add_child(home); current_scene = home
	for i: int in range(30): await process_frame
	home.call("switch_tab", "MODES")
	var f: int = await _frames(dir, 12, 0)
	((home.get("modes_view") as ModesTab).tiles["TREASURE"] as Button).pressed.emit()
	f = await _frames(dir, 24, f)
	_snap(dir + "/sheet.png")
	var sheet: TreasureSheet = home.find_children("*", "TreasureSheet", true, false)[0] as TreasureSheet
	print("  sheet rows ", sheet._rows.get_children().map(func(n: Node) -> String: return str(n.name)))
	(sheet.find_child("TreasureTier_1", true, false) as Button).pressed.emit()
	f = await _frames(dir, 12, f)
	_snap(dir + "/sheet_t1.png")
	(sheet.find_child("TreasureTier_2", true, false) as Button).pressed.emit()
	f = await _frames(dir, 8, f)
	(sheet.find_child("TreasureStart", true, false) as Button).pressed.emit()
	var g: int = 0
	while (current_scene == home or current_scene == null or current_scene.name != &"BattleScene") and g < 200:
		await process_frame; g += 1
		_snap("%s/f_%03d.png" % [dir, f]); f += 1
	f = await _frames(dir, 40, f)
	_snap(dir + "/map.png")


## The gauntlet: each trap dodged at the right time but one (`miss`), so a hit shows.
func _tt_trap(dir: String) -> void:
	var tr: TreasureRun = await _t_battle()
	var f: int = await _walk_to(dir, tr, _first(tr, "TRAP"), 0, "map_trap.png")
	for n: Node in current_scene.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var tapped: Dictionary = {}
	var g: int = 0
	while g < 420:
		await process_frame; g += 1
		_snap("%s/f_%03d.png" % [dir, f]); f += 1
		if fsm.current_state == BattleFSM.State.BATTLE_VICTORY: break
		if fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
		var hits: Array = fsm.active_attack.get("hits", [])
		var i: int = fsm.hit_index
		if i >= hits.size() or tapped.has(i): continue
		var impact: int = int((hits[i] as Dictionary).get("impactTimeMs", 0))
		if i == 1 and fsm._state_elapsed_ms >= impact - 300: _snap("%s/%s_warn.png" % [dir, str((hits[i] as Dictionary).get("trap", ""))])
		if i == 0 and fsm._state_elapsed_ms >= impact - 300 and not tapped.has(-1): tapped[-1] = true; _snap("%s/%s_warn.png" % [dir, str((hits[i] as Dictionary).get("trap", ""))])
		if fsm._state_elapsed_ms >= impact - 20:
			tapped[i] = true
			if i != 2: print("  trap ", i, " ", (hits[i] as Dictionary).get("trap"), " -> ", fsm.submit_defense_tap("DODGE").get("result"))
	f = await _frames(dir, 70, f)
	_snap(dir + "/after.png")
	print("  bag ", tr.bag(), " hp ", em.get("persistent_hp"))


func _tt_chest(dir: String) -> void:
	var tr: TreasureRun = await _t_battle()
	var id: String = ""
	for row: Variant in tr.rows():
		for nd: Variant in row as Array:
			if str((nd as Dictionary)["type"]) == "CHEST" and bool(TreasureEvents.chest_info(tr, str((nd as Dictionary)["id"]))["cursed"]): id = str((nd as Dictionary)["id"])
	var f: int = await _walk_to(dir, tr, id, 0)
	f = await _frames(dir, 10, f)
	_snap(dir + "/cursed_offer.png")
	_press("BREAK THE CHAINS")
	f = await _frames(dir, 50, f)
	_snap(dir + "/opened.png")
	f = await _frames(dir, 40, f)
	_snap(dir + "/map_cursed.png")
	print("  bag ", tr.bag(), " curses ", tr.run["curses"])


func _tt_merchant(dir: String) -> void:
	var tr: TreasureRun = await _t_battle()
	tr.bag()["gold"] = 620
	em.set("persistent_hp", 300)
	var f: int = await _walk_to(dir, tr, _first(tr, "MERCHANT"), 0)
	f = await _frames(dir, 8, f)
	_snap(dir + "/merchant.png")
	_press("HEALING DRAUGHT")
	f = await _frames(dir, 16, f)
	_snap(dir + "/bought.png")
	_press("MOVE ON")
	f = await _frames(dir, 10, f)
	f = await _walk_to(dir, tr, _first(tr, "ALTAR"), f)
	f = await _frames(dir, 8, f)
	_snap(dir + "/altar.png")
	_press("OFFER BLOOD")
	f = await _frames(dir, 40, f)
	_snap(dir + "/after_altar.png")


func _tt_boss(dir: String) -> void:
	var tr: TreasureRun = await _t_battle()
	tr.bag().merge({"gold": 1100, "upgradeStones": 46, "gems": 18, "standardKeys": 1}, true)
	var last: Array = tr.rows()[tr.rows().size() - 1] as Array
	var f: int = await _walk_to(dir, tr, str((last[0] as Dictionary)["id"]), 0, "map_boss.png")
	for n: Node in current_scene.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.enemy_hp = 1
	f = await _turn(dir, ["DODGE"], f)
	f = await _frames(dir, 90, f)
	_snap(dir + "/summary.png")


func _tt_fall(dir: String) -> void:
	var tr: TreasureRun = await _t_battle()
	tr.bag().merge({"gold": 640, "upgradeStones": 22, "gems": 8, "standardKeys": 1}, true)
	em.set("second_wind_used", true)
	var f: int = await _walk_to(dir, tr, _first(tr, "ELITE"), 0)
	for n: Node in current_scene.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.player_hp = 1
	f = await _turn(dir, ["NONE"], f)
	f = await _frames(dir, 80, f)
	_snap(dir + "/fallen.png")
