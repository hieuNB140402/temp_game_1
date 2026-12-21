class_name SlateButton
extends Button
## A button with an optional icon and a label side by side. `family` picks the ButtonKit face: a role (primary, reward, secondary,
## danger, special) or an older family name (slate, gold, nav_active, play, violet); disabled, it shows the locked face and its icon
## and label dim. `set_dot` shows the red notification dot in its corner.

var label: Label

var _icon: TextureRect
var _dot: TextureRect


func setup(text_: String, icon_name: String = "", family: String = "slate", font_size: int = 26) -> SlateButton:
	focus_mode = Control.FOCUS_NONE
	ButtonKit.set_faces(self, family)
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.offset_left = 8.0; hb.offset_right = -8.0
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_theme_constant_override("separation", 10)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(hb)
	if not icon_name.is_empty():
		_icon = UiKit.icon_rect(icon_name, 48)
		_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
		hb.add_child(_icon)
	label = Label.new()
	label.text = text_
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(label, font_size, UiKit.CREAM, 5)
	hb.add_child(label)
	_dot = TextureRect.new()
	_dot.texture = UiKit.dot_texture()
	_dot.texture_filter = UiKit.ICON_FILTER
	_dot.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_dot.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_dot.offset_left = -38.0; _dot.offset_top = 2.0; _dot.offset_right = -2.0; _dot.offset_bottom = 38.0
	_dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dot.visible = false
	add_child(_dot)
	return self


func set_family(family: String) -> void:
	ButtonKit.set_faces(self, family)


func set_dot(on: bool) -> void:
	_dot.visible = on
