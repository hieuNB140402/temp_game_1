class_name BagDrawer
extends Control
## The whole bag, pulled out over the HERO screen: what is worn, the bag with its filters (GearBag), UPGRADE and MERGE at the foot. It stays in the
## tree hidden and fills itself only while it is out. A tap on the dark above it, the X or the phone's Back puts it away.

signal slot_pressed(slot: String)
signal upgrade_pressed
signal merge_pressed

const TOP: float = 0.17       # how much of the screen stays free above it
const PAD: float = 30.0
const WORN: float = 128.0
const TOOLS_H: float = 100.0

var with_tools: bool = true   # false on the UPGRADE screen: a picker only, no UPGRADE and MERGE
var bag: GearBag
var merge_btn: SlateButton
var _card: Panel
var _close_btn: SlateButton
var _worn: Dictionary = {}   # slot -> GearCell
var _worn_lbl: Label
var _dim: ColorRect


func _ready() -> void:
	visible = false
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dim = ColorRect.new()
	_dim.color = Color(0.02, 0.02, 0.04, 0.72)
	_dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dim.gui_input.connect(func(ev: InputEvent) -> void:
		if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed: close())
	add_child(_dim)
	_card = Panel.new()
	_card.name = "Card"
	_card.add_theme_stylebox_override("panel", HomeChrome.make("plate"))
	add_child(_card)
	_worn_lbl = ArchiveArt.text("WORN", 28, UiKit.GOLD, false)
	_card.add_child(_worn_lbl)
	for slot: String in GearInfo.SLOTS:
		var cell := GearCell.new()
		cell.name = "Worn_%s" % slot
		cell.pressed.connect(func() -> void: slot_pressed.emit(slot))
		_card.add_child(cell)
		_worn[slot] = cell
	_close_btn = SlateButton.new().setup("X", "", "danger", 34)
	_close_btn.name = "CloseBtn"
	_close_btn.pressed.connect(close)
	_card.add_child(_close_btn)
	bag = GearBag.new("INVENTORY")
	_card.add_child(bag)
	if with_tools:
		var tools: Array[SlateButton] = BagStrip.make_tools(upgrade_pressed, merge_pressed)
		merge_btn = tools[1]
		for b: SlateButton in tools: _card.add_child(b)
	resized.connect(_place)


func open(filter: String = "") -> void:
	visible = true
	_place()
	if not filter.is_empty(): bag.set_filter(filter)
	var rest: float = _card.position.y
	_card.position.y = rest + 160.0
	UiMotion.fade_in(self, 0.14)
	create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT).tween_property(_card, "position:y", rest, 0.18)


func close() -> void: visible = false


func set_items(items: Array, worn_ids: Dictionary, in_slots: Dictionary) -> void:
	bag.set_items(items, worn_ids)
	for slot: String in GearInfo.SLOTS:
		var it: Dictionary = in_slots.get(slot, {}) as Dictionary
		if it.is_empty(): (_worn[slot] as GearCell).set_empty(slot)
		else: (_worn[slot] as GearCell).set_item(it)


func _place() -> void:
	if bag == null or size.x < 300.0: return
	var top: float = roundf(size.y * TOP)
	_card.position = Vector2(8.0, top); _card.size = Vector2(size.x - 16.0, size.y - top - 8.0)
	var w: float = _card.size.x - PAD * 2.0
	_worn_lbl.position = Vector2(PAD, 24.0); _worn_lbl.size = Vector2(190.0, WORN)
	var i: int = 0
	for cell: GearCell in _worn.values():
		cell.position = Vector2(PAD + 196.0 + float(i) * (WORN + 16.0), 24.0); cell.size = Vector2(WORN, WORN)
		i += 1
	_close_btn.position = Vector2(PAD + w - 96.0, 24.0); _close_btn.size = Vector2(96.0, 96.0)
	var foot: float = _card.size.y - (TOOLS_H + 24.0 if with_tools else 10.0)
	bag.position = Vector2(PAD, WORN + 38.0); bag.size = Vector2(w, foot - WORN - 52.0)
	if with_tools: BagStrip.place_tools(_card, Rect2(PAD, foot, w, TOOLS_H))
