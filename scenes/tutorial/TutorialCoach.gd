class_name TutorialCoach
extends Control
## The teaching fight (ExpeditionManager mode "TUTORIAL"; data/tutorial.json `fight`): one lesson after the other on a real fight that cannot be lost. In the hero's turn only the
## button of the lesson can be pressed; the enemy's first blows halt just before they land until the right answer comes, then he strikes at full speed. Between them no touch
## counts at all (TutorialGuard). A step with `tell` only shows something and goes on with a tap. Nothing is counted or paid.

signal finished(skipped: bool)

const DATA: String = "res://data/tutorial.json"
const STILL: float = 0.001        # the fight's speed while it waits: not 0, what is timed in real time divides by it
const SLOW: float = 0.4           # just before the halt
const SLOW_MS: int = 300
const HALT_MS: int = 42           # before the blow: a press then is a Perfect one
const END_SECS: float = 1.5
const COLOURS: Dictionary = {"PARRY": Color("ffd35a"), "DODGE": Color("ff6a6a")}

static var _cfg: Dictionary = {}

var index: int = 0
var fsm: BattleFSM
var veil: TutorialVeil
var line: TutorialLine
var skip_btn: SlateButton
var guard: TutorialGuard
var tell: TutorialTell
var halted: bool = false
var tries: int = 0                # failures of the lesson "alone"
var _hud: BattleHUD
var _hurt: bool = false           # a blow of this attack landed
var _answered: int = -1           # the hit a halt has been answered for
var _after: String = ""
var _over: float = -1.0
var _repeat: bool = false         # the enemy comes again: the hero's turn is passed over


static func cfg() -> Dictionary:
	if _cfg.is_empty(): _cfg = (JSON.parse_string(FileAccess.get_file_as_string(DATA)) as Dictionary)["fight"] as Dictionary
	return _cfg


static func on() -> bool:
	var em: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("ExpeditionManager")
	return em != null and bool(em.get("active_run")) and str(em.get("mode")) == "TUTORIAL"


static func node() -> Dictionary:
	return {"type": "BATTLE", "role": "NORMAL", "enemyId": str(cfg()["enemy"]), "statScale": 1.0, "hpScale": 1.0, "atkScale": float(cfg()["atkScale"]), "shieldLayers": 0}


static func attach(hud: BattleHUD) -> TutorialCoach:
	var c := TutorialCoach.new()
	c.name = "TutorialCoach"
	c._hud = hud
	c.fsm = hud.fsm
	hud.add_child(c)
	hud.move_child(c, hud._pause.get_index())   # over the fight and its buttons, under the pause
	return c


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	veil = TutorialVeil.new(); veil.name = "Veil"
	add_child(veil)
	line = TutorialLine.new(); line.name = "Line"
	add_child(line)
	skip_btn = SlateButton.new().setup("SKIP", "", "slate", 28)
	skip_btn.name = "SkipBtn"
	skip_btn.pressed.connect(func() -> void: _hud._pause.open(); _hud._pause._show_confirm())
	add_child(skip_btn)
	veil.free = [skip_btn, _hud._pause.button] as Array[Control]
	guard = TutorialGuard.new(); guard.name = "Guard"; guard.coach = self; guard.free = veil.free
	tell = TutorialTell.new(); tell.coach = self
	add_child(guard); add_child(tell); guard.tapped.connect(tell.tap)
	_hud._pause.say_leave("SKIP THE TUTORIAL?", "You can play it again from the settings.", "SKIP", "KEEP LEARNING")
	_hud._pause.exit_confirmed.disconnect(_hud._on_home_pressed)
	_hud._pause.exit_confirmed.connect(_leave.bind(true))
	_hud.get_node("BottomPanel").find_child("SkipTurnBtn", true, false).set("visible", false)
	_arm()
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("battle_state_changed", _on_state)
	bus.connect("defense_resolved", _on_defense)
	bus.connect("player_action_started", _on_action)
	get_viewport().size_changed.connect(_place)
	_place()


func _exit_tree() -> void: Engine.time_scale = 1.0; _sounds(1.0)


## The enemy is fitted to the hero as he is (a replay late in the game), the hero has his first three skills.
func _arm() -> void:
	var atk: float = float(fsm.player_stats.get("attack", fsm.player_stats.get("atk", 50.0)))
	fsm.enemy_max_hp = maxi(100, roundi(atk * float(cfg()["hpPerAtk"])))
	fsm.enemy_hp = fsm.enemy_max_hp
	fsm.enemy_max_break = int(cfg()["maxBreak"])
	_hud.enemy_hp_bar.max_value = fsm.enemy_max_hp; _hud._prev_enemy_hp = fsm.enemy_hp
	_hud._enemy_fx.reset(fsm.enemy_hp); _hud._refresh_enemy_hp_text()
	_emit("enemy_break_changed", [0, fsm.enemy_max_break])


## What is heard goes at the speed of the fight: a blow that halts halts with its sound, and lands with it.
func _sounds(speed: float) -> void:
	var am: Node = get_tree().root.get_node("AudioManager")
	(am.get("pace") as SfxPace).run(am.get("_sfx_pool") as Array[AudioStreamPlayer], speed)


func _place() -> void:
	var p: Rect2 = _hud._pause.button.get_global_rect()
	skip_btn.size = Vector2(190.0, 84.0)
	skip_btn.global_position = Vector2(p.position.x - 14.0 - 190.0, p.position.y + (p.size.y - 84.0) * 0.5)


func step() -> Dictionary: return (cfg()["steps"] as Array)[index] as Dictionary if index < (cfg()["steps"] as Array).size() else {}
func _emit(sig: String, args: Array) -> void: get_tree().root.get_node("EventBus").callv("emit_signal", [sig] + args)


func _next() -> void:
	_after = str(step().get("after", ""))
	index += 1; tries = 0; _repeat = false
	veil.close()


func _process(delta: float) -> void:
	var real: float = delta / maxf(Engine.time_scale, STILL)
	veil.step(real); line.step(real)
	if get_tree().paused:
		if halted: Engine.time_scale = 1.0   # the pause menu moves at its own pace
		return
	if _over >= 0.0:
		_over -= real
		if _over < 0.0: _leave(false)
		return
	var s: Dictionary = step()
	if s.is_empty(): return
	TutorialNeeds.hold_break(self)
	if str(s["turn"]) == "HERO": _hero(s, real)
	else: _foe(s)


# ------------------------------------------------------------------ the hero's turn

func _hero(s: Dictionary, real: float) -> void:
	if fsm.current_state != BattleFSM.State.PLAYER_DECISION or not _hud.decision_box.is_visible_in_tree(): _talk(_after); return
	var at: Array[Rect2] = []
	for k: Variant in s["press"]:
		for b: Button in _buttons(str(k)): at.append(b.get_global_rect())
	var shows: bool = bool(s.get("tell", false))
	if at.is_empty() and not shows: return
	_after = ""
	var lit: Array[Rect2] = []
	for k: Variant in s.get("light", []): lit.append(_light(str(k)))
	veil.framed = shows
	veil.open(at, lit, 0.62)
	_talk(str(s["text"]))
	if shows: tell.step(real, line, size.x)


## Where a finger may land now: the lesson's buttons once it has begun, and in the lesson "alone" both answers while the enemy strikes.
func open_now() -> Array[Rect2]:
	if veil.visible: return veil.holes if veil.is_read() else [] as Array[Rect2]
	var out: Array[Rect2] = []
	if _free_blow(): for k: Variant in step()["press"]: for b: Button in _buttons(str(k)): out.append(b.get_global_rect())
	return out


func defends(act: String) -> bool:
	return (halted and veil.is_read() or _free_blow()) and act in (step().get("press", []) as Array)


## The lesson "alone", at full speed: not when the fight is going to halt for him after all.
func _free_blow() -> bool:
	return bool(step().get("alone", false)) and tries < int(cfg()["help"]) and fsm.current_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]


func _buttons(key: String) -> Array[Button]:
	var out: Array[Button] = []
	match key:
		"PARRY": out.append(_hud.parry_btn)
		"DODGE": out.append(_hud.dodge_btn)
		"EXECUTE":
			var e: Button = _hud.decision_box.find_child("ExecuteBtn", true, false) as Button
			if e != null and e.is_visible_in_tree(): out.append(e)
		"SKILLS":
			for id: String in _hud._skill_btn_map:
				if id != str(fsm.hero_data.get("basicAttackId", "")): out.append((_hud._skill_btn_map[id] as Dictionary)["btn"] as Button)
		_: if _hud._skill_btn_map.has(key): out.append((_hud._skill_btn_map[key] as Dictionary)["btn"] as Button)
	return out


func _light(key: String) -> Rect2:
	return ((_hud.get_node("BottomPanel/ApRow") as Control) if key == "ap" else (_hud.enemy_break_bar.get_parent() as Control)).get_global_rect().grow(8.0)


func _on_action(_skill: String, counter: bool) -> void:
	var s: Dictionary = step()
	if counter or s.is_empty() or str(s["turn"]) != "HERO": return
	if bool(s.get("breaks", false)): fsm.enemy_break = fsm.enemy_max_break - 1   # the first blow of any skill breaks him
	if "EXECUTE" in (s["press"] as Array): fsm.enemy_hp = mini(fsm.enemy_hp, maxi(2, fsm.enemy_max_hp / 20))   # the ultimate ends it
	_next()


# ------------------------------------------------------------------ the enemy's turn

func _on_state(state: int) -> void:
	halted = false; _answered = -1; _sounds(1.0)
	var s: Dictionary = step()
	if state == BattleFSM.State.BATTLE_VICTORY:
		veil.close(); _talk(""); skip_btn.visible = false; _over = END_SECS
		return
	if s.is_empty(): return
	if state == BattleFSM.State.TURN_START and not fsm.is_player_turn:
		if not fsm._stunned["enemy"]: fsm.enemy_break = clampi(fsm.enemy_break, 0, fsm.enemy_max_break * 85 / 100)
		if str(s["turn"]) == "FOE": fsm.active_attack = _attack(s); _hurt = false
	elif state == BattleFSM.State.PLAYER_DECISION:
		_heal()
		if str(s["turn"]) == "FOE":   # not answered yet: he comes again at once
			_hud._turn_plate.holds(-1); _hud.decision_box.visible = false
			_repeat = true; fsm.skip_turn.call_deferred()
			return
		TutorialNeeds.meet(self, s)
	elif state in [BattleFSM.State.POST_ACTION_CHECK, BattleFSM.State.PLAYER_COUNTERATTACK] and str(s["turn"]) == "FOE" and not fsm.is_player_turn and fsm.hit_index >= 0:
		_judge(state)


func _attack(s: Dictionary) -> Dictionary:
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary).get("id", "")) != str(s["attack"]): continue
		var out: Dictionary = (a as Dictionary).duplicate(true)
		if bool(s.get("red", false)):
			out["name"] = "THE GROUND BURNS!"
			out["hits"] = [{"telegraphCueMs": 500, "impactTimeMs": 1500, "damageMultiplier": 0.9, "canParry": false, "canDodge": true, "statusEffect": null, "hazard": true}]   # the floor burns under him (HazardFx): what comes from below cannot be parried
		return fsm.moves.shaped(fsm, out)
	return fsm.active_attack


## The attack is over: the lesson is learned when no blow landed.
func _judge(state: int) -> void:
	if state == BattleFSM.State.POST_ACTION_CHECK and _hurt: tries += 1; return
	_next()


func _foe(s: Dictionary) -> void:
	if halted: fsm.timing.forgive()   # the wrong button, or one pressed too soon, must not lock the right one while time stands still
	var alone: bool = bool(s.get("alone", false))
	var stops: bool = bool(s.get("stop", false)) or alone and tries >= int(cfg()["help"])
	if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and stops and _answered != fsm.hit_index:
		var left: int = int((((fsm.active_attack["hits"] as Array)[fsm.hit_index]) as Dictionary)["impactTimeMs"]) - fsm._state_elapsed_ms
		if left <= HALT_MS:
			halted = true
			Engine.time_scale = STILL; _sounds(0.0)
			var at: Array[Rect2] = []
			for k: Variant in s["press"]:
				for b: Button in _buttons(str(k)): at.append(b.get_global_rect())
			veil.open(at, [_hud.state_banner_bg.get_global_rect()] as Array[Rect2], 0.4, COLOURS[str((s["press"] as Array)[0])] as Color)
			_talk(str(s["text"]) if not alone else str(s["again"]))
			return
		if left <= SLOW_MS: Engine.time_scale = minf(Engine.time_scale, SLOW); _sounds(SLOW)
	if fsm.current_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE] and alone: _talk(str(s["again"]) if tries > 0 else str(s["text"]))
	else: _talk(_after)


func _on_defense(result: String, _damage: int) -> void:
	_answered = fsm.hit_index; _sounds(1.0)
	if halted:
		halted = false; veil.close()
		if Engine.time_scale <= STILL * 2.0: Engine.time_scale = 1.0   # the clash may have set its own beat already
	if result == "HIT": _hurt = true; _heal()


## He never falls: healed before the fight looks at him.
func _heal() -> void:
	if fsm.player_hp > fsm.player_max_hp * 45 / 100: return
	fsm.player_hp = fsm.player_max_hp
	_emit("unit_hp_changed", [true, fsm.player_hp, fsm.player_max_hp])


# ------------------------------------------------------------------ words and the end

## The line stands in the sky, under the name of the enemy's move and over both heads.
func _talk(txt: String) -> void: line.say(txt, _hud.state_banner_bg.get_global_rect().end.y + 14.0, size.x)


func _leave(skipped: bool) -> void:
	set_process(false)
	Engine.time_scale = 1.0; _sounds(1.0)
	finished.emit(skipped)
	get_tree().root.get_node("ExpeditionManager").set("active_run", false)
	get_tree().change_scene_to_file(TutorialFlow.after_fight(skipped))
