class_name KarmaVfxB
extends RefCounted
## Effects of Bất Diệt Hỏa Thân, Hỏa Ngục Dấu Ấn, Đoạn Hồn Trảm and Khai Mở: A Tu La Giới (the rest of the kit's second half is in KarmaVfxEx, which calls these). Never circles or rings.

# ---------------------------------------------------------------- Bất Diệt Hỏa Thân: the fire takes his body (lava cracks across the armour, a gust of flame off him); KarmaAura keeps embers on him while it lasts

static func body(host: Node, h: Vector2) -> void:
	if not is_instance_valid(host):
		return
	var fx: Node2D = VfxKit.root(host, h, 1.0, 31)
	KarmaVfxEx.burst(fx, Vector2(0, -95), 64, Vector2(120.0, 340.0), 0.8, Vector2(4.0, 9.0), KarmaVfxEx.FIRE_RAMP, Vector2.UP, 14.0, Vector2(0.0, -120.0), Vector2(28.0, 70.0), 0.6)
	KarmaVfx.cracks(fx, Vector2(0, -100), 8, 70.0, Color(1.0, 0.48, 0.1))   # lava in the armour
	VfxKit.flare(fx, Vector2(0, -110), KarmaVfx.GOLD, 150.0, 0.3)
	VfxKit.shake(host, 8.0, 0.16)


# ---------------------------------------------------------------- Hỏa Ngục Dấu Ấn: the brand flicked off the katana's point sears into his chest and its fire climbs over his head,
# where the mark ignites as the tsuba clicks home (pixel sheets mark64_*, data/karma_fx.json; the lasting mark is KarmaAura's). Here only the layers' "shakes"
# ([[t, strength], ...]) and "stop" ([t, secs], a hit-stop); the old thread and drawn sigil come back when "drop" no longer lists them.

static func mark(host: Node, h: Vector2, e: Vector2) -> void:
	if not FxLayers.dropped("vfx_karma_mark", "thread"):
		VfxKit.later(host, 0.14, _thread_mark.bind(host, h, e))
	if not FxLayers.dropped("vfx_karma_mark", "sigil"):
		VfxKit.later(host, 0.24, _sigil.bind(host, e))
	for l: Variant in FxLayers.layers("vfx_karma_mark"):
		var d: Dictionary = l as Dictionary
		if not FxFlip.available(str(d.get("fx", ""))):
			continue
		for s: Variant in d.get("shakes", []):
			VfxKit.later(host, float((s as Array)[0]), VfxKit.shake.bind(host, float((s as Array)[1]), 0.12))
		var stop: Array = d.get("stop", []) as Array
		if stop.size() == 2:
			VfxKit.later(host, float(stop[0]), VfxKit.hit_stop.bind(host, float(stop[1]), 0.05))


static func _thread_mark(host: Node, h: Vector2, e: Vector2) -> void:
	if not is_instance_valid(host):
		return
	var tip: Vector2 = KarmaVfxEx.tip(host, 1.0, h + Vector2(190.0, -115.0))
	var target: Vector2 = e + Vector2(-20.0, -150.0)
	var fx: Node2D = VfxKit.root(host, tip, 0.5, 32)
	VfxKit.slash(fx, Vector2.ZERO, target - tip, KarmaVfx.FIRE, 9.0, 0.22)
	VfxKit.slash(fx, Vector2.ZERO, target - tip, KarmaVfx.WHITE_HOT, 3.0, 0.2)
	KarmaVfxEx.burst(fx, Vector2.ZERO, 8, Vector2(60.0, 160.0), 0.4, Vector2(3.0, 5.0), KarmaVfxEx.FIRE_RAMP, Vector2.UP, 120.0, Vector2.ZERO, Vector2.ZERO, 0.8)


static func _sigil(host: Node, e: Vector2) -> void:
	if not is_instance_valid(host):
		return
	var fx: Node2D = VfxKit.root(host, e + Vector2(-20.0, -150.0), 1.0, 33)
	var d: Array[Vector2] = [Vector2(0, -42), Vector2(30, 0), Vector2(0, 42), Vector2(-30, 0)]
	var strokes: Array = [[d[0], d[1]], [d[1], d[2]], [d[2], d[3]], [d[3], d[0]], [Vector2(0, -24), Vector2(0, 24)], [Vector2(-17, 0), Vector2(17, 0)]]
	for i: int in range(strokes.size()):
		var a: Vector2 = (strokes[i] as Array)[0]
		var b: Vector2 = (strokes[i] as Array)[1]
		var seg := Line2D.new()
		seg.width = 6.0
		seg.default_color = Color(1.0, 0.62, 0.2)
		seg.material = VfxKit.additive()
		seg.points = PackedVector2Array([a, a])
		fx.add_child(seg)
		var tw: Tween = seg.create_tween()
		tw.tween_interval(0.05 * float(i))
		tw.tween_method(func(t: float) -> void: seg.points = PackedVector2Array([a, a.lerp(b, t)]), 0.0, 1.0, 0.05)
	var up: Tween = fx.create_tween()
	up.tween_interval(0.4)
	up.set_parallel(true)
	up.tween_property(fx, "position:y", fx.position.y - 120.0, 0.35)
	up.tween_property(fx, "modulate:a", 0.0, 0.35)
	KarmaVfxEx.burst(fx, Vector2.ZERO, 14, Vector2(50.0, 150.0), 0.5, Vector2(3.0, 5.0), KarmaVfxEx.FIRE_RAMP, Vector2.UP, 180.0, Vector2.ZERO, Vector2(14.0, 20.0), 0.7)
	VfxKit.later(host, 0.3, func() -> void: VfxKit.shake(host, 4.0, 0.1))


# ---------------------------------------------------------------- Đoạn Hồn Trảm: one clean cut, a hard stop, the line holds; the souls leave him upward, a spurt of fire per Nghiệp Hỏa along the cut

static func sever(host: Node, e: Vector2, stacks: int, cfg: Dictionary = {}, big: bool = false) -> void:
	if not is_instance_valid(host):
		return
	if FxLayers.dropped("vfx_karma_sever", "bursts"):   # the pixel cut (data/karma_fx.json) opens now: here only the hard stop, once it is full, and the shake
		VfxKit.later(host, float(cfg.get("stopAt", 0.06)), VfxKit.hit_stop.bind(host, float(cfg.get("stop", 0.13)), 0.02))
		VfxKit.shake(host, float(cfg.get("shakeBig" if big else "shake", 12.0)), 0.2)
		return
	var at: Vector2 = e + Vector2(-20.0, -130.0)
	var fx: Node2D = VfxKit.root(host, at, 1.4, 33)
	if not FxLayers.dropped("vfx_karma_sever", "line"):   # the pixelfx streak across him replaces the line
		var line := Line2D.new()
		line.points = PackedVector2Array([Vector2(-190, 0), Vector2(190, 0)])
		line.width = 16.0
		line.default_color = Color(0.7, 0.62, 1.0, 0.85)
		line.material = VfxKit.additive()
		fx.add_child(line)
		var core := Line2D.new()
		core.points = line.points
		core.width = 5.0
		core.default_color = Color(1.0, 1.0, 1.0)
		core.material = VfxKit.additive()
		fx.add_child(core)
	var tw: Tween = fx.create_tween().set_ignore_time_scale(true)
	tw.tween_property(fx, "modulate:a", 0.0, 0.4).set_delay(0.3)
	VfxKit.hit_stop(host, 0.14, 0.02)
	var pale: Array[Color] = [Color(1, 1, 1), KarmaVfxEx.PALE, Color(0.55, 0.45, 0.95, 0.0)]
	KarmaVfxEx.burst(fx, Vector2(0, -4), 22, Vector2(60.0, 180.0), 0.55, Vector2(3.0, 5.0), pale, Vector2.UP, 28.0, Vector2(0.0, -30.0), Vector2(60.0, 2.0), 0.8)   # the two halves of the light fly apart
	KarmaVfxEx.burst(fx, Vector2(0, 4), 22, Vector2(60.0, 180.0), 0.55, Vector2(3.0, 5.0), pale, Vector2.DOWN, 28.0, Vector2(0.0, 30.0), Vector2(60.0, 2.0), 0.8)
	KarmaVfxEx.burst(fx, Vector2(0, -40), 12 + 2 * stacks, Vector2(25.0, 70.0), 1.1, Vector2(3.0, 5.0), pale, Vector2.UP, 12.0, Vector2(0.0, -25.0), Vector2(36.0, 60.0), 0.5)   # souls, slow
	for s: int in range(clampi(stacks, 0, 9)):
		var x: float = -120.0 + 240.0 * float(s) / maxf(1.0, float(clampi(stacks, 1, 9) - 1))
		KarmaVfxEx.burst(fx, Vector2(x, 0), 8, Vector2(120.0, 300.0), 0.5, Vector2(3.0, 6.0), KarmaVfxEx.FIRE_RAMP, Vector2.UP, 14.0, Vector2(0.0, -80.0), Vector2(4.0, 2.0), 0.85)
	if not FxLayers.dropped("vfx_karma_sever", "line"):
		VfxKit.flare(fx, Vector2.ZERO, Color(1, 1, 1), 280.0, 0.3)
	VfxKit.shake(host, 10.0, 0.18)


# ---------------------------------------------------------------- Khai Mở: A Tu La Giới: the katana is driven into the floor and a fissure of violet fire runs along it through the enemy; the world darkens

static func realm(host: Node, h: Vector2, e: Vector2) -> void:
	if not is_instance_valid(host):
		return
	var p0: Vector2 = KarmaVfxEx.tip(host, 1.0, h + Vector2(118.0, -6.0))
	var gy: float = h.y + 4.0
	var fx: Node2D = VfxKit.root(host, Vector2.ZERO, 1.6, 30)
	if not FxLayers.dropped("vfx_karma_realm", "rift"):   # the pixelfx quake replaces the procedural rift, jets and cracks
		_rift(host, fx, p0, gy, e)
		KarmaVfx.cracks(fx, p0, 6, 90.0)
	VfxKit.flash(host, Color(0.35, 0.1, 0.55, 0.45), 0.7)
	VfxKit.flare(fx, p0 + Vector2(0, -10), KarmaVfxEx.VIOLET, 220.0, 0.3)
	VfxKit.shake(host, 18.0, 0.3)
	VfxKit.hit_stop(host, 0.1, 0.04)


static func _rift(host: Node, fx: Node2D, p0: Vector2, gy: float, e: Vector2) -> void:
	var n: int = 16
	var x1: float = e.x + 170.0
	var pts := PackedVector2Array()
	for i: int in range(n + 1):
		pts.append(Vector2(lerpf(p0.x, x1, float(i) / float(n)), gy + (randf_range(-7.0, 7.0) if i > 0 else 0.0)))
	var rift := Line2D.new()
	rift.width = 11.0
	rift.default_color = Color(0.78, 0.45, 1.0, 0.9)
	rift.material = VfxKit.additive()
	fx.add_child(rift)
	var core := Line2D.new()
	core.width = 3.0
	core.default_color = Color(1.0, 0.95, 1.0)
	core.material = VfxKit.additive()
	fx.add_child(core)
	var tw: Tween = fx.create_tween().set_ignore_time_scale(true)
	tw.tween_method(func(t: float) -> void:
		var cut: int = maxi(2, int(t * float(n + 1)))
		rift.points = pts.slice(0, cut)
		core.points = pts.slice(0, cut), 0.0, 1.0, 0.3)
	tw.tween_property(fx, "modulate:a", 0.0, 0.5).set_delay(0.6)
	var cols: Array[Color] = [Color(1.0, 0.95, 1.0), KarmaVfxEx.VIOLET, Color(0.4, 0.1, 0.6), Color(0.1, 0.02, 0.2, 0.0)]
	for i: int in range(7):   # flame jets burst out of the rift in turn
		var x: float = lerpf(p0.x, e.x, float(i) / 6.0)
		VfxKit.later(host, 0.04 * float(i), _jet.bind(host, Vector2(x, gy), cols, 46 + (50 if i == 6 else 0)))


static func _jet(host: Node, at: Vector2, cols: Array[Color], count: int) -> void:
	if not is_instance_valid(host):
		return
	var fx: Node2D = VfxKit.root(host, at, 0.9, 31)
	KarmaVfxEx.burst(fx, Vector2.ZERO, count, Vector2(380.0, 760.0), 0.65, Vector2(5.0, 10.0), cols, Vector2.UP, 5.0, Vector2(0.0, -200.0), Vector2(12.0, 3.0), 0.8)
