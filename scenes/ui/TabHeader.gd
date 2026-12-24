class_name TabHeader
extends RefCounted
## Shared tab title: a pixel icon (none when the name is empty: the Shop, the Archive) and the title on a gothic plaque.


static func make(icon_name: String, title: String) -> Control:
	var hb := HBoxContainer.new()
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_theme_constant_override("separation", 78)   # the ribbon reaches past its label: the icon stands clear of it
	if not icon_name.is_empty(): hb.add_child(UiKit.icon_rect(icon_name, 72))
	var l := Label.new()
	l.text = title
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	UiTokens.style(l, "title", UiTokens.GOLD_LIGHT)
	UiLive.plaque(l)
	hb.add_child(l)
	return hb


## The head of a screen opened from Home: BACK at the left, level with the title, which stays in the middle. It stands above what scrolls.
static func with_back(title: String, on_back: Callable) -> Control:
	var line := MarginContainer.new()
	line.name = "ScreenHead"
	line.add_child(make("", title))
	var corner := Control.new()   # free of the row's layout
	corner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.add_child(corner)
	var back: Button = HomeChrome.arrow(-1, "BackBtn")
	back.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	back.offset_right = UiTokens.TOUCH; back.offset_top = -UiTokens.TOUCH * 0.5; back.offset_bottom = UiTokens.TOUCH * 0.5
	back.pressed.connect(on_back)
	corner.add_child(back)
	return line
