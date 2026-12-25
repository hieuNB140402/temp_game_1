class_name MergeAltar
extends Control
## The upper half of the merge screen: the three pieces that would be spent, embers running from them into the result on the candle plinth, and under it
## what the result is. A tap on one of the three keeps its kind.

signal keep_pressed(instance_id: String)

const TALL: float = 1096.0          # its height at full size; the merge screen gives it less on a short screen
const WIDE: float = 1064.0
const PIECE: float = 164.0
const PIECES: Array[Vector2] = [Vector2(92.0, 212.0), Vector2(450.0, 164.0), Vector2(808.0, 212.0)]
const RESULT := Rect2(410.0, 442.0, 244.0, 244.0)
const FEET := Vector2(532.0, 742.0)
const WORDS: float = 880.0          # where the name starts
const EMBER: float = 6.0

var result: GearCell
var _cells: Array[GearCell] = []
var _lit: int = 0                   # how many of the three places are filled
var _back: HomeDais
var _front: HomeDais
var _fire: Node2D
var _words: VBoxContainer
var rite: MergeRite                 # while the pieces burn


func _init() -> void:
	name = "Altar"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_back = HomeDais.new(false)
	add_child(_back)
	_fire = Node2D.new()
	_fire.draw.connect(_draw_fire)
	add_child(_fire)
	for i: int in range(3):
		var c := GearCell.new()
		c.name = "Keep_%d" % i
		c.pressed.connect(func() -> void: keep_pressed.emit(c.instance_id))
		add_child(c)
		_cells.append(c)
	result = GearCell.new()
	result.name = "ResultCell"
	result.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(result)
	_front = HomeDais.new(true)
	add_child(_front)
	_words = VBoxContainer.new()
	_words.name = "Words"
	_words.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_words.add_theme_constant_override("separation", 0)
	add_child(_words)
	resized.connect(_place)


func _process(delta: float) -> void:
	_back.step(delta)
	_front.step(delta)
	if rite != null: _warm(rite.warmth())


func _warm(k: float) -> void:
	_back.modulate = Color.WHITE.lerp(Color(1.55, 1.2, 0.95), k)
	result.self_modulate = Color.WHITE.lerp(Color(1.5, 1.22, 1.0), k)


## The three pieces on show burn into the result; `done` follows when it has cooled, or at once after `skip`.
func burn(done: Callable) -> void:
	rite = MergeRite.new()
	add_child(rite)
	rite.start(_cells, result)
	for c: GearCell in _cells + ([result] as Array[GearCell]): c.show_picture(false)
	_lit = 0
	_fire.queue_redraw()
	rite.spent.connect(func() -> void:
		for c: GearCell in _cells:
			c.set_empty("")
			c.set_selected(false))
	rite.formed.connect(func() -> void: result.show_picture(true))
	rite.finished.connect(func() -> void:
		for c: GearCell in _cells + ([result] as Array[GearCell]): c.show_picture(true)
		_warm(0.0)
		rite.queue_free()
		rite = null
		done.call())


func skip() -> void: if rite != null: rite.finish()


func _place() -> void:
	var k: float = size.y / TALL
	var left: float = (size.x - WIDE * k) * 0.5
	for i: int in range(3): _put(_cells[i], Rect2(PIECES[i], Vector2(PIECE, PIECE)), k, left)
	_put(result, RESULT, k, left)
	for d: HomeDais in [_back, _front]: d.place(Vector2(left + FEET.x * k, FEET.y * k), 1.1 * k)
	_words.position = Vector2(30.0, WORDS * k)
	_words.size = Vector2(size.x - 60.0, size.y - WORDS * k)
	_fire.queue_redraw()


static func _put(c: Control, r: Rect2, k: float, left: float) -> void:
	c.position = Vector2(left + r.position.x * k, r.position.y * k).round()
	c.size = (r.size * k).round()


## `items` are the pieces picked (up to three), `out` the result ({} when nothing is picked), `slot` what an empty place asks for.
func show_pick(items: Array[Dictionary], worn: Dictionary, keep_id: String, out: Dictionary, slot: String) -> void:
	for i: int in range(3):
		var filled: bool = i < items.size()
		if filled: _cells[i].set_item(items[i], worn.has(str(items[i]["instanceId"])))
		else: _cells[i].set_empty(slot)
		_cells[i].set_selected(filled and str(items[i]["instanceId"]) == keep_id)
		_cells[i].mouse_filter = Control.MOUSE_FILTER_STOP if filled else Control.MOUSE_FILTER_IGNORE
	_lit = items.size()
	_fire.queue_redraw()
	for c: Node in _words.get_children():
		_words.remove_child(c)
		c.queue_free()
	if out.is_empty():
		result.set_empty(slot)
		return
	result.set_item(out)
	var tone: Color = (GearInfo.RANK_COL.get(GearInfo.rank(out), UiKit.CREAM) as Color).lightened(0.15)
	var title: Label = ArchiveArt.text("%s  %s" % [GearInfo.rank(out), GearInfo.item_name(out)], 46, tone)
	UiTokens.style(title, "title", tone)
	title.add_theme_font_size_override("font_size", 46)
	_words.add_child(title)
	var stats := PackedStringArray()
	for r: Dictionary in GearInfo.rows(out): stats.append("%s +%s" % [Loc.t(str(r["label"])), GearInfo.fmt(str(r["kind"]), float(r["value"]))])
	_words.add_child(ArchiveArt.text("   ".join(stats), 27, UiKit.CREAM, true, true))
	var sig: VBoxContainer = GearSignature.box(out)
	if sig != null:
		(sig.get_node("Name") as Label).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		(sig.get_node("Name") as Label).add_theme_font_size_override("font_size", 27)
		(sig.get_node("Text") as RichTextLabel).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_words.add_child(sig)


## The embers from each filled place to the result, brighter as they come near.
func _draw_fire() -> void:
	var goal: Rect2 = result.get_rect()
	for i: int in range(_lit):
		var c: Rect2 = _cells[i].get_rect()
		var from := Vector2(c.get_center().x, c.end.y)
		var to := Vector2(goal.get_center().x, goal.position.y) if i == 1 else Vector2(goal.position.x if i == 0 else goal.end.x, goal.get_center().y - 30.0)
		var n: int = maxi(6, floori(from.distance_to(to) / 15.0))
		for j: int in range(1, n):
			var f: float = float(j) / float(n)
			var p: Vector2 = from.lerp(to, f) + Vector2(sin(f * 8.0 + float(i) * 2.0) * 9.0, sin(f * PI) * (26.0 if i != 1 else 0.0))
			var side: float = EMBER * (2.0 if j % 3 == 0 else 1.0)
			_fire.draw_rect(Rect2(p.snapped(Vector2(EMBER, EMBER)), Vector2(side, side)), Color("a8421a").lerp(Color("ffc46a"), f))
