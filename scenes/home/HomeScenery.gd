class_name HomeScenery
extends Control
## The scenery the hero stands in, on Home and (the dais alone) on the HERO screen and in the ARCHIVE, over the background art. Two
## instances: the back one (behind the hero) has the moon in the background's sky, the two torches (HomeTorch) and the dais (HomeDais);
## `front` has the candles before his feet and the rising embers.

const FPS: float = 14.0
const WALL: String = "res://assets/sprites/backgrounds/bg_home.png"
const MOON: String = "res://assets/sprites/ui/home_moon.png"   # art_src/ui_home/make_moon.py: a patch of bg_home.png painted again
const MOON_AT: Vector2 = Vector2(440.0, 280.0)                 # where it lies on that picture (1080 x 1920)
const MOON_PX: float = 4.0
const DISC_TOP: float = 470.0                                  # the upper rim of the dark disc on that picture
const EMBER: Array[Color] = [Color("7a2412"), Color("e8742a"), Color("fbb45a")]
const MIST: String = """
shader_type canvas_item;
float cell(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float mist(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(cell(i), cell(i + vec2(1.0, 0.0)), f.x), mix(cell(i + vec2(0.0, 1.0)), cell(i + vec2(1.0, 1.0)), f.x), f.y);
}
void fragment() {   // thin cloud drifting over the disc, which alone has an alpha of 254
	vec4 c = texture(TEXTURE, UV);
	if (c.a > 0.99 && c.a < 0.998) {
		vec2 p = floor(UV / TEXTURE_PIXEL_SIZE) + vec2(floor(TIME * 1.6), 0.0);
		float m = 0.65 * mist(p / vec2(26.0, 7.0)) + 0.35 * mist(p / vec2(11.0, 4.0) + 7.0);
		c.a = 1.0 - floor(smoothstep(0.52, 0.86, m) * 4.0 + 0.5) / 4.0 * 0.4;
	}
	COLOR = c * COLOR.a;
	COLOR.a = c.a;
}
"""

var front: bool = false
var wall: Texture2D                           # the picture behind the torches, and where it lies: their light brings its stones out
var wall_rect: Rect2

var _moon: Sprite2D
var _torches: Node2D                          # a HomeTorch each
var _dais: HomeDais
var _sparks: Node2D
var _t: float = 0.0
var _frame: int = -1
var _embers: Array[Dictionary] = []
var _rng := RandomNumberGenerator.new()


## Where the background lies on a screen: it covers it from the middle, but on a wide one, where its top is cut off, it comes down as far as it
## takes to see the whole moon under what ends at `foot`.
static func wall_for(vp: Vector2, foot: float) -> Rect2:
	var s: float = maxf(vp.x / 1080.0, vp.y / 1920.0)
	var at: Vector2 = vp * 0.5 - Vector2(540.0, 960.0) * s
	at.y = minf(0.0, maxf(at.y, foot + 20.0 - DISC_TOP * s))
	return Rect2(at, Vector2(1080.0, 1920.0) * s)


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rng.seed = 7


func _ready() -> void:
	if not front:
		_torches = Node2D.new()
		add_child(_torches)
	_dais = HomeDais.new(front)
	add_child(_dais)
	if front:
		_sparks = Node2D.new()
		_sparks.draw.connect(_draw_embers)
		add_child(_sparks)


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	_dais.step(delta)
	if not front:
		for t: Node in _torches.get_children(): (t as HomeTorch).step(delta)
		return
	_t += delta
	_step_embers(delta)
	if floori(_t * FPS) != _frame:
		_frame = floori(_t * FPS)
		_sparks.queue_redraw()


func place(feet: Vector2, hero_scale: float, torch_points: Array[Vector2]) -> void:
	_dais.place(feet, hero_scale / 1.5)
	if front:
		return
	while _torches.get_child_count() < torch_points.size(): _torches.add_child(HomeTorch.new(_torches.get_child_count() == 0))
	for i: int in torch_points.size(): (_torches.get_child(i) as HomeTorch).place(torch_points[i], wall, wall_rect)
	if wall != null:
		_place_moon()


## The moon hangs in the background's own sky, behind the edges of the ruin.
func _place_moon() -> void:
	if _moon == null:
		_moon = Sprite2D.new()
		_moon.texture = load(MOON) as Texture2D
		_moon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		_moon.centered = false
		var mat := ShaderMaterial.new()
		mat.shader = Shader.new()
		mat.shader.code = MIST
		_moon.material = mat
		add_child(_moon)
		move_child(_moon, 0)
	var k: float = wall_rect.size.x / 1080.0
	_moon.position = wall_rect.position + MOON_AT * k
	_moon.scale = Vector2.ONE * MOON_PX * k


func _draw_embers() -> void:
	var px: float = _dais.scale.x
	for e: Dictionary in _embers:
		var age: float = float(e["age"]) / float(e["life"])
		var col: Color = EMBER[2].lerp(EMBER[1], clampf(age * 2.0, 0.0, 1.0)).lerp(EMBER[0], clampf(age * 2.0 - 1.0, 0.0, 1.0))
		_sparks.draw_rect(Rect2(((e["pos"] as Vector2) / px).round() * px, Vector2(px, px)), Color(col, 1.0 - age * age))


func _step_embers(delta: float) -> void:
	var k: float = _dais.scale.x / HomeDais.U
	if _embers.size() < 12 and _rng.randf() < delta * 5.0:
		_embers.append({"pos": _dais.position + HomeDais.ring_point(_rng.randf() * TAU, 0.8) * _dais.scale.x, "age": 0.0, "life": _rng.randf_range(1.6, 3.2),
			"vx": _rng.randf_range(-14.0, 14.0), "vy": _rng.randf_range(-70.0, -34.0), "ph": _rng.randf() * TAU})
	for e: Dictionary in _embers:
		e["age"] = float(e["age"]) + delta
		e["pos"] = (e["pos"] as Vector2) + Vector2(float(e["vx"]) + sin(float(e["age"]) * 3.0 + float(e["ph"])) * 18.0, float(e["vy"])) * delta * k
	_embers = _embers.filter(func(e: Dictionary) -> bool: return float(e["age"]) < float(e["life"]))
