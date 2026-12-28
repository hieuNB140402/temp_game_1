extends SceneTree
## One touch, one page (PLAN Task 20.216), with real touches. On Home, its four screens and the pages over it: a double tap ends where a single tap ends, and a finger
## holding one button while another taps a second button opens one page, not two. PART=HOME|HERO|SHOP|MODES|ARCHIVE|PAGES|RULES runs one part. Run with --fixed-fps 60.

var fails: int = 0
var home: MainHome
var sm: Node


func chk(what: String, ok: bool) -> void:
	if not ok: fails += 1
	print(("ok   " if ok else "FAIL ") + what)


func wait(sec: float) -> void:
	for i: int in range(ceili(sec * 60.0)): await process_frame


func touch(i: int, at: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i; e.pressed = down; e.position = root.get_final_transform() * at
	Input.parse_input_event(e); Input.flush_buffered_events()


func tap(at: Vector2, times: int = 1) -> void:
	for n: int in range(times):
		touch(0, at, true); await wait(0.04); touch(0, at, false); await wait(0.07)


func _initialize() -> void:
	await process_frame
	sm = root.get_node("SaveManager")
	sm.set("save_path", "user://test_one_tap_%s.dat" % OS.get_environment("PART"))
	var part: String = OS.get_environment("PART")
	for p: String in ["HOME", "HERO", "SHOP", "MODES", "ARCHIVE"]:
		if part in ["", p]: await _screen(p)
	if part in ["", "PAGES"]: await _pages()
	if part in ["", "RULES"]: await _rules()
	print("test_one_tap: %s (%d failures)" % ["PASSED" if fails == 0 else "FAILED", fails])
	quit(0 if fails == 0 else 1)


## Home from a rich save, always the same.
func fresh(tab: String) -> void:
	if home != null:
		home.queue_free(); await wait(0.05)
	sm.call("reset_save")
	var d: Dictionary = sm.get("data")
	d["tutorial"] = {"step": "DONE", "seen": TutorialFlow.LOOKS.duplicate()}
	d["currencies"]["gold"] = 90000; d["currencies"]["gems"] = 9000; d["currencies"]["hellEmber"] = 500
	d["progression"]["unlockedStages"] = d["progression"].get("unlockedStages", [])
	home = (load("res://scenes/home/MainHome.tscn") as PackedScene).instantiate() as MainHome
	root.add_child(home); current_scene = home
	if tab != "HOME": home.switch_tab(tab)
	await wait(0.6)


## What stands on the screen: the tab, its inner page, every page over it.
func shown() -> String:
	var out: Array[String] = [home._active_tab, "settings" if home.settings_modal.visible else "", str((home.shop_tab_host.get_child(0) as ShopLootboxTab).page)]
	for p: Node in home.popup_host.get_children():
		if not p.is_queued_for_deletion() and (p as CanvasItem).visible: out.append(str((p.get_script() as Script).resource_path.get_file() if p.get_script() != null else p.name))
	for n: Node in home.hero_tab_host.find_children("*", "Control", true, false):
		if (n is HeroPicker or n is BagDrawer) and (n as Control).is_visible_in_tree() and not n.is_queued_for_deletion(): out.append("picker" if n is HeroPicker else "drawer")
	return " > ".join(out.filter(func(s: String) -> bool: return not s.is_empty()))


## Buttons a finger can reach now: visible, enabled, on the screen, not covered by a page over Home.
func buttons(from: Node) -> Array[BaseButton]:
	var out: Array[BaseButton] = []
	for n: Node in from.find_children("*", "BaseButton", true, false):
		var b: BaseButton = n as BaseButton
		if b.is_visible_in_tree() and not b.disabled and root.get_visible_rect().has_point(b.get_global_rect().get_center()) and b.size.x > 20.0: out.append(b)
	return out


func _screen(tab: String) -> void:
	await fresh(tab)
	var many: int = buttons(home).size()
	var before: String = shown()
	var openers: Array[int] = []
	var bad: Array[String] = []
	for i: int in range(many):
		var ends: Array[String] = []
		var who: String = ""
		for times: int in [1, 2]:
			if shown() != before or times == 1: await fresh(tab)
			var all: Array[BaseButton] = buttons(home)
			if i >= all.size(): break
			who = str(all[i].name)
			var at: Vector2 = all[i].get_global_rect().get_center()
			if who.contains("PlayBtn"): break
			await tap(at, times); await wait(2.0 if who == "ChestAdBtn" else 0.5)   # the ad runs first, then the chest opens
			ends.append(shown())
		if ends.size() < 2: continue
		if ends[0] != before: openers.append(i)
		if ends[0] != ends[1]: bad.append("%s: %s | twice: %s" % [who, ends[0], ends[1]])
	for b: String in bad: print("     ", b)
	chk("%s: a double tap ends where one tap ends (%d buttons, %d open something)" % [tab, many, openers.size()], bad.is_empty() and openers.size() > 0)
	bad.clear()
	for k: int in range(openers.size()):
		await fresh(tab)
		var all: Array[BaseButton] = buttons(home)
		var a: Vector2 = all[openers[k]].get_global_rect().get_center()
		var b: Vector2 = all[openers[(k + 1) % openers.size()]].get_global_rect().get_center()
		var clean: Array[Color] = [all[openers[k]].modulate, all[openers[(k + 1) % openers.size()]].modulate]
		var both: Array[BaseButton] = [all[openers[k]], all[openers[(k + 1) % openers.size()]]]
		if a == b: continue
		await fresh_tap_two(a, b)
		var end: String = shown()
		await fresh(tab); await tap(a); await wait(0.5)
		if end != shown(): bad.append("hold %d, tap the next: %s | alone: %s" % [openers[k], end, shown()])
	for b: String in bad: print("     ", b)
	chk("%s: holding one button and tapping another opens the held one only" % tab, bad.is_empty())


func fresh_tap_two(a: Vector2, b: Vector2) -> void:
	touch(0, a, true); await wait(0.1)
	touch(1, b, true); await wait(0.05); touch(1, b, false); await wait(0.1)
	touch(0, a, false); await wait(0.5)


## The pages over Home: a double tap on any of their buttons.
func _pages() -> void:
	var ways: Dictionary = {
		"daily": func() -> void: home.home_view.daily_pressed.emit(), "quests": func() -> void: home.home_view.quests_pressed.emit(),
		"afk": func() -> void: home.home_view.afk_pressed.emit(), "skills": func() -> void: home.home_view.skills_pressed.emit(),
		"settings": func() -> void: HomeModals.open(home.settings_modal), "boost": func() -> void: home._open_boost("gold"),
		"trial": func() -> void: home.home_view.trial.pressed.emit()}
	for key: String in ways:
		var bad: Array[String] = []
		var many: int = 1
		var i: int = 0
		while i < many:
			var ends: Array[String] = []
			var who: String = ""
			for times: int in [1, 2]:
				await fresh("HOME"); (ways[key] as Callable).call(); await wait(0.6)
				var all: Array[BaseButton] = buttons(home.settings_modal if key == "settings" else home.popup_host)
				many = all.size()
				if i >= many: break
				who = str(all[i].name)
				if who == "TutorialBtn": break
				await tap(all[i].get_global_rect().get_center(), times); await wait(0.5)
				ends.append(shown())
			if ends.size() == 2 and ends[0] != ends[1]: bad.append("%s: %s | twice: %s" % [who, ends[0], ends[1]])
			i += 1
		for b: String in bad: print("     ", b)
		chk("page %s: a double tap ends where one tap ends (%d buttons)" % [key, many], bad.is_empty() and many > 0)


## The rules by themselves, on bare buttons.
func _rules() -> void:
	await fresh("HOME"); home.hide(); await wait(0.5)
	var hits: Array[String] = []
	var mk: Callable = func(n: String, x: float, group: String) -> Button:
		var b := Button.new()
		b.name = n; b.position = Vector2(x, 300.0); b.size = Vector2(200.0, 200.0)
		if not group.is_empty(): b.add_to_group(group)
		b.pressed.connect(func() -> void: hits.append(n))
		root.add_child(b)
		return b
	var a: Button = mk.call("A", 50.0, ""); var b: Button = mk.call("B", 350.0, "")
	var guard: Button = mk.call("PARRY", 650.0, "no_press_fx")
	await wait(0.1)
	var pa := Vector2(150.0, 400.0); var pb := Vector2(450.0, 400.0); var pg := Vector2(750.0, 400.0)
	await tap(pa); await tap(pb); await tap(pa, 3)
	chk("quick taps all count while no page changes", hits == (["A", "B", "A", "A", "A"] as Array[String])); hits.clear()
	await fresh_tap_two(pa, pb)
	chk("a second finger presses nothing while the first holds a button", hits == (["A"] as Array[String]) and is_equal_approx(a.scale.x, 1.0) and is_equal_approx(b.scale.x, 1.0)); hits.clear()
	await fresh_tap_two(pa, pg)
	chk("... but PARRY and DODGE always answer", hits == (["PARRY", "A"] as Array[String])); hits.clear()
	await tap(pb)
	chk("... and the next tap is free again", hits == (["B"] as Array[String])); hits.clear()
	touch(0, Vector2(900.0, 1500.0), true); await wait(0.1); touch(1, pb, true); await wait(0.05); touch(1, pb, false); await wait(0.05); touch(0, Vector2(900.0, 1500.0), false); await wait(0.1)
	chk("a thumb resting beside the buttons blocks nothing", hits == (["B"] as Array[String])); hits.clear()
	UiTap.turn(); await tap(pa); await tap(pg)
	chk("just after a page changed a tap does nothing, a parry does", hits == (["PARRY"] as Array[String])); hits.clear()
	await wait(0.35); await tap(pa)
	chk("... and a moment later it does", hits == (["A"] as Array[String])); hits.clear()
	touch(0, pa, true); await wait(0.1); UiTap.turn(); await wait(0.5); touch(0, pa, false); await wait(0.3)
	chk("a finger from before the change presses nothing as it lifts", hits.is_empty() and is_equal_approx(a.scale.x, 1.0) and not a.button_pressed)
	touch(0, pa, true); await wait(0.1); UiTap.forget(); touch(1, pb, true); await wait(0.05); touch(1, pb, false); await wait(0.05)
	chk("a touch the phone never ended does not lock the screen", hits == (["B"] as Array[String]))
	for x: Button in [a, b, guard]: x.queue_free()
