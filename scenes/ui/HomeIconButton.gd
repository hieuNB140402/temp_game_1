class_name HomeIconButton
extends Button
## Framed pixel button: an icon with an optional caption under it, an optional sub label (AFK gold) and a red notification dot.

@export var icon_name: String = "gift"
@export var caption: String = ""
@export var icon_px: int = 72
@export var font_size: int = 22
@export var frame_name: String = "btn"

var sub_label: Label
var dot: TextureRect
var _selected: bool = false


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
	vb.offset_bottom = -12.0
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
	dot.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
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


func set_sub_text(txt: String) -> void:
	sub_label.text = txt
	sub_label.visible = not txt.is_empty()


func _apply_frames() -> void:
	var base: String = "nav_active" if _selected else frame_name
	add_theme_stylebox_override("normal", UiKit.frame_box(base))
	add_theme_stylebox_override("hover", UiKit.frame_box(base))
	add_theme_stylebox_override("pressed", UiKit.frame_box("btn_press"))
	add_theme_stylebox_override("disabled", UiKit.frame_box("btn_press"))
	add_theme_stylebox_override("focus", StyleBoxEmpty.new())
