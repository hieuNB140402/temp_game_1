extends "res://tools/rig/buttons_screens_base.gd"
## Home as a new player meets it, true size: PLAY pointed at by the tutorial (guide), back from a lost 1-1 (first), 1-1 won (won1), 1-1 to 1-4 won (won4), and mid-game (rich).
##   SHOT=<name> BLADE_LANG=vi godot --path <copy> --resolution 720x1280 --fixed-fps 30 -s tools/rig/home_new_shot.gd -- <out dir> [state ...]
## Prints every text with its size (WORD) and every button with its box (TAP), in points of 1080 across.


func _tag() -> String: return "new_%s" % OS.get_environment("SHOT")
func _groups() -> Array[String]: return ["guide", "first", "won1", "won4", "rich", "modes", "film"]


func _new(won: int) -> void:
	sm.reset_save()
	TutorialFlow.give()
	var d: Dictionary = sm.data
	var book: Dictionary = d["tutorial"] as Dictionary
	book["step"] = "DONE"
	im.call("equip_item", str(book.get("sword", "")))
	var prog: Dictionary = d["progression"] as Dictionary
	for i: int in range(won): (prog["clearedStages"] as Dictionary)["1:%d" % (i + 1)] = true
	prog["highestStage"] = won + 1; prog["selectedStage"] = won + 1
	var cur: Dictionary = d["currencies"] as Dictionary
	if won > 0:   # what the first wins paid
		cur["gold"] = [610, 1560, 2330, 2530][won - 1]; cur["gems"] = 60 + [30, 60, 95, 135][won - 1]; cur["hellEmber"] = [4, 9, 15, 24][won - 1]
		for t: String in (["eq_plate_r", "eq_ruby_ring_r", "eq_cloak_r", "eq_soulstone_r"] as Array[String]).slice(0, won): im.call("add_equipment_instance", t, 1, false)
		(d["afkRewards"] as Dictionary)["lastClaimTimestamp"] = int(sm.call("get_now_unix")) - 1200 * won
	sm.call("save_game")
	bus.emit_signal("currencies_updated", sm.call("get_currencies"))


func _shot(state: String, list: bool) -> void:
	var home: MainHome = await make_home("HOME")
	await _wait(50 if state == "guide" else 14)
	root.get_viewport().get_texture().get_image().save_png("%s/%s_%s.png" % [out, OS.get_environment("SHOT"), state])
	if not list: return
	print("VIEW ", home.get_viewport_rect().size)
	for l: Label in home.find_children("*", "Label", true, false):
		if l.is_visible_in_tree() and not l.text.strip_edges().is_empty(): print("WORD %d | %s | %s" % [l.get_theme_font_size("font_size"), l.atr(l.text).replace("\n", "/"), l.get_global_rect()])
	for b: Button in home.find_children("*", "Button", true, false):
		if b.is_visible_in_tree(): print("TAP %s | %s%s" % [b.name, b.get_global_rect(), " locked" if b.disabled else ""])


func g_guide() -> void:
	_new(0); (sm.data["tutorial"] as Dictionary)["step"] = "PLAY"
	await _shot("guide", false)
func g_first() -> void: _new(0); await _shot("first", false)
func g_won1() -> void: _new(1); await _shot("won1", true)
func g_won4() -> void: _new(4); await _shot("won4", false)
func g_rich() -> void: rich_save(); await _shot("rich", false)


func g_modes() -> void:
	_new(1)
	var home: MainHome = await make_home("MODES")
	await _wait(14)
	root.get_viewport().get_texture().get_image().save_png("%s/%s_modes.png" % [out, OS.get_environment("SHOT")])
	home.queue_free(); await _wait(4)
	home = await make_home("ARCHIVE")
	await _wait(14)
	root.get_viewport().get_texture().get_image().save_png("%s/%s_archive.png" % [out, OS.get_environment("SHOT")])



## A finger takes the quest's reward on the bar, then chooses 1-1 and 1-2 on the road; every second frame.
func g_film() -> void:
	_new(1)
	var home: MainHome = await make_home("HOME")
	await _wait(16)
	var v: HomeStageView = home.home_view
	var road: Vector2 = v.road.get_global_rect().position
	var taps: Dictionary = {16: v.next_goal.get_global_rect().get_center(), 100: road + v.road.spot(0.0), 130: road + v.road.spot(1.0)}
	for i: int in range(160):
		if taps.has(i) or taps.has(i - 3):
			var e := InputEventScreenTouch.new()
			e.pressed = taps.has(i); e.position = root.get_final_transform() * (taps.get(i, taps.get(i - 3)) as Vector2)
			Input.parse_input_event(e)
		if i % 2 == 0: root.get_viewport().get_texture().get_image().save_png("%s/f_%03d.png" % [out, i / 2])
		await process_frame
