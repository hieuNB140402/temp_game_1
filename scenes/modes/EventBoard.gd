class_name EventBoard
extends Control
## An event between two nodes (the cursed chest, the merchant, the blood altar, the Abyss's milestone): the thing itself stands in the fight where the foe
## stood, and one board lies over the battle's bottom panel. Tiles say what is won or sold, a plate says what it costs or does, the buttons are at the foot.
## `open(spec)`: title, prop (PROPS), facts (Controls under the title), leave {text, act}, and one of
##   tiles + main {text, role, act} + note   the tiles only tell (the chest)
##   tiles + pick = true                     a tap picks a tile; the plate and the button are the picked tile's (the merchant, the milestone)
##   tiles + each = true                     every tile has its own plate and button (the altar)
## A tile: id, icon, big, sub, col, gold + short (a price), off, note {icon, name, text, harm}, text, role, act.
## TreasureEvents and AbyssOverlay write the specs; art_src/ui_modes/event_props.py paints the things.

const SHEET: String = "res://assets/sprites/ui/event_props.png"
const CELL: Vector2 = Vector2(136, 100)
const PROPS: Array[String] = ["CHEST_BOUND", "CHEST_GOLD", "CHEST", "STALL", "ALTAR", "SHAFT"]
const FOOT: float = 92.0   # the row of a cell its thing stands on
const PX: float = 4.0      # one art pixel, as the backgrounds have it
const TONES: Dictionary = {"bg_ch2": Color(1.06, 1.02, 0.88), "bg_ch3": Color(0.96, 1.02, 1.06), "bg_ch4": Color(1.08, 0.93, 0.94), "bg_ch5": Color(1.10, 1.02, 0.84)}   # the light of the place
const SIDE: float = 40.0
const GAP: float = 14.0
const TITLE_H: float = 86.0
const FACTS_H: float = 64.0
const NOTE_H: float = 104.0
const MAIN_H: float = 120.0
const LEAVE_H: float = 100.0
const TILE_H: Vector2 = Vector2(210, 400)
const DIM_A: float = 0.12

var field: Control   # the battle's bottom panel, which the board covers
var spec: Dictionary = {}
var picked: int = -1

var _dim: ColorRect
var _panel: ColorRect
var _prop: TextureRect
var _foe_x: float = 760.0
var _ground: float = 0.0
var _tw: Tween
var _busy: bool = false
var _bars: CanvasItem   # the fallen foe's bars, hidden while the thing stands in his place


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	_dim = ColorRect.new()
	_dim.name = "ModalOverlay"   # what the bot knows a dialog by: this one hardly dims
	_dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dim.color = Color(0.02, 0.02, 0.04, 0.0)
	add_child(_dim)
	_prop = TextureRect.new()
	_prop.name = "Prop"
	_prop.texture = AtlasTexture.new()
	_prop.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_prop.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_prop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_prop)
	_panel = ColorRect.new()
	_panel.name = "Board"
	_panel.color = Color("141618")
	add_child(_panel)
	var sa: Node = get_tree().root.get_node_or_null("SafeArea")
	if sa != null: sa.connect("changed", _build)
	get_viewport().size_changed.connect(_build)


## Shows the event, or refreshes it in place (a ware was bought).
func open(s: Dictionary, foe: Node2D = null, bars: CanvasItem = null) -> void:
	var fresh: bool = not visible or _busy
	spec = s
	_busy = false
	visible = true
	_dim.mouse_filter = Control.MOUSE_FILTER_STOP
	if fresh:
		_find_ground(foe)
		if bars != null and bars.visible: _bars = bars; bars.visible = false
	var tiles: Array = spec.get("tiles", []) as Array
	if bool(spec.get("pick", false)) and (fresh or picked < 0 or picked >= tiles.size() or bool((tiles[picked] as Dictionary).get("off", false))):
		picked = -1
		for i: int in range(tiles.size()):
			if picked < 0 and not bool((tiles[i] as Dictionary).get("off", false)): picked = i
	set_prop(str(spec.get("prop", "CHEST")))
	_build()
	if fresh: _rise()


## The thing alone, no board (a plain chest opens by itself; a cursed one once its chains are broken).
## `note`: a plate that stays under it, the Curse that came out.
func show_prop(cell: String, foe: Node2D = null, note: Dictionary = {}) -> void:
	var fresh: bool = not visible
	visible = true
	_busy = true
	_dim.mouse_filter = Control.MOUSE_FILTER_STOP
	if fresh: _find_ground(foe)
	_empty()
	if not note.is_empty(): EventTile.note(_panel, note, Rect2(SIDE, 90.0, _panel.size.x - SIDE * 2.0, 200.0))
	set_prop(cell)
	_kill()
	_tw = create_tween().set_parallel()
	_tw.tween_property(_dim, "color:a", 0.0, 0.2)
	_prop.modulate.a = 1.0
	_prop.pivot_offset = Vector2(CELL.x * 0.5, FOOT) * PX   # it jumps as the lid gives
	_prop.scale = Vector2(1.0, 0.92)
	_tw.tween_property(_prop, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func dismiss() -> void:
	if not visible: return
	_busy = true
	_dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if _bars != null and is_instance_valid(_bars): _bars.visible = true
	_bars = null
	_kill()
	_tw = create_tween().set_parallel()
	_tw.tween_property(_dim, "color:a", 0.0, 0.2)
	_tw.tween_property(_prop, "modulate:a", 0.0, 0.2)
	_tw.tween_property(_panel, "position:y", get_viewport_rect().size.y + 40.0, 0.24).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_tw.chain().tween_callback(func() -> void: visible = false)


func is_open() -> bool:
	return visible and not _busy


func set_prop(cell: String) -> void:
	var i: int = maxi(0, PROPS.find(cell))
	var at: AtlasTexture = _prop.texture as AtlasTexture
	at.atlas = load(SHEET) as Texture2D
	at.region = Rect2(Vector2(i % 3, i / 3) * CELL, CELL)
	_prop.size = CELL * PX
	_place_prop()


## Where the foe stands: the thing takes his place.
func _find_ground(foe: Node2D) -> void:
	_ground = 0.0
	_prop.self_modulate = Color.WHITE
	if foe == null or not is_instance_valid(foe): return
	var home: Vector2 = foe.get("_home_pos") as Vector2 if foe.get("_home_pos") is Vector2 else foe.position
	var p: Vector2 = (foe.get_parent() as CanvasItem).get_global_transform_with_canvas() * home if foe.get_parent() is CanvasItem else home
	_foe_x = p.x; _ground = p.y
	var world: Node = foe
	while world != null and world.get_node_or_null("BgTexture") == null: world = world.get_parent()
	if world != null: _prop.self_modulate = TONES.get(str(world.get_node("BgTexture").get_meta(&"place", "")).trim_suffix("_sky"), Color.WHITE)


func _place_prop() -> void:
	var ground: float = _ground if _ground > 0.0 else _top() - 96.0
	var x: float = clampf(_foe_x - 30.0, CELL.x * PX * 0.5 + 20.0, maxf(CELL.x * PX * 0.5 + 20.0, size.x - CELL.x * PX * 0.5 + 24.0))
	_prop.position = Vector2(roundf(x - CELL.x * PX * 0.5), roundf(ground + 14.0 - FOOT * PX))


func _top() -> float:
	return field.get_global_rect().position.y if field != null and is_instance_valid(field) else get_viewport_rect().size.y * 0.55


# --- the board ------------------------------------------------------------------

## The panel with nothing on it, over the battle's own.
func _empty() -> void:
	ScenePage.clear(_panel)
	var vp: Vector2 = get_viewport_rect().size
	_panel.position = Vector2(0.0, _top())
	_panel.size = Vector2(vp.x, vp.y - _panel.position.y)
	_place_prop()
	var edge := ColorRect.new()
	edge.color = Color("4a4a49")
	edge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ScenePage.put(_panel, edge, Rect2(0.0, 0.0, vp.x, 4.0))


func _build() -> void:
	if not is_inside_tree() or not is_open(): return
	_empty()
	var vp: Vector2 = get_viewport_rect().size
	var sa: Node = get_tree().root.get_node_or_null("SafeArea")
	var col: Rect2 = sa.call("content_rect", vp) as Rect2 if sa != null else Rect2(Vector2.ZERO, vp)
	var x: float = col.position.x + SIDE
	var w: float = col.size.x - SIDE * 2.0
	var y: float = 10.0
	var title: Label = ScenePage.line(_panel, Loc.t(str(spec["title"])), 56, UiTokens.GOLD_LIGHT, Rect2(x, y, w, TITLE_H), true, 34)
	title.name = "Title"
	title.add_theme_font_override("font", UiTokens.title_font())
	UiKit.fit_font(title, w, 56, 34)
	y += TITLE_H
	var facts: Array = (spec.get("facts", Callable()) as Callable).call() as Array if (spec.get("facts", Callable()) as Callable).is_valid() else []
	if not facts.is_empty():
		var row := HBoxContainer.new()
		row.name = "Facts"
		row.alignment = BoxContainer.ALIGNMENT_CENTER
		row.add_theme_constant_override("separation", 16)
		row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		for f: Control in facts: row.add_child(f)
		ScenePage.put(_panel, row, Rect2(x, y, w, FACTS_H))
		y += FACTS_H + GAP
	var foot: float = col.end.y - _panel.position.y - 22.0
	var leave: Dictionary = spec["leave"] as Dictionary
	ScenePage.go(_panel, "EventLeave", str(leave["text"]), "secondary", Rect2(x, foot - LEAVE_H, w, LEAVE_H), 34, _act.bind(leave["act"]))
	var main_y: float = foot - LEAVE_H - GAP - MAIN_H
	var room: float = main_y - GAP - y   # for the tiles and the plate under them
	var each: bool = bool(spec.get("each", false))
	var tiles: Array = spec["tiles"] as Array
	var note_h: float = maxf(NOTE_H, room * (0.36 if each else 0.24))
	var tile_h: float = clampf(room - note_h - GAP, TILE_H.x, TILE_H.y)
	note_h = room - tile_h - GAP
	var tw: float = (w - GAP * float(tiles.size() - 1)) / float(tiles.size())
	for i: int in range(tiles.size()):
		var t: Dictionary = tiles[i] as Dictionary
		var tx: float = x + (tw + GAP) * float(i)
		EventTile.tile(_panel, t, Rect2(tx, y, tw, tile_h), bool(spec.get("pick", false)), i == picked, _on_tile.bind(i))
		if each:
			EventTile.note(_panel, t.get("note", {}) as Dictionary, Rect2(tx, y + tile_h + GAP, tw, note_h))
			_main("EventMain%d" % i, t, Rect2(tx, main_y, tw, MAIN_H))
	if each: return
	var on: Dictionary = spec["main"] as Dictionary if spec.has("main") else (tiles[picked] as Dictionary if picked >= 0 else {"text": spec.get("none", ""), "off": true})
	EventTile.note(_panel, on.get("note", {}) as Dictionary, Rect2(x, y + tile_h + GAP, w, note_h))
	_main("EventMain", on, Rect2(x, main_y, w, MAIN_H))


func _main(id: String, t: Dictionary, r: Rect2) -> void:
	var b: Button = ScenePage.go(_panel, id, str(t.get("text", "")), str(t.get("role", "primary")), r, 48, _act.bind(t.get("act", Callable())))
	b.disabled = bool(t.get("off", false))
	var f: Font = b.get_theme_font("font")
	var px: int = UiKit.near_px(f, b.atr(b.text), r.size.x - 96.0, 48, 26)
	while px > 26 and f.get_string_size(b.atr(b.text), HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > r.size.x - 96.0: px -= 1
	b.add_theme_font_size_override("font_size", px)


## What the hero has left, for `facts`.
static func hp_chip(hp: int, mx: int) -> Control:
	var c: CostChip = CostChip.new().setup("gold", 0)
	(c.value_label.get_parent().get_child(0) as TextureRect).texture = UiKit.icon("heart")
	c.value_label.text = "%d / %d" % [hp, mx]
	return c


func _on_tile(i: int) -> void:
	if _busy or bool(((spec["tiles"] as Array)[i] as Dictionary).get("off", false)): return
	picked = i
	_build()


func _act(cb: Callable) -> void:
	if not _busy and cb.is_valid(): cb.call()


func _rise() -> void:
	_kill()
	var y: float = _panel.position.y
	_panel.position.y = get_viewport_rect().size.y + 40.0
	_dim.color.a = 0.0
	_prop.scale = Vector2.ONE
	_prop.modulate.a = 0.0
	_tw = create_tween().set_parallel()
	_tw.tween_property(_dim, "color:a", DIM_A, 0.22)
	_tw.tween_property(_prop, "modulate:a", 1.0, 0.25)
	_tw.tween_property(_panel, "position:y", y, 0.3).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


func _kill() -> void:
	if _tw != null and _tw.is_valid(): _tw.kill()
