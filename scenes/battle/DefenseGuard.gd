class_name DefenseGuard
extends Control
## The face of the recovery on DODGE and PARRY (TimingController.RECOVERY_MS): after a press that met nothing both buttons go dark and the light comes back
## from the bottom up; when it reaches the top the hero can defend again. One on each button; draws only while the hero recovers.

const DARK: Color = Color(0.03, 0.03, 0.04, 0.72)
const CUT: float = 14.0

var fsm: BattleFSM
var _left: float = 0.0
var _edge: Color = Color.WHITE


static func attach(btn: Button, battle: BattleFSM, edge: Color) -> void:
	btn.action_mode = BaseButton.ACTION_MODE_BUTTON_PRESS   # the moment of the touch counts, not the moment the finger lifts
	var g := DefenseGuard.new()
	g.name = "Guard"; g.fsm = battle; g._edge = edge
	g.mouse_filter = Control.MOUSE_FILTER_IGNORE
	btn.add_child(g)
	g.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _process(_delta: float) -> void:
	var left: float = fsm.timing.recovery_left(int(fsm.get("_state_elapsed_ms"))) if fsm != null and fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE else 0.0
	if left != _left:
		_left = left
		queue_redraw()


func _draw() -> void:
	if _left <= 0.0 or size.y < 40.0: return
	var y: float = roundf(lerpf(6.0, size.y - 6.0, _left))   # the dark part hangs from the top and shrinks up
	var x: float = size.x - 6.0
	var tb := TriBatch.new()
	tb.poly(PackedVector2Array([Vector2(6.0 + CUT, 6.0), Vector2(x - CUT, 6.0), Vector2(x, 6.0 + CUT), Vector2(x, maxf(y, 6.0 + CUT)), Vector2(6.0, maxf(y, 6.0 + CUT)), Vector2(6.0, 6.0 + CUT)]), PackedColorArray([DARK]))
	tb.poly(PackedVector2Array([Vector2(6.0, y - 5.0), Vector2(x, y - 5.0), Vector2(x, y), Vector2(6.0, y)]), PackedColorArray([Color(_edge, 0.9)]))
	tb.flush(get_canvas_item())
