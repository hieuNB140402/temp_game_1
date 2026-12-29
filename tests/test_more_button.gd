extends SceneTree
## A button that lies on another button takes the touch alone (PLAN Task 20.236), with real touches: the three dots of every poster of the MODES open its rules and never
## the mode itself; the rest of the poster still opens the mode; a swipe that starts on the dots moves the page and presses nothing. Run with --fixed-fps 60.

var fails: int = 0
var home: MainHome
var modes: ModesTab
var hits: Dictionary = {}


func chk(what: String, ok: bool) -> void:
	if not ok: fails += 1
	print(("ok   " if ok else "FAIL ") + what)


func wait(sec: float) -> void:
	for i: int in range(ceili(sec * 60.0)): await process_frame


func touch(at: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.pressed = down; e.position = root.get_final_transform() * at
	Input.parse_input_event(e); Input.flush_buffered_events()


func tap(at: Vector2) -> void:
	touch(at, true); await wait(0.06); touch(at, false); await wait(0.5)


func swipe(at: Vector2, by: float) -> void:
	touch(at, true); await wait(0.05)
	for i: int in range(10):
		var e := InputEventScreenDrag.new()
		e.position = root.get_final_transform() * (at + Vector2(0.0, by * float(i + 1) / 10.0))
		e.relative = root.get_final_transform().basis_xform(Vector2(0.0, by / 10.0))
		Input.parse_input_event(e); Input.flush_buffered_events()
		await process_frame
	touch(at + Vector2(0.0, by), false); await wait(0.4)


func dialogs() -> Array[Node]:
	return home.find_children("*", "Control", true, false).filter(func(n: Node) -> bool: return n is ModeInfoDialog and not n.is_queued_for_deletion())


func more_of(tile: ModeTile) -> Button: return tile.find_child("MoreBtn", true, false) as Button


func _initialize() -> void:
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.set("save_path", "user://test_more_button.dat")
	Input.emulate_touch_from_mouse = true   # headless: the engine believes there is a touch screen, as on the phone, and lists follow a finger
	for open: bool in [false, true]: await _modes(sm, open)
	print("test_more_button: %s (%d failures)" % ["PASSED" if fails == 0 else "FAILED", fails])
	quit(0 if fails == 0 else 1)


func _modes(sm: Node, open: bool) -> void:
	if home != null:
		home.queue_free(); await wait(0.1)
	sm.call("reset_save")
	(sm.get("data") as Dictionary)["tutorial"] = {"step": "DONE", "seen": TutorialFlow.LOOKS.duplicate()}
	home = (load("res://scenes/home/MainHome.tscn") as PackedScene).instantiate() as MainHome
	root.add_child(home); current_scene = home
	home.switch_tab("MODES"); await wait(0.6)
	modes = home.find_children("*", "Control", true, false).filter(func(n: Node) -> bool: return n is ModesTab)[0] as ModesTab
	var page: ScrollContainer = modes.find_child("ModesScroll", true, false) as ScrollContainer
	var word: String = "open" if open else "shut"
	for mode: String in modes.tiles:
		var tile: ModeTile = modes.tiles[mode]
		for link: Dictionary in tile.pressed.get_connections():   # what the poster itself does is only counted: an open mode would leave Home
			if link["callable"] != root.get_node("UiRouter")._on_pressed.bind(tile) and open: tile.pressed.disconnect(link["callable"] as Callable)
		tile.pressed.connect(func() -> void: hits[mode] = int(hits.get(mode, 0)) + 1)
		if open: tile.set_shut("")
	for mode: String in modes.tiles:
		var tile: ModeTile = modes.tiles[mode]
		page.ensure_control_visible(tile); await wait(0.1)
		var b: Button = more_of(tile)
		for spot: Vector2 in [b.size - Vector2(42.0, 46.0), b.size - Vector2(80.0, 84.0), b.size * 0.5]:
			hits.clear()
			await tap(b.get_global_transform() * spot)
			chk("%s (%s): the dots at %s open the rules, once, and not the mode (%d, %d)" % [mode, word, spot, dialogs().size(), int(hits.get(mode, 0))], dialogs().size() == 1 and hits.is_empty())
			for d: Node in dialogs(): d.queue_free()
			await wait(0.5)
		hits.clear()
		await tap(tile.get_global_rect().get_center() - Vector2(100.0, 0.0))
		chk("%s (%s): the poster itself still answers" % [mode, word], int(hits.get(mode, 0)) == 1)
		for d: Node in dialogs(): d.queue_free()
		await wait(0.5)
	page.scroll_vertical = 0; await wait(0.1)
	hits.clear()
	var dots: Button = more_of(modes.tiles["TREASURE"] as ModeTile)
	if page.get_v_scroll_bar().max_value > page.size.y + 60.0:
		await swipe(dots.get_global_transform() * (dots.size - Vector2(42.0, 46.0)), -400.0)
		chk("a swipe that starts on the dots moves the page and presses nothing (%d)" % page.scroll_vertical, page.scroll_vertical > 40 and dialogs().is_empty() and hits.is_empty())
