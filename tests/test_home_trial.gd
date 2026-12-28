extends SceneTree
## The hero trial on Home (HeroTrialBtn, HeroTrialBoard), with real touches: when it shows, whom it offers, the ad seen, failed and offline, the time left and its
## end while Home is open, CHOOSE, UNLOCK. Run with --fixed-fps 60.

const ALL: Array[String] = ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]

var fails: int = 0
var home: MainHome
var sm: Node
var mon: Node


func chk(what: String, ok: bool) -> void:
	if not ok: fails += 1
	print(("ok   " if ok else "FAIL ") + what)


func wait(sec: float) -> void:
	for i: int in range(ceili(sec * 60.0)): await process_frame


func real(sec: float) -> void: await create_timer(sec, true, false, true).timeout


func tap(c: Control) -> void:
	var at: Vector2 = c.get_global_rect().get_center()
	for down: bool in [true, false]:
		var e := InputEventScreenTouch.new()
		e.index = 0; e.pressed = down; e.position = root.get_final_transform() * at
		Input.parse_input_event(e); Input.flush_buffered_events()
		await wait(0.05)
	await wait(0.5)


func fresh(won: int, owned: Array, gems: int = 0, more: Callable = Callable()) -> void:
	if home != null: home.queue_free(); await wait(0.05)
	sm.call("reset_save")
	var d: Dictionary = sm.get("data")
	d["tutorial"] = {"step": "DONE", "seen": TutorialFlow.LOOKS.duplicate()}
	d["currencies"]["gems"] = gems
	d["roster"]["unlockedHeroes"] = owned.duplicate(); d["roster"]["selectedHeroId"] = ALL[0]
	for i: int in range(won): d["progression"]["clearedStages"]["1:%d" % (i + 1)] = true
	if more.is_valid(): more.call()
	home = (load("res://scenes/home/MainHome.tscn") as PackedScene).instantiate() as MainHome
	root.add_child(home); current_scene = home
	await wait(0.6)


func btn() -> HeroTrialBtn: return home.home_view.trial
func board() -> HeroTrialBoard: return home.popup_host.get_node_or_null("HeroTrialBoard") as HeroTrialBoard
func chosen() -> String: return str(sm.get("data")["roster"]["selectedHeroId"])
func seen() -> String: return home.home_view.hero_preview.unit_id
func face() -> String: return (btn()._face.texture as Texture2D).resource_path.get_file().get_basename()


func _initialize() -> void:
	await process_frame
	sm = root.get_node("SaveManager"); mon = root.get_node("MonetizationManager")
	sm.set("save_path", "user://test_home_trial.dat")
	mon.set("mock_ad_delay_sec", 1.0)
	await _when()
	await _ad()
	await _no_ad()
	await _ends()
	await _choose_and_buy()
	print("test_home_trial: %s (%d failures)" % ["PASSED" if fails == 0 else "FAILED", fails])
	quit(0 if fails == 0 else 1)


func _when() -> void:
	await fresh(2, [ALL[0]])
	chk("1-2 won: no button yet", not btn().is_visible_in_tree())
	await fresh(3, [ALL[0]])
	chk("1-3 won: the button is there, no red dot on it", btn().is_visible_in_tree() and btn().find_children("*", "RedDot", true, false).is_empty())
	for c: Control in [home.home_view.daily_btn, home.home_view.next_goal, home.home_view._afk_tab, home.home_view.art.switch_btn]:
		chk("it lies clear of %s" % c.name, not btn().get_global_rect().intersects(c.get_global_rect()))
	await fresh(3, ALL)
	chk("every hero owned: no button", not btn().is_visible_in_tree())
	await fresh(3, [ALL[0], ALL[1], ALL[2]])
	chk("one hero left: his face", btn().is_visible_in_tree() and face() == ALL[3])
	await tap(btn())
	chk("one hero left: no arrows", not board()._arrows[0].visible and not board()._arrows[1].visible)
	await fresh(3, [ALL[0]])
	var faces: Dictionary = {}
	for i: int in range(3):
		GameClock.tz_override = i * 1440
		btn().refresh()
		faces[face()] = true
	GameClock.tz_override = -100000
	chk("another face each day %s" % [faces.keys()], faces.size() == 3)
	await fresh(0, [ALL[0]], 0, func() -> void: HeroTrial.start(ALL[1]))
	chk("a trial begun on the HERO screen shows its time before 1-3 too", btn().is_visible_in_tree() and btn().word.text.contains(":"))


func _ad() -> void:
	await fresh(3, [ALL[0]])
	var first: String = face()
	await tap(btn())
	var b: HeroTrialBoard = board()
	chk("a tap opens the board on the hero of the button, no ad yet", b != null and b.visible and str(b._hero["id"]) == first and HeroTrial.running().is_empty())
	var met: Dictionary = {}
	for i: int in range(3):
		met[str(b._hero["id"])] = true
		await tap(b._arrows[1])
	chk("the arrow goes through the three and round", met.size() == 3 and str(b._hero["id"]) == first)
	await tap(b._arrows[0])
	var other: String = str(b._hero["id"])
	chk("the length is the data's", b.clock.text == Torches.clock_text(Economy.hero_trial_seconds()))
	await tap(b.watch)
	chk("while the ad runs nothing else can be pressed", b.watch.disabled and b._arrows[0].disabled and b._arrows[1].disabled)
	await real(1.2); await wait(0.4)
	chk("the ad seen: the board goes, that hero stands on Home", not b.visible and chosen() == other and seen() == other)
	chk("his time runs on the button", face() == other and btn().word.text.begins_with("59:") or btn().word.text == "60:00")
	chk("SKILLS is shut for him", home.home_view._skills_btn.disabled)
	await tap(btn())
	chk("on trial: UNLOCK and the time, no ad, no arrows, no CHOOSE", b.visible and b.buy.visible and b.buy.disabled and not b.watch.visible and not b.choose.visible and not b._arrows[0].visible)
	b.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	chk("Back closes the board", not b.visible)


func _no_ad() -> void:
	await fresh(3, [ALL[0]])
	await tap(btn())
	await tap(board().watch)
	mon.set("simulate_offline", true)
	await real(1.2); await wait(0.2)
	chk("an ad that failed gives nothing, the board says OFFLINE", board().visible and HeroTrial.running().is_empty() and chosen() == ALL[0] and board().watch.disabled and board().watch.label.text == "OFFLINE")
	mon.set("simulate_offline", false)
	await tap(board().close_btn)
	chk("X closes it", not board().visible)
	await tap(btn())
	chk("online again WATCH AD is live", not board().watch.disabled)
	root.get_node("EventBus").emit_signal("ad_reward_granted", "hero_trial")
	root.get_node("EventBus").emit_signal("ad_reward_granted", HeroTrial.PLACEMENT)
	await wait(0.2)
	chk("a reward nobody asked for here changes nothing", HeroTrial.running().is_empty() and board().visible)


func _ends() -> void:
	await fresh(3, [ALL[0]], 0, func() -> void: HeroTrial.start(ALL[2]))
	chk("on trial Home shows him", seen() == ALL[2])
	sm.get("data")["roster"]["heroTrial"]["expiresAt"] = int(sm.call("get_now_unix")) + 1
	var from: int = Time.get_ticks_msec()   # the wall clock: with --fixed-fps a second of the game is shorter
	while Time.get_ticks_msec() - from < 2100: await process_frame
	await wait(0.8)
	chk("his time is up: Home goes back at once", chosen() == ALL[0] and seen() == ALL[0] and not home.home_view._skills_btn.disabled)
	chk("and the button offers again", btn().visible and btn()._ad.visible and btn().word.text == "FREE TRIAL")
	await fresh(3, [ALL[0]], 0, func() -> void: HeroTrial.start(ALL[2]))
	await tap(btn())
	sm.get("data")["roster"]["heroTrial"]["expiresAt"] = int(sm.call("get_now_unix")) - 1
	await wait(1.2)
	chk("the end with the board open: it offers the ad again", board().visible and board().watch.visible and not board().buy.visible and seen() == ALL[0])
	await fresh(3, [ALL[0]], 0, func() -> void:
		HeroTrial.start(ALL[2])
		sm.get("data")["roster"]["heroTrial"]["expiresAt"] = int(sm.call("get_now_unix")) - 1)
	chk("over during a fight: Home opens with a hero of the player's own", seen() == ALL[0] and btn()._ad.visible)


func _choose_and_buy() -> void:
	await fresh(3, [ALL[0]], 5000, func() -> void:
		HeroTrial.start(ALL[1])
		HeroUnlock.select(ALL[0]))
	await tap(btn())
	chk("another hero on Home: CHOOSE", board().choose.visible)
	await tap(board().choose)
	chk("CHOOSE brings him back", chosen() == ALL[1] and seen() == ALL[1] and not board().visible)
	await tap(btn())
	await tap(board().buy)
	await wait(0.5)
	chk("UNLOCK: he is the player's, his price is paid", (sm.get("data")["roster"]["unlockedHeroes"] as Array).has(ALL[1]) and int(sm.call("get_currency", "gems")) == 2600)
	chk("and the button offers another", btn().visible and btn()._ad.visible and face() != ALL[1])
