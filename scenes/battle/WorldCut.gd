class_name WorldCut
extends RefCounted
## Yama's Slash: for a moment the picture of the arena (the background, King Yama, the enemy) lies in two halves, slipped along the cut.
## A sheet over the arena that reads the screen under it (z 33: the effects of the cut, the hero while he is lifted, and the HUD stay whole).
## data/skills.json "executeFx" "world": slope (how much the cut falls to the right), px (one art pixel), steps [[s after the blow in real time, how far each half slips, how far it lifts off the cut (art px)]...];
## the last step must be 0. What the halves leave bare (the gap between them, the strips at the sides) is ink.

const CODE: String = """shader_type canvas_item;
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_nearest;
uniform vec2 at;
uniform float slope = 0.0;
uniform float slip = 0.0;
uniform float gap = 0.0;
uniform float px = 4.963;
uniform vec3 ink : source_color = vec3(0.035, 0.012, 0.03);
varying vec2 world;
void vertex() { world = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }
void fragment() {
	float d = world.y - at.y - slope * (world.x - at.x);
	float side = d < 0.0 ? 1.0 : -1.0;
	vec2 per_px = vec2(max(abs(dFdx(world.x)), 0.0001), max(abs(dFdy(world.y)), 0.0001));
	vec2 off = (vec2(1.0, slope) * slip + vec2(0.0, -gap)) * side / per_px;
	vec2 uv = SCREEN_UV - off * SCREEN_PIXEL_SIZE;
	float row = floor(world.y / px);   // the bare side strips end in a torn edge, on the art grid
	float torn = (5.0 + 3.0 * sin(row * 0.23) + 2.5 * sin(row * 0.71 + 1.0) + 3.0 * fract(sin(row * 12.99) * 43758.5)) * px / per_px.x * SCREEN_PIXEL_SIZE.x * clamp(slip / (8.0 * px), 0.0, 1.0);
	bool bare = side > 0.0 ? uv.x < torn : uv.x > 1.0 - torn;
	COLOR = vec4(abs(d) < gap || bare ? ink : texture(screen, uv).rgb, 1.0);
}"""
static var _shader: Shader = null


static func sheet_material() -> ShaderMaterial:
	if _shader == null:
		_shader = Shader.new()
		_shader.code = CODE
	var mat := ShaderMaterial.new()
	mat.shader = _shader
	return mat


static func open(arena: Node, at: Vector2, cfg: Dictionary) -> void:
	var steps: Array = cfg.get("steps", []) as Array
	if arena == null or steps.is_empty():
		return
	var mat: ShaderMaterial = sheet_material()
	mat.set_shader_parameter("at", at)
	mat.set_shader_parameter("slope", float(cfg.get("slope", 0.0)))
	mat.set_shader_parameter("px", float(cfg.get("px", 4.963)))
	var sheet := Polygon2D.new()
	sheet.polygon = PackedVector2Array([Vector2(at.x - 1300.0, at.y - 520.0), Vector2(at.x + 700.0, at.y - 520.0), Vector2(at.x + 700.0, at.y + 420.0), Vector2(at.x - 1300.0, at.y + 420.0)])
	sheet.material = mat
	sheet.z_index = 33
	sheet.visible = false
	arena.add_child(sheet)
	sheet.global_position = Vector2.ZERO
	var px: float = float(cfg.get("px", 4.963))
	var tw: Tween = sheet.create_tween().set_ignore_time_scale(true)
	var now: float = 0.0
	for s: Variant in steps:
		var e: Array = s as Array
		tw.tween_interval(maxf(0.001, float(e[0]) - now))
		now = float(e[0])
		tw.tween_callback(_slip.bind(sheet, mat, float(e[1]) * px, float(e[2]) * px))
	tw.tween_callback(sheet.queue_free)


static func _slip(sheet: Polygon2D, mat: ShaderMaterial, slip: float, gap: float) -> void:
	mat.set_shader_parameter("slip", slip)
	mat.set_shader_parameter("gap", gap)
	sheet.visible = slip > 0.0
