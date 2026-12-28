class_name ChestPrizes
extends Control
## What comes out of a chest (ChestShow): one piece that rises over it with its name and rank, or ten that fly to their places in two rows, the best last and in the
## middle of the upper row; a tap on one of the ten names it. `since` everywhere is the time since the lid went up.

signal came(great: bool, at: Vector2)          # a piece has arrived

const COLS: int = 5
const CELL: float = 150.0
const RISE: float = 0.6
const FLY: float = 0.36
const HOT := Color(2.2, 2.1, 1.9)              # a piece in flight
const ORDER: Array[int] = [2, 1, 3, 0, 4, 7, 6, 8, 5, 9]   # the places from the best down
const ROW: Vector2 = Vector2(44.0, 62.0)       # what lies between two cells; the badge is in it

var spot: Vector2                              # where the best one comes to lie
var ends: float = 0.95                         # everything has come

var _results: Array[Dictionary]                # the best last
var _cells: Array[Control] = []
var _spots: Array[Vector2] = []
var _lands: Array[float] = []
var _landed: int = 0
var _item: TextureRect
var _words: VBoxContainer
var _name_lbl: Label


func _init(results: Array[Dictionary]) -> void:
	_results = results
	name = "Prizes"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	if results.size() > 1: _build_ten()
	else: _build_one()


func is_ten() -> bool: return not _cells.is_empty()


## When the best one shows: the black sun rises behind it.
func best_at() -> float: return (_lands.back() as float) - 0.1 if is_ten() else 0.12


## The height it needs over the open chest.
func room() -> float: return 2.0 * (CELL + ROW.y) + 90.0 if is_ten() else 530.0


func _build_one() -> void:
	var item: Dictionary = _results[0]["item"] as Dictionary
	_item = TextureRect.new()
	_item.name = "Piece"
	_item.texture = load(GearInfo.icon_path(item)) as Texture2D
	_item.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_item.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_item.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_item.size = Vector2(192.0, 192.0)
	UiKit.crisp(_item)
	_item.visible = false
	add_child(_item)
	_make_words()
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 16)
	row.add_child(RankStyle.badge(str(_results[0]["rank"]), true, 52.0))
	if bool(_results[0].get("wasPity", false)): row.add_child(ArchiveArt.text("PITY!", 34, UiKit.CREAM, true))
	_words.add_child(row)
	_tell(_results[0])


func _build_ten() -> void:
	var at: float = 0.3
	for i: int in _results.size():
		at += 0.14 if RankStyle.gear_index(str(_results[i]["rank"])) < 3 else 0.5   # the great ones are waited for
		_lands.append(at)
		var hold := Control.new()
		hold.size = Vector2(CELL, CELL + 50.0)
		hold.mouse_filter = Control.MOUSE_FILTER_IGNORE
		hold.visible = false
		var cell := GearCell.new()
		cell.name = "Cell%d" % i
		cell.inked = true   # the rank stands under it
		cell.size = Vector2(CELL, CELL)
		cell.set_item(_results[i]["item"] as Dictionary)
		cell.pressed.connect(_pick.bind(cell, _results[i]))
		hold.add_child(cell)
		var badge: PanelContainer = RankStyle.badge(str(_results[i]["rank"]), true, 38.0)
		hold.add_child(badge)
		badge.position = Vector2((CELL - badge.custom_minimum_size.x) * 0.5, CELL + 6.0)
		add_child(hold)
		_cells.append(hold)
	_make_words()
	ends = at + 0.45


func _make_words() -> void:
	_words = VBoxContainer.new()
	_words.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_words.add_theme_constant_override("separation", 10)
	add_child(_words)
	_name_lbl = Label.new()
	_name_lbl.name = "PickedName"
	_name_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_name_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(_name_lbl, "title", UiKit.CREAM)
	_name_lbl.add_theme_font_size_override("font_size", 52)
	_words.add_child(_name_lbl)
	_words.visible = false


func _tell(res: Dictionary) -> void:
	_name_lbl.text = str(GearInfo.template(res["item"] as Dictionary).get("name", ""))
	_name_lbl.add_theme_color_override("font_color", RankStyle.gear_color(str(res["rank"])).lightened(0.72))
	_name_lbl.add_theme_color_override("font_outline_color", UiTokens.INK)
	_name_lbl.add_theme_constant_override("outline_size", 14)


func _pick(cell: GearCell, res: Dictionary) -> void:
	for h: Control in _cells: (h.get_child(0) as GearCell).set_selected(h.get_child(0) == cell)
	_tell(res)
	_words.visible = true


## `lid`: the top of the open chest.
func place(w: float, lid: float) -> void:
	_words.size.x = w - 80.0
	if not is_ten():
		spot = Vector2(w * 0.5, maxf(270.0, lid - 370.0))
		_words.position = Vector2(40.0, spot.y + 222.0)
		return
	var k: float = clampf((lid - 110.0) / (2.0 * (CELL + ROW.y) + 80.0), 0.6, 1.0)
	var gap: Vector2 = (Vector2(CELL, CELL) + ROW) * k
	var top: float = maxf(20.0, lid - 110.0 - gap.y * 2.0)
	_spots.clear()
	for i: int in _cells.size():
		var at: int = ORDER[_cells.size() - 1 - i]
		_spots.append(Vector2(w * 0.5 + (float(at % COLS) - 2.0) * gap.x, top + CELL * k * 0.5 + floorf(float(at) / float(COLS)) * gap.y))
		_cells[i].scale = Vector2(k, k)
	spot = _spots.back()
	_words.position = Vector2(40.0, top + gap.y * 2.0)


func step(since: float, mouth: Vector2, sparks: ChestSparks) -> void:
	if is_ten(): _step_ten(since, mouth, sparks)
	else: _step_one(since, mouth, sparks)


func _step_one(since: float, mouth: Vector2, sparks: ChestSparks) -> void:
	var k: float = clampf((since - 0.05) / RISE, 0.0, 1.0)
	_item.visible = k > 0.0
	_item.position = (mouth.lerp(spot, 1.0 - pow(1.0 - k, 3.0)) - _item.size * 0.5).round()
	if k > 0.0 and k < 0.8: sparks.trail(_item.position + _item.size * 0.5)
	_words.visible = k >= 1.0
	if k >= 1.0 and _landed == 0:
		_landed = 1
		for i: int in 6: sparks.star_round(spot, 60.0, 150.0)
		came.emit(RankStyle.gear_index(str(_results[0]["rank"])) >= 3, spot)


func _step_ten(since: float, mouth: Vector2, sparks: ChestSparks) -> void:
	for i: int in _cells.size():
		var left: float = _lands[i] - since
		var hold: Control = _cells[i]
		hold.visible = left < FLY
		if not hold.visible: continue
		var k: float = clampf(1.0 - left / FLY, 0.0, 1.0)
		var at: Vector2 = mouth.lerp(_spots[i], 1.0 - pow(1.0 - k, 2.2)) - Vector2(0.0, sin(k * PI) * 60.0)
		hold.position = (at - Vector2(CELL, CELL) * 0.5 * hold.scale).round()
		hold.modulate = HOT.lerp(Color.WHITE, clampf(-left / 0.25, 0.0, 1.0))
		if k < 1.0: sparks.trail(at)
		elif i >= _landed:
			_landed = i + 1
			came.emit(RankStyle.gear_index(str(_results[i]["rank"])) >= 3, _spots[i])


## A tap wants the end: nothing sounds or bursts on the way.
func finish() -> void: _landed = _results.size()


## The pieces where they lie now, for Harvest.
func things() -> Array[Dictionary]:
	if not is_ten(): return [{"item": _results[0]["item"], "rect": Harvest.rect_of(_item)}]
	var out: Array[Dictionary] = []
	for i: int in _cells.size(): out.append({"item": _results[i]["item"], "rect": Harvest.rect_of(_cells[i].get_child(0) as Control)})
	return out
