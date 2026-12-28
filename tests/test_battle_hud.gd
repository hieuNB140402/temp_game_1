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
	am.load_volumes()   # the autoload read the real save at startup; follow the fresh test save
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(40): await process_frame
	var fsm: BattleFSM = _fsm(sc)
	var hud: BattleHUD = sc.get_node("HUD") as BattleHUD
	chk("battle scene + FSM + HUD are there", fsm != null and hud != null)
	var guard: int = 0
	while (fsm.current_state != BattleFSM.State.PLAYER_DECISION or not hud.decision_box.visible) and guard < 3000: await process_frame; guard += 1   # both fighters come in first (UnitEntrance)
	chk("the player's decision state is reached", fsm.current_state == BattleFSM.State.PLAYER_DECISION)
	var plate: Node = hud.get_node("TopBars/EnemyCard/VBox/HeaderRow")
	var rank_badge: Node = plate.get_node_or_null("RankBadge")
	var enemy_rank: String = str(fsm.enemy_data.get("rank", ""))
	chk("the enemy's name plate shows its rank as a framed letter badge (B blue, A orange, S gold)", rank_badge != null and enemy_rank in ["B", "A", "S", "SS"] and (rank_badge.get_child(0) as Label).text == enemy_rank and ((rank_badge as PanelContainer).get_theme_stylebox("panel") as ChamferBox).rim == RankStyle.unit_color(enemy_rank))
	HudStyle.enemy_rank(hud, "S")
	chk("a new enemy replaces the badge, never stacks them", plate.find_children("RankBadge", "", true, false).size() == 1 and ((plate.get_node("RankBadge").get_child(0)) as Label).text == "S")
	HudStyle.enemy_rank(hud, enemy_rank)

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
	chk("Back in a fight pauses, it does not leave the game", not quit_on_go_back)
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
			var band: Control = hud.get_node("TopBand") as Control
			chk("the pause button sits in the top band's right corner, over the enemy's side " + tag, pause.button.offset_left > vp.x * 0.5 and pause.button.offset_right <= vp.x * 0.5 + HudLayout.content_width(vp, safe) * 0.5 and pause.button.offset_bottom <= band.offset_bottom and pause.button.offset_top >= float(safe["top"]))
			chk("the cards sit under the top band " + tag, hero_card.offset_top >= band.offset_bottom)
			chk("the banner is centred " + tag, absf(banner.offset_left + banner.offset_right) < 0.01)
			chk("the pause overlay covers the viewport " + tag, pause.size.is_equal_approx(vp))
			var stone: Control = hud.get_node("BottomPanel/StoneInnerFrame") as Control
			chk("the bottom panel has equal margins " + tag, absf(stone.offset_left + stone.offset_right) < 0.01)
	chk("a wide viewport keeps the HUD at 1080 units", HudLayout.content_width(Vector2(2560, 1440), {}) == 1080.0 and HudLayout.content_width(Vector2(1080, 1920), {}) == 1080.0 and HudLayout.content_width(Vector2(720, 1280), {}) == 720.0)
	hud._apply_responsive_layout()
	await _wait(0.1)
	var strip: StatusStrip = hud.hero_card.get_node("VBox/StatusRow/Strip") as StatusStrip
	var kept: Array[Dictionary] = strip.items
	strip.set_process(false)
	for n: int in [0, 5, 10]:   # the banner right under the buffs, one line or two
		var many: Array[Dictionary] = []
		for k: int in range(n): many.append({"kind": str(k), "good": true, "n": 0})
		strip.items = many
		HudLayout.place_banner(hud)
		var under: float = banner.get_global_rect().position.y - (strip.global_position.y + float(maxi(1, strip.lines())) * (StatusStrip.CHIP + StatusStrip.GAP) - StatusStrip.GAP)
		chk("the banner is right under %d buffs, %d lines (%.0f px)" % [n, strip.lines(), under], under >= 6.0 and under <= 24.0)
	strip.items = kept
	var chain: PerfectChainBar = hud.find_children("*", "PerfectChainBar", true, false)[0] as PerfectChainBar
	for step: Array in [[0, false], [3, true], [4, false], [7, false], [9, true]]:   # its reward in one line, whole, at once
		chain.show_count(int(step[0]), bool(step[1]))
		var told: RichTextLabel = chain._next
		chk("the Perfect bar shows all of \"%s\"" % chain._told, told.get_line_count() == 1 and told.get_content_width() <= told.size.x and told.size.y <= PerfectChainBar.H and told.position.x + told.size.x <= chain._help.position.x)
		var left: float = chain._num.position.x - chain._word.position.x - chain._word.size.x; var right: float = PerfectChainBar.FIRST - 13.5 - chain._num.position.x - chain._num.size.x
		chk("its count stands half way between the word and the stones (%.0f, %.0f)" % [left, right], absf(left - right) <= 2.0 and left >= 12.0)
	chain.show_count(0, false)
	for lang: String in Loc.LANGS:   # the words of SKIP TURN inside its frame in every language
		var was: String = Loc._lang; Loc.set_language(lang)
		var box := VBoxContainer.new(); hud.add_child(box); SkillDeck._head(box, func() -> void: pass); await _wait(0.05)
		var words: Label = box.find_child("Words", true, false) as Label; var btn: Rect2 = (box.find_child("SkipTurnBtn", true, false) as Control).get_global_rect()
		chk("SKIP TURN fits in %s (%.0f px to the edge)" % [lang, btn.end.x - words.get_global_rect().end.x], btn.end.x - words.get_global_rect().end.x >= 18.0 and btn.size.x <= SkillDeck.SKIP_W)
		Loc.set_language(was); box.queue_free()
	strip.set_process(true)
	HudLayout.place_banner(hud)

	await _wait(TurnPlate.SECS + 0.3)   # "YOUR TURN" glides off first
	# --- skill deck: the skills as cards, at most three in a row, the basic attack across the width under them, SKIP TURN beside the AP row, hold to inspect
	var deck_grid: VBoxContainer = hud.skill_buttons_box.get_node_or_null("Grid") as VBoxContainer
	var basic_btn: Button = hud.skill_buttons_box.get_node("BasicRow").get_child(0) as Button
	chk("the basic attack spans the skill area", basic_btn != null and deck_grid != null and absf(basic_btn.size.x - deck_grid.size.x) < 1.0)
	chk("the other skills are cards, at most three in a row, over it", deck_grid != null and deck_grid.get_child_count() >= 1 and deck_grid.get_children().all(func(l: Node) -> bool: return l.get_child_count() <= 3) and deck_grid.get_global_rect().end.y < basic_btn.get_global_rect().position.y)
	var skip_btn: Button = hud.decision_box.find_child("SkipTurnBtn", true, false) as Button
	chk("SKIP TURN is its own button, outside the skill grid", skip_btn != null and not hud.skill_buttons_box.is_ancestor_of(skip_btn))
	chk("the skip button says SKIP TURN", skip_btn != null and (skip_btn.find_child("*", true, false) != null) and str(skip_btn.find_children("*", "Label", true, false).map(func(l: Label) -> String: return l.text)).to_upper().contains("SKIP TURN"))
	chk("SKIP TURN sits level with the AP row, clear of its points, at the right end", skip_btn != null and absf(skip_btn.get_global_rect().get_center().y - hud.ap_orbs_row.get_global_rect().get_center().y) < 1.0 and hud._ap_orbs.back().get_global_rect().end.x < skip_btn.get_global_rect().position.x and skip_btn.get_global_rect().end.x > deck_grid.get_global_rect().end.x - 2.0)
	var sk_btns: Array[Button] = [basic_btn]
	for l: Node in deck_grid.get_children():
		for c: Node in l.get_children(): sk_btns.append(c as Button)
	var names_ok: bool = true
	for b: Button in sk_btns:
		var nl: Label = b.get_node_or_null("Row/Name") as Label
		var cl: Label = b.get_node_or_null("Row/Cost/Box/Val") as Label
		if nl == null or cl == null or nl.text.contains("(") or not cl.text.is_valid_int() or b.get_node_or_null("Row/Cost/Box/Gem") == null: names_ok = false
	chk("each skill shows only its name and an AP chip (the number and the AP diamond)", names_ok)
	chk("the basic attack shows its AP gain", (sk_btns[0].get_node("Row/Cost/Box/Val") as Label).text.begins_with("+"))
	var inspect: Button = sk_btns[1] if sk_btns.size() > 1 else sk_btns[0]
	var st0: int = fsm.current_state
	inspect.button_down.emit()
	await _wait(SkillDeck.HOLD_SEC + 0.3)
	var card: Control = hud.get_node_or_null("SkillDetail") as Control
	chk("holding a skill opens its detail card", card != null and card.visible)
	chk("the card names the skill", card != null and str(card.find_children("*", "Label", true, false).map(func(l: Label) -> String: return l.text)).to_upper().contains(str(inspect.get_node("Row/Name").get("text")).to_upper()))
	inspect.button_up.emit(); inspect.pressed.emit()
	await _wait(0.4)
	chk("releasing closes the card and casts nothing", not card.visible and fsm.current_state == st0)
	fsm._set_player_ap(0)
	await process_frame
	var dear: Button = null
	for b: Button in sk_btns:
		if int(b.get_meta(&"ap_cost", 0)) > 0: dear = b
	chk("a skill the AP cannot pay is dimmed", dear != null and not bool(dear.get_meta(&"affordable", true)) and dear.modulate.r < 0.9)
	if dear != null: dear.pressed.emit()
	await process_frame
	chk("tapping it casts nothing", fsm.current_state == st0)
	fsm._set_player_ap(5)
	await process_frame
	# --- EXECUTE on a staggered enemy: the right two thirds of the basic attack's row, no card moves
	var before_basic: Rect2 = basic_btn.get_global_rect()
	var before_grid: Rect2 = deck_grid.get_global_rect()
	var before_skip: Rect2 = skip_btn.get_global_rect()
	fsm._stunned["enemy"] = true
	var mh: CombatMechHud = hud.get_node("CombatMechHud") as CombatMechHud
	mh._refresh_execute()
	await _wait(0.4)
	var ex: Button = hud.decision_box.find_child("ExecuteBtn", true, false) as Button
	chk("EXECUTE shows on a staggered enemy", ex != null and ex.is_visible_in_tree())
	chk("EXECUTE moves no card, the basic attack only gets narrower", basic_btn.get_global_rect().position.is_equal_approx(before_basic.position) and basic_btn.size.x > 300.0 and deck_grid.get_global_rect().is_equal_approx(before_grid) and skip_btn.get_global_rect().is_equal_approx(before_skip))
	var ex_r: Rect2 = ex.get_global_rect() if ex != null else Rect2()
	var clear: bool = ex != null and not ex_r.intersects(hud.ap_orbs_row.get_child(hud.ap_orbs_row.get_child_count() - 2).get_global_rect())
	for b: Button in sk_btns + [skip_btn]: clear = clear and not ex_r.intersects(b.get_global_rect())
	chk("EXECUTE covers no AP crystal and no button", clear)
	chk("EXECUTE ends where the basic attack ended, as high as it", ex != null and absf(ex_r.end.x - before_basic.end.x) < 2.0 and absf(ex_r.size.y - before_basic.size.y) < 2.0)
	fsm._stunned["enemy"] = false
	mh._refresh_execute()
	chk("EXECUTE hides once the stagger ends", ex != null and not ex.visible)
	# --- skip turn: no AP, the turn goes to the enemy, a bonus action from Mark is given up with it
	var skips: Array[int] = [0]
	bus.connect("player_turn_skipped", func() -> void: skips[0] += 1)
	fsm.player_ap = 5
	if fsm.karma != null: fsm.karma.extra_ready = true
	skip_btn.pressed.emit()
	var ok_skip: bool = fsm.current_state != BattleFSM.State.PLAYER_DECISION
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
	chk("the dialog has MUSIC and EFFECTS sliders", pause._music != null and pause._sfx != null and pause._music.slider.max_value == 100.0 and pause._sfx.slider.max_value == 100.0)
	var was: float = float(am.music_volume)
	pause._music.slider.value = 60.0
	pause._music.tile.pressed.emit()
	chk("a tap on the icon turns the music off", is_zero_approx(float(am.music_volume)) and pause._music._cross.visible)
	pause._music.tile.pressed.emit()
	chk("... a second tap brings back what it was", is_equal_approx(float(am.music_volume), 0.6) and not pause._music._cross.visible)
	am.set_music_volume(was)
	pause._show_confirm()
	chk("LEAVE THE FIGHT asks first", pause._confirm.visible and not pause._main.visible)
	pause.close()
	chk("close() resumes", not paused and not pause._overlay.visible)
	pause.open()
	chk("reopening shows the main view again", pause._main.visible and not pause._confirm.visible)
	pause.close()
	root.propagate_notification(Node.NOTIFICATION_APPLICATION_PAUSED)
	chk("leaving the app (home button, screen off) pauses the fight", paused and pause._overlay.visible)
	pause._show_confirm()
	root.propagate_notification(Node.NOTIFICATION_APPLICATION_RESUMED)
	root.propagate_notification(Node.NOTIFICATION_APPLICATION_PAUSED)
	chk("coming back does not resume it, leaving again keeps the dialog as it was", paused and pause._confirm.visible)
	pause.close()
	pause.set_available(false)
	root.propagate_notification(Node.NOTIFICATION_APPLICATION_PAUSED)
	chk("leaving the app over a modal opens nothing", not paused and not pause._overlay.visible)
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
	chk("the music volume is applied to the player", absf(am.music.volume - 0.4) < 0.001 and am.music.deck().volume_db <= float(am.music.track(am.music.current)["volumeDb"]) + linear_to_db(0.4) + 0.01)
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

	# --- the frame-rate cap (settings.fps): 30 or 60, 60 by default; headless runs are never capped
	chk("a fresh save runs at 60 fps", int((sm.data["settings"] as Dictionary).get("fps", 0)) == 60 and FrameRate.saved(sm.data) == 60)
	chk("an old save gets 60 fps", FrameRate.saved(merged) == 60 and FrameRate.saved({"settings": {"fps": 30}}) == 60)
	chk("only 30 or 60 are kept", FrameRate.sanitize(45) == 60 and FrameRate.sanitize("30") == 60 and FrameRate.sanitize(30.0) == 30 and FrameRate.saved({"settings": 3}) == 60)
	chk("on Android the cap leaves the beat to the screen", FrameRate.cap(30, true) == 32 and FrameRate.cap(60, true) == 64 and FrameRate.cap(30, false) == 30)
	FrameRate.choose(sm, 30)
	sm.call("load_game")
	chk("the choice is stored in the save", FrameRate.saved(sm.data) == 30)
	am.save_volumes()
	chk("saving the volumes keeps the frame rate", FrameRate.saved(sm.data) == 30 and (sm.data["settings"] as Dictionary).has("musicVolume"))
	FrameRate.locked = 60
	chk("the bot's lock wins over the player's rate", FrameRate.target(sm.data) == 60)
	FrameRate.locked = 0
	chk("headless runs are not capped", Engine.max_fps == 0 and FrameRate.target(sm.data) == 30)

	# --- the clash zoom punch brings the camera back to where the layout put it (18:9 phones: 1080x2160)
	var cam: Camera2D = sc.get_node("Camera2D") as Camera2D
	cam.set_meta(&"home", Vector2(540.0, 1080.0)); cam.position = Vector2(540.0, 1080.0)
	var words: Callable = func() -> Array: return hud.floating_layer.get_children().filter(func(c: Node) -> bool: return c is DefenseWord and not c.is_queued_for_deletion())
	for r: String in ["PERFECT_DODGE", "PERFECT_PARRY"]:
		bus.emit_signal("defense_resolved", r, 0)
		var dw: DefenseWord = (words.call() as Array)[0] as DefenseWord
		chk("%s: one word, alone" % r, (words.call() as Array).size() == 1 and dw.result == r)
		chk("%s: over his head, on the screen" % r, dw.position.y < hud.hero_actor._home_pos.y - float(HitNumbers.HEAD[hud.hero_actor.unit_id]) and dw.position.x >= dw.half())
	bus.emit_signal("defense_resolved", "HIT", 5)
	chk("a hit taken has none of its own", ((words.call() as Array)[0] as DefenseWord).result == "PERFECT_PARRY")
	var said: DefenseWord = (words.call() as Array)[0] as DefenseWord
	var gain: EnergyGain = EnergyGain.burst(hud, 2, DefenseWord.beside(hud))
	chk("the energy it paid stands beside the word", gain.amount == 2 and gain.position.x >= said.position.x + said.half() and gain.position.x + gain.size.x < hud.get_viewport().get_visible_rect().size.x)
	for r: String in ["PARRY", "DODGE"]:
		bus.emit_signal("defense_resolved", r, 0)
		chk("%s: a plain one has no word, nor the last one's" % r, (words.call() as Array).is_empty())
	gain = EnergyGain.burst(hud, 1, DefenseWord.beside(hud))
	chk("without a word the energy stands in the middle over his head", absf(gain.position.x + gain.size.x * 0.5 - hud.hero_actor._home_pos.x) < 2.0 and gain.position.y + gain.size.y < hud.hero_actor._home_pos.y - float(HitNumbers.HEAD[hud.hero_actor.unit_id]) + 8.0)
	EnergyGain.burst(hud, 1, Vector2(300, 300))
	chk("the next one takes its place", hud.floating_layer.get_children().filter(func(c: Node) -> bool: return c is EnergyGain and not c.is_queued_for_deletion()).size() == 1)
	chk("PARRY and DODGE are drawn words", [hud.parry_btn, hud.dodge_btn].all(func(b: Button) -> bool: return (b.get_node("Face/Word") as TextureRect).texture != null))
	await _wait(0.25)
	bus.emit_signal("defense_resolved", "PERFECT_PARRY", 0)   # a second punch while the first eases out
	await _wait(2.0)
	chk("after parry punches the camera is back at the layout home (%s)" % str(cam.position), cam.position.distance_to(Vector2(540.0, 1080.0)) < 0.5 and cam.zoom.is_equal_approx(Vector2.ONE))
	chk("the point of energy on PARRY stays", hud.parry_btn.find_children("*", "Control", true, false).any(func(c: Node) -> bool: return c is EnergyGain))
	chk("and the word is gone", (words.call() as Array).is_empty())
	chk("time scale is back to 1 after the clash beats", is_equal_approx(Engine.time_scale, 1.0))
	hud._apply_responsive_layout()

	# --- sides: name, bar, status row (no portraits in the 2026-12-21 layout); AP in the bottom panel
	chk("each side has a status row under its bar", hud.hero_card.get_node_or_null("VBox/StatusRow") != null and hud.enemy_card.get_node_or_null("VBox/StatusRow") != null)
	chk("the AP row is drawn with the energy icon", hud._ap_orbs.size() > 0 and hud._ap_orbs[0].get_theme_stylebox("panel") == EnergyIcon.orb(true) and hud._ap_orbs[-1].get_theme_stylebox("panel") == EnergyIcon.orb(hud._ap_orbs.size() <= fsm.player_ap))
	chk("the AP row sits at the top of the bottom panel", hud.ap_orbs_row.get_parent() == hud.get_node("BottomPanel") and hud.ap_orbs_row.get_child(0) == hud.ap_lbl)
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
	bus.emit_signal("unit_hp_changed", true, int(full * 0.2), full)
	await _wait(1.2)
	chk("a low HP bar turns blood red", (hud.hero_hp_bar.get_theme_stylebox("fill") as StoneBar).top == UiTokens.BLOOD_LIGHT)
	bus.emit_signal("unit_hp_changed", true, full - 30, full)
	await _wait(1.2)
	chk("a healthy bar is jade again", (hud.hero_hp_bar.get_theme_stylebox("fill") as StoneBar).top == UiTokens.JADE_LIGHT)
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
	var all_units: Array = root.get_node("DataManager").get("_enemies").keys() + root.get_node("DataManager").get("_heroes").keys()
	chk("every fighter has its feet measured (StandLine)", all_units.size() > 20 and all_units.all(func(id: Variant) -> bool: return StandLine.DROP.has(str(id))))
	chk("both sides stand on one line, their figures let down to it", hud.hero_actor._home_pos.y == hud.enemy_actor._home_pos.y and is_equal_approx(hud.hero_actor.rig_view().position.y, float(StandLine.DROP[hud.hero_actor.unit_id])))
	print("HUDTEST pass=%d fail=%d" % [ok, bad])
	sm.save_path = "user://save.dat"
	quit(1 if bad > 0 else 0)
