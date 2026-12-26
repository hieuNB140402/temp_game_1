extends RefCounted
## Autoplay bot: plays the real scenes by pressing their real buttons. Home: tabs, every popup and its buttons, the skill
## tree, gear, shop, then PLAY / modes with a random hero, stage and loadout. Battle: skills (skip included), timed
## DODGE / PARRY taps around each impact (sometimes early, late, wrong or missing), pause, and every expedition /
## end-of-fight dialog. It checks invariants and progress and records what it covered.

const Checks = preload("res://tests/autoplay/Checks.gd")
const BotBattle = preload("res://tests/autoplay/BotBattle.gd")

var tree: SceneTree
var rng := RandomNumberGenerator.new()
var checks: Checks
var t: float = 0.0
var _act_cd: float = 0.0
var _home_actions: int = 0
var _scan_cd: int = 0
var _blocker: Control = null
var _fsm: BattleFSM = null
var _hud: Node = null
var _scene_id: int = 0
var _sigma: float = 120.0
var _hoard: bool = false          # this fight: build AP with basics, then cast the dearest skill
var _planned: Dictionary = {}   # "action#hit" -> {"at": ms, "act": "PARRY"/"DODGE"/""}
var _act_n: int = 0     # enemy actions seen: one plan per hit of each (a move used again is planned again)
var _last_st: int = -1
var cover: Dictionary = {}      # coverage counters
var hp_log: Array[String] = []  # last player HP signals (time:hp)


func _init(p_tree: SceneTree, seed_v: int) -> void:
	tree = p_tree
	rng.seed = seed_v
	checks = Checks.new(self)


func _n(path: String) -> Node:
	return tree.root.get_node_or_null(path)


func count(key: String) -> void:
	cover[key] = int(cover.get(key, 0)) + 1


## A rich test save in its own file (the real save is never touched): currencies, all heroes, stages, gear to merge.
func setup_save() -> void:
	var sm: Node = _n("SaveManager")
	sm.set("save_path", "user://autoplay_tmp.dat")
	sm.call("reset_save")
	var d: Dictionary = sm.get("data")
	d["currencies"] = {"gold": 400000, "gems": 60000, "upgradeStones": 6000, "standardKeys": 60, "goldenKeys": 25, "hellEmber": 3000}
	var all_heroes: Array = []
	for h: Dictionary in (_n("DataManager").call("get_all_heroes") as Array): all_heroes.append(str(h["id"]))
	d["roster"]["unlockedHeroes"] = all_heroes
	d["progression"]["highestChapter"] = 3
	d["progression"]["highestStage"] = 5
	for i: int in range(1, 11): d["progression"]["clearedStages"]["1:%d" % i] = true   # chapter 1 cleared: the Abyss open, CURSED on its stages
	for c: int in [2, 3]:
		for i: int in range(1, 6): d["progression"]["clearedStages"]["%d:%d" % [c, i]] = true   # and chapters 2-3: Boss Rush and Survival open
	var im: Node = _n("InventoryManager")
	var tmpls: Array = (_n("DataManager").call("get_all_equipment") as Array)
	for i: int in range(14):
		var tm: Dictionary = tmpls[rng.randi() % tmpls.size()]
		for k: int in range(3 if i % 4 == 0 else 1):   # some triples so MERGE has work
			im.call("add_equipment_instance", str(tm["id"]), 1 + rng.randi() % 4, false)
	sm.call("save_game")
	_n("AudioManager").call("load_volumes")
	var ev: Node = _n("EventBus")
	ev.connect("player_action_started", func(name: String, is_counter: bool) -> void: count("cast:" + ("COUNTER:" if is_counter else "") + name))
	ev.connect("defense_resolved", func(res: String, _dmg: int) -> void: count("defense:" + res))
	ev.connect("unit_hp_changed", func(is_player: bool, hp: int, _mx: int) -> void:
		if is_player:
			hp_log.append("%.2f:%d" % [t, hp])
			if hp_log.size() > 6: hp_log.pop_front())
	ev.connect("battle_state_changed", func(st: int) -> void: count("state:" + str(BattleFSM.State.keys()[st])))


func tick(dt: float) -> void:
	t += dt
	var sc: Node = tree.current_scene
	if sc == null:
		return
	if sc.get_instance_id() != _scene_id:
		_scene_id = sc.get_instance_id()
		_fsm = null; _hud = null; _planned.clear(); _blocker = null
		count("scene:" + str(sc.name))
		if sc.name == &"BattleScene":
			_sigma = [40.0, 90.0, 140.0, 260.0][rng.randi() % 4]
			_hoard = rng.randf() < 0.4
	_scan_cd -= 1
	if _scan_cd <= 0:
		_scan_cd = 4
		_blocker = _find_blocker(sc)
	if not is_instance_valid(_blocker):
		_blocker = null   # a freed dialog compares equal to null but still fails a typed argument
	_act_cd -= dt
	if sc.name == &"MainHome":
		_home(sc)
	elif sc.name == &"BattleScene":
		_battle(sc)
	if not is_instance_valid(_blocker):
		_blocker = null   # a freed dialog compares equal to null but still fails a typed argument
	checks.tick(sc, _fsm, _hud, _blocker, dt)


# --- generic UI helpers --------------------------------------------------------

## The topmost visible full-screen backdrop that eats input (a dim behind a dialog), or null.
func _find_blocker(sc: Node) -> Control:
	var vp: Vector2 = sc.get_viewport().get_visible_rect().size
	var best: Control = null
	for n: Node in sc.find_children("*", "ColorRect", true, false):
		var c: ColorRect = n as ColorRect
		if not c.is_visible_in_tree() or c.mouse_filter != Control.MOUSE_FILTER_STOP or (c.color.a < 0.2 and c.name != &"ModalOverlay") or c.color.a > 0.97:
			continue   # a dim is see-through; an opaque full-screen rect is a background; the end of a run leaves the fight bright
		var r: Rect2 = c.get_global_rect()
		if r.size.x < vp.x * 0.8 or r.size.y < vp.y * 0.8:
			continue
		if best == null or _above(c, best):
			best = c
	return best


func _layer(n: Node) -> int:
	var cl: CanvasLayer = (n as CanvasItem).get_canvas_layer_node() if n is CanvasItem else null
	return 0 if cl == null else cl.layer


func _above(a: Node, b: Node) -> bool:
	return _layer(a) > _layer(b) or (_layer(a) == _layer(b) and a.is_greater_than(b))


func _buttons(sc: Node, over: Control) -> Array[Button]:
	var out: Array[Button] = []
	for n: Node in sc.find_children("*", "Button", true, false):
		var b: Button = n as Button
		if not b.is_visible_in_tree() or b.disabled or b.modulate.a < 0.05:
			continue
		if over != null and not (over.is_ancestor_of(b) or _above(b, over)):
			continue
		out.append(b)
	return out


func label_of(b: Button) -> String:
	var s: String = b.text
	if s.is_empty():
		for l: Node in b.find_children("*", "Label", true, false):
			s += (l as Label).text + " "
	return (s.strip_edges() if not s.strip_edges().is_empty() else str(b.name)).replace("\n", " ")


var recent: Array[String] = []   # the last actions, attached to the first report of each error


func press(b: Button, where: String) -> void:
	count("press:%s:%s" % [where, label_of(b).left(40)])
	recent.append("%.1fs %s:%s" % [t, where, label_of(b).left(30)])
	if recent.size() > 8:
		recent.pop_front()
	if b.toggle_mode:
		b.button_pressed = not b.button_pressed
		return
	b.button_down.emit()
	b.pressed.emit()
	b.button_up.emit()


func _weighted(btns: Array[Button], weight: Callable) -> Button:
	var total: float = 0.0; var ws: Array[float] = []
	for b: Button in btns:
		var w: float = float(weight.call(b))
		ws.append(w)
		total += w
	var r: float = rng.randf() * total
	for i: int in range(btns.size()):
		r -= ws[i]
		if r <= 0.0:
			return btns[i]
	return btns.back()


func _modal_weight(b: Button) -> float:
	var s: String = label_of(b).to_upper()
	for k: String in ["EXIT", "LEAVE", "HOME", "GIVE UP", "ACCEPT DEFEAT", "CLOSE", "BANK", "RETREAT"]:
		if s.contains(k):
			return 0.8
	return 2.5


# --- Home ---------------------------------------------------------------------

func _home(sc: Node) -> void:
	if _act_cd > 0.0:
		return
	_act_cd = rng.randf_range(0.2, 0.5)
	if _blocker != null:
		var mb: Array[Button] = _buttons(sc, _blocker)
		if not mb.is_empty():
			press(_weighted(mb, _modal_weight), "home-modal")
		return
	var cursed: Button = sc.get("home_view").get("_cursed") as Button   # CURSED beside PLAY: a mode start from Home
	var starters: Array[Button] = [sc.get("home_view").get("_play") as Button, cursed]
	for tile: ModeTile in (sc.get("modes_view").get("tiles") as Dictionary).values():   # one that is shut or used up only tells its rules
		if tile.can_start and (_only_card.is_empty() or tile.title_label.text.contains(_only_card)): starters.append(tile)
	var btns: Array[Button] = _buttons(sc, null).filter(func(b: Button) -> bool: return not starters.has(b))
	_home_actions += 1
	if _home_actions > 30 and rng.randf() < 0.12:
		_prepare_run()
		sc.call("_refresh_hero_and_stage")   # the banner and CURSED follow the stage just picked
		var s: Button = starters[0] if rng.randf() < 1.0 - _mode_share else starters[1 + rng.randi() % (starters.size() - 1)]
		_home_actions = 0
		sc.call("switch_tab", "HOME" if s == starters[0] or s == cursed else "MODES")   # the tab first: a mode card is hidden until MODES shows
		if s.is_visible_in_tree() and not s.disabled:
			press(s, "home-start")
		return
	if not btns.is_empty():
		press(btns[rng.randi() % btns.size()], "home")


var _only_card: String = OS.get_environment("AUTOPLAY_CARD").to_upper()   # e.g. SURVIVAL: the Modes runs start from that card only
var _mode_share: float = clampf(float(OS.get_environment("AUTOPLAY_MODES")) if OS.has_environment("AUTOPLAY_MODES") else 0.25, 0.0, 1.0)   # how often a run starts from a Modes card


## A random hero, stage and (for the samurai) loadout before PLAY.
func _prepare_run() -> void:
	var d: Dictionary = _n("SaveManager").get("data")
	var heroes: Array = d["roster"]["unlockedHeroes"]
	d["roster"]["selectedHeroId"] = str(heroes[rng.randi() % heroes.size()])
	d["progression"]["selectedChapter"] = 1 + rng.randi() % 5
	if rng.randf() < 0.75: d["torches"] = Torches.fresh()   # else a run may find none left: the board of the Torches, its ad or its X
	d["progression"]["selectedStage"] = 1 + rng.randi() % (10 if int(d["progression"]["selectedChapter"]) == 1 else 5)
	var stm: Node = _n("SkillTreeManager")
	var hid: String = str(d["roster"]["selectedHeroId"])
	if bool(stm.call("has_tree", hid)):
		var tdef: Dictionary = stm.call("get_tree_def", hid)
		for nd: Dictionary in (tdef.get("nodes", []) as Array):
			if rng.randf() < 0.7:
				stm.call("unlock", hid, str(nd.get("id", "")))
		for sid: String in (stm.call("get_unlocked_skill_ids", hid) as Array[String]):
			if rng.randf() < 0.5:
				stm.call("toggle_equip", hid, sid)
	count("run:" + hid)


# --- Battle -------------------------------------------------------------------

func _battle(sc: Node) -> void:
	if _fsm == null:
		for n: Node in sc.find_children("*", "BattleFSM", true, false):
			_fsm = n as BattleFSM
		_hud = sc.get_node_or_null("HUD")
		if _fsm == null or _hud == null:
			return
	if _blocker != null:
		if _act_cd <= 0.0:
			_act_cd = rng.randf_range(0.25, 0.6)
			var mb: Array[Button] = _buttons(sc, _blocker)
			if not mb.is_empty():
				press(_weighted(mb, _modal_weight), "battle-modal")
		return
	if _fsm.current_state != _last_st:
		_last_st = _fsm.current_state
		if _last_st == BattleFSM.State.ENEMY_TELEGRAPH: _act_n += 1
	match _fsm.current_state:
		BattleFSM.State.PLAYER_DECISION:
			BotBattle.decide(self, _hud)
		BattleFSM.State.ENEMY_HIT_RESOLVE:
			_defend()


func _defend() -> void:
	var hits: Array = _fsm.active_attack.get("hits", [])
	var hi: int = _fsm.hit_index
	if hi >= hits.size():
		return
	var key: String = "%d#%s#%d" % [_act_n, str(_fsm.active_attack.get("id", "")), hi]
	if not _planned.has(key):
		var hit: Dictionary = hits[hi]
		var impact: float = float(hit.get("impactTimeMs", 600))
		var act: String = "PARRY" if bool(hit.get("canParry", true)) else "DODGE"
		var roll: float = rng.randf()
		if roll < 0.08: act = ""                                   # no tap at all
		elif roll < 0.16: act = "DODGE" if act == "PARRY" else "PARRY"   # the wrong button
		var at: float = impact + float(TimingController.AIM_MS.get(act, 0.0)) + rng.randfn(0.0, _sigma)
		if rng.randf() < 0.06 and int(hit.get("feintOffsetMs", 0)) > 0:
			at = impact - float(hit.get("feintOffsetMs", 0))         # bitten by the feint
		_planned[key] = {"at": at, "act": act, "done": false}
	var p: Dictionary = _planned[key]
	if bool(p["done"]) or str(p["act"]).is_empty():
		return
	if float(_fsm.get("_state_elapsed_ms")) >= float(p["at"]):
		p["done"] = true
		var btn: Button = _hud.get("parry_btn" if str(p["act"]) == "PARRY" else "dodge_btn") as Button
		if btn != null and btn.is_visible_in_tree():
			press(btn, "defend")
