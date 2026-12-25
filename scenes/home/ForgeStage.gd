class_name ForgeStage
extends Control
## The hall of the UPGRADE screen: the piece of gear large over the dais, what is worn down its left side (a tap is `slot_pressed`), and down its right
## what it gives: each stat now and after the next level, then the passives, which no level changes. Its name, rank and level are under the dais.

signal slot_pressed(slot: String)

const CELL: Vector2 = Vector2(112.0, 162.0)   # the side cells: smallest and largest
const HEAD_H: float = 40.0
const GAP: float = 14.0
const WORDS_H: float = 148.0                  # the name, the rank and level, the level bar
const TILES: int = 4                          # two stats and two passives at most

var _back: HomeScenery
var _front: HomeScenery
var _pic: TextureRect
var _worn: Dictionary = {}       # slot -> GearCell
var _tiles: Array[Panel] = []    # each with the labels Name, Now, Next
var _worn_lbl: Label
var _next_lbl: Label
var _name_lbl: Label
var _level_lbl: Label
var _bar: ProgressBar
var _glow: Tween


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(0.0, 640.0)
	_back = HomeScenery.new()
	add_child(_back)
	_pic = TextureRect.new()
	_pic.name = "Piece"
	_pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_pic.texture_filter = UiKit.ICON_FILTER
	_pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_pic)
	_front = HomeScenery.new()
	_front.front = true
	add_child(_front)
	_worn_lbl = ArchiveArt.text("WORN", 24, UiKit.GOLD)
	_next_lbl = ArchiveArt.text("NEXT LEVEL", 24, UiKit.GOLD)
	_name_lbl = ArchiveArt.text("", 50, UiKit.CREAM)
	UiTokens.style(_name_lbl, "title", UiKit.CREAM)
	_name_lbl.name = "PieceName"
	_level_lbl = ArchiveArt.text("", 30, UiKit.CREAM)
	_bar = ProgressBar.new()
	_bar.show_percentage = false
	_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	StoneBar.dress(_bar, Color("f0a040"), Color("8a3a12"), 5.0)
	for c: Control in [_worn_lbl, _next_lbl, _name_lbl, _level_lbl, _bar]: add_child(c)
	for slot: String in GearInfo.SLOTS:
		var cell := GearCell.new()
		cell.name = "Slot_%s" % slot
		cell.set_empty(slot)
		cell.pressed.connect(func() -> void: slot_pressed.emit(slot))
		add_child(cell)
		_worn[slot] = cell
	for i: int in range(TILES): _tiles.append(_tile())
	resized.connect(_place)
	_place()


func _tile() -> Panel:
	var p := Panel.new()
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_theme_stylebox_override("panel", HomeChrome.make("chip"))
	for row: Array in [["Name", 24, UiKit.CREAM, 0.08, 0.34], ["Now", 28, UiTokens.TEXT_MUTED, 0.34, 0.58], ["Next", 42, UiTokens.JADE_LIGHT, 0.56, 0.94]]:
		var l: Label = ArchiveArt.text("", int(row[1]), row[2] as Color)
		l.name = str(row[0])
		l.anchor_right = 1.0; l.anchor_top = float(row[3]); l.anchor_bottom = float(row[4])
		p.add_child(l)
	add_child(p)
	return p


## `items` maps a slot to the item in it ({} when free); `picked` is the piece on the dais.
func set_worn(items: Dictionary, picked: String) -> void:
	for slot: String in GearInfo.SLOTS:
		var cell: GearCell = _worn[slot] as GearCell
		var item: Dictionary = items.get(slot, {}) as Dictionary
		if item.is_empty(): cell.set_empty(slot)
		else: cell.set_item(item)
		cell.set_selected(not item.is_empty() and cell.instance_id == picked)


func set_piece(item: Dictionary) -> void:
	var some: bool = not item.is_empty()
	for c: Control in [_pic, _name_lbl, _level_lbl, _bar, _next_lbl]: c.visible = some
	for p: Panel in _tiles: p.visible = false
	if not some: return
	var level: int = int(item["level"])
	var top: int = GearInfo.max_level(item)
	var maxed: bool = level >= top
	_pic.texture = load(GearInfo.icon_path(item)) as Texture2D
	_name_lbl.text = Loc.up(GearInfo.item_name(item))
	_name_lbl.add_theme_color_override("font_color", GearInfo.RANK_COL.get(GearInfo.rank(item), UiKit.CREAM) as Color)
	_level_lbl.text = "%s  ·  Lv.%d%s" % [GearInfo.rank(item), level, Loc.t("  MAX") if maxed else "  >  Lv.%d" % (level + 1)]
	_bar.max_value = float(top)
	_bar.value = float(level)
	_next_lbl.text = "MAX LEVEL" if maxed else "NEXT LEVEL"
	var after: Dictionary = {}
	if not maxed:
		for r: Dictionary in GearInfo.rows(item, level + 1): after[str(r["id"])] = float(r["value"])
	var rows: Array[Dictionary] = GearInfo.rows(item)
	for i: int in range(mini(rows.size(), TILES)): _show(_tiles[i], rows[i], after)
	_place()


## A stat: now, and under it after the next level. A passive, or anything at the top level, has one number.
func _show(tile: Panel, row: Dictionary, after: Dictionary) -> void:
	var grows: bool = not bool(row["passive"]) and after.has(str(row["id"]))
	var kind: String = str(row["kind"])
	var plus: String = "+" if bool(row["passive"]) else ""
	(tile.get_node("Name") as Label).text = str(row["label"])
	var now: Label = tile.get_node("Now") as Label
	var next: Label = tile.get_node("Next") as Label
	now.visible = grows
	now.text = GearInfo.fmt(kind, float(row["value"]))
	next.text = plus + GearInfo.fmt(kind, float(after[str(row["id"])]) if grows else float(row["value"]))
	next.anchor_top = 0.56 if grows else 0.4
	next.add_theme_color_override("font_color", UiTokens.JADE_LIGHT if grows else UiKit.GOLD)
	tile.visible = true


## An upgrade went through: the piece glows like hot iron and cools.
func flash() -> void:
	if _glow != null: _glow.kill()
	_pic.modulate = Color(2.2, 1.7, 1.2)
	_glow = create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_glow.tween_property(_pic, "modulate", Color.WHITE, 0.45)


func _place() -> void:
	if _tiles.size() < TILES or size.x < 300.0: return
	var cx: float = size.x * 0.5
	var cell: float = roundf(clampf((size.y - HEAD_H - GAP * 3.0) / 4.0, CELL.x, CELL.y))
	var right: float = size.x - cell
	_worn_lbl.position = Vector2(-10.0, 0.0); _worn_lbl.size = Vector2(cell + 20.0, HEAD_H - 4.0)
	_next_lbl.position = Vector2(right - 16.0, 0.0); _next_lbl.size = Vector2(cell + 32.0, HEAD_H - 4.0)
	UiKit.fit_font(_next_lbl, cell + 26.0, 24, 18)
	var i: int = 0
	for slot: GearCell in _worn.values():
		var y: float = HEAD_H + float(i) * (cell + GAP)
		slot.position = Vector2(0.0, y); slot.size = Vector2(cell, cell)
		_tiles[i].position = Vector2(right, y); _tiles[i].size = Vector2(cell, cell)
		UiKit.fit_font(_tiles[i].get_node("Name") as Label, cell - 24.0, 24, 16)
		UiKit.fit_font(_tiles[i].get_node("Next") as Label, cell - 24.0, 42, 26)
		i += 1
	var mid: float = size.x - (cell + 16.0) * 2.0   # free between the two columns
	var words: float = size.y - WORDS_H
	_name_lbl.position = Vector2(cx - mid * 0.5, words); _name_lbl.size = Vector2(mid, 64.0)
	UiKit.fit_font(_name_lbl, mid - 10.0, 50, 30)
	_level_lbl.position = Vector2(cx - mid * 0.5, words + 64.0); _level_lbl.size = Vector2(mid, 40.0)
	_bar.position = Vector2(cx - 270.0, words + 110.0); _bar.size = Vector2(540.0, 28.0)
	var k: float = clampf(words / 560.0, 0.85, 1.25)
	var feet := Vector2(cx, words - 104.0 * k)
	var no_torches: Array[Vector2] = []
	_back.place(feet, k * 1.3, no_torches)
	_front.place(feet, k * 1.3, no_torches)
	var side: float = clampf(feet.y - 10.0, 240.0, 430.0)
	_pic.size = Vector2(side, side)
	_pic.position = Vector2(cx - side * 0.5, maxf(feet.y - side - 6.0, 0.0))
