extends SceneTree
## Battle screen: the symmetric HUD at many aspect ratios, no strike meter / intent tag, the pause dialog, skip turn, the volume settings and the bar / AP motion.
##   godot --headless --path . -s tests/test_battle_hud.gd
var ok: int = 0
var bad: int = 0
func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)
func _wait(sec: float) -> void:
	await create_timer(sec, true).timeout
func _fsm(sc: Node) -> BattleFSM:
	for n: Node in sc.find_children("*", "BattleFSM", true, false): return n as BattleFSM
	return null
func _initialize() -> void:
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	var am: Node = root.get_node("AudioManager")
	var bus: Node = root.get_node("EventBus")
	sm.save_path = "user://test_hud_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(40): await process_frame
	var fsm: BattleFSM = _fsm(sc)
	var hud: BattleHUD = sc.get_node("HUD") as BattleHUD
	chk("battle scene + FSM + HUD are there", fsm != null and hud != null)
	var guard: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and guard < 900: await process_frame; guard += 1
	chk("the player's decision state is reached", fsm.current_state == BattleFSM.State.PLAYER_DECISION)

	# --- no timing meter, no enemy intent tag; the defence buttons stay
	chk("no strike meter", hud.get_node_or_null("StrikeMeter") == null)
	chk("no intent tag / label on the enemy card", hud.get_node_or_null("TopBars/EnemyCard/VBox/IntentRow") == null)
	chk("DODGE and PARRY buttons stay", hud.get_node_or_null("BottomPanel/DefenseButtons/DodgeBtn") != null and hud.get_node_or_null("BottomPanel/DefenseButtons/ParryBtn") != null)

	# --- symmetric layout at many viewports (and with odd safe-area insets, which are ignored left / right)
	var viewports: Array[Vector2] = [Vector2(1080, 1920), Vector2(1080, 2026), Vector2(1080, 2340), Vector2(1080, 1620), Vector2(1440, 1920), Vector2(1920, 1440), Vector2(2560, 1440), Vector2(1080, 1080)]
	var safes: Array[Dictionary] = [{"top": 0.0, "bottom": 0.0, "left": 0.0, "right": 0.0}, {"top": 66.0, "bottom": 40.0, "left": 0.0, "right": 0.0}, {"top": 20.0, "bottom": 20.0, "left": 120.0, "right": 30.0}]
	var hero_card: Control = hud.get_node("TopBars/HeroCard") as Control
	var enemy_card: Control = hud.get_node("TopBars/EnemyCard") as Control
	var banner: Control = hud.get_node("StateBannerBg") as Control
	var pause: PauseMenu = hud.get_node("PauseMenu") as PauseMenu
	chk("TopBars spans the viewport width", hud.get_node("TopBars").anchor_left == 0.0 and hud.get_node("TopBars").anchor_right == 1.0)
	for vp: Vector2 in viewports:
		for safe: Dictionary in safes:
			HudLayout.apply(hud, vp, safe)
			var tag: String = "%dx%d top%d" % [int(vp.x), int(vp.y), int(safe["top"])]
			var hw: float = hero_card.offset_right - hero_card.offset_left
			var ew: float = enemy_card.offset_right - enemy_card.offset_left
			chk("cards are the same size " + tag, absf(hw - ew) < 0.01 and hw > 200.0)
			chk("cards mirror about the centre " + tag, absf(hero_card.offset_left + enemy_card.offset_right - vp.x) < 0.01 and absf(hero_card.offset_right + enemy_card.offset_left - vp.x) < 0.01)
			chk("cards are on the screen " + tag, hero_card.offset_left >= 0.0 and enemy_card.offset_right <= vp.x + 0.01)
			chk("cards have the same top and height " + tag, hero_card.offset_top == enemy_card.offset_top and hero_card.offset_bottom == enemy_card.offset_bottom)
			var btn_c: float = pause.button.offset_left + (pause.button.offset_right - pause.button.offset_left) * 0.5
			chk("the pause button is centred " + tag, absf(btn_c - vp.x * 0.5) < 0.01)
			chk("the pause button sits between the cards " + tag, pause.button.offset_left > hero_card.offset_right and pause.button.offset_right < enemy_card.offset_left)
			chk("the banner is centred " + tag, absf(banner.offset_left + banner.offset_right) < 0.01)
			chk("the pause overlay covers the viewport " + tag, pause.size.is_equal_approx(vp))
			var stone: Control = hud.get_node("BottomPanel/StoneInnerFrame") as Control
			chk("the bottom panel has equal margins " + tag, absf(stone.offset_left + stone.offset_right) < 0.01)
	chk("a wide viewport keeps the HUD at 1080 units", HudLayout.content_width(Vector2(2560, 1440), {}) == 1080.0 and HudLayout.content_width(Vector2(1080, 1920), {}) == 1080.0 and HudLayout.content_width(Vector2(720, 1280), {}) == 720.0)
	hud._apply_responsive_layout()

	# --- skip turn: no AP, the turn goes to the enemy, a bonus action from Dấu Ấn is given up with it
	var skip_btn: Button = hud.skill_buttons_box.get_node_or_null("SkipTurnBtn") as Button
	chk("a SKIP TURN button ends the skill list", skip_btn != null and hud.skill_buttons_box.get_child(hud.skill_buttons_box.get_child_count() - 1) == skip_btn)
	chk("the skip button costs 0 AP in its label", skip_btn != null and skip_btn.text.contains("0 AP"))
	var skips: Array[int] = [0]
	bus.connect("player_turn_skipped", func() -> void: skips[0] += 1)
	fsm.player_ap = 5
	if fsm.karma != null: fsm.karma.extra_ready = true
	var ok_skip: bool = fsm.skip_turn()
	chk("skip_turn() works in the decision state", ok_skip and skips[0] == 1)
	chk("skipping keeps the AP", fsm.player_ap == 5)
	chk("skipping gives up a pending bonus action", fsm.karma == null or not fsm.karma.extra_ready)
	chk("the turn passes on", fsm.current_state != BattleFSM.State.PLAYER_DECISION)
	chk("skip_turn() does nothing outside the decision state", not fsm.skip_turn() and skips[0] == 1)

	# --- pause dialog
	fsm.current_state = BattleFSM.State.PLAYER_DECISION
	pause.set_available(true)
	chk("the tree is not paused", not paused)
	pause.open()
	chk("open() pauses the battle and shows the dialog", paused and pause._overlay.visible)
	chk("the music goes on while paused", am.process_mode == Node.PROCESS_MODE_ALWAYS)
	chk("the dialog has MUSIC and EFFECTS sliders", pause._music != null and pause._sfx != null and pause._music.max_value == 100.0 and pause._sfx.max_value == 100.0)
	pause._show_confirm()
	chk("EXIT TO HOME asks first", pause._confirm.visible and not pause._main.visible)
	pause.close()
	chk("close() resumes", not paused and not pause._overlay.visible)
	pause.open()
	chk("reopening shows the main view again", pause._main.visible and not pause._confirm.visible)
	pause.close()
	pause.set_available(false)
	pause.open()
	chk("it cannot be opened when unavailable (a modal is up)", not paused and not pause.button.visible)
	pause.set_available(true)
	chk("leaving the confirm dialog runs the Give Up flow", pause.is_connected("exit_confirmed", Callable(hud, "_on_home_pressed")))

	# --- volumes: applied live, saved in the save, loaded from it
	chk("fresh save has the default settings", (sm.data.get("settings", {}) as Dictionary).get("musicVolume", -1.0) == 1.0 and (sm.data.get("settings", {}) as Dictionary).get("sfxVolume", -1.0) == 1.0)
	var old_save: Dictionary = {"coins": 1}
	var merged: Dictionary = sm._merge_defaults(old_save, sm.create_default_save())
	chk("an old save gets the settings", (merged.get("settings", {}) as Dictionary).get("musicVolume", -1.0) == 1.0)
	am.set_music_volume(0.4); am.set_sfx_volume(0.0)
	chk("the music volume is applied to the player", absf(am._bgm_player.volume_db - (am.BGM_BASE_DB + linear_to_db(0.4))) < 0.01)
	chk("a zero volume is silent", am._db(0.0) == -80.0 and am._db(0.0005) == -80.0 and absf(am._db(1.0)) < 0.001)
	am.save_volumes()
	var st: Dictionary = sm.data["settings"] as Dictionary
	chk("the volumes are stored in the save", absf(float(st["musicVolume"]) - 0.4) < 0.001 and float(st["sfxVolume"]) == 0.0)
	am.music_volume = 1.0; am.sfx_volume = 1.0
	am.load_volumes()
	chk("load_volumes() restores them", absf(am.music_volume - 0.4) < 0.001 and am.sfx_volume == 0.0)
	am.set_sfx_volume(7.0); am.set_music_volume(-3.0)
	chk("volumes are clamped to 0..1", am.sfx_volume == 1.0 and am.music_volume == 0.0)
	am.set_music_volume(1.0); am.save_volumes()

	# --- bar and AP motion
	var hero_fx: HudFx.BarFx = hud._hero_fx
	chk("the hero bar has its motion layer", hero_fx != null and hud._enemy_fx != null and hud._break_fx != null)
	hero_fx.reset(fsm.player_max_hp)
	var full: int = fsm.player_max_hp
	bus.emit_signal("unit_hp_changed", true, full - 150, full)
	chk("a loss sets the bar at once and leaves a trail", is_equal_approx(hud.hero_hp_bar.value, float(full - 150)) and hero_fx.trail > float(full - 150))
	await _wait(1.3)
	chk("the trail drains away", hero_fx.trail < 0.0)
	bus.emit_signal("unit_hp_changed", true, full - 30, full)
	chk("a heal starts a glow and a shine", hero_fx.shine >= 0.0 or hero_fx.trail >= 0.0 or hud.hero_hp_bar.value > float(full - 150))
	await _wait(1.1)
	chk("a heal reaches the new value", is_equal_approx(hud.hero_hp_bar.value, float(full - 30)))
	chk("the HP text counts to the new value", hud.hero_hp_lbl.text.contains(str(full - 30)))
	bus.emit_signal("unit_hp_changed", false, 10, hud.enemy_hp_bar.max_value)
	chk("the enemy bar loses with the same trail, filling from the right", hud.enemy_hp_bar.fill_mode == ProgressBar.FILL_END_TO_BEGIN and hud._enemy_fx.trail >= 0.0)
	fsm._set_player_ap(2)
	await _wait(0.5)
	fsm._set_player_ap(6)
	await _wait(1.0)
	var orbs_ok: bool = hud._ap_orbs.size() > 0
	for orb: Panel in hud._ap_orbs:
		if not orb.scale.is_equal_approx(Vector2.ONE) or not orb.modulate.is_equal_approx(Color.WHITE): orbs_ok = false
	chk("AP orbs come back to rest after spending / gaining", orbs_ok)
	chk("the AP label shows the AP", hud.ap_lbl.text.contains("6"))
	print("HUDTEST pass=%d fail=%d" % [ok, bad])
	sm.save_path = "user://save.dat"
	quit(1 if bad > 0 else 0)
