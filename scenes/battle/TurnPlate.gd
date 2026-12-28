class_name TurnPlate
extends Control
## The breather between the enemy's turn and the hero's: a "YOUR TURN" plate glides across the skill area, stops in the middle and glides off (SECS in all);
## it comes once both fighters are back in their places, and
## the skills show, and can be pressed, only after it. So a finger still tapping PARRY never lands on a skill. An extra action has no plate: no enemy came first.
## The other way round after the hero's turn: "ENEMY TURN", blood red, glides by from the right for the length of the FSM's rest (EnemyMoves.REST_MS); then DODGE and PARRY show.

signal done
signal glides   # YOUR TURN comes in now: both fighters are home (StageTollHud)

const SECS: float = 1.2
const IN_SECS: float = 0.28
const OUT_SECS: float = 0.26
const PLATE_H: float = 150.0      # the ribbon at four times its art (StoneSkin.ribbon_rect)
const ENDS: float = 134.0         # its split ends reach this far out on each side
const WIDE: float = 860.0         # on a fold or a tablet it keeps its shape instead of filling the panel
const HOME_MAX_SECS: float = 1.5   # the longest it waits for them

var _due: bool = true   # the enemy acted (or the fight just began) since the last plate
var _on: bool = false   # up, or about to be
var _foe: bool = false   # whose plate that is
var _tw: Tween
var _halted: bool = false   # stopped with the fight (stop): the skills stay off until the next fight begins
var _plate: PanelContainer
var _hud: BattleHUD
var _word: Label


static func attach(hud: BattleHUD) -> TurnPlate:
	var t := TurnPlate.new()
	t.name = "TurnPlate"; t._hud = hud
	hud.get_node("BottomPanel").add_child(t)
	return t


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	offset_left = 18.0; offset_right = -18.0; offset_top = 130.0; offset_bottom = -20.0   # under the AP row
	clip_contents = true
	gui_input.connect(func(ev: InputEvent) -> void:   # a tap hurries a hero who is still coming in
		if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed: UnitEntrance.hurry(_hud))
	mouse_filter = Control.MOUSE_FILTER_STOP   # swallows the taps meant for PARRY
	visible = false
	_plate = PanelContainer.new()
	_plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var face: ChamferBox = ButtonKit.box("secondary").duplicate() as ChamferBox   # dark stone and a gold rim: a sign, not a button
	face.cut = 26.0; face.fill_top = Color("26221f"); face.fill_bottom = Color("131110"); face.rim_w = 5.0
	face.rim = Color("a87a2c"); face.rim_light = Color("f0c766"); face.rim_dark = Color("5a3d14"); face.inner = Color(1.0, 0.8, 0.4, 0.22); face.grain = 0.5; face.skin = "ribbon"
	_plate.add_theme_stylebox_override("panel", face)
	add_child(_plate)
	var l := Label.new()
	_word = l
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", 76)
	l.add_theme_color_override("font_outline_color", Color("2a0d04"))
	l.add_theme_constant_override("outline_size", 14)
	_plate.add_child(l)



## Called with every battle state. True while the plate keeps the skills off the screen.
## `foe`: a TURN_START of the enemy's own turn (not in practice).
func holds(state: int, foe: bool = false) -> bool:
	if state == BattleFSM.State.BATTLE_INIT: _halted = false
	if _halted: return true   # a counter still landing may bring the hero's turn back
	if state in [BattleFSM.State.BATTLE_INIT, BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]: _due = true
	if state != BattleFSM.State.PLAYER_DECISION:
		if _tw != null: _tw.kill(); _tw = null
		_on = foe and state == BattleFSM.State.TURN_START; _foe = _on; visible = false
		if _on: _run.call_deferred(true)   # a staggered enemy loses his turn in the same breath: no plate then
		return false
	if _due: _due = false; _on = true; _foe = false; _run()
	return _on


## The turn was given up: the plate comes with the next one, also when the enemy had none in between.
func again() -> void: _due = true


## The hero's turn comes with a toll of the place first (StageToll): the plate glides over it, so the skills come no later. False: no plate now, the fight has stopped.
func turn_first() -> bool:
	if _halted: return false
	if _tw != null: _tw.kill(); _tw = null
	_due = false; _on = true; _foe = false; _run()
	return true


## The fight stopped on its own (a broken bounty): no turn comes, so the plate goes at once and the skills stay hidden.
func stop() -> void:
	if _tw != null: _tw.kill(); _tw = null
	_on = false; _due = false; _halted = true; visible = false


func _run(foe: bool = false) -> void:
	if not _on or foe != _foe: return   # a staggered enemy's plate, put off a moment, must not come over the hero's
	visible = true; _plate.visible = false
	while foe and _on and is_inside_tree() and not _hud.fsm.moves.change.is_empty(): await get_tree().process_frame   # he takes his second form first
	if not foe:
		for i: int in range(2):
			if not is_inside_tree(): return   # the fight was left meanwhile
			await get_tree().process_frame   # a scene that has just loaded has one very long frame: it would swallow the plate
		while _on and is_inside_tree() and UnitEntrance.busy(_hud): await get_tree().process_frame   # they come in first
		var waited: float = 0.0
		while _on and is_inside_tree() and not _all_home() and waited < HOME_MAX_SECS:   # it is his turn once the enemy stands in his place again, and he in his
			await get_tree().process_frame
			waited += get_process_delta_time()   # the fight's time: a parry's freeze does not count
	if not _on or not is_inside_tree(): return
	if not foe: glides.emit()
	_word.text = "ENEMY TURN" if foe else "YOUR TURN"
	_word.add_theme_color_override("font_color", Color("ff8a78") if foe else Color("ffdc8a"))
	_plate.self_modulate = Color(1.9, 0.62, 0.56) if foe else Color.WHITE   # the same stone, blood red
	var dir: float = -1.0 if foe else 1.0
	var secs: float = float(EnemyMoves.REST_MS) / 1000.0 - 0.03 if foe else SECS
	var into: float = 0.18 if foe else IN_SECS
	var out: float = 0.17 if foe else OUT_SECS
	if _tw != null: _tw.kill()
	_plate.visible = true
	var w: float = maxf(size.x, 400.0)
	_plate.size = Vector2(minf(w - ENDS * 2.0, WIDE), PLATE_H)
	var mid: float = roundf((w - _plate.size.x) * 0.5)
	_plate.position = Vector2(mid - dir * (w + mid), roundf((size.y - PLATE_H) * 0.42))
	_tw = create_tween().set_ignore_time_scale(not foe)   # a slow-motion beat must not stretch the wait; the enemy's keeps the fight's own clock
	_tw.tween_property(_plate, "position:x", mid - dir * 10.0, into).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	_tw.tween_property(_plate, "position:x", mid + dir * 10.0, secs - into - out)   # it hangs there, barely drifting
	_tw.tween_property(_plate, "position:x", mid + dir * w * 1.05, out).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
	_tw.tween_callback(func() -> void:
		_tw = null; _on = false; visible = false
		if not foe: done.emit())


func _all_home() -> bool:
	for who: UnitActor in [_hud.enemy_actor, _hud.hero_actor]:
		if who.position.distance_to(who._home_pos) > 3.0 or who._action_tween != null and who._action_tween.is_running(): return false
	return true
