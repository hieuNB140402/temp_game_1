class_name PracticeCoach
extends Control
## Practice from the ARCHIVE (ExpeditionManager mode "PRACTICE"): the enemy comes with the chosen attack again and again, the hero never acts, neither side ever dies,
## and a row of counters says how the defence goes. In place of the hero's turn it heals both sides, clears what the last attack left and sends the enemy
## again. SLOW runs the fight at SLOW_SPEED; leaving goes back to the ARCHIVE. Nothing here is counted or paid.

const Responsive = preload("res://scenes/ui/ResponsiveLayout.gd")
const SLOW_SPEED: float = 0.6
const REST_SECS: float = 0.55
const COUNTERS: Array = [["PARRY %d", "ffd35a"], ["DODGE %d", "ff6a6a"], ["PERFECT %d", "6bffeb"], ["MISSED %d", "b8b8c4"]]

static var _back: bool = false

var slow: bool = false
var counts: Array[int] = [0, 0, 0, 0]
var fsm: BattleFSM

var _hud: BattleHUD
var _attacks: Array[Dictionary] = []
var _labels: Array[Label] = []
var _slow_btn: SlateButton
var _wait: float = -1.0


## The node of a practice fight: `attack` is the name of the one to train, "" for all of them.
static func node(enemy_id: String, attack: String) -> Dictionary:
	return {"type": "BATTLE", "role": "NORMAL", "enemyId": enemy_id, "statScale": 1.0, "hpScale": 6.0, "atkScale": 1.0, "shieldLayers": 0, "practice": attack}


## The attacks that can be trained: not the ones that only answer a skill.
static func trainable(enemy: Dictionary) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for a: Variant in enemy.get("attacks", []) as Array:
		if not (a as Dictionary).has("reactTo"): out.append(a as Dictionary)
	return out


## Home asks once: was the last fight a practice?
static func came_back() -> bool:
	var was: bool = _back
	_back = false
	return was


static func attach(hud: BattleHUD) -> PracticeCoach:
	var c := PracticeCoach.new()
	c.name = "PracticeCoach"
	c._hud = hud
	c.fsm = hud.fsm
	hud.add_child(c)
	hud.move_child(c, hud.get_node("BottomPanel").get_index() + 1)   # part of the panel: every dialog, the pause one too, opens over it
	return c


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var em: Node = get_tree().root.get_node("ExpeditionManager")
	var want: String = str((em.call("get_current_node") as Dictionary).get("practice", ""))
	for a: Dictionary in trainable(fsm.enemy_data):
		if want.is_empty() or str(a.get("name", "")) == want: _attacks.append(a)
	fsm.enemy_hp_floor = 1   # a counter, reflected fire or a bleed that would kill it leaves 1 HP: a victory would end the practice
	fsm.toll.watched = false   # what an attack leaves is paid at once: he has no turn here in which it could show itself
	_hud._pause.ask_first = false
	_back = true
	_build()
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("battle_state_changed", _on_state)
	bus.connect("defense_resolved", _on_defense)
	_on_state(int(fsm.current_state))


func _exit_tree() -> void: Engine.time_scale = 1.0


func _build() -> void:
	var row := HBoxContainer.new()
	row.name = "Counters"
	row.add_theme_constant_override("separation", 8)
	add_child(row)
	for c: Array in COUNTERS:
		var l: Label = ArchiveArt.text("", 26, Color(str(c[1])))
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(l)
		_labels.append(l)
	_slow_btn = SlateButton.new().setup("SLOW", "hourglass", "slate", 26)
	_slow_btn.name = "SlowBtn"
	_slow_btn.pressed.connect(toggle_slow)
	add_child(_slow_btn)
	_show_counts()
	_place()
	get_viewport().size_changed.connect(_place)
	Responsive.on_safe_area_changed(self, _place)


## The counters stand where a run's chips are; the speed button is at the end of the AP row, where SKIP TURN
## would be (the hero never acts here).
func _place() -> void:
	var strip: Control = _hud._exp_overlay._strip_panel
	var row: Control = get_node("Counters") as Control
	row.position = Vector2(strip.offset_left, strip.offset_top)
	row.size = Vector2(strip.offset_right - strip.offset_left, strip.offset_bottom - strip.offset_top)
	var ap: Rect2 = (_hud.get_node("BottomPanel/ApRow") as Control).get_global_rect()
	_slow_btn.size = Vector2(320.0, 96.0)
	_slow_btn.global_position = Vector2(ap.end.x + 6.0 - 320.0, ap.get_center().y - 48.0)


func toggle_slow() -> void:
	slow = not slow
	_slow_btn.label.text = "FULL SPEED" if slow else "SLOW"
	Engine.time_scale = SLOW_SPEED if slow else 1.0


func _process(delta: float) -> void:
	if slow: Engine.time_scale = minf(Engine.time_scale, SLOW_SPEED)   # a hit-stop sets it back to 1
	if _wait < 0.0: return
	_wait -= delta
	if _wait < 0.0 and fsm.current_state == BattleFSM.State.PLAYER_DECISION: fsm.skip_turn()


func _on_state(state: int) -> void:
	if state != BattleFSM.State.PLAYER_DECISION: return
	_hud._turn_plate.holds(-1)   # no YOUR TURN and no skills: the hero only defends
	_hud.decision_box.visible = false
	_reset()
	_wait = REST_SECS


func _reset() -> void:
	(fsm._statuses["player"] as Array).clear()
	(fsm._statuses["enemy"] as Array).clear()
	fsm.passives = EnemyPassives.new(fsm.enemy_data)
	fsm.enemy_break = 0
	fsm.enemy_hp = fsm.enemy_max_hp
	fsm.moves.pending = {}
	_heal()
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.emit_signal("unit_hp_changed", false, fsm.enemy_hp, fsm.enemy_max_hp)
	bus.emit_signal("enemy_break_changed", 0, fsm.enemy_max_break)
	fsm.active_attack = fsm.moves.shaped(fsm, _attacks[randi() % _attacks.size()] as Dictionary)
	_dress()


## An enemy with two forms (Syzareth) trains each attack in the form that has it.
func _dress() -> void:
	var clip: String = str((fsm.enemy_data.get("change", {}) as Dictionary).get("clip", ""))
	var rv: RigView = _hud.enemy_actor.rig_view()
	if clip.is_empty() or rv == null: return
	if int(fsm.active_attack.get("phase", 1)) > 1: RigForm.wear(rv.rig, RigForm.second(rv.rig, clip))
	elif fsm.active_attack.has("maxPhase"): RigForm.wear(rv.rig, "total")


func _heal() -> void:
	var full: int = mini(fsm.player_max_hp, fsm.player_hp + fsm.mech.heal_room(fsm))   # Valeria's corrupted form stays at half
	if fsm.player_hp == full: return
	fsm.player_hp = full
	get_tree().root.get_node("EventBus").emit_signal("unit_hp_changed", true, fsm.player_hp, fsm.player_max_hp)


func _on_defense(result: String, _damage: int) -> void:
	if result.ends_with("PARRY"): counts[0] += 1
	elif result.ends_with("DODGE"): counts[1] += 1
	else: counts[3] += 1
	if result.begins_with("PERFECT"): counts[2] += 1
	if result == "HIT": _heal()   # before the fight looks whether he is dead
	_show_counts()


func _show_counts() -> void:
	for i: int in range(COUNTERS.size()): _labels[i].text = Loc.t(str((COUNTERS[i] as Array)[0])) % counts[i]
