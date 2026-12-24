class_name ArchiveTab
extends Control
## The ARCHIVE tab: a list of stone rows, one under the other, one for each section of data/archive.json, with its picture, how much of it is open and a red dot
## while a reward waits. A section not built yet is a dead card that says COMING SOON. A tap is `section_pressed`; MainHome opens the shelf.

signal section_pressed(section: String)
signal back_pressed

const PICTURE: float = 144.0   # the owner's cards (ui/archive/card_*); the painted ones fill their square, so they are drawn smaller
const PAINTED: float = 130.0
const ROW_H: float = 192.0

var cards: Dictionary = {}   # section id -> Button

var _counts: Dictionary = {}
var _dots: Dictionary = {}


func _ready() -> void:
	var vb := VBoxContainer.new()
	vb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vb.offset_left = 28.0; vb.offset_right = -28.0; vb.offset_top = 24.0; vb.offset_bottom = -20.0
	vb.add_theme_constant_override("separation", 26)
	add_child(vb)
	vb.add_child(TabHeader.with_back("ARCHIVE", back_pressed.emit))
	var scroll := ScrollContainer.new()   # a short screen scrolls the rows
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(scroll)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.size_flags_vertical = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 12)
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
	b.custom_minimum_size = Vector2(0.0, ROW_H)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.size_flags_vertical = Control.SIZE_EXPAND_FILL
	b.disabled = not open
	b.pressed.connect(func() -> void: section_pressed.emit(id))
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	row.offset_left = 60.0; row.offset_right = -60.0
	row.add_theme_constant_override("separation", 34)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(row)
	var pic := TextureRect.new()
	pic.texture = ArchiveArt.card_tex(str(sec.get("icon", "")))
	pic.texture_filter = UiKit.ICON_FILTER
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	var slot := CenterContainer.new()
	slot.custom_minimum_size = Vector2(PICTURE, PICTURE)
	slot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pic.custom_minimum_size = Vector2.ONE * (PICTURE if str(sec.get("icon", "")).begins_with("card_") else PAINTED)
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	slot.add_child(pic)
	row.add_child(slot)
	var col := VBoxContainer.new()
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", 4)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(col)
	col.add_child(ArchiveArt.text(str(sec.get("title", "")), 38, UiKit.GOLD, false))
	var count: Label = ArchiveArt.text("" if open else "COMING SOON", 28, UiKit.CREAM, false)
	col.add_child(count)
	var go := TextureRect.new()
	go.texture = UiKit.chevron(1)
	go.texture_filter = UiKit.ICON_FILTER
	go.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	go.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	go.custom_minimum_size = Vector2(44.0, 44.0)
	go.mouse_filter = Control.MOUSE_FILTER_IGNORE
	go.visible = open
	row.add_child(go)
	_dots[id] = ArchiveArt.dot(b, false)
	ButtonKit.set_faces(b, "slate")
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
