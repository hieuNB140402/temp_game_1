class_name ArchiveLexicon
extends GearSheet
## The EFFECT DICTIONARY of the ARCHIVE (data/archive.json `lexicon`): the basics of a fight, then every buff and debuff with its icon.


func open_for(_section: String) -> void:
	_build_screen("EFFECT DICTIONARY")
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.mouse_filter = Control.MOUSE_FILTER_PASS
	list.add_theme_constant_override("separation", 18)
	body.add_child(StoneScroll.make(list))
	for g: Variant in ArchiveBook.cfg().get("lexicon", []) as Array:
		list.add_child(ArchiveArt.text(Loc.up(str((g as Dictionary)["title"])), 36, UiKit.EMBER, false))
		for e: Variant in (g as Dictionary)["entries"] as Array: list.add_child(_row(e as Dictionary))


func _row(e: Dictionary) -> HBoxContainer:
	var hb := HBoxContainer.new()
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_theme_constant_override("separation", 20)
	hb.add_child(ArchiveArt.icon(str(e.get("kind", e.get("icon", "star"))), 72.0))
	var vb := VBoxContainer.new()
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_theme_constant_override("separation", 0)
	hb.add_child(vb)
	vb.add_child(ArchiveArt.text(str(e["name"]), 30, UiKit.GOLD, false, true))
	vb.add_child(ArchiveArt.text(str(e["text"]), 27, UiKit.CREAM, false, true))
	return hb
