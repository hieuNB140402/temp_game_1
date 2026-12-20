class_name KarmaVfx
extends RefCounted
## Skill VFX of "Vô Vỏ Chi Kiếm" (see KarmaCombat, docs/ai_specs/05): procedural slashes, flares, pixel flame bursts, scars, cracks, sparks and embers, never circles or rings (project rule).
## `play()` is called through SkillVfx.play for the ids in IDS, at the skill's impact; positions are world coordinates. Each effect is timed against its rig clip (rig_skills.py).

const IDS: Array[String] = ["vfx_karma_chain", "vfx_karma_rush", "vfx_karma_guard", "vfx_karma_step"]
const FIRE: Color = Color(1.0, 0.46, 0.10)
const GOLD: Color = Color(1.0, 0.82, 0.34)
const WHITE_HOT: Color = Color(1.0, 0.97, 0.82)
const COLD: Color = Color(0.44, 0.72, 1.0)
const DEEP: Color = Color(0.45, 0.06, 0.10)
const STANCE_COLOR: Dictionary = {"ASH": Color(0.80, 0.72, 0.60), "INFERNO": Color(1.0, 0.36, 0.12), "PURGATORY": Color(0.44, 0.72, 1.0), "REALM": Color(0.85, 0.45, 1.0)}


## A one-shot burst of square pixel particles (fire, smoke, embers) at `pos` (local to `parent`). `explosive` 1 = they all leave at once, 0 = spread over the lifetime.
## The point of a burst over a shape: fire reads as fire, and it can be sized by what the skill does (stacks, hits) instead of a fixed picture.
static func burst(parent: Node, pos: Vector2, count: int, speed: Vector2, life: float, size: Vector2, cols: Array[Color], dir: Vector2 = Vector2.UP, spread: float = 180.0, gravity: Vector2 = Vector2(0.0, -40.0), extents: Vector2 = Vector2.ZERO, explosive: float = 0.92) -> CPUParticles2D:
	var p := CPUParticles2D.new()
	p.texture = VfxKit.pixel_tex()
	p.local_coords = false
	p.one_shot = true
	p.explosiveness = explosive
	p.amount = count
	p.lifetime = life
	p.direction = dir
	p.spread = spread
	p.gravity = gravity
	p.initial_velocity_min = speed.x
	p.initial_velocity_max = speed.y
	p.scale_amount_min = size.x / 4.0   # the particle texture is 4 px wide
	p.scale_amount_max = size.y / 4.0
	if extents != Vector2.ZERO:
		p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
		p.emission_rect_extents = extents
	var g := Gradient.new()
	var offs := PackedFloat32Array()
	for i: int in range(cols.size()):
		offs.append(float(i) / float(cols.size() - 1))
	g.offsets = offs
	g.colors = PackedColorArray(cols)
	p.color_ramp = g
	p.position = pos
	parent.add_child(p)
	p.emitting = true
	return p


## A cut that stays: the slash leaves a glowing scar that smoulders and fades (Nghiệp Hỏa is carved into the foe).
static func scar(parent: Node2D, a: Vector2, b: Vector2, secs: float) -> void:
	var line := Line2D.new()
	line.points = PackedVector2Array([a, b])
	line.width = 5.0
	line.default_color = Color(1.0, 0.5, 0.12, 0.9)
	line.material = VfxKit.additive()
	line.begin_cap_mode = Line2D.LINE_CAP_ROUND
	line.end_cap_mode = Line2D.LINE_CAP_ROUND
	parent.add_child(line)
	var core := Line2D.new()
	core.points = PackedVector2Array([a, b])
	core.width = 2.0
	core.default_color = Color(1.0, 0.95, 0.7, 0.95)
	core.material = VfxKit.additive()
	line.add_child(core)
	var tw: Tween = line.create_tween().set_ignore_time_scale(true)
	tw.tween_property(line, "modulate:a", 0.0, secs).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(line.queue_free)
	var mid: Vector2 = (a + b) * 0.5
	burst(parent, mid, 8, Vector2(30.0, 110.0), 0.6, Vector2(3.0, 6.0), [Color(1.0, 0.9, 0.5), Color(1.0, 0.45, 0.1), Color(0.5, 0.1, 0.05, 0.0)], Vector2.UP, 28.0, Vector2(0.0, -70.0), Vector2(absf(b.x - a.x) * 0.4, absf(b.y - a.y) * 0.4 + 2.0), 0.3)


## Cracks spreading through armour: jagged lines out of a point that fade.
static func cracks(parent: Node2D, at: Vector2, count: int, reach: float, col: Color = Color(1.0, 0.92, 0.6)) -> void:
	for i: int in range(count):
		var ang: float = TAU * float(i) / float(count) + randf_range(-0.3, 0.3)
		var pts := PackedVector2Array([at])
		var p: Vector2 = at
		var step: float = reach / 4.0
		for k: int in range(4):
			p += Vector2.from_angle(ang + randf_range(-0.5, 0.5)) * step * randf_range(0.7, 1.2)
			pts.append(p)
		var line := Line2D.new()
		line.points = pts
		line.width = 2.0
		line.default_color = col
		line.material = VfxKit.additive()
		parent.add_child(line)
		var tw: Tween = line.create_tween().set_ignore_time_scale(true)
		tw.tween_interval(0.12)
		tw.tween_property(line, "modulate:a", 0.0, 0.4)
		tw.tween_callback(line.queue_free)


static func has_vfx(vfx_id: String) -> bool:
	return IDS.has(vfx_id) or KarmaVfxEx.has_vfx(vfx_id)


static func play(host: Node, vfx_id: String, e_ground: Vector2, _h_ground: Vector2) -> void:
	var e: Vector2 = e_ground + Vector2(-20, -140)
	match vfx_id:
		"vfx_karma_chain": _chain(host, e)
		"vfx_karma_rush": _rush(host, e)
		"vfx_karma_step": _step(host, e, e_ground, _stacks_blasted(host))


## How many Nghiệp Hỏa the last blast consumed (KarmaAura keeps the latest snapshot).
static func _stacks_blasted(host: Node) -> int:
	var aura: Node = host.get_parent().get_node_or_null("KarmaAura") if host.get_parent() != null else null
	return int(aura.call("last_blast")) if aura != null else 3


# ---------------------------------------------------------------- Xích Hỏa Liên Trảm: three slashes, timed with the clip's hits (0.05 / 0.16 / 0.29 s after the impact moment)

static func _chain(host: Node, e: Vector2) -> void:
	var fx: Node2D = VfxKit.root(host, e, 1.3)
	var strokes: Array = [
		[0.05, Vector2(-150, -140), Vector2(150, 140), 34.0, false],
		[0.16, Vector2(-140, 130), Vector2(150, -130), 30.0, false],
		[0.29, Vector2(-190, -8), Vector2(210, 8), 46.0, true],
	]
	for s: Array in strokes:
		VfxKit.later(host, float(s[0]), _stroke.bind(host, fx, e, s[1] as Vector2, s[2] as Vector2, float(s[3]), bool(s[4])))


static func _stroke(host: Node, fx: Node2D, e: Vector2, a: Vector2, b: Vector2, width: float, last: bool) -> void:
	if not is_instance_valid(fx):
		return
	VfxKit.slash(fx, a, b, FIRE, width, 0.34)
	VfxKit.slash(fx, a * 0.9, b * 0.9, WHITE_HOT, width * 0.32, 0.30)
	scar(fx, a * 0.8, b * 0.8, 0.9)
	var aim: float = (b - a).angle()
	ClashVfx.streaks(host, e, 12, 50.0, 150.0, 230.0, GOLD, 0.30, aim, 0.9)
	ClashVfx.streaks(host, e, 8, 40.0, 110.0, 160.0, GOLD, 0.26, aim + PI, 0.9)
	VfxKit.embers(fx, Vector2.ZERO, 10 if not last else 20, GOLD, FIRE, Vector2(60, 220), 90.0, Vector2.from_angle(aim), 160.0, 0.7, Vector2(1.5, 3.2))
	VfxKit.shake(host, 6.0 if not last else 12.0, 0.12)
	if last:
		VfxKit.flare(fx, Vector2.ZERO, WHITE_HOT, 220.0, 0.28)
		VfxKit.hit_stop(host, 0.06, 0.05)


# ---------------------------------------------------------------- Địa Ngục Xung Kích: the pierce, one long level cut through the armour

static func _rush(host: Node, e: Vector2) -> void:
	if FxLayers.dropped("vfx_karma_rush", "slash"):   # the pixel cut and burning ground (data/karma_fx.json layers) replace the drawn slash
		ClashVfx.streaks(host, e, 26, 80.0, 240.0, 400.0, GOLD, 0.34, 0.0, 1.2)
		VfxKit.shake(host, 14.0, 0.18)
		VfxKit.hit_stop(host, 0.07, 0.04)
		return
	var fx: Node2D = VfxKit.root(host, e, 1.2)
	VfxKit.slash(fx, Vector2(-560, -4), Vector2(300, -4), FIRE, 46.0, 0.24)
	VfxKit.slash(fx, Vector2(-520, -4), Vector2(280, -4), WHITE_HOT, 14.0, 0.22)
	VfxKit.slash(fx, Vector2(-420, 18), Vector2(220, 18), GOLD, 8.0, 0.20, 0.02)
	ClashVfx.streaks(host, e, 26, 80.0, 240.0, 400.0, GOLD, 0.34, 0.0, 1.2)   # the sparks go on forward, through the enemy
	ClashVfx.streaks(host, e, 12, 50.0, 150.0, 220.0, FIRE, 0.30, PI, 1.0)
	VfxKit.flare(fx, Vector2.ZERO, WHITE_HOT, 260.0, 0.30)
	VfxKit.later(host, 0.0, _shards.bind(fx))   # armour plates split off
	cracks(fx, Vector2(-10, -4), 7, 140.0)
	VfxKit.shake(host, 14.0, 0.18)
	VfxKit.hit_stop(host, 0.07, 0.04)


static func _shards(fx: Node2D) -> void:
	for i: int in range(9):
		var shard := Polygon2D.new()
		var s: float = randf_range(8.0, 16.0)
		shard.polygon = VfxKit.poly([-s, 0, 0, -s * 0.6, s * 1.3, 0, 0, s * 0.6])
		shard.color = Color(0.82, 0.78, 0.74) if i % 2 == 0 else GOLD
		shard.material = VfxKit.additive() if i % 2 == 1 else null
		shard.rotation = randf() * TAU
		fx.add_child(shard)
		var tw: Tween = shard.create_tween().set_parallel(true)
		tw.tween_property(shard, "position", Vector2(randf_range(60.0, 260.0), randf_range(-110.0, 110.0)), 0.42).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
		tw.tween_property(shard, "rotation", shard.rotation + randf_range(-5.0, 5.0), 0.42)
		tw.tween_property(shard, "modulate:a", 0.0, 0.3).set_delay(0.18)
		tw.chain().tween_callback(shard.queue_free)


# ---------------------------------------------------------------- Thế Thủ Luyện Ngục: the cold fire is set on the katana (nothing round him or in front of him: the layers are the HUD badge's)

## [time into the clip, how far along the blade the cold fire has run]: it leads the free hand and reaches the tip as the hand lifts off (see skill_guard's heat track).
const GUARD_FRONT: Array = [[0.42, 0.4], [0.5, 0.58], [0.6, 0.68], [0.7, 0.8], [0.8, 0.88], [0.9, 0.96], [1.0, 1.0]]


## Thế Thủ's effects, timed from the START of its action (KarmaVfxEx.start_self). The pixel sheets (data/karma_fx.json layers) replace the soft sparks and the tip burst;
## their camera kicks are the layers' "shake" / "shakeT".
static func guard_start(host: Node, shield: int = 1) -> void:
	if not FxLayers.dropped("vfx_karma_guard", "sparks"):
		for k: Array in GUARD_FRONT:
			VfxKit.later(host, float(k[0]), _guard_spark.bind(host, float(k[1])))
	if not FxLayers.dropped("vfx_karma_guard", "tip"):
		VfxKit.later(host, 1.08, _guard_tip.bind(host))   # the clip strokes the blade first; the fire flicks off the tip when the hand lifts off
	for l: Variant in FxLayers.layers("vfx_karma_guard"):
		var d: Dictionary = l as Dictionary
		if d.has("shake") and FxFlip.available(str(d.get("fx", ""))) and shield >= int(d.get("minShield", 0)):
			VfxKit.later(host, float(d.get("shakeT", d.get("t", 0.0))), VfxKit.shake.bind(host, float(d["shake"]), 0.12))


## A point of the hero's katana (0 hilt .. 1 tip) in scene space, Vector2.ZERO without a rig.
static func blade_point(host: Node, frac: float) -> Vector2:
	return _blade_world(host, frac)


static func _blade_world(host: Node, frac: float) -> Vector2:
	var aura: Node = host.get_parent().get_node_or_null("KarmaAura") if host.get_parent() != null else null
	return aura.call("blade_world", frac) as Vector2 if aura != null else Vector2.ZERO


## A few cold sparks shaken off the blade where the fire front is.
static func _guard_spark(host: Node, frac: float) -> void:
	var p: Vector2 = _blade_world(host, frac)
	if not is_instance_valid(host) or p == Vector2.ZERO:
		return
	var fx: Node2D = VfxKit.root(host, p, 0.8, 32)
	burst(fx, Vector2.ZERO, 7, Vector2(40.0, 130.0), 0.5, Vector2(3.0, 5.0), [Color(0.92, 0.97, 1.0), COLD, Color(0.25, 0.35, 0.9, 0.0)], Vector2.UP, 55.0, Vector2(0.0, -40.0), Vector2(3.0, 3.0), 0.8)


static func _guard_tip(host: Node) -> void:
	if not is_instance_valid(host):
		return
	var tip: Vector2 = _blade_world(host, 1.0)   # the hand lifts off the tip: the cold fire flicks off the end of the blade (nothing else is drawn: the stance lives on the katana)
	if tip == Vector2.ZERO:
		return
	var tfx: Node2D = VfxKit.root(host, tip, 0.9, 33)
	burst(tfx, Vector2.ZERO, 18, Vector2(120.0, 320.0), 0.55, Vector2(3.0, 6.0), [Color(0.95, 0.99, 1.0), COLD, Color(0.25, 0.35, 0.9, 0.0)], Vector2(-1.0, -0.3), 38.0, Vector2(0.0, 30.0), Vector2(2.0, 8.0), 0.9)
	VfxKit.flare(tfx, Vector2.ZERO, Color(0.85, 0.95, 1.0), 110.0, 0.26)
	VfxKit.shake(host, 6.0, 0.14)


# ---------------------------------------------------------------- U Minh Bộ: the stab from behind sets every Nghiệp Hỏa off, one eruption per stack (StepFx; this burst without its sheets)

static func _step(host: Node, e: Vector2, e_ground: Vector2, stacks: int) -> void:
	if FxLayers.dropped("vfx_karma_step", "burst") and StepFx.blast(host, e_ground, stacks):   # the pixel thrust (a data layer) and one eruption per stack
		VfxKit.shake(host, 10.0, 0.14)
		VfxKit.hit_stop(host, 0.07, 0.04)
		return
	var n: int = clampi(stacks, 1, 9)
	var fx: Node2D = VfxKit.root(host, e_ground, 1.5)
	VfxKit.slash(fx, Vector2(150, -140), Vector2(-90, -138), WHITE_HOT, 20.0, 0.22)   # the stab, from behind
	# every Nghiệp Hỏa carved into the foe pours out through the wound: a burst from its body, a geyser up through it, sparks, embers
	burst(fx, Vector2(-14, -130), 16 + 7 * n, Vector2(140.0, 420.0), 0.7, Vector2(4.0, 8.0), [WHITE_HOT, GOLD, FIRE, DEEP, Color(0.2, 0.02, 0.03, 0.0)], Vector2.UP, 180.0, Vector2(0.0, 40.0), Vector2(12.0, 30.0), 0.95)
	burst(fx, Vector2(-14, -60), 12 + 4 * n, Vector2(300.0, 620.0), 0.65, Vector2(4.0, 7.0), [WHITE_HOT, GOLD, FIRE, Color(0.4, 0.05, 0.04, 0.0)], Vector2.UP, 9.0, Vector2(0.0, -120.0), Vector2(10.0, 50.0), 0.7)
	VfxKit.flare(fx, Vector2(0, -130), WHITE_HOT, 200.0 + 12.0 * float(n), 0.34)
	ClashVfx.streaks(host, e, 8 + 2 * n, 60.0, 200.0, 300.0, GOLD, 0.36, -PI * 0.5, PI * 1.1)
	VfxKit.embers(fx, Vector2(0, -120), 8 + 3 * n, GOLD, DEEP, Vector2(80, 300), 100.0, Vector2(0, -1), 120.0, 1.0, Vector2(1.5, 3.8))
	VfxKit.shake(host, 8.0 + 2.0 * float(n), 0.2)
	VfxKit.hit_stop(host, 0.06 + 0.005 * float(n), 0.04)
