class_name StarkFx
extends RefCounted
## An impact frame: for a few hundredths of a second the arena is two colours, a flat ground with the fighters as black shapes on it and every bright light in a third, while the
## picture jumps toward the blow. A flat sheet under the fighters and one over everything in the arena that reads the screen (as WorldCut does; the HUD stays whole).
## data/karma_fx.json {"stark": {"frames": [[s after its t, "ground" colour, "ink" colour, "light" colour, zoom] ...], "end": s, "dark": [the frames of her Corrupted form]}, "dx", "dy", "t"}.
## A frame without colours ("") only zooms. The clock is real time: a hit-stop does not hold it.

const CODE: String = """shader_type canvas_item;
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_nearest;
uniform vec2 at;
uniform float zoom = 1.0;
uniform bool stark = false;
uniform vec3 ground : source_color;
uniform vec3 ink : source_color;
uniform vec3 light : source_color;
varying vec2 world;
void vertex() { world = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }
void fragment() {
	vec2 per_px = vec2(max(abs(dFdx(world.x)), 0.0001), max(abs(dFdy(world.y)), 0.0001));
	vec2 uv = SCREEN_UV - (world - at) * (1.0 - 1.0 / zoom) / per_px * SCREEN_PIXEL_SIZE;
	vec3 c = texture(screen, uv).rgb;
	if (stark) {
		bool plain = distance(c, vec3(0.0, 1.0, 0.0)) < 0.12;
		c = plain ? ground : (max(c.r, max(c.g, c.b)) > 0.97 ? light : ink);
	}
	COLOR = vec4(c, 1.0);
}"""
const FIELD: Array[Vector2] = [Vector2(-800, -800), Vector2(2700, -800), Vector2(2700, 2800), Vector2(-800, 2800)]
static var _shader: Shader = null


static func sheet_material() -> ShaderMaterial:
	if _shader == null:
		_shader = Shader.new()
		_shader.code = CODE
	var mat := ShaderMaterial.new()
	mat.shader = _shader
	return mat


static func open(arena: Node, at: Vector2, cfg: Dictionary, dark: bool) -> void:
	var frames: Array = cfg.get("dark" if dark and cfg.has("dark") else "frames", []) as Array
	if arena == null or not is_instance_valid(arena) or frames.is_empty(): return
	var mat: ShaderMaterial = sheet_material()
	mat.set_shader_parameter("at", at)
	var under: Polygon2D = _sheet(arena)   # pure green: the one colour nothing in the game has, so the sheet above knows the ground
	under.color = Color(0, 1, 0)
	var row: int = -1   # over the stage and the darkness a skill lays on it (FxLayers._dim), under the fighters and what is drawn behind them
	for c: Node in arena.get_children():
		if c.name == &"BattleAtmosphere" or str(c.name).begins_with("Dim"): row = c.get_index()
	if row >= 0: arena.move_child(under, row + 1)
	var over: Polygon2D = _sheet(arena)
	over.material = mat
	over.z_index = 60
	var tw: Tween = over.create_tween().set_ignore_time_scale(true)
	var now: float = 0.0
	for f: Variant in frames:
		var e: Array = f as Array
		if float(e[0]) > now: tw.tween_interval(float(e[0]) - now)
		now = float(e[0])
		tw.tween_callback(_show.bind(under, over, mat, e))
	tw.tween_interval(maxf(0.01, float(cfg.get("end", now)) - now))
	tw.tween_callback(under.queue_free)
	tw.tween_callback(over.queue_free)


static func _sheet(arena: Node) -> Polygon2D:
	var s := Polygon2D.new()
	s.polygon = PackedVector2Array(FIELD)
	s.visible = false
	arena.add_child(s)
	return s


static func _show(under: Polygon2D, over: Polygon2D, mat: ShaderMaterial, e: Array) -> void:
	var stark: bool = not str(e[1]).is_empty()
	under.visible = stark
	over.visible = true
	mat.set_shader_parameter("stark", stark)
	mat.set_shader_parameter("zoom", float(e[4]))
	if stark:
		for i: int in range(3): mat.set_shader_parameter(["ground", "ink", "light"][i], Color(str(e[1 + i])))
