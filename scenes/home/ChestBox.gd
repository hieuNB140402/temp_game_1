class_name ChestBox
extends Node2D
## A chest of the Shop in its parts (assets/sprites/ui/chest_show.png, painted by art_src/ui_shop/make_chest.py), for the opening: shut, with the light coming out under
## its lid, and open. Its origin is the middle of its foot; `scale` is the size of one of its pixels.

const SHEET: String = "res://assets/sprites/ui/chest_show.png"
const CELL: Vector2 = Vector2(48.0, 56.0)
const FOOT: Vector2 = Vector2(24.0, 55.0)
enum {BODY, SHUT, HALF, OPEN, LIGHT, FIRE}
const KIND: Dictionary = {   # the row, the pixels across (the picture of the Shop is as wide), the lock, the mouth
	"chest": {"row": 0.0, "wide": 30.0, "lock": Vector2(-6.0, -14.0), "mouth": Vector2(0.0, -15.0)},
	"chest_gold": {"row": 1.0, "wide": 37.0, "lock": Vector2(-5.0, -15.0), "mouth": Vector2(0.0, -18.0)}}

var lift: float = 0.0          # how far the light has pushed the lid up, in its pixels

var _kind: Dictionary
var _parts: Array[Sprite2D] = []


func _init(picture: String) -> void:
	_kind = KIND.get(picture, KIND["chest"]) as Dictionary
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_parts.resize(6)
	for i: int in [HALF, OPEN, BODY, LIGHT, SHUT, FIRE]:
		var s := Sprite2D.new()
		s.texture = load(SHEET) as Texture2D
		s.region_enabled = true
		s.region_rect = Rect2(Vector2(CELL.x * float(i), CELL.y * float(_kind["row"])), CELL)
		s.centered = false
		s.position = -FOOT
		add_child(s)
		_parts[i] = s
	pose(0.0)


func wide() -> float: return float(_kind["wide"])
func lock() -> Vector2: return position + (_kind["lock"] as Vector2) * scale
func mouth() -> Vector2: return position + (_kind["mouth"] as Vector2) * scale


## `up`: 0 shut, 1 open; the lid is thrown up in one frame between them.
func pose(up: float) -> void:
	_parts[SHUT].visible = up < 0.3
	_parts[FIRE].visible = up < 0.3
	_parts[HALF].visible = up >= 0.3 and up < 0.75
	_parts[OPEN].visible = up >= 0.75
	_parts[SHUT].position.y = -FOOT.y - roundf(lift)
	_parts[FIRE].position.y = -FOOT.y - roundf(lift * 0.5)


func glow(col: Color, strength: float) -> void:
	_parts[LIGHT].visible = strength > 0.01
	_parts[LIGHT].modulate = Color(col.lerp(Color.WHITE, clampf(strength - 0.6, 0.0, 0.6)), minf(1.0, strength * 1.6))
	for i: int in [HALF, OPEN]: _parts[i].modulate = Color.WHITE.lerp(col.lightened(0.35), clampf(strength * 0.55, 0.0, 0.6))
