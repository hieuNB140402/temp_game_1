class_name TutorialGuard
extends Control
## Over the whole teaching fight, from its first frame to its last: every touch and key ends here but for what the lesson asks for at this moment (TutorialCoach.open_now)
## and for `free` (pause, skip). A press between two lessons once passed the next one unseen, or left the hero in a missed parry while the fight stood still.

signal tapped

var coach: TutorialCoach
var free: Array[Control] = []


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	process_mode = Node.PROCESS_MODE_ALWAYS


func _ready() -> void: set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _has_point(p: Vector2) -> bool:
	var at: Vector2 = p + global_position
	for r: Rect2 in coach.open_now(): if r.has_point(at): return false
	for c: Control in free: if is_instance_valid(c) and c.is_visible_in_tree() and c.get_global_rect().has_point(at): return false
	return true


func _gui_input(e: InputEvent) -> void:
	accept_event()
	if e is InputEventMouseButton and (e as InputEventMouseButton).pressed and (e as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT: tapped.emit()


## The keys that defend (BattleHUD._unhandled_input) go the same way as the fingers.
func _input(e: InputEvent) -> void:
	var act: String = "DODGE" if e.is_action("ui_left") else ("PARRY" if e.is_action("ui_right") or e.is_action("ui_accept") else "")
	if act.is_empty() or get_tree().paused or e is InputEventMouse or e is InputEventScreenTouch: return
	if not coach.defends(act): get_viewport().set_input_as_handled()
