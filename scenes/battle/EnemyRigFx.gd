class_name EnemyRigFx
extends Node2D
## FX of an enemy rig's clips (rig.json meta "weapon"), driven by the clip's "fx" tracks (see CutoutRig.evaluate). Lives inside the rig's
## SubViewport like RigFx, so it shares the pixel look and the unit's flash / rim material. No rings or domes anywhere.
##   trail   0..1   a smear swept by the weapon between its tip and its middle (newest bright, oldest gone)
##   (more smears from rig.json "smears": [{param, tip, mid, copies, gap, len, outer, inner}], points named in "fx_points": the claw's
##   three rake streaks, the tail's lash)
##   eyes    0..1   the eyes flare (meta "eyes": points in head space)
##   smoke   0..1   black ash rising off the body, with a few dying embers
##   fade    0..1   pixel dissolve of the body, the top first (shader on the part sprites)
##   everything on the ground or on contact (impact, stomp, gore, scrape, dash, sweep, roar): EnemyRigBursts, from rig.json "bursts"
## frenzy (set by EnemyMoveDirector when the enemy enters its Frenzy phase): the smears burn blood red and the eyes never go dark.
## glow (rig.json "glow"): a passive shown on the body, EnemyRigGlow (Malvok's Spined Carapace; PassiveHud turns it on and off).
## rims (rig.json "rims" or a clip's "rims"): hard pixel rims round parts while a param is up, EnemyRigRim (Veyrath's tail on Tử Trảo & Vĩ Gai).

const K = preload("res://scenes/battle/EnemyFxKit.gd")
const SMEAR_INNER: float = 0.62   # the weapon's smear covers the outer part of the blade only: a crescent, not a wedge
const FRENZY_OUTER: Color = Color("ff5a44")
const FRENZY_INNER: Color = Color("4a0d14")

var rig: CutoutRig
var bursts: EnemyRigBursts
var glow: EnemyRigGlow = null
var rim: EnemyRigRim = null
var loops: EnemyRigLoops = null   # rig.json "loops": looping sheets at a point while a param is up (Vaelor's stun wisps)
var cloth: RigCloth = null   # rig.json "cloth": waves on a cloak
var frenzy: bool = false:
	set(v):
		frenzy = v
		for s: _Smear in _smears:
			s.outer = FRENZY_OUTER if v else s.base_outer
			s.inner = FRENZY_INNER if v else s.base_inner
var _ground_y: float = 600.0
var _smears: Array[_Smear] = []
var _smoke: CPUParticles2D
var _embers: CPUParticles2D
var _eyes: _Eyes
var _mat: ShaderMaterial


class _Smear extends Node2D:   # quads between successive outer / inner samples, drawn as triangles so a fast swing never fails to triangulate
	var param: String = "trail"
	var length: int = 5
	var tip_joint: Node2D
	var mid_joint: Node2D
	var tip: Vector2
	var mid: Vector2
	var offset: Vector2   # joint-space shift of both points (one of the claw's three streaks)
	var outer: Color = EnemyFxKit.BONE
	var inner: Color = EnemyFxKit.BLOOD
	var base_outer: Color = EnemyFxKit.BONE
	var base_inner: Color = EnemyFxKit.BLOOD
	var tips: Array[Vector2] = []
	var mids: Array[Vector2] = []

	func step(on: bool) -> void:
		if on and tip_joint != null and mid_joint != null:
			tips.append(tip_joint.to_global(tip + offset))
			mids.append(mid_joint.to_global(mid + offset))
		elif not tips.is_empty():
			tips.pop_front()
			mids.pop_front()
		else:
			return
		while tips.size() > length:
			tips.pop_front()
			mids.pop_front()
		queue_redraw()

	func _draw() -> void:
		var n: int = tips.size()
		for i: int in range(n - 1):
			var a0: float = float(i) / float(n - 1) * 0.75
			var a1: float = float(i + 1) / float(n - 1) * 0.75
			var c := PackedColorArray([Color(outer, a0), Color(outer, a1), Color(inner, 0.0), Color(inner, 0.0)])
			var q := PackedVector2Array([tips[i], tips[i + 1], mids[i + 1], mids[i]])
			_tri(q[0], q[1], q[2], c[0], c[1], c[2])
			_tri(q[0], q[2], q[3], c[0], c[2], c[3])

	## A blade held still leaves points on top of each other: such a flat triangle draws nothing and the renderer
	## logs "triangulation failed", so it is skipped.
	func _tri(p0: Vector2, p1: Vector2, p2: Vector2, c0: Color, c1: Color, c2: Color) -> void:
		if absf((p1 - p0).cross(p2 - p0)) < 0.5:
			return
		draw_polygon(PackedVector2Array([p0, p1, p2]), PackedColorArray([c0, c1, c2]))


class _Eyes extends Node2D:
	var pts: Array[Vector2] = []
	var amount: float = 0.0
	var cell: float = 4.0
	var cols: Array = [Color(1.0, 0.22, 0.16), Color(1.0, 0.86, 0.62), Color(1.0, 0.3, 0.2)]   # glow, core, streak (rig.json "eye_colors")

	func _draw() -> void:
		if amount <= 0.01:
			return
		for p: Vector2 in pts:
			draw_rect(Rect2(p - Vector2(cell, cell * 0.5), Vector2(cell * 2.0, cell)), Color(cols[0] as Color, amount))
			draw_rect(Rect2(p - Vector2(cell * 0.5, cell * 0.5), Vector2(cell, cell)), Color(cols[1] as Color, amount))
			draw_rect(Rect2(p + Vector2(cell, -cell * 0.25), Vector2(cell * 3.0 * amount, cell * 0.5)), Color(cols[2] as Color, amount * 0.6))


func setup(owner_rig: CutoutRig) -> void:
	rig = owner_rig
	var w: Dictionary = rig.meta.get("weapon", {}) as Dictionary
	var weapon: Node2D = rig.joint(str(w.get("joint", "")))
	var tip: Vector2 = K.v2(w.get("tip", [0, 0]))
	_ground_y = float((rig.meta.get("ground", [0, 600]) as Array)[1])
	var cell: float = float(rig.meta.get("grid", 4))
	_add_smear("trail", weapon, tip, weapon, tip * SMEAR_INNER, Vector2.ZERO, 5, K.BONE, K.BLOOD)
	var pts: Dictionary = rig.meta.get("fx_points", {}) as Dictionary
	for s: Variant in rig.meta.get("smears", []):
		var d: Dictionary = s as Dictionary
		var a: Array = pts.get(str(d.get("tip", "")), []) as Array
		var b: Array = pts.get(str(d.get("mid", "")), []) as Array
		if a.size() != 2 or b.size() != 2: continue
		var copies: int = int(d.get("copies", 1))
		var gap: Vector2 = K.v2(d.get("gap", [0, 0]))
		for i: int in range(copies):
			var off: Vector2 = gap * (float(i) - float(copies - 1) * 0.5)
			_add_smear(str(d.get("param", "")), rig.joint(str(a[0])), K.v2(a[1]), rig.joint(str(b[0])), K.v2(b[1]), off, int(d.get("len", 5)),
					Color(str(d.get("outer", "e2cfa6"))), Color(str(d.get("inner", "6b1d26"))))
	bursts = EnemyRigBursts.new()
	add_child(bursts)
	bursts.setup(rig, weapon, tip)
	if rig.meta.has("glow"):
		glow = EnemyRigGlow.new()
		add_child(glow)
		glow.setup(rig)
	if not EnemyRigRim.specs(rig.meta).is_empty():
		rim = EnemyRigRim.new()
		add_child(rim)
		rim.setup(rig)
	if rig.meta.has("loops"):
		loops = EnemyRigLoops.new()
		add_child(loops)
		loops.setup(rig)
	var torso: Node2D = rig.joint("torso")
	var px: ImageTexture = K.pixel()
	_smoke = K.emitter(torso, px, 80, 1.35, Vector2(0, -80), Vector2.UP, 40.0, 10.0, 45.0, cell * 1.5, cell * 2.5,
			K.fade([Color(0.30, 0.25, 0.24, 0.9), Color(0.52, 0.47, 0.44, 0.55), Color(0.62, 0.58, 0.55, 0.0)]))
	var ash: Dictionary = rig.meta.get("ash_colors", {}) as Dictionary   # a rig's own ember / ash tint for its death (Veyrath: violet)
	var emb: Color = Color(str(ash["ember"])) if ash.has("ember") else K.EMBER
	_embers = K.emitter(torso, px, 28, 1.0, Vector2(0, -100), Vector2.UP, 50.0, 20.0, 70.0, cell * 0.6, cell, K.fade([emb, Color(Color(str(ash["fade"])) if ash.has("fade") else K.BLOOD, 0.0)]))
	for e: CPUParticles2D in [_smoke, _embers]:
		e.one_shot = false
		e.explosiveness = 0.0
		e.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
		e.emission_rect_extents = Vector2(14.0 * cell, 16.0 * cell)
		e.position = Vector2(0.0, -24.0 * cell)
		K.place(e, 30)
	_smoke.scale_amount_curve = K.curve(0.6, 1.7)
	_eyes = _Eyes.new()
	_eyes.cell = cell
	for i: int in range(mini(3, (rig.meta.get("eye_colors", []) as Array).size())): _eyes.cols[i] = Color(str(rig.meta["eye_colors"][i]))
	for p: Variant in rig.meta.get("eyes", []):
		_eyes.pts.append(K.v2(p))
	K.place(_eyes, 16)
	var head: Node2D = rig.joint("head")
	(head if head != null else self).add_child(_eyes)   # the Eclipsed Knight has no head: an eyes node without a parent is never freed
	_mat = ShaderMaterial.new()
	_mat.shader = preload("res://assets/shaders/rig_dissolve.gdshader")
	_mat.set_shader_parameter("cell", cell)
	_mat.set_shader_parameter("top", _ground_y - float(rig.meta.get("dissolve_h", 240)))
	_mat.set_shader_parameter("bottom", _ground_y)
	if ash.has("ember"): _mat.set_shader_parameter("ember", emb)
	if ash.has("ash"): _mat.set_shader_parameter("ash", Color(str(ash["ash"])))
	rig.material = _mat
	for p: Variant in rig.meta.get("parts", []):   # every joint and part sprite down the chain takes the rig's material (a joint in between would cut it)
		var pn: String = str((p as Dictionary)["name"])
		for n: CanvasItem in [rig.joint(pn), rig.sprite(pn)]:
			if n != null:
				n.use_parent_material = true
	cloth = RigCloth.attach(rig, _mat)


func _add_smear(param: String, tj: Node2D, tip: Vector2, mj: Node2D, mid: Vector2, off: Vector2, length: int, outer: Color, inner: Color) -> void:
	var s := _Smear.new()
	s.param = param
	s.tip_joint = tj
	s.mid_joint = mj
	s.tip = tip
	s.mid = mid
	s.offset = off
	s.length = length
	s.outer = outer
	s.inner = inner
	s.base_outer = outer
	s.base_inner = inner
	s.top_level = true
	K.place(s, 23)
	add_child(s)
	_smears.append(s)


## Seconds until the held attack clip's blow has landed (its "hit", else its last "impact" key), so the unit stays where it struck; 0 when none
## is pending. A dodge ends the enemy's turn before the blow comes down: without this he would walk home mid-swing and hit the floor there.
func blow_left() -> float:
	if rig.hold == "" or rig.current != rig.hold or not rig.playing: return 0.0
	var a: Dictionary = (rig.meta.get("anims", {}) as Dictionary).get(rig.hold, {}) as Dictionary
	var t_hit: float = float(a.get("hit", 0.0))
	if not a.has("hit"):
		for k: Variant in ((a.get("fx", {}) as Dictionary).get("impact", []) as Array):
			if float((k as Array)[1]) > 0.0: t_hit = float((k as Array)[0])
	return maxf(0.0, (t_hit + 0.15 - rig.time) / maxf(rig.speed, 0.01))


func apply(p: Dictionary) -> void:
	for s: _Smear in _smears:
		s.step(float(p.get(s.param, 0.0)) > 0.5)
	bursts.apply(p)
	if rim != null: rim.apply(p)
	if loops != null: loops.apply(p)
	if glow != null: glow.lit = float(p.get("spines", 0.0)) > 0.5
	var eyes: float = maxf(float(p.get("eyes", 0.0)), 0.6 if frenzy else 0.0)
	if not is_equal_approx(eyes, _eyes.amount):
		_eyes.amount = eyes
		_eyes.queue_redraw()
	var sm: bool = float(p.get("smoke", 0.0)) > 0.5
	_smoke.emitting = sm
	_embers.emitting = sm
	_mat.set_shader_parameter("fade", float(p.get("fade", 0.0)))
	if cloth != null: cloth.apply(p)
