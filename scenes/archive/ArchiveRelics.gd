class_name ArchiveRelics
extends ArchivePage
## The RELICS of the ARCHIVE (data/archive.json `relics`): the one picked over the candle plinth with where it comes from, and all of them as a grid under it.
## A Relic not found yet is a dark shape without a name.

const COLUMNS: int = 4
const GAP: float = 14.0
const CELL: float = 208.0          # on a 16:9 screen; a longer one makes them larger
const WORDS: float = 370.0         # the name and the story

var cells: Dictionary = {}         # Relic id -> its RelicCell
var picked: String = ""

var _box: Control
var _back: HomeDais
var _front: HomeDais
var _pic: TextureRect
var _name: Label
var _story: Label
var _says: Control


func open_for(_section: String) -> void:
	_build_page("RELICS")
	_box = Control.new()
	_box.name = "Altar"
	_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(_box)
	_back = HomeDais.new(false)
	_pic = UiKit.icon_rect("star", 320)
	_pic.custom_minimum_size = Vector2.ZERO
	_front = HomeDais.new(true)
	_name = ArchiveKit.title("", 60, 0.0, true)
	_name.name = "RelicName"
	_story = ArchiveArt.text("", 34, UiKit.CREAM, true, true)
	_story.name = "Story"
	_story.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	_says = ArchiveKit.boxed(_story)
	for c: Node in [_back, _pic, _front, _name, _says]: _box.add_child(c)
	for id: String in ArchiveBook.ids("RELICS"):
		var c := RelicCell.new()
		c.name = "Row_%s" % id
		c.set_relic(id, -1)
		c.pressed.connect(pick.bind(id))
		_box.add_child(c)
		cells[id] = c
	_box.resized.connect(_place)
	var found: Array = cells.keys().filter(func(id: String) -> bool: return ArchiveBook.is_open("RELICS", id))
	pick(str(cells.keys()[0] if found.is_empty() else found[0]))


func _process(delta: float) -> void:
	_back.step(delta)
	_front.step(delta)


func pick(id: String) -> void:
	picked = id
	var open: bool = ArchiveBook.is_open("RELICS", id)
	var d: Dictionary = RelicVault.def(id)
	for k: String in cells: (cells[k] as RelicCell).set_selected(k == id)
	_pic.texture = UiKit.big_icon(str(d.get("icon", "star")))
	_pic.modulate = Color.WHITE if open else RelicCell.NOT_FOUND
	_name.text = str(d.get("name", "")) if open else "???"
	UiKit.fit_font(_name, 980.0, 60, 36)
	_story.text = ArchiveBook.relic_story(id) if open else "NOT FOUND YET"
	_story.add_theme_color_override("font_color", UiKit.CREAM if open else UiTokens.TEXT_MUTED)


func _place() -> void:
	var w: float = _box.size.x
	var rows: int = ceili(float(cells.size()) / COLUMNS)
	var cell: float = minf(CELL * clampf(_box.size.y / 1700.0, 0.9, 1.17), (w - GAP * float(COLUMNS - 1)) / COLUMNS)
	var top: float = _box.size.y - float(rows) * (cell + GAP) + GAP
	var left: float = (w - float(COLUMNS) * (cell + GAP) + GAP) * 0.5
	var i: int = 0
	for c: RelicCell in cells.values():
		@warning_ignore("integer_division")
		ArchiveKit.put(c, left + float(i % COLUMNS) * (cell + GAP), top + float(i / COLUMNS) * (cell + GAP), cell, cell)
		i += 1
	var room: float = top - 24.0 - WORDS            # what the plinth and the Relic have
	var k: float = clampf(room / 690.0, 0.55, 1.3)
	var feet := Vector2(w * 0.5, room * 0.5 + 175.0 * k)
	_back.place(feet, k)
	_front.place(feet, k)
	ArchiveKit.put(_pic, feet.x - 220.0 * k, feet.y - 460.0 * k, 440.0 * k, 440.0 * k)
	UiKit.fit_font(_name, w - 40.0, 60, 36)
	ArchiveKit.put(_name, 0.0, room, w, 80.0)
	ArchiveKit.put(_says, 50.0, room + 88.0, w - 100.0, WORDS - 88.0)
