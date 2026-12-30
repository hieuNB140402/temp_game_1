class_name Ending
extends CanvasLayer
## The end of the campaign, after the king's own (KingDawn): the morning over the bridge and the swamp, through the gate that was barred from outside, over
## the vanguard that may sleep at last; then the hero who won, a part of his own, and the name of the game. It lies over the screen that plays it: the fight
## (RunEnd, once, at the first win of the last stage, when everything won is in the save already) or the chronicle (whenever he likes). SKIP asks once and ends all of it.

signal over

const PARTS: Dictionary = {
	"hero_aldric_veyr": ["end_morning", "end_gate", "end_aldric"],     # the vanguard is his: he is the one who lets it go
	"hero_hellfire_samurai": ["end_morning", "end_gate", "end_rest", "end_homura"],
	"hero_althea_cineris": ["end_morning", "end_gate", "end_rest", "end_althea"],
	"hero_valeria_veyr": ["end_morning", "end_gate", "end_rest", "end_valeria"],
}
const LAST: Vector2i = Vector2i(5, 5)

var scene: Cutscene
var board: StoryBoard
var _left: Array = []
var _root: Control
var _name: Label
var _under: CanvasItem


## `under`: what need not be drawn behind it (the fight).
static func play(from: Node, hero: String, under: CanvasItem = null) -> Ending:
	var e := Ending.new()
	e.name = "Ending"
	e.layer = 90
	e._left = (PARTS.get(hero, PARTS["hero_aldric_veyr"]) as Array).duplicate()
	e._under = under
	from.add_child(e)
	return e


## Is this win the first of the last stage? Asked before the win is written into the save.
static func due(stage_data: Dictionary, cleared: Dictionary) -> bool:
	return Vector2i(int(stage_data.get("chapter", 0)), int(stage_data.get("stage", 0))) == LAST and not cleared.has("%d:%d" % [LAST.x, LAST.y])


func _ready() -> void:
	_root = Control.new()
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_root)
	var back := ColorRect.new()
	back.color = Color("050408")
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_root.add_child(back)
	UiMotion.fade_in(_root, 0.5)
	get_tree().root.get_node("AudioManager").call("play_music", "theme")
	_next()


func _next() -> void:
	if _left.is_empty(): _done(); return
	if _under != null and _root.modulate.a >= 1.0: _under.visible = false
	scene = Cutscene.new().open(str(_left.pop_front()))
	_root.add_child(scene)
	scene.skip_pressed.connect(_ask)
	scene.titled.connect(_title)
	scene.finished.connect(func(skipped: bool) -> void:
		scene.queue_free(); scene = null
		if skipped: _left.clear()
		_next())


func _done() -> void:
	FxFlip.release()
	if _under == null: AssetLoad.run.clear()     # no fight holds them
	if is_instance_valid(_under): _under.visible = true
	over.emit()
	var tw: Tween = create_tween()
	tw.tween_property(_root, "modulate:a", 0.0, 0.35)
	tw.tween_callback(queue_free)


## In the light over the hero, as on the splash; it goes dark with the scene.
func _title() -> void:
	_name = Label.new()
	_name.text = "Sunless Duel"
	_name.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiTokens.style(_name, "display", Color("fff0c8"))
	_name.add_theme_font_size_override("font_size", int(minf(168.0, _root.size.x * 0.156)))
	_name.add_theme_color_override("font_outline_color", Color("2a1410"))
	_name.add_theme_constant_override("outline_size", 22)
	_name.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_name.modulate.a = 0.0
	scene.add_child(_name)
	scene.move_child(_name, scene.stage.get_index() + 1)     # under the dark at the end
	_name.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	_name.offset_top = _root.size.y * 0.3
	var sub: Label = _name.duplicate() as Label   # the full name is "Sunless Duel: Parry RPG"
	var px: int = _name.get_theme_font_size("font_size")
	sub.text = "Parry RPG"
	sub.add_theme_font_size_override("font_size", int(px * 0.45))
	sub.add_theme_color_override("font_color", Color("ffcf8a"))
	sub.add_theme_constant_override("outline_size", 14)
	sub.modulate.a = 1.0
	_name.add_child(sub)
	sub.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	sub.offset_top = px * 1.1; sub.offset_bottom = px * 1.7
	_name.create_tween().tween_property(_name, "modulate:a", 1.0, 1.6).set_trans(Tween.TRANS_SINE)


func _ask() -> void:
	if board != null or scene == null: return
	scene.hold(true)
	board = StoryBoard.new()
	_root.add_child(board)
	board.skip(false)
	board.picked.connect(func(i: int) -> void:
		board.queue_free(); board = null
		scene.hold(false)
		if i > 0: scene.end(true))


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST: _ask.call_deferred()   # not now: the tree takes no new child while a notification goes round
