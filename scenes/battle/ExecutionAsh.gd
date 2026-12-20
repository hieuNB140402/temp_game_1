class_name ExecutionAsh
extends RefCounted
## A kill by Diêm La Trảm (ExecutionVfx.landed): the enemy's rig view is cut in two along the crescent's curve (a circle), the lips of the cut
## white-hot, the inner half (towards the circle's centre: the upper one) lifted off the outer one and thrown along `slide_dir` (the way
## the crescent went), then the body burns away from the cut outwards, cell by
## cell on the enemy's own art grid: each cell turns white, ember, red, ash and goes out (binary alpha, in steps, nothing soft). The view keeps
## this material: the enemy is gone (a new fight builds a new view).
## Numbers: data/skills.json "executeFx" "ash" (s from the blow, art px of the enemy): lipT, freezeT (the enemy's rig stops there: it stays
## in its recoil while it burns; its death clip, which starts with the victory, is not seen), split [[t, apart, slide]...], burnT, burnSecs, reachPx.

const CODE: String = """shader_type canvas_item;
uniform vec2 center;
uniform float radius = 400.0;
uniform vec2 slide_dir = vec2(-0.57, 0.82);
uniform float split = 0.0;
uniform float slide = 0.0;
uniform float burn = -1.0;
uniform float reach = 160.0;
uniform float grid = 4.0;
uniform float lip = 0.0;
uniform vec4 c_hot : source_color = vec4(1.0, 0.94, 0.77, 1.0);
uniform vec4 c_ember : source_color = vec4(1.0, 0.70, 0.29, 1.0);
uniform vec4 c_red : source_color = vec4(0.77, 0.12, 0.10, 1.0);
uniform vec4 c_dark : source_color = vec4(0.25, 0.03, 0.07, 1.0);
uniform vec4 c_ash : source_color = vec4(0.20, 0.17, 0.17, 1.0);
varying vec4 tint;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void vertex() { tint = COLOR; }
void fragment() {
	vec2 size = 1.0 / TEXTURE_PIXEL_SIZE;
	vec2 p = UV * size;
	vec2 v = p - center;
	vec2 nrm = v / max(length(v), 0.001);
	float side = length(v) >= radius ? 1.0 : -1.0;
	// the outer half stays; the inner one (towards the centre) is lifted in by split and slides along the cut by slide
	vec2 src = side > 0.0 ? p : p + nrm * split - slide_dir * slide;
	float sd = length(src - center) - radius;
	float keep = side > 0.0 ? step(0.0, sd) : step(sd, 0.0);
	vec4 col = texture(TEXTURE, src / size);
	float a = step(0.5, col.a) * keep;
	vec2 cell = floor(src / grid);
	float dist = abs(length((cell + 0.5) * grid - center) - radius);
	vec3 rgb = col.rgb;
	if (lip > 0.5 && dist < grid * 1.2) rgb = c_hot.rgb;
	else if (lip > 0.5 && dist < grid * 2.2) rgb = c_ember.rgb;
	else if (lip > 0.5 && dist < grid * 3.2) rgb = c_red.rgb;
	float wob = 0.06 * sin(cell.y * 0.21 + side * 1.3) + 0.04 * sin(cell.x * 0.47 + 2.0 + side) + 0.03 * sin(cell.y * 1.13 + side * 4.0) + 0.04 * hash(floor(cell * 0.5));   // a ragged front, like burning paper
	float k = burn - (dist / reach * 0.9 + wob);
	if (k > 0.0) {
		if (k < 0.06) rgb = c_hot.rgb;
		else if (k < 0.12) rgb = c_ember.rgb;
		else if (k < 0.18) rgb = c_red.rgb;
		else if (k < 0.24) rgb = c_dark.rgb;
		else if (k < 0.32) rgb = c_ash.rgb;
		else a = 0.0;
	}
	COLOR = vec4(rgb * tint.rgb, a * tint.a);
}"""
static var _shader: Shader = null


## Cuts the enemy along the circle round `center` of `radius` (world; `at` = a point of the cut on the body) and burns it away; `down` (world)
## is the way the inner (upper) half slides along the cut.
static func burn(enemy: UnitActor, at: Vector2, center: Vector2, radius: float, down: Vector2, cfg: Dictionary) -> void:
	var rv: RigView = enemy.rig_view()
	if rv == null or not is_instance_valid(rv.view):
		return   # a sprite enemy: the ash sheet alone
	if _shader == null:
		_shader = Shader.new()
		_shader.code = CODE
	var view: Sprite2D = rv.view
	var grid: float = float(rv.rig.meta.get("grid", 1))
	var c: Vector2 = view.to_local(center) - view.offset
	var r: float = (view.to_local(center + Vector2(radius, 0.0)) - view.to_local(center)).length()
	var d: Vector2 = ((view.to_local(at + down * 100.0) - view.offset) - (view.to_local(at) - view.offset)).normalized()
	var mat := ShaderMaterial.new()
	mat.shader = _shader
	mat.set_shader_parameter("center", c)
	mat.set_shader_parameter("radius", r)
	mat.set_shader_parameter("slide_dir", d)
	mat.set_shader_parameter("grid", grid)
	mat.set_shader_parameter("reach", float(cfg.get("reachPx", 44.0)) * grid)
	view.material = mat
	var tw: Tween = view.create_tween()   # in game time: a hit-stop holds it too
	var now: float = 0.0
	var ev: Array = [[float(cfg.get("lipT", 0.04)), func() -> void: mat.set_shader_parameter("lip", 1.0)],
		[float(cfg.get("freezeT", 0.1)), func() -> void: if is_instance_valid(rv.rig): rv.rig.process_mode = Node.PROCESS_MODE_DISABLED]]
	for s: Variant in cfg.get("split", [[0.3, 1, 0], [0.4, 2, 2]]) as Array:
		var e: Array = s as Array
		var apart: float = float(e[1]) * grid
		var along: float = float(e[2]) * grid if e.size() > 2 else 0.0
		ev.append([float(e[0]), func() -> void:
			mat.set_shader_parameter("split", apart)
			mat.set_shader_parameter("slide", along)])
	ev.sort_custom(func(x: Array, y: Array) -> bool: return float(x[0]) < float(y[0]))
	for e: Array in ev:
		if float(e[0]) > now:
			tw.tween_interval(float(e[0]) - now)
			now = float(e[0])
		tw.tween_callback(e[1] as Callable)
	var at_t: float = float(cfg.get("burnT", 0.55))
	if at_t > now:
		tw.tween_interval(at_t - now)
	tw.tween_method(func(x: float) -> void: mat.set_shader_parameter("burn", x), 0.0, 1.45, float(cfg.get("burnSecs", 0.6)))
