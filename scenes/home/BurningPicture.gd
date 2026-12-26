class_name BurningPicture
extends Control
## A hero's picture (the cell of HeroCard) that catches fire in its middle and burns away to the edges: `burn` from 0 to 1. The paper chars ahead of the
## fire, small flames lick up from its edge, embers rise and flakes of ash whirl over the whole screen. Everything lies on the picture's own pixels; the
## colours are the hero's.

const EDGE_CODE: String = "shader_type canvas_item;
uniform sampler2D when : filter_nearest;
uniform float u = -1.0;
uniform vec3 core; uniform vec3 rim; uniform vec3 ember;
const vec2 SIZE = vec2(100.0, 146.0);
float left_at(vec2 cell) { return texture(when, (cell + 0.5) / SIZE).r - u; }
float tall(float x, float t) { return 1.0 + 8.0 * fract(sin(x * 12.9898 + t * 78.233) * 43758.5453); }
void fragment() {
	vec2 cell = floor((UV - REGION_RECT.xy) / REGION_RECT.zw * SIZE);
	vec3 c = texture(TEXTURE, UV).rgb;
	float side = min(min(cell.x, 99.0 - cell.x), min(cell.y, 145.0 - cell.y));
	if (side < 1.0) c = vec3(0.10, 0.07, 0.05); else if (side < 2.0) c = vec3(0.56, 0.42, 0.22); else if (side < 3.0) c = vec3(0.24, 0.17, 0.10);
	float d = left_at(cell);
	float t = floor(TIME * 14.0);
	float high = (tall(cell.x, t) + tall(cell.x - 1.0, t) + tall(cell.x + 1.0, t)) / 3.0;
	float lick = 0.0;
	if (u > 0.0 && d < 0.034) {
		for (float k = 1.0; k < 9.0; k += 1.0) {
			if (k > high || cell.y + k > 145.0) break;
			float e = left_at(cell + vec2(0.0, k));
			if (e >= 0.0 && e < 0.03) { lick = 1.0 - k / (high + 1.0); break; }
		}
	}
	if (d < 0.0) {
		if (lick <= 0.0) discard;
		c = lick > 0.72 ? core : (lick > 0.34 ? rim : ember);
	}
	else if (d < 0.012) c = core;
	else if (d < 0.034) c = lick > 0.6 ? core : rim;
	else if (d < 0.058) c = ember;
	else if (d < 0.13) c = mix(vec3(0.05, 0.035, 0.03), c * 0.35, floor((d - 0.058) / 0.024) * 0.3);
	else if (d < 0.26) c = mix(c * 0.55 + rim * 0.10, c, floor((d - 0.13) / 0.033) * 0.25);
	COLOR = vec4(c, COLOR.a);
}"
const CELL: Vector2 = Vector2(100.0, 146.0)   # of the cell of HeroCard: without the dark foot its words stand on
const TOP: float = 14.0
const MOST: int = 340
const N: int = 8              # numbers a flying bit
const ASH: Color = Color("2c2628")

static var _shader: Shader

var burn: float = -1.0: set = _set_burn
var _when: Image
var _pic: Sprite2D
var _tones: Array[Color] = []
var _bits := PackedFloat32Array()   # x, y, vx, vy, age, life, kind (0 ember, 1 ash), side
var _count: int = 0
var _mesh: MultiMesh
var _buf := PackedFloat32Array()


## `tones`: the flame's core, its rim, the dying edge.
func setup(cell: int, tones: Array[Color]) -> BurningPicture:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tones = tones
	if _shader == null:
		_shader = Shader.new()
		_shader.code = EDGE_CODE
	_when = _map(Vector2(50.0, 88.0))
	var mat := ShaderMaterial.new()
	mat.shader = _shader
	mat.set_shader_parameter("when", ImageTexture.create_from_image(_when))
	for i: int in range(3): mat.set_shader_parameter(["core", "rim", "ember"][i], Vector3(tones[i].r, tones[i].g, tones[i].b))
	_pic = Sprite2D.new()
	_pic.texture = load(HeroCard.SHEET) as Texture2D
	_pic.region_enabled = true
	_pic.region_rect = Rect2(Vector2(HeroCard.CELL.x * float(cell), TOP), CELL)
	_pic.centered = false
	_pic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_pic.material = mat
	add_child(_pic)
	_bits.resize(MOST * N)
	_buf.resize(MOST * 12)
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE
	_mesh = MultiMesh.new()
	_mesh.transform_format = MultiMesh.TRANSFORM_2D
	_mesh.use_colors = true
	_mesh.mesh = quad
	_mesh.instance_count = MOST
	_mesh.visible_instance_count = 0
	var over := MultiMeshInstance2D.new()   # all of them in one draw call
	over.multimesh = _mesh
	add_child(over)
	resized.connect(func() -> void: _pic.scale = size / CELL)
	return self


## When each cell burns (0 to 1): from `mid` outwards, on a ragged front.
static func _map(mid: Vector2) -> Image:
	var n := FastNoiseLite.new()
	n.seed = 7; n.frequency = 0.035; n.fractal_octaves = 4
	var img: Image = Image.create_empty(int(CELL.x), int(CELL.y), false, Image.FORMAT_RF)
	var v := PackedFloat32Array()
	for y: int in range(int(CELL.y)):
		for x: int in range(int(CELL.x)): v.append((Vector2(x, y) - mid).length() / 100.0 * 0.66 + (n.get_noise_2d(x, y) * 0.5 + 0.5) * 0.62)
	var sorted: PackedFloat32Array = v.duplicate()
	sorted.sort()
	var low: float = sorted[0]
	var span: float = sorted[-1] - low
	for i: int in range(v.size()): img.set_pixel(i % int(CELL.x), i / int(CELL.x), Color((v[i] - low) / span, 0.0, 0.0))
	return img


func _set_burn(v: float) -> void:
	burn = v
	(_pic.material as ShaderMaterial).set_shader_parameter("u", v)


func _process(delta: float) -> void:
	var px: float = maxf(1.0, size.x / CELL.x)
	if burn >= 0.0 and burn < 1.0: _throw(px, delta)
	var i: int = 0
	while i < _count:
		var o: int = i * N
		_bits[o + 4] += delta
		if _bits[o + 4] >= _bits[o + 5]:   # the last one takes its place
			_count -= 1
			for k: int in range(N): _bits[o + k] = _bits[_count * N + k]
			continue
		var age: float = _bits[o + 4]
		var ash: bool = _bits[o + 6] > 0.5
		_bits[o + 2] += sin(age * 3.4 + _bits[o + 5] * 40.0) * (420.0 if ash else 300.0) * delta
		_bits[o + 3] += (-46.0 if ash else -90.0) * delta   # the heat carries everything up
		_bits[o] += _bits[o + 2] * delta
		_bits[o + 1] += _bits[o + 3] * delta
		var a: float = age / _bits[o + 5]
		var col: Color = (_tones[2] if a < 0.16 else ASH) if ash else (_tones[0] if a < 0.3 else (_tones[1] if a < 0.68 else _tones[2]))
		var w: float = _bits[o + 7]
		var b: int = i * 12
		_buf[b] = w; _buf[b + 1] = 0.0; _buf[b + 2] = 0.0; _buf[b + 3] = floorf(_bits[o] / px) * px + w * 0.5
		_buf[b + 4] = 0.0; _buf[b + 5] = w; _buf[b + 6] = 0.0; _buf[b + 7] = floorf(_bits[o + 1] / px) * px + w * 0.5
		_buf[b + 8] = col.r; _buf[b + 9] = col.g; _buf[b + 10] = col.b; _buf[b + 11] = 1.0
		i += 1
	_mesh.visible_instance_count = _count
	if _count > 0: _mesh.buffer = _buf


## New bits from where the paper burns just now, more the longer the edge is.
func _throw(px: float, delta: float) -> void:
	for k: int in range(int(180.0 * minf(2.0, delta * 60.0))):
		if _count >= MOST: return
		var c := Vector2i(randi() % int(CELL.x), randi() % int(CELL.y))
		var d: float = _when.get_pixelv(c).r - burn
		if d < 0.0 or d > 0.03: continue
		var ash: bool = randf() < 0.42
		var o: int = _count * N
		_bits[o] = (c.x + 0.5) * px; _bits[o + 1] = (c.y + 0.5) * px
		_bits[o + 2] = randf_range(-190.0, 190.0)
		_bits[o + 3] = randf_range(-150.0, 110.0) if ash else randf_range(-430.0, -90.0)
		_bits[o + 4] = 0.0; _bits[o + 5] = randf_range(1.6, 3.4) if ash else randf_range(0.9, 2.5)
		_bits[o + 6] = 1.0 if ash else 0.0
		var big: float = randf()
		_bits[o + 7] = px * (1.0 if big < 0.58 else (2.0 if big < 0.92 else 3.0))
		_count += 1
