class_name CurrencyChip
extends PanelContainer
## Top-bar currency pill: a pixel icon (or any Control, e.g. EmberIcon) and a value label.

var value_label: Label


func setup(icon_control: Control, value_color: Color) -> CurrencyChip:
	add_theme_stylebox_override("panel", UiKit.frame_box("chip", 3, 6))
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 6)
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	add_child(hb)
	hb.add_child(icon_control)
	value_label = Label.new()
	value_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	value_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	value_label.clip_text = true
	UiKit.style_label(value_label, 30, value_color, 5)
	hb.add_child(value_label)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return self


func set_value(txt: String) -> void:
	value_label.text = txt
