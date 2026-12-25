class_name ArchiveTab
extends PosterPage
## The ARCHIVE: the sections of data/archive.json as posters in four groups, on a page that scrolls (PosterPage). A poster is one button (ModeTile): its name,
## its emblem and how much of it is open; a red gem hangs on it while a reward waits. A section not built yet is dark and says COMING SOON. A tap is
## `section_pressed`; MainHome opens it.

signal section_pressed(section: String)

const GROUPS: Array = [   # the line of a group, then its rows
	["THE LIVING AND THE DEAD", [["MONSTERS"], ["HEROES"]]],
	["LEGENDS", [["CHRONICLE", "RELICS"]]],
	["DEEDS", [["FEATS", "RECORDS"]]],
	["THE CRAFT OF WAR", [["PRACTICE", "LEXICON"]]],
]


func _ready() -> void:
	_build_page("ARCHIVE", "ArchiveScroll")
	var defs: Dictionary = {}
	for v: Variant in ArchiveBook.cfg().get("sections", []) as Array: defs[str((v as Dictionary)["id"])] = v
	for g: Array in GROUPS:
		_head(str(g[0]))
		for ids: Array in g[1] as Array:
			var row: Array[ModeTile] = []
			for id: String in ids: row.append(_tile(defs[id] as Dictionary))
			_tiles(row)
	_zoom()
	visibility_changed.connect(func() -> void: if is_visible_in_tree(): refresh())
	refresh()


func _tile(sec: Dictionary) -> ModeTile:
	var id: String = str(sec["id"])
	var tile: ModeTile = ModeTile.new().setup(id, str(sec.get("icon", "")), str(sec.get("title", "")))
	tile.set_shut("" if bool(sec.get("open", false)) else "COMING SOON")
	tile.disabled = not tile.can_start
	tile.pressed.connect(func() -> void: section_pressed.emit(id))
	return tile


func refresh() -> void:
	for tile: ModeTile in tiles.values():
		if not tile.can_start: continue
		var n: String = count(tile.mode)
		tile.set_marks([[tile.icon_name, n]] if not n.is_empty() else [])
		tile.call_out(tile.mode in ["MONSTERS", "HEROES", "FEATS"] and ArchiveBook.has_waiting(tile.mode))


## What of a section is open or done, "8/13"; the fights won for the RECORDS; nothing for PRACTICE.
static func count(id: String) -> String:
	var done: int = 0
	var all: int = 0
	match id:
		"MONSTERS", "HEROES", "RELICS": return "%d/%d" % [ArchiveBook.open_count(id), ArchiveBook.ids(id).size()]
		"CHRONICLE":
			for p: Variant in ArchiveBook.cfg().get("chronicle", []) as Array:
				all += 1
				if ArchiveBook.is_told(p as Dictionary): done += 1
			return "%d/%d" % [done, all]
		"FEATS":
			for f: String in ArchiveBook.ids(id):
				for g: Variant in ArchiveBook.goals(id, f):
					all += 1
					if ArchiveBook.is_reached(f, g as Dictionary): done += 1
			return "%d/%d" % [done, all]
		"LEXICON":
			for group: Variant in ArchiveBook.cfg().get("lexicon", []) as Array: all += ((group as Dictionary)["entries"] as Array).size()
			return str(all)
		"RECORDS": return UiKit.fmt_int(ArchiveBook.stat("wins"))
	return ""
