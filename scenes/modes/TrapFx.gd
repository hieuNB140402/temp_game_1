class_name TrapFx
extends RefCounted
## Treasure Hunt's sweeping blade trap on screen (HazardFx draws the fire trap). On its cue a steel groove glints along the floor and
## arrows of light run along it from the left, faster as the swing nears; at the impact a long crescent blade sweeps across at the
## hero's knees, leaving a steel streak and a spray of sparks. Streaks, shards and sparks only (no rings).

const STEEL := Color(0.78, 0.88, 1.0)
const GROOVE := Color(0.16, 0.2, 0.28)
const SPAN: float = 620.0


static func warn(hud: BattleHUD, secs: float) -> void:
	var host: Node = HazardFx._host(hud)
	if host == null: return
	var fx: Node2D = VfxKit.root(host, hud.hero_actor.global_position + Vector2(0.0, 2.0), secs + 0.6, 18)
	var groove := Line2D.new()
	groove.points = PackedVector2Array([Vector2(-SPAN, 0.0), Vector2(SPAN, 0.0)]); groove.width = 18.0
	groove.default_color = Color(GROOVE, 0.0); groove.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	fx.add_child(groove)
	var shine := Line2D.new()
	shine.points = groove.points; shine.width = 7.0; shine.default_color = Color(STEEL, 0.0); shine.material = VfxKit.additive()
	fx.add_child(shine)
	var tw: Tween = fx.create_tween().set_parallel(true)
	tw.tween_property(groove, "default_color:a", 0.95, secs * 0.4)
	tw.tween_property(shine, "default_color:a", 0.8, secs).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
	var n: int = maxi(3, roundi(secs / 0.16))
	for i: int in range(n):   # arrows of light along the groove: the way the blade will come
		var at: float = secs * (1.0 - pow(1.0 - float(i) / float(n), 1.5))
		VfxKit.later(fx, maxf(0.01, at), func() -> void:
			var arrow := Polygon2D.new()
			arrow.polygon = VfxKit.poly([-48, -16, 16, 0, -48, 16, -30, 0]); arrow.color = STEEL; arrow.material = VfxKit.additive()
			arrow.position = Vector2(-SPAN, -30.0); fx.add_child(arrow)
			var a: Tween = arrow.create_tween().set_parallel(true)
			a.tween_property(arrow, "position:x", SPAN * 0.4, 0.32)
			a.tween_property(arrow, "modulate:a", 0.0, 0.32).set_delay(0.12))
	for k: int in range(3):   # the blade's glint at the edge, winking brighter
		VfxKit.later(fx, secs * float(k) / 3.0, func() -> void: VfxKit.flare(fx, fx.global_position + Vector2(-SPAN + 40.0, -50.0), Color(STEEL, 0.6 + 0.15 * float(k)), 90.0 + 40.0 * float(k), 0.5))
	VfxKit.later(fx, secs + 0.05, func() -> void: fx.create_tween().tween_property(fx, "modulate:a", 0.0, 0.4))


## The swing: a crescent blade across at knee height, a steel streak behind it, sparks at the hero.
static func strike(hud: BattleHUD) -> void:
	var host: Node = HazardFx._host(hud)
	if host == null: return
	var fx: Node2D = VfxKit.root(host, hud.hero_actor.global_position + Vector2(0.0, -46.0), 0.9, 33)
	var blade := Polygon2D.new()
	blade.polygon = VfxKit.poly([-150, 22, -60, -14, 60, -26, 170, -6, 70, -8, -40, 4])
	blade.color = Color(0.86, 0.9, 0.98); blade.position = Vector2(-SPAN, 0.0); fx.add_child(blade)
	var edge := Polygon2D.new()
	edge.polygon = VfxKit.poly([-60, -14, 60, -26, 170, -6, 60, -20]); edge.color = Color(1.0, 1.0, 1.0, 0.9); edge.material = VfxKit.additive()
	blade.add_child(edge)
	var tw: Tween = blade.create_tween()
	tw.tween_property(blade, "position:x", SPAN, 0.2).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_property(blade, "modulate:a", 0.0, 0.08)
	VfxKit.slash(fx, Vector2(-SPAN * 0.8, 6.0), Vector2(SPAN * 0.8, -8.0), Color(STEEL, 0.85), 26.0, 0.5, 0.06)
	VfxKit.later(fx, 0.1, func() -> void:
		VfxKit.embers(fx, Vector2.ZERO, 26, Color(1.0, 0.95, 0.7), STEEL, Vector2(160.0, 360.0), 40.0, Vector2(1.0, -0.6), 420.0, 0.5, Vector2(2.0, 3.5))
		VfxKit.flash(host, Color(0.8, 0.9, 1.0, 0.16), 0.14)
		VfxKit.shake(host, 10.0, 0.2))
