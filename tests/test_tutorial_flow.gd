extends SceneTree
## The whole tutorial by finger, from the splash of a new player to the first stage: language, cutscenes (taps, SKIP and its question), the way to the fight and back, the sword,
## SKILLS, PLAY, the gate, 1-1. Closing the game at every part, skipping all of it, a replay, an old save, the first look at four screens. The fight itself: test_tutorial.gd.
##   godot --headless --fixed-fps 60 --path . -s tests/test_tutorial_flow.gd        (prints FLOWTEST pass=N fail=M)

var checks: int = 0
var fails: int = 0
var sm: Node
var em: Node


func _initialize() -> void: _go.call_deferred()
func ok(good: bool, what: String) -> void:
	checks += 1
	if not good: fails += 1; print("FAIL ", what)


func _until(what: Callable, frames: int = 2400) -> bool:
	for i: int in range(frames):
		if bool(what.call()): return true
		await process_frame
	return false


func _tap(at: Vector2) -> void:
	for down: bool in [true, false]:
		var e := InputEventScreenTouch.new()
		e.index = 0; e.pressed = down; e.position = root.get_final_transform() * at
		Input.parse_input_event(e)
		for i: int in range(3): await process_frame


func _mid(c: Control) -> Vector2: return c.get_global_rect().get_center()
func _step() -> String: return str((sm.get("data") as Dictionary)["tutorial"]["step"])
func _at(scene: String) -> bool: return current_scene != null and str(current_scene.name) == scene
func _story() -> Story: return current_scene as Story


func _new_player() -> void:
	sm.set("save_path", "user://tutorial_flow.dat")
	sm.call("reset_save"); TutorialFlow.again = ""


## The game is opened: from the splash.
func _start() -> void:
	await _until(func() -> bool: return not bool(root.get_node("UiRouter").get("_busy")))
	sm.call("load_game")
	change_scene_to_file("res://scenes/boot/Splash.tscn")
	await process_frame
	await process_frame


func _go() -> void:
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager")
	var part: String = OS.get_environment("PART")
	if part in ["", "ALL", "WAY"]: await _way()
	if part in ["", "ALL", "SKIP"]: await _skips()
	if part in ["", "ALL", "MORE"]: await _more()
	print("FLOWTEST pass=%d fail=%d" % [checks - fails, fails])
	quit(1 if fails > 0 else 0)


func _way() -> void:
	_new_player()
	await _start()
	ok(await _until(func() -> bool: return _at("Story") and _story().board != null), "a new player: the language first")
	for i: int in range(20): await process_frame
	ok(_story().board.buttons.size() == Loc.LANGS.size(), "a button for every language")
	ok(Loc.is_en() and _story().board.buttons.all(func(b: SlateButton) -> bool: return str(b.get_meta(&"btn_role")) != "primary"), "in English, no button lit")
	ok(_story().board.buttons[0].label.text == "English" and _story().board.buttons[-1].label.text == "Tiếng Việt", "English first, Vietnamese last")
	await _tap(_mid(_story().board.buttons[Loc.LANGS.find("vi")]))
	ok(await _until(func() -> bool: return _story().scene != null and _story().scene.beat >= 0), "then the night")
	ok(Loc.is_vi() and str(sm.get("data")["settings"]["language"]) == "vi", "in Vietnamese")
	ok(_step() == "NIGHT", "the step is saved")
	Loc.set_language("en")
	# the phone's Back asks the same (the whole tree is locked while it goes round), two in a row ask once
	for i: int in range(2): root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	for i: int in range(20): await process_frame
	ok(_story().board != null and _story().board.is_inside_tree() and _story().find_children("*", "StoryBoard", true, false).size() == 1, "Back asks, on the screen, once")
	if _story().board != null and _story().board.is_inside_tree(): await _tap(_mid(_story().board.buttons[0]))
	for i: int in range(5): await process_frame
	ok(_story().board == null and _story().scene != null and _story().scene.is_processing(), "... and KEEP WATCHING goes on")
	# SKIP asks, and the scene waits
	for i: int in range(40): await process_frame
	var c: Cutscene = _story().scene
	await _tap(_mid(c.skip_btn))
	ok(_story().board != null and _story().board.buttons.size() == 3, "SKIP asks")
	var t: float = c._t
	for i: int in range(20): await process_frame
	ok(is_equal_approx(t, c._t), "the scene stands still under the question")
	await _tap(_mid(_story().board.buttons[0]))
	for i: int in range(24): await process_frame   # 0.3 s after the board is gone the scene takes taps again (UiTap)
	ok(_story().board == null and c._t > t, "KEEP WATCHING goes on")
	# taps lead through it
	var beats: int = c._beats.size()
	for i: int in range(beats):
		ok(c.beat == i, "beat %d (%d)" % [i, c.beat])
		await _tap(Vector2(540.0, 900.0))
		for k: int in range(24): await process_frame
	ok(await _until(func() -> bool: return _at("BattleScene")), "after the night, the fight")
	ok(_step() == "FIGHT" and str(em.get("mode")) == "TUTORIAL", "the teaching fight")
	# closed in the middle of the fight: it begins again there
	await _start()
	ok(await _until(func() -> bool: return _at("BattleScene")), "closed in the fight: back in the fight")
	var gold: int = int(sm.call("get_currency", "gold"))
	var coach: TutorialCoach = current_scene.find_child("TutorialCoach", true, false) as TutorialCoach
	ok(coach != null, "with its coach")
	coach._leave(false)
	ok(await _until(func() -> bool: return _at("Story") and _story().scene != null and _story().scene.beat >= 0), "won: the legion")
	_story().scene.end(true)
	ok(await _until(func() -> bool: return _at("MainHome")), "then Home")
	ok(_step() == "GEAR", "with the sword to wear")
	ok(int(sm.call("get_currency", "gold")) == gold, "no Gold for it")
	ok((sm.get("data")["inventory"] as Array).size() == 1 and str(sm.get("data")["inventory"][0]["templateId"]) == "eq_sword_r", "one rank R sword")
	await _home()
	ok(await _until(func() -> bool: return _at("Story") and _story().scene != null), "PLAY: the gate")
	ok(_step() == "GATE", "saved at the gate")
	_story().scene.end(false)
	ok(await _until(func() -> bool: return _at("BattleScene")), "behind it, a fight")
	ok(_step() == "DONE" and str(em.get("mode")) == "STAGE" and int(em.get("chapter")) == 1 and int(em.get("stage")) == 1, "stage 1-1, the tutorial is over")


func _guide() -> HomeGuide: return current_scene.get_node_or_null("HomeGuide") as HomeGuide


## Waits until the guide points at `at`, looks whether anything else answers, and presses it.
func _press(at: Callable, what: String) -> void:
	var there: bool = await _until(func() -> bool:
		var c: Control = at.call() as Control
		return c != null and _guide() != null and _guide().veil.holes.size() == 1 and _guide().veil.holes[0].is_equal_approx(c.get_global_rect()), 300)
	ok(there, "points at " + what)
	if not there: return
	for i: int in range(30): await process_frame
	var c: Control = at.call() as Control
	ok(Rect2(Vector2.ZERO, root.get_visible_rect().size).encloses(c.get_global_rect()), what + " is on the screen")
	ok(not _guide().line.get_global_rect().intersects(c.get_global_rect()) and not _guide().skip_btn.get_global_rect().intersects(c.get_global_rect()), what + ": words and SKIP clear of it")
	ok(Rect2(Vector2.ZERO, root.get_visible_rect().size).encloses(_guide().line.get_global_rect()), what + ": words on the screen")
	await _tap(_mid(c))


func _home() -> void:
	var h: MainHome = current_scene as MainHome
	for i: int in range(30): await process_frame
	await _tap(_mid(h.home_view._play))      # not yet
	for i: int in range(20): await process_frame
	ok(_at("MainHome") and h._active_tab == "HOME", "PLAY does not answer before its turn")
	await _press(func() -> Control: return h.home_view.tabs["HERO"] as Control, "HERO")
	await _press(func() -> Control: return _guide()._cell(str(TutorialFlow.book()["sword"])), "the sword")
	await _press(func() -> Control:
		var d: ItemDialog = _guide()._popup(ItemDialog) as ItemDialog
		return d.equip_btn if d != null else null, "EQUIP")
	ok(await _until(func() -> bool: return _step() == "SKILLS", 120), "worn: on to the skills")
	await _press(func() -> Control: return _guide()._tab()._stage.skills_btn, "SKILLS")
	await _press(func() -> Control:
		var d: Control = _guide()._popup(SkillTreePopup)
		return d.find_child("BackBtn", true, false) as Control if d != null else null, "BACK of the skills")
	ok(await _until(func() -> bool: return _step() == "PLAY", 120), "seen: on to PLAY")
	await _press(func() -> Control: return _guide()._tab().find_child("BackBtn", true, false) as Control, "BACK of HERO")
	await _press(func() -> Control: return h.home_view._play, "PLAY")


func _skips() -> void:
	# everything passed over at the first scene
	_new_player(); TutorialFlow.to("NIGHT")
	await _start()
	ok(await _until(func() -> bool: return _at("Story") and _story().scene != null and _story().scene.beat >= 0), "the night")
	for i: int in range(40): await process_frame
	await _tap(_mid(_story().scene.skip_btn))
	for i: int in range(24): await process_frame   # the board has just opened
	await _tap(_mid(_story().board.buttons[2]))
	ok(await _until(func() -> bool: return _at("MainHome")), "SKIP THE TUTORIAL: Home")
	ok(_step() == "DONE" and (sm.get("data")["inventory"] as Array).size() == 1, "over, with the sword")
	# out of the fight
	_new_player(); TutorialFlow.to("FIGHT")
	await _start()
	ok(await _until(func() -> bool: return _at("BattleScene")), "the fight")
	(current_scene.find_child("TutorialCoach", true, false) as TutorialCoach)._leave(true)
	ok(await _until(func() -> bool: return _at("MainHome")), "SKIP in the fight: Home")
	ok(_step() == "DONE" and (sm.get("data")["inventory"] as Array).size() == 1, "over, with the sword")
	# on Home
	_new_player(); TutorialFlow.give(); TutorialFlow.to("GEAR")
	await _start()
	ok(await _until(func() -> bool: return _at("MainHome") and _guide() != null and _guide().skip_btn.visible), "closed at the sword: Home, still at it")
	for i: int in range(30): await process_frame
	await _tap(_mid(_guide().skip_btn))
	ok(_step() == "DONE" and (sm.get("data")["inventory"] as Array).size() == 1, "SKIP on Home, no second sword")
	for at: String in ["LEGION", "GATE"]:
		_new_player(); TutorialFlow.to(at)
		await _start()
		ok(await _until(func() -> bool: return _at("Story") and _story().scene != null and _story().scene.beat >= 0), "closed at %s: again there" % at)


func _more() -> void:
	# an old save knows nothing of a tutorial
	_new_player()
	(sm.get("data") as Dictionary).erase("tutorial"); sm.call("save_game")
	await _start()
	ok(await _until(func() -> bool: return _at("MainHome")), "an old save: Home")
	ok(_step() == "DONE" and _guide() == null, "nobody teaches him")
	var h: MainHome = current_scene as MainHome
	ok(h.settings_modal.find_child("TutorialBtn", true, false) != null, "the settings offer it")
	HomeModals.open(h.settings_modal)
	for i: int in range(40): await process_frame
	await _tap(_mid(h.settings_modal.find_child("TutorialBtn", true, false) as Control))
	ok(await _until(func() -> bool: return _at("Story") and _story().scene != null), "a replay begins with the night")
	_story().scene.end(true)
	ok(await _until(func() -> bool: return _at("BattleScene")), "the fight")
	(current_scene.find_child("TutorialCoach", true, false) as TutorialCoach)._leave(false)
	ok(await _until(func() -> bool: return _at("Story") and _story().scene != null and _story()._scene_id() == "legion"), "the legion")
	_story().scene.end(true)
	ok(await _until(func() -> bool: return _at("Story") and _story().scene != null and _story()._scene_id() == "gate"), "the gate")
	_story().scene.end(true)
	ok(await _until(func() -> bool: return _at("MainHome")), "and Home")
	ok(_step() == "DONE" and (sm.get("data")["inventory"] as Array).is_empty() and TutorialFlow.again.is_empty(), "nothing given twice")
	# the first look at four screens
	_new_player(); TutorialFlow.to("DONE")
	await _start()
	ok(await _until(func() -> bool: return _at("MainHome") and _guide() != null), "after the tutorial the guide still waits")
	h = current_scene as MainHome
	for tab: String in ["SHOP", "ARCHIVE"]:
		h.switch_tab(tab)
		await _said(tab)
		h.switch_tab("HOME"); h.switch_tab(tab)
		for i: int in range(20): await process_frame
		ok(_guide() == null or not _guide().veil.visible, tab + ": only once")
	h.switch_tab("HOME"); h._open_quests("TODAY")
	await _said("QUESTS")
	(h._popups["quests"] as Control).visible = false
	h.switch_tab("HERO"); (h.hero_tab_host.get_child(0) as HeroGearTab)._open_upgrade("")
	await _said("UPGRADE")
	for i: int in range(5): await process_frame
	ok(_guide() == null, "then the guide is gone")


func _said(what: String) -> void:
	ok(await _until(func() -> bool: return _guide() != null and _guide().veil.visible and _guide()._look == what, 120), what + ": one line")
	for i: int in range(20): await process_frame
	await _tap(Vector2(540.0, 1500.0))
	for i: int in range(4): await process_frame
	ok(_guide() == null or not _guide().veil.visible, what + ": a tap puts it away")
