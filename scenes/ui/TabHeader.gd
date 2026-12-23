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
