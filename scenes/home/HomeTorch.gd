class_name HomeTorch
extends Node2D
## A torch on a pillar of the Home hall: a flame from a fluid simulation (art_src/ui_home/make_torch.py paints the sheet) burning in an
## iron basket, and its light, which brings out the stones of the wall behind it and flickers with the flame. Its origin is the middle of
## the basket's rim. HomeScenery steps it; a step only moves a region and sets an alpha.

const SHEET: String = "res://assets/sprites/ui/home_torch.png"
const CELL: Vector2 = Vector2(16.0, 28.0)
const IRON: Rect2 = Rect2(0.0, 112.0, 16.0, 20.0)
const RIM: Vector2 = Vector2(10.5, 3.0)       # the middle of the rim, in the iron's cell
const COLS: int = 10
const FPS: float = 18.0
const PX: float = 6.0                      # an art pixel (the owner had the torches made smaller on 2026-12-25); the background's is WALL_PX, and the light falls on its pixels
const WALL_PX: float = 4.0
const REACH: float = 240.0                    # how far the light goes
const LUM: Array[float] = [0.96, 0.98, 0.98, 0.96, 0.94, 0.92, 0.94, 0.92, 0.92, 0.96, 1.0, 1.0, 0.98, 0.94, 0.92, 0.92, 0.92, 0.92, 0.88, 0.88, 0.88, 0.92, 0.96, 0.96, 0.92, 0.92, 0.9, 0.86, 0.88, 0.9, 0.94, 0.96, 0.96, 0.98, 0.94, 0.96, 0.96, 0.9, 0.94, 0.96]   # the light of each frame
const WALL_LIGHT: String = """
shader_type canvas_item;
render_mode blend_add;
uniform float reach = 300.0;
uniform vec3 tint = vec3(5.6, 2.5, 0.8);
varying vec2 at;
void vertex() { at = VERTEX; }
void fragment() {
	vec2 p = (floor(at / 4.0) + 0.5) * 4.0;
	float d = length(p * vec2(1.0, 0.8)) / reach;
	float l = floor(pow(clamp(1.0 - d, 0.0, 1.0), 1.7) * 24.0 + 0.5) / 24.0;
	COLOR = vec4(texture(TEXTURE, UV).rgb * tint * l, COLOR.a);
}
"""

var _flame: Sprite2D
var _iron: Sprite2D
var _stones: Node2D                           # the wall behind it, lit
var _wall: Texture2D
var _wall_rect: Rect2
var _t: float = 0.0
var _frame: int = -1


## `left`: the pillar is on its left.
func _init(left: bool) -> void:
	_t = 0.0 if left else 1.3
	_stones = Node2D.new()
	var mat := ShaderMaterial.new()
	mat.shader = Shader.new()
	mat.shader.code = WALL_LIGHT
	mat.set_shader_parameter("reach", REACH)
	_stones.material = mat
	_stones.draw.connect(_draw_stones)
	add_child(_stones)
	_flame = _sprite(left)
	_iron = _sprite(left)
	_iron.region_rect = IRON
	var side: float = RIM.x if left else IRON.size.x - RIM.x
	_iron.position = Vector2(-side, -RIM.y) * PX
	_flame.position = Vector2(-CELL.x * 0.5, 3.0 - CELL.y) * PX


func _sprite(left: bool) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = load(SHEET) as Texture2D
	s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	s.region_enabled = true
	s.centered = false
	s.scale = Vector2(PX, PX)
	s.flip_h = not left
	add_child(s)
	return s


## `wall` is the picture behind it, `wall_rect` where that lies in the parent's coordinates; the torch grows with it and stands on its pixels.
func place(at: Vector2, wall: Texture2D, wall_rect: Rect2) -> void:
	var k: float = wall_rect.size.x / 1080.0
	position = wall_rect.position + ((at - wall_rect.position) / (WALL_PX * k)).round() * WALL_PX * k
	scale = Vector2(k, k)
	_wall = wall
	_wall_rect = Rect2((wall_rect.position - position) / k, wall_rect.size / k)
	_stones.queue_redraw()
	step(0.0)


func step(delta: float) -> void:
	_t += delta
	var f: int = floori(_t * FPS) % LUM.size()
	if f == _frame:
		return
	_frame = f
	_flame.region_rect = Rect2(Vector2(float(f % COLS), floorf(float(f) / float(COLS))) * CELL, CELL)
	_stones.modulate.a = clampf(0.55 + (LUM[f] - 0.85) * 3.0, 0.5, 1.0)


func _draw_stones() -> void:
	if _wall == null:
		return
	var lit: Rect2 = Rect2(-REACH, -REACH * 1.25, REACH * 2.0, REACH * 2.5).intersection(_wall_rect)
	var k: Vector2 = _wall.get_size() / _wall_rect.size
	_stones.draw_texture_rect_region(_wall, lit, Rect2((lit.position - _wall_rect.position) * k, lit.size * k))
