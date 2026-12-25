class_name SceneNote
extends GearSheet
## What a thing on a ScenePage is in full, opened by a tap on it: a line for each rule or condition (icon, name, what it does), what it pays, and a last word.


## `lines`: [icon, name, text] each; an empty icon is a plain line.
func open(title: String, colour: Color, lines: Array, pay: Dictionary = {}, foot: String = "") -> void:
	name = "SceneNote"
	_build_dialog(title, 940.0)
	title_lbl.add_theme_color_override("font_color", colour)
	UiKit.fit_font(title_lbl, 800.0, 40, 26)
	for l: Array in lines:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 20)
		body.add_child(row)
		if not str(l[0]).is_empty():
			var pic: TextureRect = UiKit.icon_rect(str(l[0]), 76)
			pic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			row.add_child(pic)
		var words := VBoxContainer.new()
		words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		words.add_theme_constant_override("separation", 0)
		row.add_child(words)
		if not str(l[1]).is_empty(): words.add_child(ArchiveArt.text(str(l[1]), 32, UiKit.GOLD, false, true))
		if not str(l[2]).is_empty(): words.add_child(ArchiveArt.text(str(l[2]), 28, UiKit.CREAM, false, true))
	if not pay.is_empty():
		var room := Control.new()
		room.custom_minimum_size.y = 84.0
		body.add_child(room)
		ScenePage.pay_row(room, pay, 30, Rect2()).set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	if not foot.is_empty(): body.add_child(ArchiveArt.text(foot, 28, UiKit.CYAN, true, true))
	var shut: SlateButton = _button("CLOSE", "slate", 96.0)
	shut.name = "CloseBtn"
	shut.pressed.connect(close)
	body.add_child(shut)
