class_name TurnPlate
extends Control
## The breather between the enemy's turn and the hero's: a "YOUR TURN" plate glides across the skill area, stops in the middle and glides off (SECS in all);
## the skills show, and can be pressed, only after it. So a finger still tapping PARRY never lands on a skill. An extra action has no plate: no enemy came first.

signal done

const SECS: float = 1.0
const IN_SECS: float = 0.28
const OUT_SECS: float = 0.26
const PLATE_H: float = 190.0

var _due: bool = true   # the enemy acted (or the fight just began) since the last plate
var _on: bool = false   # up, or about to be
var _tw: Tween
var _halted: bool = false   # stopped with the fight (stop): the skills stay off until the next fight begins
var _plate: PanelContainer


static func attach(hud: BattleHUD) -> TurnPlate:
	var t := TurnPlate.new()
	t.name = "TurnPlate"
	hud.get_node("BottomPanel").add_child(t)
	return t


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	offset_left = 34.0; offset_right = -34.0; offset_top = 170.0; offset_bottom = -34.0   # inside the stone frame, under the AP line
	clip_contents = true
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
	l.text = "YOUR TURN"
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", 76)
	l.add_theme_color_override("font_color", Color("ffdc8a"))
	l.add_theme_color_override("font_outline_color", Color("2a0d04"))
	l.add_theme_constant_override("outline_size", 14)
	_plate.add_child(l)


## Called with every battle state. True while the plate keeps the skills off the screen.
func holds(state: int) -> bool:
	if state == BattleFSM.State.BATTLE_INIT: _halted = false
	if _halted: return true   # a counter still landing may bring the hero's turn back
	if state in [BattleFSM.State.BATTLE_INIT, BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]: _due = true
	if state != BattleFSM.State.PLAYER_DECISION:
		if _tw != null: _tw.kill(); _tw = null
		_on = false; visible = false
		return false
	if _due: _due = false; _on = true; _run()
	return _on


## The fight stopped on its own (a broken bounty): no turn comes, so the plate goes at once and the skills stay hidden.
func stop() -> void:
	if _tw != null: _tw.kill(); _tw = null
	_on = false; _due = false; _halted = true; visible = false


func _run() -> void:
	visible = true; _plate.visible = false
	for i: int in range(2): await get_tree().process_frame   # a scene that has just loaded has one very long frame: it would swallow the plate
	if not _on: return
	if _tw != null: _tw.kill()
	_plate.visible = true
	var w: float = maxf(size.x, 400.0)
	_plate.size = Vector2(w * 0.76, PLATE_H)
	var mid: float = roundf((w - _plate.size.x) * 0.5)
	_plate.position = Vector2(-w, roundf((size.y - PLATE_H) * 0.42))
	_tw = create_tween().set_ignore_time_scale(true)   # a slow-motion beat must not stretch the wait
	_tw.tween_property(_plate, "position:x", mid - 10.0, IN_SECS).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	_tw.tween_property(_plate, "position:x", mid + 10.0, SECS - IN_SECS - OUT_SECS)   # it hangs there, barely drifting
	_tw.tween_property(_plate, "position:x", w * 1.05, OUT_SECS).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
	_tw.tween_callback(func() -> void:
		_tw = null; _on = false; visible = false
		done.emit())
