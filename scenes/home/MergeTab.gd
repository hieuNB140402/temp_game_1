class_name MergeTab
extends RefCounted
## The tab of a group on the merge screen: the picture of its slot, the rank step and how many pieces it has.

const SIDE: Vector2 = Vector2(245.0, 108.0)


static func make(g: Dictionary, lit: bool, many: bool) -> Button:
	var key: String = str(g["key"])
	var b := Button.new()
	b.name = "Group_%s" % key.replace("|", "_")
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = SIDE - Vector2(20.0, 0.0) if many else SIDE   # the fifth shows its edge
	ButtonKit.set_faces(b, "nav_active" if lit else "slate")
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	row.offset_left = 22.0; row.offset_right = -18.0
	row.add_theme_constant_override("separation", 10)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(row)
	var pic: TextureRect = UiKit.icon_rect(str(GearInfo.SLOT_ICONS[g["slot"]]), 64)
	pic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(pic)
	var words := VBoxContainer.new()
	words.alignment = BoxContainer.ALIGNMENT_CENTER
	words.add_theme_constant_override("separation", -4)
	words.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(words)
	var up: String = RankStyle.GEAR_ORDER[RankStyle.gear_index(str(g["rank"])) + 1]
	words.add_child(ArchiveArt.text("%s > %s" % [g["rank"], up], 25, (GearInfo.RANK_COL.get(g["rank"], UiKit.CREAM) as Color).lightened(0.3), false))
	words.add_child(ArchiveArt.text("x%d" % (g["items"] as Array).size(), 25, UiKit.CREAM, false))
	return b
