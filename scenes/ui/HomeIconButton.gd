class_name HomeIconButton
extends Button
## Framed button: an icon in the middle, a small caption along the bottom edge (over the foot of the icon), an optional sub label and a red notification dot. `frame_name` is a
## ButtonKit family or role ("slate" is the Home hub's riveted frame): selected it is the ember nav tab, `set_ready` turns it gold;
## disabled, it shows the locked face and its icon and caption dim.

const CAPTION_FOOT: float = 16.0   # the caption ends this far above the button's foot (the stone rim)

@export var icon_name: String = "gift"
@export var caption: String = ""
@export var icon_px: int = 72
@export var font_size: int = 22
@export var frame_name: String = "btn"

## The main button of its row: a warm light behind the icon that never goes out (the HOME tab).
@export var lit: bool = false

var icon_view: TextureRect
var sub_label: Label
var dot: TextureRect
var _selected: bool = false
var _ready_on: bool = false
var _sparks: Node


func _ready() -> void:
	text = ""
	focus_mode = Control.FOCUS_NONE
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_apply_frames()
	if lit: add_child(_glow())
	icon_view = UiKit.icon_rect(icon_name, icon_px)
	var ir: TextureRect = icon_view
	ir.set_anchors_preset(Control.PRESET_CENTER)
	var up: float = 0.0 if caption.is_empty() else float(font_size) * 0.55   # as near the middle as the caption lets it
	ir.offset_left = -icon_px * 0.5; ir.offset_right = icon_px * 0.5
	ir.offset_top = -icon_px * 0.5 - up; ir.offset_bottom = icon_px * 0.5 - up
	add_child(ir)
	var words := VBoxContainer.new()
	words.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	words.offset_left = 4.0; words.offset_right = -4.0; words.offset_bottom = -CAPTION_FOOT
	words.alignment = BoxContainer.ALIGNMENT_END
	words.add_theme_constant_override("separation", -4)
	words.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(words)
	if not caption.is_empty():
		var lbl := Label.new()
		lbl.text = caption
		lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		UiKit.style_label(lbl, font_size, UiKit.CREAM, 7)
		words.add_child(lbl)
	sub_label = Label.new()
	sub_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sub_label.visible = false
	UiKit.style_label(sub_label, maxi(16, font_size - 4), UiKit.GOLD, 4)
	words.add_child(sub_label)
	dot = TextureRect.new()
	dot.texture = UiKit.dot_texture()
	dot.texture_filter = UiKit.ICON_FILTER
	dot.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	dot.custom_minimum_size = Vector2(36.0, 36.0)
	dot.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	dot.offset_left = -40.0
	dot.offset_top = 4.0
	dot.offset_right = -4.0
	dot.offset_bottom = 40.0
	dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dot.visible = false
	add_child(dot)


func _glow() -> TextureRect:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
	g.colors = PackedColorArray([Color(1.0, 0.82, 0.42, 0.85), Color(1.0, 0.55, 0.18, 0.4), Color(1.0, 0.4, 0.1, 0.0)])
	var t := GradientTexture2D.new()
	t.gradient = g; t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5); t.fill_to = Vector2(1.0, 0.5)
	t.width = 48; t.height = 48   # shown large with hard pixels, like the rest of the art
	var r := TextureRect.new()
	r.name = "Glow"
	r.texture = t
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	r.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	r.offset_left = 14.0; r.offset_right = -14.0; r.offset_top = 14.0; r.offset_bottom = -14.0
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r


func set_selected(on: bool) -> void:
	_selected = on
	_apply_frames()


## A reward waits behind this button: a gold frame with twinkles (slate frames only).
func set_ready(on: bool) -> void:
	if on == _ready_on:
		return
	_ready_on = on
	_apply_frames()
	if on:
		_sparks = UiLive.Twinkle.new()
		add_child(_sparks)
	elif _sparks != null:
		_sparks.queue_free()
		_sparks = null
		queue_redraw()


func set_sub_text(txt: String) -> void:
	sub_label.text = txt
	sub_label.visible = not txt.is_empty()


func _apply_frames() -> void:
	ButtonKit.set_faces(self, "nav_active" if _selected else ("gold" if _ready_on else frame_name))
