class_name ShopStage
extends Control
## The upper part of the Shop's first page: the chest on the candle plinth with a glow behind it, its name and a badge for each rank it gives, the
## arrows to the other chest (a red dot when something free waits there), the keys held, the "more" button (the odds), and a strip over the plinth when a chest did not open.

signal turned(dir: int)
signal rates_pressed

const GLOW: Dictionary = {true: Color(0.55, 0.25, 1.0, 0.42), false: Color(1.0, 0.55, 0.2, 0.26)}
const FLOOR_H: float = 150.0   # from the middle of the plinth to the foot

var strip: ShopResultStrip
var dots: Array[TextureRect] = []

var _glow: TextureRect
var _back: HomeScenery
var _front: HomeScenery
var _pic: TextureRect
var _name: Label
var _ranks: HBoxContainer
var _more: MoreButton
var _keys: CostChip
var _arrows: Array[Button] = []


func _init() -> void:
	name = "Stage"
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	custom_minimum_size = Vector2(0.0, 520.0)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var fade := Gradient.new()
	fade.set_color(0, Color.WHITE); fade.set_color(1, Color(1.0, 1.0, 1.0, 0.0))
	var tex := GradientTexture2D.new()
	tex.gradient = fade; tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5); tex.fill_to = Vector2(1.0, 0.5)
	tex.width = 64; tex.height = 64
	_glow = _picture_rect(tex)
	_glow.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_back = HomeScenery.new()
	add_child(_back)
	_pic = _picture_rect(null)
	_pic.name = "ChestPicture"
	_pic.texture_filter = UiKit.ICON_FILTER
	_front = HomeScenery.new()
	_front.front = true
	add_child(_front)
	_name = _stage_label("ChestName", 72)
	UiTokens.style(_name, "title", UiTokens.GOLD_LIGHT)
	_name.add_theme_font_size_override("font_size", 72)
	_ranks = HBoxContainer.new()
	_ranks.name = "ChestRanks"
	_ranks.alignment = BoxContainer.ALIGNMENT_CENTER
	_ranks.add_theme_constant_override("separation", 12)
	_ranks.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_ranks)
	_more = MoreButton.make("RatesBtn", func() -> void: rates_pressed.emit(), true)
	add_child(_more)
	_keys = CostChip.new().setup("goldenKeys", 0, 28)
	_keys.name = "KeysHeld"
	_keys.position = Vector2(6.0, 24.0)
	add_child(_keys)
	for dir: int in [-1, 1]:
		var a: Button = HomeChrome.arrow(dir, "PrevChestBtn" if dir < 0 else "NextChestBtn")
		a.pressed.connect(turned.emit.bind(dir))
		add_child(a)
		_arrows.append(a)
		dots.append(RedDot.on(a, false))
	strip = ShopResultStrip.new()
	strip.visible = false
	add_child(strip)
	strip.minimum_size_changed.connect(func() -> void: _place_strip.call_deferred())   # its text wraps once the width is known
	resized.connect(_place)
	ready.connect(_place)


func _picture_rect(tex: Texture2D) -> TextureRect:
	var t := TextureRect.new()
	t.texture = tex
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(t)
	return t


func _stage_label(node_name: String, px: int) -> Label:
	var l: Label = ArchiveArt.text("", px, UiKit.CREAM, true)
	l.name = node_name
	add_child(l)
	return l


## The stage's pieces by its size: the plinth at the foot, the chest on it, the name above.
func _place() -> void:
	if not is_node_ready(): return   # the plinth builds itself in the tree
	var w: float = size.x
	var h: float = size.y
	var floor_y: float = h - FLOOR_H
	var side: float = clampf(floor_y + 40.0 - 150.0, 220.0, 520.0)
	var none: Array[Vector2] = []
	for s: HomeScenery in [_back, _front]:
		s.place(Vector2(w * 0.5, floor_y), 1.75 * clampf(side / 460.0, 0.75, 1.1), none)
	_box_rect(_pic, Rect2((w - side) * 0.5, floor_y + 40.0 - side, side, side))
	_box_rect(_glow, Rect2(w * 0.5 - side * 1.1, floor_y - side * 1.5, side * 2.2, side * 2.2))
	_box_rect(_name, Rect2(130.0, 0.0, w - 260.0, 96.0))
	_box_rect(_ranks, Rect2(130.0, 102.0, w - 260.0, 46.0))
	_more.position = Vector2(w - UiTokens.TOUCH - 6.0, 24.0)
	var mid: float = floor_y + 40.0 - side * 0.5
	for i: int in 2:
		_box_rect(_arrows[i], Rect2(0.0 if i == 0 else w - 110.0, mid - 55.0, 110.0, 110.0))
	_place_strip()


func _place_strip() -> void:
	var high: float = strip.get_combined_minimum_size().y
	_box_rect(strip, Rect2(0.0, size.y - high, size.x, high))


func _box_rect(c: Control, r: Rect2) -> void:
	c.position = r.position.round()
	c.size = r.size.round()


func show_chest(picture: String, title: String, ranks: Array, special: bool) -> void:
	strip.visible = false
	_pic.texture = UiKit.big_icon(picture)
	_glow.modulate = GLOW[special]
	_name.text = title
	_name.add_theme_color_override("font_color", ShopStyle.VIOLET_LIGHT if special else UiTokens.GOLD_LIGHT)
	for c: Node in _ranks.get_children():
		_ranks.remove_child(c)
		c.queue_free()
	for k: String in ranks: _ranks.add_child(RankStyle.badge(k, true, 42.0))
	if is_inside_tree(): UiMotion.pulse(_pic, 0.06)


## The keys held for the chest that shows.
func show_keys(currency: String, held: int) -> void: _keys.set_currency(currency); _keys.set_amount(held)


## While its opening shows it, the chest is not on the page too.
func hide_chest(on: bool) -> void: _pic.self_modulate.a = 0.0 if on else 1.0


func chest_rect() -> Rect2: return Harvest.rect_of(_pic)


## An opening's answer: the strip tells why nothing opened, and goes when something did.
func answer(res: Dictionary) -> void:
	strip.visible = not bool(res.get("opened", false))
	if not strip.visible: return
	strip.show_reason(str(res.get("reason", "")))
	_place_strip()
