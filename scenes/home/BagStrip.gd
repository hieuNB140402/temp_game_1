class_name BagStrip
extends Panel
## The bag at the foot of the HERO screen: its count, the best pieces that are not worn, and UPGRADE and MERGE under the thumb. VIEW ALL, or a tap
## anywhere on the card, pulls out the whole bag (BagDrawer). One row of pieces; a long screen gives it more rows (`tall_for`), so that the hero
## stays between his gear and his Relics.

signal open_pressed
signal item_pressed(instance_id: String)
signal upgrade_pressed
signal merge_pressed

const BARE: float = 234.0      # the card without its rows
const TOOLS: float = 106.0     # what UPGRADE and MERGE take of that
const COLUMNS: int = 6
const MAX_ROWS: int = 5
const EDGE: float = 22.0
const CELL_H: Vector2 = Vector2(144.0, 166.0)   # smallest, largest
const GAP: float = 14.0

var with_tools: bool = true   # false on the UPGRADE screen: a picker only, no UPGRADE and MERGE
var selected: String = ""      # the piece with the bright rim
var merge_btn: SlateButton
var _count: Label
var _view: SlateButton
var _cells: Array[GearCell] = []
var _none: Label
var _spare: Array[Dictionary] = []   # what is not worn, the best first
var _rows: int = 1


func _ready() -> void:
	add_theme_stylebox_override("panel", HomeChrome.make("plate"))
	gui_input.connect(func(ev: InputEvent) -> void:
		var tap: InputEventMouseButton = ev as InputEventMouseButton
		if tap == null or tap.button_index != MOUSE_BUTTON_LEFT: return
		if tap.pressed: UiTap.hold(self); UiPress.down(self); return
		UiTap.let_go(self); UiPress.up(self)
		if not tap.canceled: open_pressed.emit())
	var title: Label = ArchiveArt.text("INVENTORY", 38, UiTokens.GOLD_LIGHT, false)
	UiTokens.style(title, "title", UiTokens.GOLD_LIGHT)
	title.add_theme_font_size_override("font_size", 38)
	_count = ArchiveArt.text("", 30, UiTokens.TEXT_MUTED, false)
	var head := HBoxContainer.new()
	head.name = "Head"
	head.mouse_filter = Control.MOUSE_FILTER_IGNORE
	head.add_theme_constant_override("separation", 14)
	head.add_child(title)
	_count.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(_count)
	_view = SlateButton.new().setup("VIEW ALL", "", "slate", 24)
	_view.name = "ViewAllBtn"
	_view.custom_minimum_size = Vector2(210.0, 96.0)
	_view.pressed.connect(open_pressed.emit)
	head.add_child(_view)
	add_child(head)
	for i: int in range(COLUMNS * MAX_ROWS):
		var cell := GearCell.new()
		cell.pressed.connect(func() -> void: item_pressed.emit(cell.instance_id))
		add_child(cell)
		_cells.append(cell)
	_none = ArchiveArt.text("", 26, UiTokens.TEXT_MUTED)
	add_child(_none)
	if with_tools:
		var tools: Array[SlateButton] = make_tools(upgrade_pressed, merge_pressed)
		merge_btn = tools[1]
		for b: SlateButton in tools: add_child(b)
	resized.connect(_place)
	_place()


## UPGRADE and MERGE, the same two here and at the foot of the drawer.
static func make_tools(on_upgrade: Signal, on_merge: Signal) -> Array[SlateButton]:
	var out: Array[SlateButton] = []
	for t: Array in [["UpgradeBtn", "UPGRADE", "upgrade", "reward", on_upgrade], ["MergeBtn", "MERGE", "star", "primary", on_merge]]:
		var b: SlateButton = SlateButton.new().setup(str(t[1]), str(t[2]), str(t[3]), 28)
		b.name = str(t[0])
		b.pressed.connect(func() -> void: (t[4] as Signal).emit())
		out.append(b)
	return out


func set_items(items: Array, worn: Dictionary) -> void:
	_count.text = str(items.size())
	_spare = GearInfo.sorted(items, worn).filter(func(it: Dictionary) -> bool: return not worn.has(str(it["instanceId"])))
	_none.visible = _spare.is_empty()
	_none.text = "Nothing here yet.\nOpen chests in the SHOP tab to find gear." if items.is_empty() else "Everything you own is worn."
	_fill()


func _fill() -> void:
	for i: int in range(_cells.size()):
		_cells[i].visible = i < mini(_spare.size(), _rows * COLUMNS)
		if not _cells[i].visible: continue
		_cells[i].set_item(_spare[i])
		_cells[i].set_selected(_cells[i].instance_id == selected)


## The card's height when `room` is free for it: as many rows as go in, each as tall as it may be.
static func tall_for(room_: float, tools: bool = true) -> float:
	var room: float = room_ if tools else room_ + TOOLS   # counted as if they were there
	var rows: int = rows_in(room)
	return (0.0 if tools else -TOOLS) + BARE + float(rows - 1) * GAP + float(rows) * clampf((room - BARE - float(rows - 1) * GAP) / float(rows), CELL_H.x, CELL_H.y)


static func rows_in(room: float) -> int: return clampi(floori((room - BARE + GAP) / (CELL_H.x + GAP)), 1, MAX_ROWS)


func _place() -> void:
	if _none == null: return
	var w: float = size.x - EDGE * 2.0
	var head: Control = get_node("Head") as Control
	head.position = Vector2(EDGE + 4.0, 10.0); head.size = Vector2(w - 4.0, 96.0)
	var foot: float = 0.0 if with_tools else TOOLS
	_rows = rows_in(size.y + foot + 1.0)
	var cell := Vector2((w - GAP * float(COLUMNS - 1)) / float(COLUMNS), (size.y + foot - BARE - float(_rows - 1) * GAP) / float(_rows))
	for i: int in range(_cells.size()):
		_cells[i].position = Vector2(EDGE + float(i % COLUMNS) * (cell.x + GAP), 112.0 + floorf(float(i) / float(COLUMNS)) * (cell.y + GAP)); _cells[i].size = cell
	_fill()
	_none.position = Vector2(EDGE, 112.0); _none.size = Vector2(w, size.y + foot - BARE)
	if with_tools: place_tools(self, Rect2(EDGE, size.y - 114.0, w, 96.0))


## Both tools side by side in `at`.
static func place_tools(host: Control, at: Rect2) -> void:
	var half: float = (at.size.x - 14.0) * 0.5
	var i: int = 0
	for n: String in ["UpgradeBtn", "MergeBtn"]:
		var b: Control = host.get_node(n) as Control
		b.custom_minimum_size = Vector2.ZERO
		b.position = at.position + Vector2(float(i) * (half + 14.0), 0.0); b.size = Vector2(half, at.size.y)
		i += 1
