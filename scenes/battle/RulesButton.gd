class_name RulesButton
extends Button
## The scroll beside the "?" of the Perfect bar, as large as it: a tap opens the rules of the fight (RunSheet.open_rules). It shows only where something
## rules the fight (RunBook.key). Its small red dot blinks until it is pressed, and again when the rules change (a new wave's affixes, a Curse taken).

const SIDE: float = 96.0       # what a finger may touch; the face on it is the "?"'s size
const DOT: float = 0.6         # of the game's red dot, which would hide so small a face

var _dot: RedDot
var _icon := TextureRect.new()
var _key: String = ""          # the rules on show
var _read: String = ""         # the ones that were read


func _init() -> void:
	name = "RulesBtn"
	focus_mode = Control.FOCUS_NONE
	visible = false
	custom_minimum_size = Vector2(SIDE, SIDE); size = custom_minimum_size
	set_meta(&"chamfer", true); set_meta(&"btn_role", "secondary")
	for st: String in ["normal", "hover", "pressed", "hover_pressed", "disabled", "focus"]: add_theme_stylebox_override(st, StyleBoxEmpty.new())
	var face := Control.new()
	face.name = "Face"
	face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	face.position = _face().position; face.size = _face().size
	add_child(face)
	_icon.texture = load(UiKit.RULES_PATH) as Texture2D
	_icon.texture_filter = UiKit.ICON_FILTER
	_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; _icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_icon.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 11)
	_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	face.add_child(_icon)
	_dot = RedDot.on(face, false)
	_dot.pivot_offset = Vector2(RedDot.SIDE * 0.5 + 6.0, RedDot.SIDE * 0.5 - 6.0); _dot.scale = Vector2.ONE * DOT


func _ready() -> void: _dot.blink()


static func _face() -> Rect2: return Rect2(Vector2((SIDE - PerfectChainBar.SIGN.x) * 0.5, SIDE - PerfectChainBar.SIGN.y), PerfectChainBar.SIGN)


func _draw() -> void:
	draw_style_box(ButtonKit.box("secondary", {DRAW_PRESSED: "pressed", DRAW_HOVER: "hover", DRAW_HOVER_PRESSED: "pressed"}.get(get_draw_mode(), "normal") as String), _face())


## Its face stands in line with the "?", which makes room for it.
func place(bar: PerfectChainBar) -> void:
	bar.make_room(visible)
	position = (bar.position + Vector2(PerfectChainBar.SIGNS_END - PerfectChainBar.SIGN.x, PerfectChainBar.SIGN_Y) - _face().position).round()


func show_run(em: Node) -> void:
	_key = RunBook.key(em)
	visible = not _key.is_empty()
	_dot.visible = _key != _read
	var bar: PerfectChainBar = get_parent().get_node_or_null("PerfectChain") as PerfectChainBar if get_parent() != null else null
	if bar != null: place(bar)


func open(hud: BattleHUD, em: Node) -> void:
	RunSheet.open_rules(hud, em)
	_read = _key; _dot.visible = false
