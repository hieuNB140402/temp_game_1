class_name PlinthPicture
extends Control
## A picture standing on Home's candle plinth with a glow behind it, as large as the control allows.

const REST: float = 0.08   # how far the picture's foot stands below the middle of the plinth's top

var wide: float = 0.6   # the picture and its plinth, as a share of the width

var _glow: TextureRect
var _back: HomeScenery
var _pic: TextureRect
var _front: HomeScenery


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var fade := Gradient.new()
	fade.set_color(0, Color.WHITE); fade.set_color(1, Color(1.0, 1.0, 1.0, 0.0))
	var tex := GradientTexture2D.new()
	tex.gradient = fade; tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5); tex.fill_to = Vector2(1.0, 0.5)
	_glow = _rect(tex)
	_back = HomeScenery.new()
	add_child(_back)
	_pic = _rect(null)
	_pic.name = "Picture"
	_pic.texture_filter = UiKit.ICON_FILTER
	_front = HomeScenery.new()
	_front.front = true
	add_child(_front)
	resized.connect(_place)
	ready.connect(_place)


func _rect(tex: Texture2D) -> TextureRect:
	var t := TextureRect.new()
	t.texture = tex
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(t)
	return t


## `glow`: its colour and strength (the alpha).
func show_picture(icon: String, glow: Color) -> void:
	_pic.texture = null if icon.is_empty() else UiKit.big_icon(icon)   # "": the board stands something of its own there
	_glow.modulate = glow


func pulse() -> void: UiMotion.pulse(_pic, 0.1)


func _place() -> void:
	if not is_node_ready() or size.y < 60.0: return   # the plinth builds itself in the tree
	var foot: float = size.y * 0.26                   # the plinth's body below the middle of its top
	var feet := Vector2(size.x * 0.5, size.y - foot)
	var side: float = minf(feet.y / (1.0 - REST), size.x * wide)
	var none: Array[Vector2] = []
	for s: HomeScenery in [_back, _front]: s.place(feet, side / 220.0, none)
	_set_box(_pic, Rect2(feet.x - side * 0.5, feet.y - side * (1.0 - REST), side, side))
	_set_box(_glow, Rect2(feet.x - side, feet.y - side * 1.4, side * 2.0, side * 2.0))


func _set_box(c: Control, r: Rect2) -> void:
	c.position = r.position.round()
	c.size = r.size.round()
