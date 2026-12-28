extends SceneTree
## The press state (UiPress, PLAN Task 20.219) with real touches: on Home, its four screens and the settings every button goes dark while a finger holds it, keeps its size, and has
## its own colour back after a lifted, a swiped away, a cancelled and a hidden press; a locked button, a second finger and a lost screen leave none dark. Run with --fixed-fps 60.

const OFF: float = 0.4   # the layer is gone by then
var fails: int = 0
var home: MainHome


func chk(what: String, ok: bool) -> void:
	if not ok: fails += 1
	print(("ok   " if ok else "FAIL ") + what)


func wait(sec: float) -> void:
	for i: int in range(ceili(sec * 60.0)): await process_frame


func touch(at: Vector2, down: bool, i: int = 0, cancel: bool = false) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i; e.pressed = down; e.canceled = cancel; e.position = root.get_final_transform() * at
	Input.parse_input_event(e); Input.flush_buffered_events()


func drag(from: Vector2, to: Vector2) -> void:
	for n: int in range(1, 11):
		var e := InputEventScreenDrag.new()
		e.index = 0; e.position = root.get_final_transform() * from.lerp(to, n / 10.0); e.relative = root.get_final_transform().basis_xform((to - from) / 10.0)
		Input.parse_input_event(e); Input.flush_buffered_events()
		await process_frame


func rgb(c: CanvasItem) -> Vector3: return Vector3(c.modulate.r, c.modulate.g, c.modulate.b)
func view(b: Control) -> CanvasItem: return b.get_meta(&"press_face", b) as CanvasItem
func mid(b: Control) -> Vector2: return b.get_global_rect().get_center()


func reach(from: Node) -> Array[BaseButton]:
	var out: Array[BaseButton] = []
	for n: Node in from.find_children("*", "BaseButton", true, false):
		var b: BaseButton = n as BaseButton
		if b.is_visible_in_tree() and not b.disabled and not b.is_in_group("no_press_fx") and root.get_visible_rect().has_point(mid(b)) and b.size.x > 20.0: out.append(b)
	return out


## Held by a real touch, then cancelled, so that nothing opens. A button covered by another is skipped (its touch belongs to the other).
func each(from: Node, where: String) -> void:
	var n: int = 0
	var bad: Array[String] = []
	for b: BaseButton in reach(from):
		var was: Vector3 = rgb(view(b))
		touch(mid(b), true); await process_frame; await process_frame
		if b.button_pressed or b.get_draw_mode() == BaseButton.DRAW_PRESSED:
			n += 1
			if UiPress.of(b) < 1.0 or b.scale != Vector2.ONE: bad.append("%s not dark or not still" % b.name)
			if not b.has_meta(&"press_paint") and not rgb(view(b)).is_equal_approx(was * (1.0 - UiPress.DARK)): bad.append("%s has another colour" % b.name)
		touch(mid(b), false, 0, true); await wait(OFF)
		if UiPress.of(b) > 0.0 or rgb(view(b)).distance_to(was) > 0.02: bad.append("%s stays dark" % b.name)
	chk("%s: %d buttons go dark under a finger and come back %s" % [where, n, ", ".join(bad)], n > 0 and bad.is_empty())


func _initialize() -> void:
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.set("save_path", "user://test_press_shade.dat"); sm.call("reset_save")
	var d: Dictionary = sm.get("data")
	d["tutorial"] = {"step": "DONE", "seen": TutorialFlow.LOOKS.duplicate()}
	d["currencies"]["gold"] = 90000; d["currencies"]["gems"] = 9000
	home = (load("res://scenes/home/MainHome.tscn") as PackedScene).instantiate() as MainHome
	root.add_child(home); current_scene = home
	await wait(0.6)
	for tab: String in ["HOME", "HERO", "SHOP", "MODES", "ARCHIVE"]:
		home.switch_tab(tab); await wait(0.6)
		await each(home, tab)
	await _swipe()
	home.switch_tab("HOME"); await wait(0.6)
	HomeModals.open(home.settings_modal); await wait(0.6)
	await each(home.settings_modal, "SETTINGS")
	home.settings_modal.hide(); await wait(0.6)
	await _alone()
	print("test_press_shade: %s (%d failures)" % ["PASSED" if fails == 0 else "FAILED", fails])
	quit(0 if fails == 0 else 1)


func _swipe() -> void:
	var tile: BaseButton = reach(home).filter(func(b: BaseButton) -> bool: return b is ModeTile)[0]
	var at: Vector2 = mid(tile)
	touch(at, true); await wait(0.1)
	chk("a poster in a list is dark at first", UiPress.of(tile) == 1.0)
	await drag(at, at - Vector2(0.0, 260.0)); await wait(OFF)
	chk("a swipe takes the layer away while the finger is still down", UiPress.of(tile) == 0.0 and rgb(tile) == Vector3.ONE)
	touch(at - Vector2(0.0, 260.0), false); await wait(OFF)
	chk("and it stays away", UiPress.of(tile) == 0.0)


## One button of its own over everything, for the cases that need one.
func _alone() -> void:
	var layer := CanvasLayer.new(); layer.layer = 100; root.add_child(layer)
	var a := Button.new(); var b := Button.new()
	for x: Button in [a, b]:
		x.size = Vector2(300.0, 200.0); layer.add_child(x)
	a.position = Vector2(100.0, 600.0); b.position = Vector2(600.0, 600.0)
	await wait(0.1)
	touch(mid(a), true); touch(mid(a), false); await process_frame
	chk("the shortest tap is seen", UiPress.of(a) > 0.9)
	await wait(OFF); chk("and passes", UiPress.of(a) == 0.0 and a.modulate == Color.WHITE)
	touch(mid(a), true); await wait(0.1); a.hide(); await wait(OFF)
	chk("hidden while held: not dark when it comes back", UiPress.of(a) == 0.0 and a.modulate == Color.WHITE)
	a.show(); await wait(0.1); chk("... shown again under the same finger: still not", UiPress.of(a) == 0.0)
	touch(mid(a), false); await wait(OFF)
	a.disabled = true; touch(mid(a), true); await wait(0.1)
	chk("a locked button shows none", UiPress.of(a) == 0.0 and a.modulate == Color.WHITE)
	touch(mid(a), false); a.disabled = false; await wait(OFF)
	touch(mid(a), true); await wait(0.1); touch(mid(b), true, 1); await wait(0.1)
	chk("a second finger, which is refused, shows none", UiPress.of(a) == 1.0 and UiPress.of(b) == 0.0)
	touch(mid(b), false, 1); touch(mid(a), false); await wait(OFF)
	touch(mid(a), true); await wait(0.1); a.modulate = Color(1.0, 0.5, 0.5); await wait(0.1); touch(mid(a), false); await wait(OFF)
	chk("a colour given meanwhile is kept", a.modulate.is_equal_approx(Color(1.0, 0.5, 0.5)))
	a.modulate = Color(1.0, 1.0, 1.0, 0.2)
	touch(mid(a), true); a.create_tween().tween_property(a, "modulate:a", 1.0, 0.2); await wait(0.1); touch(mid(a), false); await wait(OFF)
	chk("a fade that runs meanwhile ends as it should", a.modulate.is_equal_approx(Color.WHITE))
	touch(mid(a), true); await wait(0.1); UiTap.forget(); await wait(OFF)
	chk("the game loses the screen: not left dark", UiPress.of(a) == 0.0 and a.modulate == Color.WHITE)
	touch(mid(a), false); await wait(0.1)
	touch(mid(a), true); await wait(0.1); a.queue_free(); await wait(OFF)
	chk("a button freed while held leaves nothing behind", UiPress._live.is_empty())
	touch(Vector2(250.0, 700.0), false)
	layer.queue_free()
