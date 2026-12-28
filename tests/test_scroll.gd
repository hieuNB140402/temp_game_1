extends "res://tools/rig/buttons_screens_base.gd"
## Every list follows a finger wherever it lands (UiRouter lets the press through the cards and buttons inside a ScrollContainer, and sets the slop). Finger test: real touch events (press, 12 drags of 20 px, release) from a grid of start points. Prints, for each scroll area, the share
## of swipes that moved it, how far it lagged the finger, how long it glided, and how many buttons the swipes pressed by mistake.
##   godot --headless --fixed-fps 60 --path . -s tests/test_scroll.gd   (exit 1 on a swipe that does nothing, a misclick or a lost tap); `-- x [bag skills merge story relic shop modes archive sheets]

const STEP: float = 20.0
const N: int = 12
var bad: int = 0
var pressed_n: int = 0
var areas: int = 0


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	only = args.slice(1)
	await _wait(2)
	sm = root.get_node("SaveManager"); im = root.get_node("InventoryManager"); dm = root.get_node("DataManager")
	em = root.get_node("ExpeditionManager"); bus = root.get_node("EventBus"); mon = root.get_node("MonetizationManager")
	sm.save_path = "user://test_scroll_tmp.dat"
	for g: String in _groups():
		if not only.is_empty() and not only.has(g): continue
		await call("g_" + g)
		await _clean()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	if areas < 5 and only.is_empty(): bad += 1; print("FAIL only %d scroll areas were swiped" % areas)
	print("SCROLLTEST areas=%d fail=%d" % [areas, bad])
	quit(1 if bad > 0 else 0)


func _tag() -> String: return "scroll"
func _groups() -> Array[String]: return ["bag", "skills", "merge", "story", "shop", "modes", "archive", "sheets"]


func _touch(p: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = 0; e.position = root.get_final_transform() * p; e.pressed = down
	Input.parse_input_event(e)


func _drag(p: Vector2, rel: Vector2) -> void:
	var e := InputEventScreenDrag.new()
	e.index = 0; e.position = root.get_final_transform() * p; e.relative = root.get_final_transform().basis_xform(rel); e.velocity = e.relative * 60.0
	Input.parse_input_event(e)


func probe(what: String) -> void:
	await _wait(20)   # a page that just opened takes no touch for 0.3 s (UiTap)
	Input.emulate_touch_from_mouse = true   # headless: makes the engine think there is a touch screen, as on the phone
	for b: Node in root.find_children("*", "BaseButton", true, false):
		if not b.has_meta(&"probe"):
			b.set_meta(&"probe", true)
			(b as BaseButton).pressed.connect(func() -> void: pressed_n += 1)
	var found: Array[int] = []
	for n0: Node in root.find_children("*", "ScrollContainer", true, false): found.append(n0.get_instance_id())
	for id: int in found:
		if not is_instance_id_valid(id): continue
		var s: ScrollContainer = instance_from_id(id) as ScrollContainer
		if not s.is_visible_in_tree(): continue
		var bar: VScrollBar = s.get_v_scroll_bar()
		var room: float = bar.max_value - bar.page
		var r: Rect2 = s.get_global_rect()
		if room < 8.0:
			print("SCROLL %-10s %-22s fits, nothing to scroll" % [what, s.name]); continue
		var ok: int = 0; var n: int = 0; var gap: float = 0.0; var glide: float = 0.0; var dead: Array[String] = []
		pressed_n = 0
		for gy: int in range(6):
			for gx: int in range(5):
				var p := Vector2(r.position.x + (r.size.x - 40.0) * (gx + 0.5) / 5.0, r.position.y + r.size.y * (gy + 0.5) / 6.0)
				var up: bool = gy >= 3   # the lower half swipes up from the top, the upper half down from the end
				var tc: Control = _top(root, p)
				if tc == null or not (tc == s or s.is_ancestor_of(tc)): continue   # another sheet lies over it here
				s.scroll_vertical = 0 if up else int(room)
				await _wait(2)
				if not is_instance_valid(s): return
				var from: float = s.scroll_vertical
				var dir: float = -1.0 if up else 1.0
				_touch(p, true)
				await _wait(1)
				var q: Vector2 = p
				for i: int in range(N):
					q.y += STEP * dir
					_drag(q, Vector2(0.0, STEP * dir))
					await _wait(1)
				var moved: float = absf(s.scroll_vertical - from)
				var want: float = minf(STEP * N, room)
				_touch(q, false)
				await _wait(1)
				var at: float = s.scroll_vertical
				await _wait(40)
				glide += absf(s.scroll_vertical - at)
				n += 1
				if moved > want * 0.5: ok += 1; gap = maxf(gap, want - moved)
				else:
					bad += 1
					var c: Control = _top(root, p)
					var w: String = "%s(%s)" % [c.name if c != null else "?", c.get_class() if c != null else ""]
					if not dead.has(w): dead.append(w)
		if n == 0: continue
		areas += 1; bad += pressed_n
		print("SCROLL %-10s %-22s %d/%d swipes scroll | room %d | worst lag %d px | mean glide %d px | misclicks %d | dead on: %s" % [what, s.name, ok, n, room, gap, glide / n, pressed_n, ", ".join(dead.slice(0, 6))])
		await _feel(what, s, room)
		if not is_instance_valid(s): return


## The glide after a quick flick of `frames` frames, with `still` frames without an event before the finger lifts; then a tap with a 6 px tremble on each button in view.
func _feel(what: String, s: ScrollContainer, room: float) -> void:
	if room < 300.0: return
	var r: Rect2 = s.get_global_rect()
	for t: Array in [["flick", 4, 40.0, 0], ["flick, late lift", 4, 40.0, 1], ["slow", 12, 6.0, 0]]:
		s.scroll_vertical = 0; await _wait(2)
		var q := Vector2(r.get_center().x, r.position.y + r.size.y * 0.8)
		_touch(q, true); await _wait(1)
		for i: int in range(int(t[1])):
			for k: int in 2: q.y -= float(t[2]) * 0.5; _drag(q, Vector2(0.0, -float(t[2]) * 0.5))   # a 120 Hz screen: two events a frame
			await _wait(1)
		await _wait(int(t[3]))
		var at: float = s.scroll_vertical
		_touch(q, false)
		var steps: Array[int] = []
		for i: int in range(60):
			var a: int = s.scroll_vertical; await _wait(1); steps.append(s.scroll_vertical - a)
		print("FEEL   %-10s %-18s moved %d, glided %d: %s" % [what, t[0], at, s.scroll_vertical - at, str(steps.slice(0, 40))])
	s.scroll_vertical = 0; await _wait(3)
	var taps: int = 0
	var hit: int = 0
	for b: Node in s.find_children("*", "BaseButton", true, false):
		var c: Vector2 = (b as Control).get_global_rect().get_center()
		if not (b as Control).is_visible_in_tree() or (b as BaseButton).disabled or not r.has_point(c) or _top(root, c) != b: continue
		var before: int = pressed_n
		taps += 1
		_touch(c, true); await _wait(2); _drag(c + Vector2(2, 6), Vector2(2, 6)); await _wait(2); _touch(c + Vector2(2, 6), false); await _wait(2)
		if pressed_n > before: hit += 1
		break   # one is enough: a tap may open something or rebuild the list
	bad += taps - hit
	print("FEEL   %-10s trembling tap: %d of %d pressed" % [what, hit, taps])


## The front-most control at `p` that takes the mouse.
func _top(n: Node, p: Vector2) -> Control:
	var kids: Array[Node] = n.get_children()
	kids.reverse()
	for k: Node in kids:
		if k is CanvasItem and not (k as CanvasItem).visible: continue
		var t: Control = _top(k, p)
		if t != null: return t
	var c: Control = n as Control
	return c if c != null and c.mouse_filter != Control.MOUSE_FILTER_IGNORE and c.get_global_rect().has_point(p) else null


func g_bag() -> void:
	rich_save()
	for i: int in 60: im.call("add_equipment_instance", "eq_katana_r", 1 + i % 9, false)
	hero_tab(await make_home("HERO")).open_bag(); await _wait(14); await probe("bag")


func g_skills() -> void:
	rich_save()
	var home: MainHome = await make_home()
	home.call("_open_skill_tree"); await _wait(24); await probe("skills")


func g_merge() -> void:
	rich_save()
	var home: MainHome = await make_home("HERO")
	for t: String in ["eq_sapphire_ring_sr", "eq_ruby_ring_r", "eq_scroll_r", "eq_cloak_sr", "eq_spear_sr", "eq_plate_s", "eq_pendant_s", "eq_soulstone_s"]:
		for i: int in 3: im.call("add_equipment_instance", t, 1, false)
	hero_tab(home).call("_open_merge"); await _wait(24); await probe("merge")


func g_story() -> void:
	rich_save()
	var home: MainHome = await make_home("HERO")
	if not hero_tab(home).has_method("_on_story_pressed"): return
	hero_tab(home).call("_on_story_pressed"); await _wait(24); await probe("story")


func g_shop() -> void:
	rich_save()
	var tab: ShopLootboxTab = (await make_home("SHOP")).shop_tab_host.get_child(0) as ShopLootboxTab
	(tab.get_child(0) as Control).offset_bottom = -900.0   # the pages fit a phone: a low window, so that they scroll
	for p: String in ["HEROES", "KEYS", "REWARDS"]:
		tab.open_page(p); await _wait(6); await probe("shop " + p.to_lower())


func g_modes() -> void:
	rich_save({"all_cleared": true}); await make_home("MODES"); await probe("modes")


func g_archive() -> void:
	rich_save({"all_cleared": true}); var home: MainHome = await make_home("ARCHIVE"); await probe("archive")
	for sec: String in ["CHRONICLE", "LEXICON"]:
		home._open_archive(sec); await _wait(16); await probe("archive " + sec.to_lower())
		(home.popup_host.get_child(home.popup_host.get_child_count() - 1) as GearSheet).close(); await _wait(2)


func g_sheets() -> void:
	for m: String in ["open_bounty", "open_bossrush", "open_trial", "open_cursed"]:
		rich_save({"all_cleared": true})
		var home: MainHome = await make_home("MODES")
		if m == "open_cursed": home.call("_open_cursed_picker")
		else: home.modes_view.call(m); await _wait(26)
		await probe(m.trim_prefix("open_")); await _clean()
