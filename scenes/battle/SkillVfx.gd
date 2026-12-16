class_name SkillVfx
extends RefCounted
## Procedural per-skill VFX for the Hellfire Samurai (Line2D / Polygon2D / CPUParticles2D + tweens, additive pixel look).
## `play()` is called by BattleJuiceController for ids listed in IDS; positions are world (global) coordinates.

const IDS: Array[String] = [
	"vfx_cinder_brand", "vfx_grudge_slash", "vfx_blood_oath", "vfx_soul_sever",
	"vfx_ashen_chains", "vfx_burning_ward", "vfx_naraka_gate",
]
const ORANGE: Color = Color(1.0, 0.46, 0.10)
const AMBER: Color = Color(1.0, 0.80, 0.30)
const CRIMSON: Color = Color(0.86, 0.10, 0.22)
const VIOLET: Color = Color(0.62, 0.45, 1.0)


static func has_vfx(vfx_id: String) -> bool:
	return IDS.has(vfx_id)


static func play(host: Node, vfx_id: String, e_ground: Vector2, h_ground: Vector2) -> void:
	var e: Vector2 = e_ground + Vector2(-20, -145)
	var h: Vector2 = h_ground + Vector2(20, -145)
	match vfx_id:
		"vfx_cinder_brand": _cinder_brand(host, e)
		"vfx_grudge_slash": _grudge_slash(host, e)
		"vfx_blood_oath": _blood_oath(host, h_ground, h)
		"vfx_soul_sever": _soul_sever(host, e)
		"vfx_ashen_chains": _ashen_chains(host, h, e)
		"vfx_burning_ward": _burning_ward(host, h_ground, h)
		"vfx_naraka_gate": _naraka_gate(host, e_ground, h)


# ---------------------------------------------------------------- windup clips

## Sparks and flare synced with the frames of a windup clip (called when the clip starts, actor stands still).
static func windup_fx(actor: Node2D, windup_id: String) -> void:
	if windup_id != "skill_brand":
		return
	_puff_later(actor, 0.37, Vector2(70, -182), 10, 46.0, 0.0)    # hand starts wiping, first embers
	_puff_later(actor, 0.53, Vector2(135, -190), 22, 80.0, 5.0)  # flick: fire runs along the blade
	_puff_later(actor, 0.66, Vector2(175, -195), 26, 100.0, 0.0)  # whole blade ablaze


static func _puff_later(actor: Node2D, delay: float, off: Vector2, count: int, radius: float, shake: float) -> void:
	var at: Vector2 = actor.global_position + off
	VfxKit.later(actor, delay, _puff.bind(actor, at, count, radius, shake))


static func _puff(actor: Node2D, at: Vector2, count: int, radius: float, shake: float) -> void:
	if not is_instance_valid(actor):
		return
	var fx: Node2D = VfxKit.root(actor, at, 0.9, 31)
	VfxKit.ring(fx, Vector2.ZERO, ORANGE, radius, 0.28)
	VfxKit.embers(fx, Vector2.ZERO, count, AMBER, ORANGE, Vector2(18, 70), 60.0, Vector2(0, -1), -25.0, 0.6, Vector2(1.0, 2.2))
	if shake > 0.0:
		actor.get_tree().root.get_node("EventBus").emit_signal("camera_shake_requested", shake, 0.14)


# ---------------------------------------------------------------- skills

static func _cinder_brand(host: Node, e: Vector2) -> void:
	var fx: Node2D = VfxKit.root(host, e, 1.2)
	var sigil := Line2D.new()
	sigil.width = 6.0; sigil.default_color = ORANGE; sigil.closed = true; sigil.material = VfxKit.additive(); sigil.points = VfxKit.circle(46.0, 18)
	fx.add_child(sigil)
	VfxKit.fade_scale(sigil, Vector2(0.5, 0.5), Vector2(1.0, 1.0), 0.18, 0.9)
	VfxKit.slash(fx, Vector2(-115, -115), Vector2(115, 115), AMBER, 30.0, 0.42)
	VfxKit.slash(fx, Vector2(115, -115), Vector2(-115, 115), ORANGE, 18.0, 0.42, 0.06)
	VfxKit.embers(fx, Vector2.ZERO, 22, AMBER, ORANGE, Vector2(60, 190), 70.0, Vector2(0, -1), -40.0, 0.9, Vector2(1.5, 3.5))
	VfxKit.ring(fx, Vector2.ZERO, ORANGE, 95.0, 0.3)
	VfxKit.shake(host, 7.0, 0.12)


static func _grudge_slash(host: Node, e: Vector2) -> void:
	var fx: Node2D = VfxKit.root(host, e, 1.2)
	VfxKit.slash(fx, Vector2(-170, -190), Vector2(150, 190), CRIMSON, 48.0, 0.50)
	VfxKit.slash(fx, Vector2(-160, -150), Vector2(170, 160), Color(1.0, 0.75, 0.75), 14.0, 0.44, 0.02)
	VfxKit.slash(fx, Vector2(170, -170), Vector2(-150, 170), Color(0.70, 0.06, 0.18), 36.0, 0.50, 0.10)
	VfxKit.embers(fx, Vector2.ZERO, 30, CRIMSON, Color(0.25, 0.02, 0.08), Vector2(120, 340), 180.0, Vector2(0, -1), 520.0, 0.8, Vector2(1.5, 4.0))
	VfxKit.ring(fx, Vector2.ZERO, CRIMSON, 130.0, 0.26)
	VfxKit.shake(host, 12.0, 0.16)
	VfxKit.hit_stop(host, 0.07, 0.05)


static func _blood_oath(host: Node, h_ground: Vector2, h: Vector2) -> void:
	var fx: Node2D = VfxKit.root(host, h_ground, 1.5)
	VfxKit.ring(fx, Vector2(0, 6), CRIMSON, 150.0, 0.55, 0.32, 8.0)
	VfxKit.later(host, 0.22, func() -> void: VfxKit.ring(fx, Vector2(0, 6), Color(1.0, 0.35, 0.35), 115.0, 0.5, 0.32, 6.0))
	for i: int in range(7):
		var tongue := Polygon2D.new()
		tongue.polygon = VfxKit.poly([-11, 0, 11, 0, 0, -70])
		tongue.color = Color(1.0, 0.22, 0.28) if i % 2 == 0 else Color(0.62, 0.05, 0.14)
		tongue.position = Vector2(-66.0 + float(i) * 22.0, 8); tongue.scale = Vector2(1.0, 0.15)
		fx.add_child(tongue)
		var tw: Tween = tongue.create_tween().set_parallel(true)
		tw.tween_property(tongue, "scale", Vector2(1.0, 1.5 + 0.2 * float(i % 3)), 0.45).set_delay(0.03 * float(i)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_property(tongue, "modulate:a", 0.0, 0.5).set_delay(0.35)
	VfxKit.embers(fx, Vector2(0, -60), 34, Color(1.0, 0.45, 0.45), CRIMSON, Vector2(40, 150), 40.0, Vector2(0, -1), -60.0, 1.0, Vector2(1.5, 3.5))
	var actor: UnitActor = host.get("hero_actor") as UnitActor
	if actor != null:
		var tw2: Tween = actor.visual_root.create_tween()
		tw2.tween_property(actor.visual_root, "modulate", Color(1.7, 0.45, 0.45), 0.10)
		tw2.tween_property(actor.visual_root, "modulate", Color.WHITE, 0.45)
	VfxKit.shake(host, 6.0, 0.14)


static func _soul_sever(host: Node, e: Vector2) -> void:
	VfxKit.flash(host, Color(0.85, 0.78, 1.0, 0.38), 0.16)
	var fx: Node2D = VfxKit.root(host, e, 1.2)
	VfxKit.slash(fx, Vector2(200, -280), Vector2(-200, 280), Color(0.55, 0.40, 1.0, 0.80), 40.0, 0.55)
	VfxKit.slash(fx, Vector2(200, -280), Vector2(-200, 280), Color(1.0, 1.0, 1.0), 12.0, 0.55)
	for side: float in [-1.0, 1.0]:
		var shard := Polygon2D.new()
		shard.polygon = VfxKit.poly([-8, -16, 8, -10, 6, 16, -6, 12])
		shard.color = Color(0.9, 0.85, 1.0); shard.material = VfxKit.additive(); shard.position = Vector2(side * 6.0, 0.0)
		fx.add_child(shard)
		var tw: Tween = shard.create_tween().set_parallel(true)
		tw.tween_property(shard, "position", Vector2(side * 90.0, side * -26.0), 0.45).set_delay(0.12).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
		tw.tween_property(shard, "modulate:a", 0.0, 0.4).set_delay(0.2)
	VfxKit.embers(fx, Vector2.ZERO, 26, Color(1, 1, 1), VIOLET, Vector2(160, 420), 180.0, Vector2(0, -1), 300.0, 0.7, Vector2(1.0, 3.0))
	VfxKit.ring(fx, Vector2.ZERO, VIOLET, 150.0, 0.3)
	VfxKit.shake(host, 14.0, 0.18)
	VfxKit.hit_stop(host, 0.09, 0.04)


static func _ashen_chains(host: Node, h: Vector2, e: Vector2) -> void:
	var fx: Node2D = Node2D.new()
	fx.z_index = 30
	host.add_child(fx)
	VfxKit.expire(host, fx, 1.4)
	for c: int in range(2):
		var sign_c: float = 1.0 if c == 0 else -1.0
		var links: Array[Polygon2D] = []
		for i: int in range(16):
			var link := Polygon2D.new()
			link.polygon = VfxKit.poly([-9, -5, 9, -5, 9, 5, -9, 5])
			link.color = Color(0.82, 0.78, 0.74) if i % 2 == 0 else ORANGE
			link.material = VfxKit.additive() if i % 2 == 1 else null
			link.visible = false; fx.add_child(link); links.append(link)
		var tw: Tween = fx.create_tween()
		tw.tween_interval(0.10 * float(c))
		tw.tween_method(func(p: float) -> void: _place_links(links, h, e, p, sign_c), 0.0, 1.0, 0.28)
		tw.tween_callback(func() -> void: _chain_wrap(fx, e, c))
		tw.tween_interval(0.35)
		tw.tween_callback(func() -> void: for l: Polygon2D in links: l.queue_free())
	VfxKit.shake(host, 8.0, 0.14)


static func _place_links(links: Array[Polygon2D], a: Vector2, b: Vector2, progress: float, wave_sign: float) -> void:
	var dir: Vector2 = (b - a).normalized()
	var perp: Vector2 = Vector2(-dir.y, dir.x)
	for i: int in range(links.size()):
		var t: float = float(i) / float(links.size() - 1)
		links[i].visible = t <= progress
		links[i].global_position = a.lerp(b, t) + perp * sin(t * 9.0 + progress * 12.0) * 26.0 * wave_sign * (1.0 - t * 0.6)
		links[i].rotation = dir.angle() + (0.0 if i % 2 == 0 else PI * 0.5)


static func _chain_wrap(fx: Node2D, e: Vector2, idx: int) -> void:
	var band := Line2D.new()
	band.width = 7.0; band.default_color = ORANGE; band.closed = true; band.material = VfxKit.additive(); band.points = VfxKit.circle(62.0 + 16.0 * float(idx), 14)
	band.global_position = e; band.scale = Vector2(1.5, 1.5)
	fx.add_child(band)
	var tw: Tween = band.create_tween().set_parallel(true)
	tw.tween_property(band, "scale", Vector2(0.85, 0.85), 0.16).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_property(band, "modulate:a", 0.0, 0.55).set_delay(0.2)
	VfxKit.embers(fx, e, 16, AMBER, ORANGE, Vector2(50, 170), 90.0, Vector2(0, -1), -30.0, 0.8, Vector2(1.5, 3.0))
	VfxKit.ring(fx, e, ORANGE, 110.0, 0.25)


static func _burning_ward(host: Node, h_ground: Vector2, h: Vector2) -> void:
	var fx: Node2D = VfxKit.root(host, h, 1.6, 27)
	var dome := Polygon2D.new()
	dome.polygon = VfxKit.circle(120.0, 28)
	dome.color = Color(1.0, 0.50, 0.12, 0.30); dome.material = VfxKit.additive(); dome.scale = Vector2(0.3, 0.3)
	fx.add_child(dome)
	var tw: Tween = dome.create_tween()
	tw.tween_property(dome, "scale", Vector2(1.0, 1.0), 0.25).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tw.tween_interval(0.8)
	tw.tween_property(dome, "modulate:a", 0.0, 0.4)
	var rim := Line2D.new()
	rim.width = 6.0; rim.default_color = Color(1.0, 0.85, 0.4); rim.closed = true; rim.points = VfxKit.circle(120.0, 28); rim.scale = Vector2(0.3, 0.3)
	fx.add_child(rim)
	var rt: Tween = rim.create_tween().set_parallel(true)
	rt.tween_property(rim, "scale", Vector2(1.0, 1.0), 0.25).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	rt.tween_property(rim, "modulate:a", 0.0, 0.5).set_delay(0.9)
	var orbit := Node2D.new()
	fx.add_child(orbit)
	for i: int in range(8):
		var flame := Polygon2D.new()
		flame.polygon = VfxKit.poly([-15, 0, 15, 0, 0, -50])
		flame.color = AMBER if i % 2 == 0 else Color(1.0, 0.35, 0.08)
		var a: float = float(i) * TAU / 8.0
		flame.position = Vector2(cos(a), sin(a)) * 118.0; flame.rotation = a + PI * 0.5
		orbit.add_child(flame)
	var tw2: Tween = orbit.create_tween().set_parallel(true)
	tw2.tween_property(orbit, "rotation", TAU * 0.9, 1.3)
	tw2.tween_property(orbit, "modulate:a", 0.0, 0.4).set_delay(0.95)
	VfxKit.ring(fx, h_ground - h + Vector2(0, 8), AMBER, 140.0, 0.45, 0.32, 7.0)
	VfxKit.embers(fx, Vector2(0, 40), 20, ORANGE, Color(1.0, 0.25, 0.05), Vector2(30, 120), 360.0, Vector2(0, -1), -50.0, 1.1, Vector2(1.5, 3.0))
	VfxKit.shake(host, 5.0, 0.12)


static func _naraka_gate(host: Node, e_ground: Vector2, h: Vector2) -> void:
	VfxKit.flash(host, Color(0.40, 0.0, 0.06, 0.34), 0.8)
	var gate: Node2D = VfxKit.root(host, e_ground + Vector2(0, 14), 1.9, 12)
	var void_poly := Polygon2D.new()
	void_poly.polygon = VfxKit.poly([-104, 0, 104, 0, 104, -300, -104, -300]); void_poly.color = Color(0.0, 0.0, 0.0, 0.62); void_poly.modulate.a = 0.0
	gate.add_child(void_poly)
	var vt: Tween = void_poly.create_tween()
	vt.tween_property(void_poly, "modulate:a", 1.0, 0.3)
	vt.tween_interval(0.9)
	vt.tween_property(void_poly, "modulate:a", 0.0, 0.5)
	for sx: float in [-1.0, 1.0]:
		var pillar := Polygon2D.new()
		pillar.polygon = VfxKit.poly([-15, 0, 15, 0, 12, -310, -12, -310]); pillar.color = Color(0.26, 0.09, 0.10)
		pillar.position = Vector2(sx * 118.0, 0); pillar.scale = Vector2(1.0, 0.05)
		var edge := Line2D.new()
		edge.points = PackedVector2Array([Vector2(-15, 0), Vector2(-12, -310), Vector2(12, -310), Vector2(15, 0)]); edge.width = 5.0
		edge.default_color = Color(1.0, 0.30, 0.10); edge.material = VfxKit.additive()
		pillar.add_child(edge); gate.add_child(pillar)
		var pt: Tween = pillar.create_tween()
		pt.tween_property(pillar, "scale", Vector2(1.0, 1.0), 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		pt.tween_interval(0.9)
		pt.tween_property(pillar, "modulate:a", 0.0, 0.5)
	var arch := Line2D.new()
	var arch_pts := PackedVector2Array()
	for i: int in range(21):
		var a: float = PI + float(i) * PI / 20.0
		arch_pts.append(Vector2(cos(a) * 118.0, -310.0 + sin(a) * 78.0))
	arch.points = arch_pts; arch.width = 9.0; arch.default_color = Color(1.0, 0.25, 0.12); arch.material = VfxKit.additive(); arch.modulate.a = 0.0
	gate.add_child(arch)
	var at: Tween = arch.create_tween()
	at.tween_property(arch, "modulate:a", 1.0, 0.25).set_delay(0.18)
	at.tween_interval(0.8)
	at.tween_property(arch, "modulate:a", 0.0, 0.5)
	VfxKit.embers(gate, Vector2(0, 0), 46, Color(1.0, 0.42, 0.06), CRIMSON, Vector2(180, 520), 38.0, Vector2(0, -1), -120.0, 1.1, Vector2(2.5, 6.0))
	VfxKit.later(host, 0.30, func() -> void: host.call("_on_skill_vfx_requested", "vfx_hellfire_eruption", true))
	var self_fx: Node2D = VfxKit.root(host, h, 1.0)
	VfxKit.embers(self_fx, Vector2.ZERO, 18, Color(1.0, 0.65, 0.3), CRIMSON, Vector2(40, 140), 360.0, Vector2(0, -1), -30.0, 0.8, Vector2(1.5, 3.0))
	VfxKit.shake(host, 10.0, 0.30)
