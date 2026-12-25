class_name RelicAltar
extends Control
## The upper part of the Relic screen: the Relic on show over the candle plinth, its name and its level as five studs, and down the left side the
## three slots (a tap on an open one is `slot_pressed`).

signal slot_pressed(slot: int)

const TOP: float = 250.0            # clear of the title and the wallet
const CELL: float = 172.0
const GAP: float = 14.0
const WORDS_H: float = 126.0        # the name and the studs
const STUD: float = 16.0

var slots: Array[RelicCell] = []

var _back: HomeDais
var _front: HomeDais
var _pic: TextureRect
var _name: Label
var _studs: Control
var _level: int = 0
var _glow: Tween


func _init() -> void:
	name = "Altar"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_back = HomeDais.new(false)
	add_child(_back)
	_pic = UiKit.icon_rect("star", 320)
	_pic.name = "Relic"
	add_child(_pic)
	_front = HomeDais.new(true)
	add_child(_front)
	_name = ArchiveArt.text("", 52, UiKit.CREAM)
	_name.name = "RelicName"
	add_child(_name)
	_studs = Control.new()
	_studs.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_studs.draw.connect(_draw_studs)
	add_child(_studs)
	for i: int in range(RelicVault.equipped().size()):
		var c := RelicCell.new()
		c.name = "Slot_%d" % (i + 1)
		c.pressed.connect(func() -> void: slot_pressed.emit(i))
		add_child(c)
		slots.append(c)
	resized.connect(_place)


func _process(delta: float) -> void:
	_back.step(delta)
	_front.step(delta)


## `id` stands on the plinth; `slot` is the one that EQUIP fills.
func show_relic(id: String, slot: int) -> void:
	var worn: Array[String] = RelicVault.equipped()
	for i: int in range(slots.size()):
		var open: bool = i < RelicVault.slots_open()
		if worn[i].is_empty(): slots[i].set_free(open, RelicVault.slot_label(i))
		else: slots[i].set_relic(worn[i], i)
		slots[i].disabled = not open
		slots[i].set_selected(open and i == slot)
	var d: Dictionary = RelicVault.def(id)
	_level = RelicVault.level(id)
	_pic.texture = UiKit.big_icon(str(d.get("icon", "star")))
	_pic.self_modulate = Color.WHITE if _level > 0 else RelicCell.NOT_FOUND
	var tone: Color = RelicSlots.RARITY_COL.get(str(d.get("rarity", "COMMON")), UiKit.CREAM) as Color
	_name.text = Loc.up(Loc.t(str(d.get("name", ""))))
	UiTokens.style(_name, "title", tone if _level > 0 else UiTokens.TEXT_MUTED)
	_studs.visible = _level > 0
	_studs.queue_redraw()
	_place()


## An upgrade went through: the Relic glows like hot iron and cools.
func flash() -> void:
	if _glow != null: _glow.kill()
	_pic.modulate = Color(2.0, 1.6, 1.2)
	_glow = create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_glow.tween_property(_pic, "modulate", Color.WHITE, 0.45)


func _place() -> void:
	if size.x < 300.0: return
	var cell: float = minf(CELL, floorf((size.y - TOP - WORDS_H - GAP * 2.0) / 3.0))
	for i: int in range(slots.size()):
		slots[i].position = Vector2(8.0, TOP + float(i) * (cell + GAP))
		slots[i].size = Vector2(cell, cell)
	var words: float = size.y - WORDS_H
	_name.position = Vector2(20.0, words); _name.size = Vector2(size.x - 40.0, 70.0)
	UiKit.fit_font(_name, size.x - 60.0, 52, 32)
	_studs.position = Vector2(size.x * 0.5 - 60.0, words + 80.0); _studs.size = Vector2(120.0, 24.0)
	var k: float = clampf((words - 160.0) / 760.0, 0.8, 1.15)
	var feet := Vector2(size.x * 0.5 + 30.0, words - 118.0 * k)
	for d: HomeDais in [_back, _front]: d.place(feet, 1.1 * k)
	var side: float = clampf((feet.y - TOP) * 0.78, 220.0, 352.0)
	_pic.size = Vector2(side, side)
	_pic.position = Vector2(feet.x - side * 0.5, feet.y - side - 16.0).round()


func _draw_studs() -> void:
	var n: int = RelicVault.max_level()
	var x: float = (_studs.size.x - float(n) * STUD - float(n - 1) * 10.0) * 0.5
	for i: int in range(n):
		var r := Rect2(x + float(i) * (STUD + 10.0), 4.0, STUD, STUD)
		_studs.draw_rect(r.grow(3.0), Color("0b090e"))
		_studs.draw_rect(r, Color("f0a93c") if i < _level else Color("3a3440"))
		if i < _level: _studs.draw_rect(Rect2(r.position, Vector2(STUD, 4.0)), Color("ffe9a0"))
