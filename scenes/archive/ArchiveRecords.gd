class_name ArchiveRecords
extends GearSheet
## The RECORDS of the ARCHIVE: lifetime numbers of the fights, the modes' bests and how full the collection is.

const GROUPS: Array = [
	["IN BATTLE", [["Fights won", "wins"], ["Fights lost", "losses"], ["Fights without a scratch", "flawless"], ["Longest run of Perfects", "bestChain"], ["Biggest hit", "bestHit"], ["Parries", "parry"],
		["Perfect Parries", "perfectParry"], ["Dodges", "dodge"], ["Perfect Dodges", "perfectDodge"], ["Enemies Staggered", "stagger"], ["Executions", "execute"]]],
	["GAME MODES", [["Stages cleared", "stages"], ["Deepest floor of the Abyss", "abyss"], ["Best week in the Trial Tower", "trial"], ["Best wave in the Arena", "survival"]]],
	["COLLECTION", [["Monsters met", "MONSTERS"], ["Characters unlocked", "HEROES"], ["Relics found", "relics"]]],
]


func open_for(_section: String) -> void:
	_build_screen("RECORDS")
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.mouse_filter = Control.MOUSE_FILTER_PASS
	list.add_theme_constant_override("separation", 8)
	body.add_child(StoneScroll.make(list))
	for g: Array in GROUPS:
		list.add_child(ArchiveArt.text(str(g[0]), 36, UiKit.EMBER, false))
		for r: Array in g[1] as Array: list.add_child(_row(str(r[0]), value(str(r[1]))))


static func value(key: String) -> String:
	if key in ["MONSTERS", "HEROES"]: return "%d / %d" % [ArchiveBook.open_count(key), ArchiveBook.ids(key).size()]
	return UiKit.fmt_int(ArchiveBook.stat(key))


func _row(caption: String, shown: String) -> PanelContainer:
	var p := PanelContainer.new()
	p.mouse_filter = Control.MOUSE_FILTER_PASS
	var box: ChamferBox = RankStyle.frame(RankStyle.NONE)
	box.content_margin_left = 22.0; box.content_margin_right = 22.0; box.content_margin_top = 10.0; box.content_margin_bottom = 10.0
	p.add_theme_stylebox_override("panel", box)
	var hb := HBoxContainer.new()
	p.add_child(hb)
	hb.add_child(ArchiveArt.text(caption, 28, UiKit.CREAM, false, true))
	hb.add_child(ArchiveArt.text(shown, 30, UiKit.GOLD, false))
	return p
