class_name PickTiles
extends HBoxContainer
## A choice as tiles side by side, one of them lit (the settings: 30 or 60 pictures a second): an icon and a word each. `apply(index)` runs when
## the player picks another one.

const HEIGHT: float = 128.0

var tiles: Array[Button] = []


## `options`: [icon or "", text] each.
static func make(options: Array, picked: int, apply: Callable) -> PickTiles:
	var row := PickTiles.new()
	row.add_theme_constant_override("separation", 20)
	for i: int in options.size():
		var b := Button.new()
		b.name = "Pick%d" % i
		b.focus_mode = Control.FOCUS_NONE
		b.custom_minimum_size = Vector2(0.0, HEIGHT)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ButtonKit.card(b, "a tile of a choice: the picked one is lit")
		var hb := HBoxContainer.new()
		hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		hb.alignment = BoxContainer.ALIGNMENT_CENTER
		hb.add_theme_constant_override("separation", 14)
		hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(hb)
		if not str(options[i][0]).is_empty(): hb.add_child(UiKit.icon_rect(str(options[i][0]), 84))
		var l: Label = ArchiveArt.text(str(options[i][1]), 44, UiTokens.GOLD_LIGHT)
		UiTokens.style(l, "title", UiTokens.GOLD_LIGHT)
		l.add_theme_font_size_override("font_size", 44)
		hb.add_child(l)
		b.pressed.connect(func() -> void:
			if bool(b.get_meta(&"btn_selected", false)): return
			row.light(i)
			apply.call(i))
		row.tiles.append(b)
		row.add_child(b)
	row.light(picked)
	return row


func light(picked: int) -> void:
	for i: int in tiles.size():
		var on: bool = i == picked
		tiles[i].set_meta(&"btn_selected", on)
		for state: String in ["normal", "hover", "pressed", "hover_pressed"]: tiles[i].add_theme_stylebox_override(state, StoneFrame.make("card_pick" if on else "slot"))
		(tiles[i].get_child(0) as Control).modulate = Color.WHITE if on else Color(0.58, 0.58, 0.64)
