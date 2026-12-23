class_name ArchiveShelf
extends GearSheet
## One section of the ARCHIVE as a full screen: a cell for every enemy or hero (portrait in its rank colour, name, how often beaten or how many
## wins, a red dot while a reward waits). An enemy not met yet is a black shape; a tap on an open cell reads its page (ArchiveEntry).

var section: String = "MONSTERS"
var practice: bool = false   # the PRACTICE section: the same enemies, a tap picks what to train (ArchiveDrill)

var _grid: GridContainer


func open_for(new_section: String) -> void:
	practice = new_section == "PRACTICE"
	section = "MONSTERS" if practice else new_section
	_build_screen("PRACTICE" if practice else ("MONSTERS" if section == "MONSTERS" else "CHARACTERS"))
	_grid = GridContainer.new()
	_grid.columns = 2
	_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_grid.add_theme_constant_override("h_separation", 16)
	_grid.add_theme_constant_override("v_separation", 16)
	body.add_child(StoneScroll.make(_grid))
	refresh()


func refresh() -> void:
	for c: Node in _grid.get_children():
		_grid.remove_child(c)
		c.queue_free()
	for id: String in ArchiveBook.ids(section): _grid.add_child(_cell(id))


func _cell(id: String) -> Button:
	var open: bool = ArchiveBook.is_open(section, id)
	var unit: Dictionary = ArchiveBook.unit(section, id)
	var b := Button.new()
	b.name = "Cell_%s" % id
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(0.0, 392.0)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.disabled = not open
	b.pressed.connect(func() -> void: read(id))
	var col := VBoxContainer.new()
	col.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	col.offset_left = 22.0; col.offset_right = -22.0; col.offset_top = 22.0; col.offset_bottom = -22.0
	col.add_theme_constant_override("separation", 4)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(col)
	var pic: Panel = ArchiveArt.portrait(section, id, str(unit.get("rank", "")), open)
	pic.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.add_child(pic)
	var known: bool = open or section == "HEROES"
	var name_lbl: Label = ArchiveArt.text(Loc.up(str(unit.get("name", ""))) if known else "???", 28, UiKit.GOLD if open else Color(0.72, 0.72, 0.78))
	col.add_child(name_lbl)
	UiKit.fit_font(name_lbl, 380.0, 28, 20)
	var sub: String = "NOT MET YET" if section == "MONSTERS" else "NOT UNLOCKED"
	if open: sub = Loc.t("DEFEATED: %s") % UiKit.fmt_int(ArchiveBook.kills(id)) if section == "MONSTERS" else Loc.t("WINS: %s") % UiKit.fmt_int(ArchiveBook.wins(id))
	if open and practice: sub = "TAP TO TRAIN"
	col.add_child(ArchiveArt.text(sub, 24, UiKit.CREAM if open else Color(0.62, 0.62, 0.7)))
	ArchiveArt.dot(b, open and not practice and not ArchiveBook.waiting(section, id).is_empty())
	ButtonKit.set_faces(b, "slate")
	return b


func read(id: String) -> void:
	if practice:
		var drill := ArchiveDrill.new()
		add_child(drill)
		drill.open_for(id)
		return
	var page := ArchiveEntry.new()
	add_child(page)
	page.closed.connect(refresh)
	page.open_for(section, id)
