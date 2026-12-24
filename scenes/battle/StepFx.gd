class_name StepFx
extends RefCounted
## U Minh Bộ's own pixel effects (sheets from art_src/hero_samurai64/fx/make_step_fx.py, numbers in data/skills.json sk_karma_step):
## "shadowStep": the hero comes apart into a pool of netherworld shadow and climbs out of another (SkillMotion._shadow_step times it); his rig view
## goes to a flat shadow with a red rim and drops out art-pixel cell by cell from the feet up, in steps (binary alpha, no fade).
## "stepBlast": the Nghiệp Hỏa he sets off (KarmaVfx._step at the impact): a karma flame lights on the enemy for every stack, then they go off one
## after another, each a crack torn open with fire bursting out of it; from 6 stacks (the bonus) the last one blows the biggest.

const SKILL: String = "sk_karma_step"
const DISSOLVE_CODE: String = """shader_type canvas_item;
uniform float fade = 0.0;
uniform float dark = 0.0;
uniform vec4 shade : source_color = vec4(0.09, 0.03, 0.08, 1.0);
uniform vec4 rim : source_color = vec4(0.66, 0.10, 0.09, 1.0);
uniform float grid = 6.0;
uniform float top = 0.30;
uniform float bottom = 0.71;
uniform float sink = 0.0;   // 0 standing .. 1 gone below the ground line
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float keep(float a, vec2 uv, vec2 cells) {   // the alpha is sampled by the caller: TEXTURE is not passed to a function (some renderers reject a built-in sampler as an argument)
	vec2 cp = floor(uv * cells);
	float yn = clamp((bottom - (cp.y + 0.5) / cells.y) / max(0.01, bottom - top), 0.0, 1.0);
	return step(0.5, a) * step(fade * 1.1 - 0.05, yn * 0.6 + hash(cp) * 0.4);
}
void fragment() {
	vec2 d = TEXTURE_PIXEL_SIZE * grid;
	vec2 cells = 1.0 / d;
	vec2 uv = UV - vec2(0.0, floor(sink * (bottom - top) * 1.04 * cells.y + 0.5) / cells.y);
	float k = keep(texture(TEXTURE, uv).a, uv, cells);
	vec2 ux = vec2(d.x, 0.0);
	vec2 uy = vec2(0.0, d.y);
	float inner = keep(texture(TEXTURE, uv + ux).a, uv + ux, cells) * keep(texture(TEXTURE, uv - ux).a, uv - ux, cells) * keep(texture(TEXTURE, uv + uy).a, uv + uy, cells) * keep(texture(TEXTURE, uv - uy).a, uv - uy, cells);
	if (sink > 0.0 && UV.y > bottom) k = 0.0;
	vec3 col = mix(texture(TEXTURE, uv).rgb, shade.rgb, dark);
	if (dark > 0.5 && inner < 0.5) col = rim.rgb;
	COLOR = vec4(col, k * COLOR.a);
}"""
const OUT_STEPS: Array = [[0.1, 0.0, 0.06], [0.2, 0.0, 0.2], [0.3, 0.0, 0.38], [0.4, 0.0, 0.58], [0.45, 0.0, 0.8], [0.45, 0.0, 1.0]]   # [dark, fade, sink] in turn: he is drawn down through the pit
const IN_STEPS: Array = [[0.45, 0.0, 0.85], [0.4, 0.0, 0.62], [0.3, 0.0, 0.4], [0.2, 0.0, 0.2], [0.1, 0.0, 0.07], [0.0, 0.0, 0.0]]
static var _shader: Shader = null


## The skill's block of numbers (data/skills.json).
static func cfg(key: String) -> Dictionary:
	var dm: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("DataManager")
	var s: Dictionary = dm.call("get_skill", SKILL) as Dictionary if dm != null else {}
	return s.get(key, {}) as Dictionary


## True when the pixel sheets are there (data/karma_fx.json drops the procedural smoke for them).
static func pixel() -> bool:
	return FxLayers.dropped("vfx_karma_step", "smoke") and FxFlip.available(str(cfg("shadowStep").get("fx", "")))


## The pit at `ground` (world), just behind him: it opens on both sides. Only where he goes down (`out`) hands come up behind and before him, take
## hold and pull him under.
static func shadow(actor: UnitActor, ground: Vector2, st: Dictionary, out: bool = false) -> void:
	if actor.get_parent() == null:
		return
	var at: Vector2 = ground + Vector2(0.0, float(st.get("dy", 4.0)))
	var opts: Dictionary = {"px": st.get("px", 4.963), "z": st.get("z", 0), "behind": actor, "flip_x": randf() < 0.5}
	FxFlip.play(actor.get_parent(), str(st.get("fx", "")), at, opts)
	if out and FxFlip.available(str(st.get("hands", ""))):
		FxFlip.play(actor.get_parent(), str(st["hands"]), at, opts)
		FxFlip.play(actor.get_parent(), str(st["handsFront"]), at, {"px": opts["px"], "z": 34, "flip_x": opts["flip_x"]})


## Steps him into the shadow (out) or out of it over `secs`. Without a rig he is faded instead.
static func dissolve(actor: UnitActor, out: bool, secs: float, st: Dictionary) -> void:
	var rv: RigView = actor.rig_view()
	if rv == null:
		var fw: Tween = actor.create_tween()
		fw.tween_property(actor.visual_root, "modulate:a", 0.0 if out else 1.0, secs)
		return
	if _shader == null:
		_shader = Shader.new()
		_shader.code = DISSOLVE_CODE
	if rv.view.has_meta("step_tw"):
		var old: Tween = rv.view.get_meta("step_tw") as Tween
		if old != null and old.is_valid():
			old.kill()
	if not rv.view.has_meta("step_mat"):
		rv.view.set_meta("step_mat", rv.view.material)
	var mat := ShaderMaterial.new()
	mat.shader = _shader
	mat.set_shader_parameter("grid", float(rv.rig.meta.get("grid", 6)))
	mat.set_shader_parameter("shade", _col(st.get("shade", [0.09, 0.03, 0.08])))
	mat.set_shader_parameter("rim", _col(st.get("rim", [0.66, 0.10, 0.09])))
	rv.view.material = mat
	actor.visual_root.modulate.a = 1.0
	var steps: Array = OUT_STEPS if out else IN_STEPS
	_step_to(0.0, mat, steps)
	var tw: Tween = rv.create_tween().set_ignore_time_scale(true)   # a hit-stop must not hold him half in the shadow
	rv.view.set_meta("step_tw", tw)
	tw.tween_method(_step_to.bind(mat, steps), 0.0, 0.999, secs)   # by time, so a slow frame skips a step instead of stretching the dissolve
	tw.tween_callback(_done.bind(actor, rv, out))


static func _step_to(p: float, mat: ShaderMaterial, steps: Array) -> void:
	var s: Array = steps[clampi(int(p * float(steps.size())), 0, steps.size() - 1)] as Array
	mat.set_shader_parameter("dark", float(s[0]))
	mat.set_shader_parameter("fade", float(s[1]))
	mat.set_shader_parameter("sink", float(s[2]))


static func _done(actor: UnitActor, rv: RigView, out: bool) -> void:
	if not is_instance_valid(rv):
		return
	if out and is_instance_valid(actor):
		actor.visual_root.modulate.a = 0.0
	rv.view.material = rv.view.get_meta("step_mat") as Material
	rv.view.remove_meta("step_mat")
	rv.view.remove_meta("step_tw")


## The blast at the impact: `stacks` karma flames, then one eruption per stack along stepBlast.points (offsets from the enemy's feet); from
## bigFrom stacks the last one is the big one on the body's middle. Returns false when the sheets are not there (KarmaVfx draws its own burst then).
static func blast(host: Node, e_ground: Vector2, stacks: int) -> bool:
	var b: Dictionary = cfg("stepBlast")
	var fx: Array = b.get("fx", []) as Array
	if fx.is_empty() or not FxFlip.available(str(fx[0])):
		return false
	var n: int = clampi(stacks, 0, 9)
	var pts: Array = b.get("points", [[-30, -175]]) as Array
	var px: float = float(b.get("px", 4.963))
	var first: float = float(b.get("first", 0.1))
	var every: float = minf(float(b.get("every", 0.065)), float(b.get("span", 0.45)) / maxf(1.0, float(n - 1)))
	for i: int in range(n):
		var last: bool = i == n - 1 and n >= int(b.get("bigFrom", 6))   # the big one tells the bonus (from 6 stacks: AP back and a mark)
		var at: Vector2 = e_ground + (_v2(b.get("center", [-30, -175])) if last else _v2(pts[i % pts.size()]))
		var t: float = first + every * float(i)
		var lit: float = float(b.get("light", 0.016)) * float(i)   # the karma flames light one after another, quickly: the count reads first
		FxFlip.play(host, str(b.get("brand", "")), at + Vector2(0.0, -4.0), {"px": px, "z": 35, "loop": true, "delay": lit, "life": t - lit})
		FxFlip.play(host, str(b.get("big", fx[0])) if last else str(fx[i % fx.size()]), at, {"px": px, "z": 36, "delay": t, "flip_x": i % 2 == 1})
		VfxKit.later(host, t, VfxKit.shake.bind(host, 18.0 if last else 5.0 + 1.2 * float(i), 0.16 if last else 0.08))
		if last:
			VfxKit.later(host, t, VfxKit.hit_stop.bind(host, 0.06, 0.05))
	return true


static func _v2(a: Variant) -> Vector2:
	var v: Array = a as Array
	return Vector2(float(v[0]), float(v[1]))


static func _col(a: Variant) -> Color:
	var v: Array = a as Array
	return Color(float(v[0]), float(v[1]), float(v[2]), float(v[3]) if v.size() > 3 else 1.0)
