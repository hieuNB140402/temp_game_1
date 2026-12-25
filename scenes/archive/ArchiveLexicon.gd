class_name ArchiveLexicon
extends ArchivePage
## The EFFECT DICTIONARY of the ARCHIVE (data/archive.json `lexicon`): every icon a fight shows, group by group, and last the passives of the gear
## (GearSignature.entries). A tap on one explains it on the card that stays over the list.

const CELL: float = 132.0
const GAP: float = 10.0
const CARD_H: float = 330.0

var cells: Array[ArchiveKit.Tap] = []
var entries: Array[Dictionary] = []

var _pic: TextureRect
var _name: Label
var _text: Label
var _says: Control
var _entry: Panel
var _grids: Array[GridContainer] = []


func open_for(_section: String) -> void:
	_build_page("EFFECT DICTIONARY")
	_entry = _card()
	body.add_child(_entry)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 10)
	body.add_child(StoneScroll.make(list))
	list.resized.connect(_columns.bind(list))
	for g: Variant in ArchiveBook.cfg().get("lexicon", []) as Array: _group(list, str((g as Dictionary)["title"]), (g as Dictionary)["entries"] as Array)
	_group(list, "Gear passives (S / SS / SSS)", GearSignature.entries())
	pick(0)


func pick(index: int) -> void:
	for i: int in cells.size(): cells[i].set_lit(i == index)
	var e: Dictionary = entries[index]
	_pic.texture = _picture(e)
	_name.text = str(e["name"])
	_text.text = str(e["text"])
	_fit()


## The words take what the picture leaves of the card, and shrink until they fit it.
func _fit() -> void:
	var room: float = _entry.size.x - 324.0 - 36.0
	if room < 200.0 or entries.is_empty(): return
	ArchiveKit.put(_name, 322.0, 36.0, room, 78.0)
	ArchiveKit.put(_says, 324.0, 120.0, room, 184.0)
	UiKit.fit_font(_name, room, 56, 30)
	var words: String = Loc.t(_text.text)
	var px: int = 36
	while px > 22 and _text.get_theme_font("font").get_multiline_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, room - 6.0, px).y > 176.0: px -= 1
	_text.add_theme_font_size_override("font_size", px)


## As many pictures to a row as the page is wide.
func _columns(list: Control) -> void:
	for g: GridContainer in _grids: g.columns = maxi(3, int((list.size.x + GAP) / (CELL + GAP)))


func _card() -> Panel:
	var p: Panel = ArchiveKit.card()
	p.name = "Entry"
	p.custom_minimum_size = Vector2(0.0, CARD_H)
	_pic = ArchiveKit.icon("star")
	ArchiveKit.put(_pic, 48.0, 50.0, 230.0, 230.0)
	_name = ArchiveKit.title("", 56)
	_text = ArchiveArt.text("", 36, UiKit.CREAM, false, true)
	_text.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	_text.add_theme_constant_override("line_spacing", -4)
	_says = ArchiveKit.boxed(_text)
	p.resized.connect(_fit)
	for c: Control in [_pic, _name, _says]: p.add_child(c)
	return p


func _group(list: VBoxContainer, caption: String, rows: Array) -> void:
	list.add_child(ArchiveKit.title(Loc.up(caption), 36, 900.0))
	var grid := GridContainer.new()
	grid.columns = 6
	_grids.append(grid)
	grid.add_theme_constant_override("h_separation", int(GAP))
	grid.add_theme_constant_override("v_separation", int(GAP))
	list.add_child(grid)
	for v: Variant in rows:
		var e: Dictionary = v as Dictionary
		var c := ArchiveKit.Tap.new("an entry of the dictionary")
		c.name = "Entry_%d" % entries.size()
		c.custom_minimum_size = Vector2(CELL, CELL)
		var pic: TextureRect = ArchiveKit.icon("star")
		pic.texture = _picture(e)
		c.add_child(pic)
		pic.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 20)
		c.pressed.connect(pick.bind(entries.size()))
		grid.add_child(c)
		cells.append(c)
		entries.append(e)


static func _picture(e: Dictionary) -> Texture2D:
	if e.has("item"): return load("res://assets/sprites/items/eq_%s.png" % e["item"]) as Texture2D
	return ArchiveArt.picture(str(e.get("kind", e.get("icon", "star"))))
