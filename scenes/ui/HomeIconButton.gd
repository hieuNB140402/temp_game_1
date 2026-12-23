class_name HomeIconButton
extends Button
## Framed button: an icon with an optional caption under it, an optional sub label and a red notification dot. `frame_name` is a
## ButtonKit family or role ("slate" is the Home hub's riveted frame): selected it is the ember nav tab, `set_ready` turns it gold;
## disabled, it shows the locked face and its icon and caption dim.

@export var icon_name: String = "gift"
@export var caption: String = ""
@export var icon_px: int = 72
@export var font_size: int = 22
@export var frame_name: String = "btn"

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
	var vb := VBoxContainer.new()
	vb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vb.offset_left = 8.0
	vb.offset_right = -8.0
	vb.offset_top = 8.0
	vb.offset_bottom = -20.0
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 2)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(vb)
	var ir: TextureRect = UiKit.icon_rect(icon_name, icon_px)
	ir.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	vb.add_child(ir)
	if not caption.is_empty():
		var lbl := Label.new()
		lbl.text = caption
		lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		UiKit.style_label(lbl, font_size, UiKit.CREAM, 5)
		vb.add_child(lbl)
	sub_label = Label.new()
	sub_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sub_label.visible = false
	UiKit.style_label(sub_label, maxi(16, font_size - 4), UiKit.GOLD, 4)
	vb.add_child(sub_label)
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
