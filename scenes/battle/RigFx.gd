class_name RigFx
extends Node2D
## Engine-side FX for rig skill clips, driven by the "fx" tracks of an animation (see CutoutRig): katana heat (shader on the blade sprite),
## flames and sparks along the blade, a rage aura, blood drip, a ground fissure of flame stubs, flame walls (two emitters, behind and at the sides of the body)
## and a blade-tip trail. Everything lives inside the rig's SubViewport, so it shares the pixel look and the unit's flash / rim material.

const BLADE_SHADER: Shader = preload("res://assets/shaders/rig_blade.gdshader")
const RAMPS: Dictionary = {
	"fire": ["#7a2412", "#c8340e", "#f46212", "#ff9a1e", "#ffd042", "#fff096"],
	"blood": ["#4a0c1c", "#8a1428", "#c01c34", "#e8404f", "#ff8f93", "#ffd9d9"],
	"spark": ["#27415e", "#3f7fb5", "#7cc8f5", "#b4e6ff", "#e6f8ff", "#ffffff"],   # steel on steel: the parry
	"ash": ["#1c0d10", "#3a1812", "#66280f", "#964016", "#c8601e", "#f0a050"],   # Thế Tàn Tro: smouldering cinders
	"inferno": ["#4a0810", "#9a1418", "#e0281c", "#ff5a22", "#ffa23c", "#fff0b0"],   # Thế Hỏa Ngục: red-hot
	"purgatory": ["#101a3a", "#1f3f8a", "#3d78d6", "#6fb7ff", "#bfe3ff", "#ffffff"],   # Thế Luyện Ngục: cold fire
	"realm": ["#14062a", "#4a1a78", "#8a2fb8", "#d97bff", "#f2c2ff", "#ffffff"],   # A Tu La Giới: violet-black
}
## Baseline FX while a buff look is active and the current clip has no fx of its own.
const LOOKS: Dictionary = {
	"blood": {"ramp": "blood", "p": {"heat": 1.0, "flame": 0.35, "aura": 0.22, "sparks": 0.1}},
	"ward": {"ramp": "fire", "p": {"heat": 1.0, "flame": 0.3, "ward": 0.32, "sparks": 0.1}},
	"karma_ash": {"ramp": "ash", "p": {"heat": 1.0, "flame": 0.1, "sparks": 0.04}},
	"karma_inferno": {"ramp": "inferno", "p": {"heat": 1.0, "flame": 0.7, "sparks": 0.28}},
	"karma_purgatory": {"ramp": "purgatory", "p": {"heat": 1.0, "flame": 0.45, "sparks": 0.15}},
	"karma_realm": {"ramp": "realm", "p": {"heat": 1.0, "flame": 0.6, "aura": 0.25, "sparks": 0.2}},
}
const STEEL: Array = ["#262b34", "#3e4552", "#5a6372", "#8a93a2"]

var rig: CutoutRig
var _u: float = 1.0                       # canvas px -> rig px
var _blade_spr: Sprite2D
var _blade_mat: ShaderMaterial
var _tip: Vector2 = Vector2(160.0, -100.0)   # blade tip in blade-joint space
var _flames: CPUParticles2D
var _sparks: CPUParticles2D
var _aura: CPUParticles2D
var _drip: CPUParticles2D
var _cage_back: CPUParticles2D
var _cage_front: CPUParticles2D
var _seal: _Seal
var _glow: Sprite2D
var _trail: Line2D
var _trail_pts: Array[Vector2] = []
var _ramp: String = ""
var _pix: ImageTexture
var _pixfire: RigPixFire = null     # rigs on an art-pixel grid (meta "grid") burn with pixel fire instead of the soft flames and sparks


class _Seal extends Node2D:
	var reveal: float = 0.0
	var spin: float = 0.0
	var rx: float = 130.0
	var ry: float = 30.0
	var cols: Array = [Color.RED, Color.ORANGE]

	func _process(delta: float) -> void:
		spin += delta * 0.8
		visible = reveal > 0.01
		queue_redraw()

	func _draw() -> void:   # a fissure of flickering flame stubs along the ground, widening from the centre (no ring)
		var n: int = 48
		for i: int in range(n):
			var x: float = float(i) / float(n - 1) * 2.0 - 1.0
			if absf(x) > reveal:
				continue
			var h: float = 4.0 + 13.0 * absf(sin(float(i) * 1.9 + spin * 4.0))
			draw_rect(Rect2(Vector2(x * rx - 3.0, -h), Vector2(6.0, h)), cols[i % 2] as Color)


func setup(owner_rig: CutoutRig) -> void:
	rig = owner_rig
	_u = 1.0 / float(rig.meta.get("scale", 1))
	var img := Image.create(1, 1, false, Image.FORMAT_RGBA8)
	img.fill(Color.WHITE)
	_pix = ImageTexture.create_from_image(img)
	var b: Dictionary = rig.meta.get("blade", {}) as Dictionary
	_tip = _p(b.get("tip", [129, -101])) * _u
	var blade_joint: Node2D = rig.joint("blade")
	_blade_spr = rig.sprite("blade")
	_blade_mat = ShaderMaterial.new()
	_blade_mat.shader = BLADE_SHADER
	var tl: float = _tip.length()
	_blade_mat.set_shader_parameter("blade_len", tl)
	_blade_mat.set_shader_parameter("axis", _tip / tl)
	_blade_mat.set_shader_parameter("hilt_px", -_blade_spr.offset)
	var pts := PackedVector2Array()
	for i: int in range(26):
		pts.append(_tip * (0.1 + 0.9 * float(i) / 25.0))
	_flames = _emitter(blade_joint, 8, pts, 0.55, 130, Vector2(0, -110), 80.0, 160.0, 9.0, 15.0)
	_flames.spread = 28.0
	_sparks = _emitter(blade_joint, 9, pts, 0.8, 20, Vector2(0, -60), 70.0, 180.0, 3.0, 5.0)
	_sparks.spread = 120.0
	_aura = _emitter(rig.joint("torso"), 7, PackedVector2Array(), 1.0, 46, Vector2(0, -60), 25.0, 70.0, 5.0, 9.0)
	_aura.emission_shape = CPUParticles2D.EMISSION_SHAPE_SPHERE
	_aura.emission_sphere_radius = 90.0 * _u
	_aura.position = Vector2(0, -70.0 * _u)
	_aura.spread = 60.0
	_drip = _emitter(blade_joint, 9, PackedVector2Array([Vector2(0, 8)]), 0.55, 14, Vector2(0, 900), 15.0, 60.0, 4.0, 7.0)
	_drip.direction = Vector2.DOWN
	_drip.spread = 8.0
	var g: Vector2 = _p(rig.meta.get("ground", [225, 488])) * _u
	_cage_back = _emitter(rig, -1, _wall(false), 0.7, 200, Vector2(0, -150), 110.0, 200.0, 15.0, 24.0)
	_cage_front = _emitter(rig, 12, _wall(true), 0.7, 110, Vector2(0, -150), 70.0, 130.0, 12.0, 18.0)
	for c: CPUParticles2D in [_cage_back, _cage_front]:
		c.position = g
		c.direction = Vector2.UP
		c.spread = 10.0
	_seal = _Seal.new()
	_seal.position = g
	_seal.rx = 135.0 * _u
	_seal.ry = 31.0 * _u
	_seal.z_as_relative = false
	_seal.z_index = -2
	add_child(_seal)
	_glow = Sprite2D.new()
	var gt := GradientTexture2D.new()
	gt.fill = GradientTexture2D.FILL_RADIAL
	gt.fill_from = Vector2(0.5, 0.5)
	gt.fill_to = Vector2(1.0, 0.5)
	gt.width = 64
	gt.height = 64
	gt.gradient = Gradient.new()
	gt.gradient.colors = PackedColorArray([Color(1, 1, 1, 0.9), Color(1, 1, 1, 0.0)])
	_glow.texture = gt
	_glow.material = CanvasItemMaterial.new()
	(_glow.material as CanvasItemMaterial).blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_glow.position = _tip * 0.5
	_glow.rotation = _tip.angle()
	_glow.scale = Vector2(tl / 40.0, 1.3)
	_glow.z_as_relative = false
	_glow.z_index = 7
	blade_joint.add_child(_glow)
	_trail = Line2D.new()
	_trail.top_level = true
	_trail.width = 15.0 * _u
	var wc := Curve.new()
	wc.add_point(Vector2(0.0, 0.05))
	wc.add_point(Vector2(1.0, 1.0))
	_trail.width_curve = wc
	_trail.z_as_relative = false
	_trail.z_index = 6
	_trail.begin_cap_mode = Line2D.LINE_CAP_ROUND
	add_child(_trail)
	if rig.meta.has("grid"):
		_pixfire = RigPixFire.new()
		add_child(_pixfire)
		_pixfire.setup(blade_joint, _tip, float(rig.meta["grid"]))
		_glow.visible = false   # no soft glow round a pixel blade
	_set_ramp("fire")


## params: fx track values (heat, flame, sparks, aura, drip, seal, ward, trail); `active` = the animation has fx tracks.
func apply(params: Dictionary, ramp: String, active: bool) -> void:
	_blade_spr.material = _blade_mat if (active and params.has("heat")) else null   # no heat track = the katana stays as it is
	if not active:
		params = {}
	_set_ramp(ramp)
	var heat: float = float(params.get("heat", 0.0))
	_blade_mat.set_shader_parameter("heat", heat)
	_glow.modulate.a = clampf(heat * float(params.get("glow", 0.55)), 0.0, 1.0)
	if _pixfire != null:
		_pixfire.flame = float(params.get("flame", 0.0))
		_pixfire.embers = float(params.get("sparks", 0.0))
		params = params.duplicate()
		params.erase("flame"); params.erase("sparks")
	_drive(_flames, float(params.get("flame", 0.0)), 80.0, 160.0, 9.0, 15.0, true)
	_drive(_sparks, float(params.get("sparks", 0.0)), 70.0, 180.0, 3.0, 5.0, true)
	_drive(_aura, float(params.get("aura", 0.0)), 25.0, 70.0, 5.0, 9.0, false)
	_drive(_drip, float(params.get("drip", 0.0)), 15.0, 60.0, 4.0, 7.0, false)
	var w: float = float(params.get("ward", 0.0))
	_drive(_cage_back, w, 110.0, 200.0, 15.0, 24.0, false)
	_drive(_cage_front, w * 0.55, 70.0, 130.0, 12.0, 18.0, false)
	_seal.reveal = float(params.get("seal", 0.0))
	var tv: float = float(params.get("trail", 0.0))   # > 0.5 draws the tip trail; the value also scales its width
	_trail.width = (6.0 + 9.0 * clampf(tv, 0.0, 3.0)) * _u
	_trail_step(tv > 0.5)


func _drive(e: CPUParticles2D, v: float, vmin: float, vmax: float, smin: float, smax: float, follow_up: bool) -> void:
	e.emitting = v > 0.03
	var k: float = 0.45 + 0.55 * clampf(v, 0.0, 1.6)   # above 1 = bigger / faster than the usual maximum
	e.initial_velocity_min = vmin * k * _u
	e.initial_velocity_max = vmax * k * _u
	e.scale_amount_min = smin * k * _u
	e.scale_amount_max = smax * k * _u
	if follow_up:   # flames rise in world space whatever the katana angle
		e.direction = e.global_transform.basis_xform_inv(Vector2.UP).normalized()   # also right under a mirrored blade (the katana turned back)


func _trail_step(on: bool) -> void:
	if on:
		_trail_pts.append(rig.joint("blade").to_global(_tip))
	elif not _trail_pts.is_empty():
		_trail_pts.pop_front()
	while _trail_pts.size() > 10:
		_trail_pts.pop_front()
	_trail.clear_points()
	for p: Vector2 in _trail_pts:
		_trail.add_point(p)


func _set_ramp(ramp: String) -> void:
	if ramp == _ramp or not RAMPS.has(ramp):
		return
	_ramp = ramp
	var hex: Array = RAMPS[ramp]
	var cols: Array[Color] = []
	for h: Variant in hex:
		cols.append(Color(str(h)))
	var hot: Array[Vector3] = []
	for c: Color in cols:
		hot.append(Vector3(c.r, c.g, c.b))
	_blade_mat.set_shader_parameter("hot", hot)
	var st: Array[Vector3] = []
	for s: Variant in STEEL:
		var c: Color = Color(str(s))
		st.append(Vector3(c.r, c.g, c.b))
	_blade_mat.set_shader_parameter("steel", st)
	var grad := Gradient.new()
	grad.offsets = PackedFloat32Array([0.0, 0.3, 0.65, 0.9, 1.0])
	grad.colors = PackedColorArray([cols[5], cols[4], cols[3], cols[1], Color(cols[0], 0.0)])
	for e: CPUParticles2D in [_flames, _sparks, _aura]:
		e.color_ramp = grad
	if _pixfire != null:
		_pixfire.cols = cols
	var cage := Gradient.new()   # a wall of fire: bright yellow at the root, orange body, dark red tips
	cage.offsets = PackedFloat32Array([0.0, 0.25, 0.55, 0.85, 1.0])
	cage.colors = PackedColorArray([cols[4], cols[3], cols[2], cols[1], Color(cols[0], 0.0)])
	_cage_back.color_ramp = cage
	_cage_front.color_ramp = cage
	var dg := Gradient.new()
	dg.colors = PackedColorArray([cols[3], cols[1]])
	_drip.color_ramp = dg
	_glow.modulate = Color(cols[3], _glow.modulate.a)
	var tg := Gradient.new()   # oldest point transparent -> newest opaque: a tapering streak
	tg.colors = PackedColorArray([Color(cols[3], 0.0), Color(cols[5], 0.9)])
	_trail.gradient = tg
	_seal.cols = [cols[3], cols[2]]


func _emitter(parent: Node, z: int, points: PackedVector2Array, life: float, amount: int, grav: Vector2, vmin: float, vmax: float, smin: float, smax: float) -> CPUParticles2D:
	var e := CPUParticles2D.new()
	e.texture = _pix
	e.local_coords = false
	e.emitting = false
	e.amount = amount
	e.lifetime = life
	e.gravity = grav * _u
	e.initial_velocity_min = vmin * _u
	e.initial_velocity_max = vmax * _u
	e.scale_amount_min = smin * _u
	e.scale_amount_max = smax * _u
	var curve := Curve.new()
	curve.add_point(Vector2(0.0, 1.0))
	curve.add_point(Vector2(1.0, 0.15))
	e.scale_amount_curve = curve
	if not points.is_empty():
		e.emission_shape = CPUParticles2D.EMISSION_SHAPE_POINTS
		e.emission_points = points
	e.z_as_relative = false
	e.z_index = z
	parent.add_child(e)
	return e


## Where the flame walls burn: behind him a straight wall along the ground, in front only a post at each side (no ring).
func _wall(near: bool) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i: int in range(40):
		var x: float = (float(i) / 39.0 * 2.0 - 1.0) * 135.0
		if near and absf(x) < 95.0:
			continue
		pts.append(Vector2(x, 0.0) * _u)
	return pts


func _p(a: Variant) -> Vector2:
	var arr: Array = a as Array
	return Vector2(float(arr[0]), float(arr[1]))
