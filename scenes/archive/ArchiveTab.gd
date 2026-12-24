class_name ArchiveTab
extends Control
## The ARCHIVE: a tile for each section of data/archive.json, two in a row and all one size: a still poster, the name, how much of it is open and a red
## dot while a reward waits. The whole tile is the button. A section not built yet is dark and says COMING SOON. A tap is `section_pressed`; MainHome opens it.

signal section_pressed(section: String)
signal back_pressed

const SHEET: String = "res://assets/sprites/ui/archive_posters.png"   # art_src/ui_modes/archive_posters.py
const ORDER: Array[String] = ["MONSTERS", "HEROES", "CHRONICLE", "RELICS", "FEATS", "PRACTICE", "LEXICON", "RECORDS"]
const CELL: Vector2 = Vector2(160.0, 120.0)
const SHOWN: float = 116.0
const TILE_H: float = 372.0

var cards: Dictionary = {}   # section id -> Button

var _counts: Dictionary = {}
var _dots: Dictionary = {}


func _ready() -> void:
	var vb := VBoxContainer.new()
	vb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vb.offset_left = 28.0; vb.offset_right = -28.0; vb.offset_top = 24.0; vb.offset_bottom = -8.0
	vb.add_theme_constant_override("separation", 26)
	add_child(vb)
	vb.add_child(TabHeader.with_back("ARCHIVE", back_pressed.emit))
	var scroll := ScrollContainer.new()   # a short screen scrolls the rows
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(scroll)
	var list := GridContainer.new()
	list.columns = 2
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("h_separation", 16)
	list.add_theme_constant_override("v_separation", 16)
	scroll.add_child(list)
	for v: Variant in ArchiveBook.cfg().get("sections", []) as Array: list.add_child(_card(v as Dictionary))
	visibility_changed.connect(func() -> void: if is_visible_in_tree(): refresh())
	refresh()


func _card(sec: Dictionary) -> Button:
	var id: String = str(sec["id"])
	var open: bool = bool(sec.get("open", false))
	var b := Button.new()
	b.name = "Card_%s" % id
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(0.0, TILE_H)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.disabled = not open
	b.pressed.connect(func() -> void: section_pressed.emit(id))
	ButtonKit.set_faces(b, "slate")
	for state: String in ["normal", "hover", "pressed", "disabled", "hover_pressed"]:   # the thin frame of a card, as on MODES: the whole tile is the button
		b.add_theme_stylebox_override(state, get_theme_stylebox("panel", "Card"))
	b.button_down.connect(func() -> void: b.modulate = Color(0.72, 0.72, 0.78))
	b.button_up.connect(func() -> void: b.modulate = Color.WHITE)
	var poster: ModePoster = ModePoster.new().cut(SHEET, CELL, 4, ORDER.find(id), SHOWN)
	poster.set_open(open)
	b.add_child(poster)
	b.resized.connect(func() -> void: poster.position = Vector2((b.size.x - poster.size.x) * 0.5, (b.size.y - poster.size.y) * 0.5).round())
	var col := VBoxContainer.new()
	col.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	col.offset_left = 24.0; col.offset_right = -24.0; col.offset_bottom = -24.0
	col.alignment = BoxContainer.ALIGNMENT_END
	col.add_theme_constant_override("separation", 0)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(col)
	var title: Label = ArchiveArt.text(str(sec.get("title", "")), 38, UiTokens.GOLD_LIGHT)
	UiTokens.style(title, "title", UiTokens.GOLD_LIGHT)
	UiKit.fit_font(title, InfoCard.TEXT_W, title.get_theme_font_size("font_size"), 28)
	col.add_child(title)
	var count: Label = ArchiveArt.text("" if open else "COMING SOON", 26, UiKit.CREAM)
	col.add_child(count)
	_dots[id] = ArchiveArt.dot(b, false)
	cards[id] = b
	_counts[id] = count
	return b


func refresh() -> void:
	for id: String in _counts:
		if (cards[id] as Button).disabled: continue
		(_counts[id] as Label).text = _count(id)
		(_dots[id] as TextureRect).visible = id in ["MONSTERS", "HEROES", "FEATS"] and ArchiveBook.has_waiting(id)


func _count(id: String) -> String:
	match id:
		"MONSTERS": return Loc.t("%d / %d MET") % [ArchiveBook.open_count(id), ArchiveBook.ids(id).size()]
		"HEROES": return Loc.t("%d / %d UNLOCKED") % [ArchiveBook.open_count(id), ArchiveBook.ids(id).size()]
		"RELICS": return Loc.t("%d / %d FOUND") % [ArchiveBook.open_count(id), ArchiveBook.ids(id).size()]
		"CHRONICLE":
			var parts: Array = ArchiveBook.cfg().get("chronicle", []) as Array
			return Loc.t("%d / %d READ") % [parts.filter(func(p: Variant) -> bool: return ArchiveBook.is_told(p as Dictionary)).size(), parts.size()]
		"FEATS":
			var done: int = 0
			var all: int = 0
			for f: String in ArchiveBook.ids(id):
				for g: Variant in ArchiveBook.goals(id, f):
					all += 1
					if ArchiveBook.is_reached(f, g as Dictionary): done += 1
			return Loc.t("%d / %d DONE") % [done, all]
		"LEXICON":
			var n: int = 0
			for group: Variant in ArchiveBook.cfg().get("lexicon", []) as Array: n += ((group as Dictionary)["entries"] as Array).size()
			return Loc.t("%d ENTRIES") % n
		"PRACTICE": return "ONE ENEMY AT A TIME"
		"RECORDS": return "%s: %s" % [Loc.up("Fights won"), UiKit.fmt_int(ArchiveBook.stat("wins"))]
	return ""
