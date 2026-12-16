class_name TabHeader
extends RefCounted
## Shared tab title: a pixel icon, the title in gold, and a bevelled underline.


static func make(icon_name: String, title: String) -> Control:
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 6)
	var hb := HBoxContainer.new()
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_theme_constant_override("separation", 14)
	hb.add_child(UiKit.icon_rect(icon_name, 72))
	var l := Label.new()
	l.text = title
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	UiKit.style_label(l, 52, UiKit.GOLD, 10)
	hb.add_child(l)
	box.add_child(hb)
	var line := ColorRect.new()
	line.color = Color(0.78, 0.55, 0.12)
	line.custom_minimum_size = Vector2(0.0, 4.0)
	box.add_child(line)
	return box
