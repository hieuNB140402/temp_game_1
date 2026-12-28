class_name RulesGuide
extends Control
## The first fight that has a rule of its own (a stage's miasma, fog or sky, a mode's rules): as the hero's turn begins the screen goes dark but for the RulesButton, and
## one line says what it is. Nothing else takes a finger but the pause; the rules open with that press, and the guide is never seen again (`seen` in the save's `tutorial`).

const LOOK: String = "RULES"
const WORDS: String = "This place has a rule of its own. Tap the scroll to read it."

var veil: TutorialVeil
var line: TutorialLine
var _hud: BattleHUD
var _btn: RulesButton
var _read: bool = false


static func attach(hud: BattleHUD, btn: RulesButton) -> void:
	if not btn.visible or not TutorialFlow.fresh(LOOK) or hud.get_node_or_null("RulesGuide") != null: return
	var g := RulesGuide.new()
	g.name = "RulesGuide"; g._hud = hud; g._btn = btn
	hud.add_child(g)
	if hud._pause != null: hud.move_child(g, hud._pause.get_index())   # over the fight and its buttons, under the pause


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	veil = TutorialVeil.new(); veil.name = "Veil"
	add_child(veil)
	line = TutorialLine.new(); line.name = "Line"
	line.process_mode = Node.PROCESS_MODE_INHERIT
	add_child(line)
	veil.free = [_hud._pause.button] as Array[Control]
	_btn.pressed.connect(_on_read)


func _on_read() -> void:
	if _read: return
	_read = true
	TutorialFlow.saw(LOOK)
	veil.close(); line.visible = false
	queue_free()


func _process(delta: float) -> void:
	veil.step(delta); line.step(delta)
	var now: bool = _btn.is_visible_in_tree() and _hud.fsm.current_state == BattleFSM.State.PLAYER_DECISION and _hud.decision_box.is_visible_in_tree()
	if not now: veil.close(); line.say("", 0.0, size.x); return
	var r: Rect2 = (_btn.get_node("Face") as Control).get_global_rect().grow(8.0)
	veil.open([r] as Array[Rect2], [] as Array[Rect2], 0.66)
	line.say(WORDS, _hud.state_banner_bg.get_global_rect().end.y + 14.0, size.x)   # in the sky, as in the teaching fight: over both heads
