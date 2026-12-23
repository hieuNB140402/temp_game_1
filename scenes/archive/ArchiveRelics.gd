class_name ArchiveRelics
extends GearSheet
## The RELICS of the ARCHIVE (data/archive.json `relics`): where each one comes from. A Relic not found yet is a black shape without a name.


func open_for(_section: String) -> void:
	_build_screen("RELICS")
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.mouse_filter = Control.MOUSE_FILTER_PASS
	list.add_theme_constant_override("separation", 14)
	body.add_child(StoneScroll.make(list))
	for id: String in ArchiveBook.ids("RELICS"): list.add_child(_row(id))


func _row(id: String) -> PanelContainer:
	var open: bool = ArchiveBook.is_open("RELICS", id)
	var d: Dictionary = RelicVault.def(id)
	var p := PanelContainer.new()
	p.name = "Row_%s" % id
	p.mouse_filter = Control.MOUSE_FILTER_PASS
	p.custom_minimum_size = Vector2(0.0, 150.0)
	var box: ChamferBox = RankStyle.frame(Color(str(d.get("tint", "#ffffff"))) if open else RankStyle.NONE)
	box.content_margin_left = 22.0; box.content_margin_right = 22.0; box.content_margin_top = 16.0; box.content_margin_bottom = 18.0
	p.add_theme_stylebox_override("panel", box)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 22)
	p.add_child(hb)
	var pic: TextureRect = ArchiveArt.icon(str(d.get("icon", "star")), 96.0)
	pic.modulate = Color.WHITE.lerp(Color(str(d.get("tint", "#ffffff"))), 0.35) if open else Color(0.0, 0.0, 0.0, 0.75)
	hb.add_child(pic)
	var vb := VBoxContainer.new()
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 4)
	hb.add_child(vb)
	vb.add_child(ArchiveArt.text(str(d.get("name", "")) if open else "???", 32, UiKit.GOLD if open else Color(0.72, 0.72, 0.78), false, true))
	vb.add_child(ArchiveArt.text(ArchiveBook.relic_story(id) if open else "NOT FOUND YET", 28 if open else 24, UiKit.CREAM if open else Color(0.62, 0.62, 0.7), false, true))
	return p
