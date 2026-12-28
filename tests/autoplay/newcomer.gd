extends SceneTree
## A new player by finger, from an empty save: language, cutscenes, the teaching fight, Home's steps, then stage after stage with what he earns. Every press is a real touch at the
## middle of a button, and a button that does not answer it is written down (DEAD). It also writes what each run cost and paid and when the Torches were out.
##   FROM=1: past the tutorial; FROM=2-1: with that stage open.
##   KEEP=1: goes on with the save of this seed (kill it and start it again).
##   LANGUAGE=<0 en|1 ja|2 ko|3 de|4 vi> HAND=<sigma ms>[s] godot --headless --fixed-fps 60 --path . -s tests/autoplay/newcomer.gd -- <seed> <game seconds> [MONKEY]
## MONKEY: after the teaching steps he stays outside of the fights and presses whatever he sees, the phone's Back and closing the game in between.
const ErrLog = preload("res://tests/autoplay/ErrLog.gd")
var log: ErrLog
var rng := RandomNumberGenerator.new()
var sm: Node
var t: float = 0.0
var budget: float = 600.0
var sigma: float = 130.0
var slop: bool = false
var monkey: bool = false
var dead: Dictionary = {}
var last: Array[String] = []
var _plan: Dictionary = {}
var _seen_run: int = 0
var _idle: float = 0.0
var _what: String = ""
var _fight_t: float = 0.0
var _run_t: float = 0.0
var _presses: int = 0
var _spent: Dictionary = {}
var covered: Dictionary = {}
var _pulse: int = 0      # the turns of the fights
var _pulse_was: int = 0


func _initialize() -> void: _go.call_deferred()
func note(s: String) -> void: print("[%6.0f] %s" % [t, s])


func wait(sec: float) -> void:
	for i: int in range(maxi(1, roundi(sec * 60.0))):
		await process_frame
		t += 1.0 / 60.0; log.now_s = t


func touch(at: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = 0; e.pressed = down; e.position = root.get_final_transform() * at
	Input.parse_input_event(e); Input.flush_buffered_events()


func tap_at(at: Vector2) -> void:
	touch(at, true); await wait(0.05); touch(at, false); await wait(0.05)


func label_of(b: Control) -> String:
	var s: String = str(b.get("text")) if b is Button else ""
	for l: Node in b.find_children("*", "Label", true, false):
		if (l as Label).is_visible_in_tree(): s += (l as Label).text + " "
	return (str(b.name) + ":" + s.strip_edges().replace("\n", " ")).left(60)


## Presses a button with a finger; true when it answered.
func press(b: BaseButton, why: String = "") -> bool:
	if not is_instance_valid(b) or not b.is_visible_in_tree() or b.disabled: return false
	var name_: String = label_of(b); var kind: String = screen() + "|" + str(b.name)
	last.append("%.0fs %s" % [t, name_])
	if last.size() > 10: last.pop_front()
	var got: Array = [false]
	var cb: Callable = func() -> void: got[0] = true
	b.pressed.connect(cb, CONNECT_ONE_SHOT)
	var r: Rect2 = b.get_global_rect()
	var at: Vector2 = r.get_center()
	touch(at, true)
	var over: Control = root.gui_get_hovered_control()   # what the finger came down on
	var mine: bool = over != null and (over == b or b.is_ancestor_of(over))
	var over_s: String = str(over.get_path()).right(110) if over != null else "nothing"
	await wait(0.05)
	touch(at, false); await wait(0.06)
	_presses += 1
	if OS.get_environment("TRAIL") != "": print("P %.0f %s | %s %s" % [t, screen(), name_, got[0]])
	covered[kind] = true
	if is_instance_valid(b) and b.pressed.is_connected(cb): b.pressed.disconnect(cb)
	if not bool(got[0]) and why != "moving": 
		if not mine and (over_s.contains("Dim") or over_s.contains("PopupHost") or over_s.contains("SettingsModal") or over_s.contains("@Control@")): return false   # something lies over it, as it should
		var k: String = screen() + "|" + name_
		dead[k] = int(dead.get(k, 0)) + 1
		if int(dead[k]) == 1:
			note("DEAD %s at %s mine %s, now %s, over %s ; %s" % [k, at, mine, "gone" if not is_instance_valid(b) else ("seen, off %s" % b.disabled if b.is_visible_in_tree() else "hidden"), over_s, " | ".join(last.slice(-4))])
	return bool(got[0])


func screen() -> String:
	if current_scene == null: return "-"
	var s: String = str(current_scene.name)
	if s == "MainHome": s += "/" + str(current_scene.get("_active_tab"))
	return s


## What a finger could press right now: on the screen, not clipped by its scroll, and with nothing over its middle that takes touches.
func can(b: Control) -> bool:
	if b == null or not is_instance_valid(b) or not b.is_visible_in_tree() or (b is BaseButton and (b as BaseButton).disabled): return false
	var c: Vector2 = b.get_global_rect().get_center()
	if not root.get_visible_rect().grow(-4.0).has_point(c): return false
	var p: Node = b.get_parent()
	while p != null:
		if p is Control and ((p as Control).clip_contents or p is ScrollContainer) and not (p as Control).get_global_rect().has_point(c): return false
		if p is CanvasItem and (p as CanvasItem).modulate.a < 0.3: return false
		p = p.get_parent()
	return true


func buttons(under: Node = null) -> Array[BaseButton]:
	var out: Array[BaseButton] = []
	for n: Node in (under if under != null else current_scene).find_children("*", "BaseButton", true, false):
		if can(n as Control): out.append(n as BaseButton)
	return out


func named(n: String, under: Node = null) -> BaseButton:
	for b: BaseButton in buttons(under):
		if str(b.name) == n: return b
	return null


func data() -> Dictionary: return sm.get("data") as Dictionary
func step() -> String: return str((data()["tutorial"] as Dictionary)["step"])
func cur(c: String) -> int: return int(sm.call("get_currency", c))


func purse() -> String:
	return "gold %d gems %d stones %d ember %d torch %d inv %d lv %d" % [cur("gold"), cur("gems"), cur("upgradeStones"), cur("hellEmber"), Torches.left(), (data()["inventory"] as Array).size(), HeroLevels.level(str(data()["roster"]["selectedHeroId"]))]


func _go() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	rng.seed = int(a[0]); seed(int(a[0])); budget = float(a[1]); monkey = a.size() > 2
	var hand: String = OS.get_environment("HAND")
	if hand != "": slop = hand.ends_with("s"); sigma = float(hand.trim_suffix("s"))
	log = ErrLog.new(); OS.add_logger(log)
	log.context = func() -> String: return screen() + " | " + " | ".join(last)
	sm = root.get_node("SaveManager")
	root.get_node("MonetizationManager").set("mock_ad_delay_sec", 0.3)
	sm.set("save_path", "user://newcomer_%s.dat" % a[0]); sm.call("load_game" if OS.get_environment("KEEP") != "" and FileAccess.file_exists(str(sm.get("save_path"))) else "reset_save")
	if OS.get_environment("FROM") != "": TutorialFlow.give(); TutorialFlow.to("DONE")
	if OS.get_environment("FROM").contains("-"):
		var pr: Dictionary = sm.get("data")["progression"]; var at: PackedStringArray = OS.get_environment("FROM").split("-")
		pr["highestChapter"] = int(at[0]); pr["highestStage"] = int(at[1]); pr["selectedChapter"] = int(at[0]); pr["selectedStage"] = int(at[1]); sm.call("save_game")
	var bus: Node = root.get_node("EventBus")
	bus.connect("battle_state_changed", _on_state)
	change_scene_to_file("res://scenes/boot/Splash.tscn")
	await wait(0.2)
	while t < budget:
		var before: String = screen() + step()
		match str(current_scene.name) if current_scene != null else "":
			"Story": await _story()
			"BattleScene": await _battle()
			"MainHome": await _home()
			_: await wait(0.1)
		if screen() + step() != before or _pulse != _pulse_was: _idle = t; _pulse_was = _pulse
		if t - _idle > 90.0:
			note("STUCK %s step %s: %s ; buttons %s" % [screen(), step(), " | ".join(last), str(buttons().map(func(b: BaseButton) -> String: return label_of(b))).left(600)]); break
	note("END " + purse() + " cleared " + str((data()["progression"]["clearedStages"] as Dictionary).keys()))
	print("PRESSES %d kinds %d dead %d" % [_presses, covered.size(), dead.size()])
	for k: String in dead: print("DEADSUM %d x %s" % [dead[k], k])
	for e: Variant in log.snapshot(): print("LOGGED ", str(e).left(900))
	quit()


func _story() -> void:
	var s: Story = current_scene as Story
	if s.board != null and not s.board.buttons.is_empty():
		await wait(0.8)
		if s.board != null and is_instance_valid(s.board): await press(s.board.buttons[clampi(int(OS.get_environment("LANGUAGE")), 0, s.board.buttons.size() - 1)] as BaseButton)
		await wait(0.5)
	elif s.scene != null: await wait(1.2); await tap_at(Vector2(540.0, 900.0))
	else: await wait(0.1)


# ------------------------------------------------------------------ the fight

func _on_state(st: int) -> void:
	if st == BattleFSM.State.ENEMY_TELEGRAPH: _plan.clear(); _pulse += 1


func _battle() -> void:
	var hud: BattleHUD = current_scene.get_node_or_null("HUD") as BattleHUD
	if hud == null or hud.fsm == null: await wait(0.1); return
	var fsm: BattleFSM = hud.fsm
	var em: Node = root.get_node("ExpeditionManager")
	if hud.get_instance_id() != _seen_run:
		_seen_run = hud.get_instance_id(); _run_t = t
		note("RUN %s %d-%d  %s" % [str(em.get("mode")), int(em.get("chapter")), int(em.get("stage")), purse()])
	var coach: TutorialCoach = hud.get_node_or_null("TutorialCoach") as TutorialCoach
	if hud.end_screen != null and is_instance_valid(hud.end_screen) and hud.end_screen.is_visible_in_tree() and hud.end_screen.title_lbl != null:
		await _ended(hud, em); return
	if coach != null and is_instance_valid(coach) and coach.halted:
		await wait(0.5)
		if not is_instance_valid(hud) or not is_instance_valid(coach): return
		var want: Button = hud.parry_btn if can(hud.parry_btn) and coach.veil.holes.size() > 0 and coach.veil.holes[0].intersects(hud.parry_btn.get_global_rect()) else hud.dodge_btn
		if can(want): await press(want)
		return
	if coach != null and is_instance_valid(coach) and fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and not coach.defends("PARRY") and not coach.defends("DODGE"): await wait(0.05); return   # no touch counts between two lessons
	if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and fsm.active_attack.has("hits"):
		await _defend(hud, fsm); return
	if fsm.current_state == BattleFSM.State.PLAYER_DECISION or not fsm.current_state in [BattleFSM.State.ENEMY_TELEGRAPH]:
		# cards, events, boards over the fight come first
		var over: Array[BaseButton] = buttons(hud).filter(func(b: BaseButton) -> bool: return not hud.decision_box.is_ancestor_of(b) and b != hud.parry_btn and b != hud.dodge_btn and not (hud._pause != null and hud._pause.is_ancestor_of(b)) and not (coach != null and coach.is_ancestor_of(b)) and not str(b.name) in ["RulesBtn", "PerfectBtn", "PauseBtn"])
		over = over.filter(func(b: BaseButton) -> bool: return b is PickCard or b is ShopButton or b is SlateButton)
		if not over.is_empty() and fsm.current_state != BattleFSM.State.PLAYER_DECISION:
			await wait(0.7)
			over = over.filter(func(x: Variant) -> bool: return is_instance_valid(x))
			if over.is_empty(): return
			var b: BaseButton = over[rng.randi() % over.size()]
			if can(b): await press(b, "moving")
			await wait(0.4); return
	var rules: RulesGuide = hud.get_node_or_null("RulesGuide") as RulesGuide
	if rules != null and rules.veil.visible:   # the first place with a rule of its own: he reads it
		await wait(0.6); await press(rules._btn, "moving"); await wait(1.0)
		note("RULES read: %s" % str(is_instance_valid(hud) and hud.get_node_or_null("RunSheet") != null))
		if is_instance_valid(hud) and hud.get_node_or_null("RunSheet") != null: (hud.get_node("RunSheet") as RunSheet).close()
		return
	if fsm.current_state == BattleFSM.State.PLAYER_DECISION and hud.decision_box.is_visible_in_tree():
		await wait(rng.randf_range(0.5, 1.4))
		if fsm.current_state != BattleFSM.State.PLAYER_DECISION: return
		var ok: Array[BaseButton] = buttons(hud.decision_box).filter(func(b: BaseButton) -> bool: return b.name != &"SkipTurnBtn" and bool(b.get_meta(&"affordable", true)))
		if coach != null and is_instance_valid(coach):   # only what the lesson leaves open
			ok = ok.filter(func(b: BaseButton) -> bool: return coach.veil.holes.any(func(r: Rect2) -> bool: return r.has_point(b.get_global_rect().get_center())))
			if bool(coach.step().get("tell", false)): await wait(1.2); coach.tell.tap()   # it only shows something: a tap anywhere
			elif not ok.is_empty(): await press(ok[0], "moving")
			await wait(0.3); return
		if ok.is_empty(): await _tap_cards(hud); return
		ok.sort_custom(func(x: BaseButton, y: BaseButton) -> bool: return int(x.get_meta(&"ap_cost", 0)) > int(y.get_meta(&"ap_cost", 0)))
		if not is_instance_valid(hud): return
		var ex: BaseButton = named("ExecuteBtn", hud.decision_box)
		await press(ex if ex != null else (ok[0] if rng.randf() < 0.7 else ok[rng.randi() % ok.size()]), "moving")
		await wait(0.3); return
	await _tap_cards(hud)


func _tap_cards(_hud: BattleHUD) -> void: await wait(0.05)


func _defend(hud: BattleHUD, fsm: BattleFSM) -> void:
	var hits: Array = fsm.active_attack["hits"] as Array
	var i: int = fsm.hit_index
	if i < hits.size():
		var h: Dictionary = hits[i] as Dictionary
		if not _plan.has(i):
			var gold: bool = bool(h.get("canParry", true)); var act: String = "PARRY" if gold else "DODGE"
			var off: float = rng.randfn(0.0, sigma)
			if slop:
				if gold and rng.randf() < 0.55: act = "DODGE"
				if rng.randf() < 0.1: act = ""
			_plan[i] = {"act": act, "at": float(h.get("impactTimeMs", 600)) + float(TimingController.AIM_MS.get(act, 0.0)) + off, "done": act == ""}
		var p: Dictionary = _plan[i]
		if not bool(p["done"]) and float(fsm._state_elapsed_ms) >= float(p["at"]):
			p["done"] = true
			var b: Button = hud.parry_btn if str(p["act"]) == "PARRY" else hud.dodge_btn
			if can(b):
				touch(b.get_global_rect().get_center(), true); await process_frame; t += 1.0 / 60.0
				touch(b.get_global_rect().get_center(), false)
	await process_frame; t += 1.0 / 60.0


func _ended(hud: BattleHUD, em: Node) -> void:
	await wait(3.0)
	if not is_instance_valid(hud) or hud.end_screen == null: return
	var tb: TorchBoard = hud.modal_overlay.get_node_or_null("TorchBoard") as TorchBoard
	if tb != null and tb.is_visible_in_tree(): _board(); await press((tb.watch if can(tb.watch) else tb.close_btn) as BaseButton); await wait(2.6); return
	var es: EndScreen = hud.end_screen
	var bs: Array[BaseButton] = buttons(es)
	if bs.is_empty(): await wait(0.3); return
	var title: String = es.title_lbl.text
	note("OVER %s %d-%d node %s %.0fs  %s  [%s]" % [title, int(em.get("chapter")), int(em.get("stage")), str(em.get("current_node_index")), t - _run_t, purse(), ", ".join(bs.map(func(b: BaseButton) -> String: return label_of(b)))])
	var go: BaseButton = null
	for n: String in ["NextStageBtn", "RetryBtn", "ContinueBtn", "HomeBtn", "GiveUpBtn"]:
		go = named(n, es)
		if go != null and not (n in ["NextStageBtn", "RetryBtn"] and rng.randf() < 0.5): break   # half the time he goes Home to see what he has
	if go == null: go = bs[rng.randi() % bs.size()]
	await press(go); await wait(1.0)
	_board()


func _board() -> void:
	var b: TorchBoard = current_scene.find_child("TorchBoard", true, false) as TorchBoard if current_scene != null else null
	if b == null or not b.is_visible_in_tree(): return
	note("NO TORCH at %s: %s, watch %s" % [screen(), b.clock.text, "off" if b.watch.disabled else "on"])


# ------------------------------------------------------------------ Home

func top_popup() -> Control:
	var h: MainHome = current_scene as MainHome
	var best: Control = null
	for c: Node in h.popup_host.get_children():
		if c is Control and (c as Control).is_visible_in_tree() and (c as Control).mouse_filter != Control.MOUSE_FILTER_IGNORE: best = c as Control
	return best


func _home() -> void:
	var h: MainHome = current_scene as MainHome
	await wait(0.5)
	if not is_instance_valid(h) or current_scene != h: return
	var g: HomeGuide = h.get_node_or_null("HomeGuide") as HomeGuide
	if g != null and g.veil != null and g.veil.visible:
		if g.veil.holes.size() == 1:
			await wait(0.4)
			var m: Vector2 = g.veil.holes[0].get_center()
			last.append("%.0fs guide %s" % [t, step()]); await tap_at(m)
		else: await tap_at(Vector2(540.0, 1500.0))
		await wait(0.3); return
	var tb: TorchBoard = h.find_child("TorchBoard", true, false) as TorchBoard
	if tb != null and tb.is_visible_in_tree() and Torches.left() <= 0:
		_board()
		await wait(0.4)
		if can(tb.watch): await press(tb.watch); await wait(2.6); note("ad: " + purse())
		else:
			await press(tb.close_btn as BaseButton)
			note("WAITS for a torch; open to him: " + open_things(h))
			_later(1800)
		return
	if monkey: await _monkey(h); return
	await _player(h)


## The player closes the game and comes back later.
func _later(secs: int) -> void:
	var s: Dictionary = data()["torches"] as Dictionary
	s["seen"] = int(s["seen"]) - secs


func open_things(h: MainHome) -> String:
	var out: Array = []
	for m: String in ["ABYSS", "CURSED", "TRIAL", "TREASURE", "BOUNTY", "BOSS_RUSH", "SURVIVAL"]:
		if ModeCatalog.is_open(m): out.append(m)
	return str(out) + " dots " + str(h.home_view.tabs.keys().filter(func(k: String) -> bool: return (h.home_view.tabs[k] as HomeTile).dot.visible))


var _chores: int = 0
func _player(h: MainHome) -> void:
	var p: Control = top_popup()
	if p != null or h._active_tab != "HOME":
		# something is open: he takes what is offered, else goes back
		var bs: Array[BaseButton] = buttons(p if p != null else h)
		for w: String in ["CLAIM", "NHẬN", "EQUIP", "TRANG BỊ", "UNLOCK", "MỞ KHÓA", "UPGRADE", "NÂNG CẤP", "LEVEL UP", "OPEN"]:
			for b: BaseButton in bs:
				if label_of(b).get_slice(":", 1).to_upper().contains(Loc.t(w).to_upper()) and _chores < 14 and rng.randf() < 0.8:
					_chores += 1; await press(b); await wait(1.2); return
		_chores += 3
		var back: BaseButton = null
		for n: String in ["BackBtn", "CloseBtn", "CloseX", "XBtn"]:
			if back == null: back = named(n, p if p != null else h)
		if back != null and rng.randf() < 0.75: await press(back)
		else: propagate_back()
		await wait(0.6); return
	if _chores < 14:
		_chores += 2
		var goals: Array[BaseButton] = []
		for b: BaseButton in buttons(h):
			if b != h.home_view._play and b != h.home_view._cursed: goals.append(b)
		if not goals.is_empty():
			var lit: Array[BaseButton] = goals.filter(func(b: BaseButton) -> bool: return b.find_children("*", "RedDot", true, false).any(func(d: Node) -> bool: return (d as CanvasItem).is_visible_in_tree()))
			await press((lit if not lit.is_empty() and rng.randf() < 0.8 else goals)[rng.randi() % (lit if not lit.is_empty() else goals).size()] if lit.is_empty() else lit[rng.randi() % lit.size()]); await wait(1.0)
		return
	_chores = 0
	_gear(); note("PLAY " + purse())
	await press(h.home_view._play); await wait(1.2); _board()


## He wears the best he owns and buys what he can, as the screens would (by code: the screens themselves are pressed above).
func _gear() -> void:
	var stm: Node = root.get_node("SkillTreeManager"); var hid: String = str(data()["roster"]["selectedHeroId"])
	for nd: Dictionary in ((stm.call("get_tree_def", hid) as Dictionary).get("nodes", []) as Array): stm.call("unlock", hid, str(nd.get("id", "")))


	var im: Node = root.get_node("InventoryManager")
	var worth: Callable = func(it: Dictionary) -> float:
		var v: Dictionary = im.call("compute_item_stats", it) as Dictionary; var n: float = 0.0
		for k: String in v: if v[k] is float or v[k] is int: n += float(v[k]) * float({"attack": 4.0, "maxHp": 0.5, "defense": 4.0, "critRate": 400.0, "critDamage": 150.0}.get(k, 0.0))
		return n
	while cur("gold") >= 2000: if not bool((im.call("open_lootbox", "box_standard", "FALLBACK") as Dictionary)["opened"]): break
	for it: Dictionary in im.call("get_inventory"):
		var slot: String = str((root.get_node("DataManager").call("get_equipment", str(it["templateId"])) as Dictionary).get("slot", ""))
		var on: Dictionary = {}
		for w: Dictionary in im.call("get_equipped_items"):
			if str((root.get_node("DataManager").call("get_equipment", str(w["templateId"])) as Dictionary).get("slot", "")) == slot: on = w
		if on.is_empty() or float(worth.call(it)) > float(worth.call(on)): im.call("equip_item", str(it["instanceId"]))
	for i: int in range(60):
		var best: String = ""; var least: int = 1 << 30
		for w: Dictionary in im.call("get_equipped_items"):
			var c: Dictionary = im.call("get_upgrade_cost", str(w["instanceId"])) as Dictionary
			if int(w["level"]) < int(im.call("max_item_level", w)) and int(c.get("gold", 1 << 29)) < least and int(c.get("gold", 0)) <= cur("gold"): least = int(c["gold"]); best = str(w["instanceId"])
		if best == "" or (im.call("upgrade_item", best) as Dictionary).get("upgraded", false) != true: break
	var free: int = HeroLevels.free_points(hid)
	if free > 0: HeroLevels.spend(hid, {"attack": free - free / 2, "maxHp": free / 2})


func propagate_back() -> void: root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)


func _monkey(h: MainHome) -> void:
	var r: float = rng.randf()
	if r < 0.08: last.append("Back"); propagate_back(); await wait(0.4); return
	if r < 0.10:
		last.append("closed and opened"); sm.call("load_game"); change_scene_to_file("res://scenes/boot/Splash.tscn"); await wait(2.0); return
	var bs: Array[BaseButton] = buttons(h).filter(func(b: BaseButton) -> bool: return b != h.home_view._play)
	if bs.is_empty(): await wait(0.2); return
	var fresh: Array[BaseButton] = bs.filter(func(b: BaseButton) -> bool: return not covered.has(screen() + "|" + str(b.name)))
	var b: BaseButton = (fresh if not fresh.is_empty() and rng.randf() < 0.6 else bs)[rng.randi() % (fresh if not fresh.is_empty() else bs).size()] if fresh.is_empty() else fresh[rng.randi() % fresh.size()]
	await press(b); await wait(rng.randf_range(0.1, 0.6))
