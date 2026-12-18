class_name HazardFx
extends RefCounted
## Infernal Ground's eruption on screen (RunRules: a hit with "hazard"). On its cue jagged cracks open in the floor under the hero and
## glow brighter as the blast nears, sparks leaking out; at the impact flame tongues burst up out of them with embers and a jolt.
## No ring, no dome: cracks, tongues and sparks only (project rule). The enemy does not swing at it: it steps back home.

const CRACK_DARK := Color(0.45, 0.05, 0.04)
const CRACK_HOT := Color(1.0, 0.62, 0.18)
const FLAME_A := Color(1.0, 0.55, 0.14)
const FLAME_B := Color(1.0, 0.86, 0.36)
const SPAN: float = 400.0   # how wide the cracked ground is, centred under the hero
const PX: float = 6.0       # the pixel step the cracks are drawn on


static func is_hazard(fsm: BattleFSM) -> bool:
	var hits: Array = fsm.active_attack.get("hits", []) as Array
	return fsm.hit_index < hits.size() and bool((hits[fsm.hit_index] as Dictionary).get("hazard", false))


static func _host(hud: BattleHUD) -> Node:
	return hud.hero_actor.get_parent().get_node_or_null("BattleJuiceController")


## A Treasure Hunt trap's kind ("fire", "blade"; Infernal Ground: "").
static func kind(hud: BattleHUD) -> String:
	var hits: Array = hud.fsm.active_attack.get("hits", []) as Array
	return str((hits[hud.fsm.hit_index] as Dictionary).get("trap", "")) if hud.fsm.hit_index < hits.size() else ""


## The cue: the cracks open now and the blast comes in `secs` (a blade trap: TrapFx).
static func warn(hud: BattleHUD, secs: float) -> void:
	var host: Node = _host(hud)
	if host == null: return
	if kind(hud) == "blade": TrapFx.warn(hud, secs); return
	hud.enemy_actor.return_to_home(0.3)
	var fx: Node2D = VfxKit.root(host, hud.hero_actor.global_position + Vector2(0.0, 6.0), secs + 0.9, 18)
	var band := Polygon2D.new()   # the floor itself heats up: a flat strip of light along the ground, brighter as the blast nears
	band.polygon = VfxKit.poly([-SPAN * 0.55, -PX * 4.0, SPAN * 0.55, -PX * 4.0, SPAN * 0.5, PX * 3.0, -SPAN * 0.5, PX * 3.0])
	band.color = Color(CRACK_HOT, 0.0); band.material = VfxKit.additive()
	fx.add_child(band)
	var cracks: Array[Line2D] = []
	for k: int in range(3):
		var ln := Line2D.new()
		ln.points = _jagged(k)
		ln.width = PX * (2.4 if k == 0 else 1.5)
		ln.default_color = CRACK_DARK
		ln.joint_mode = Line2D.LINE_JOINT_SHARP
		ln.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		fx.add_child(ln)
		cracks.append(ln)
	var glow := Line2D.new()   # the hot core along the main crack, additive
	glow.points = cracks[0].points; glow.width = PX * 1.3; glow.default_color = Color(CRACK_HOT, 0.0); glow.material = VfxKit.additive()
	fx.add_child(glow)
	var tw: Tween = fx.create_tween().set_parallel(true)
	for ln: Line2D in cracks:
		tw.tween_property(ln, "default_color", CRACK_HOT.darkened(0.25), secs).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_property(glow, "default_color", CRACK_HOT, secs).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
	tw.tween_property(band, "color:a", 0.42, secs).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	var leaks: int = maxi(3, roundi(secs / 0.14))
	for i: int in range(leaks):   # sparks leak from the cracks, faster as the blast nears
		var at: float = secs * (1.0 - pow(1.0 - float(i) / float(leaks), 1.6))
		VfxKit.later(fx, maxf(0.01, at), func() -> void:
			VfxKit.embers(fx, Vector2(randf_range(-SPAN * 0.45, SPAN * 0.45), 0.0), 5, FLAME_B, FLAME_A, Vector2(50.0, 120.0), 25.0, Vector2.UP, 60.0, 0.55, Vector2(1.5, 2.5)))
	VfxKit.later(fx, secs + 0.05, func() -> void:
		var out: Tween = fx.create_tween().set_parallel(true)
		out.tween_property(fx, "modulate:a", 0.0, 0.7).set_delay(0.15))


## Void Curse's echo: the enemy's last hit comes once more. A violet cross-flare and streaks on him so it reads at a glance.
static func echo_mark(hud: BattleHUD) -> void:
	var host: Node = _host(hud)
	if host == null: return
	var at: Vector2 = hud.enemy_actor.global_position + Vector2(-20.0, -150.0)
	VfxKit.flare(host, at, Color(0.78, 0.5, 1.0, 0.95), 230.0, 0.45)
	var fx: Node2D = VfxKit.root(host, at, 0.8, 32)
	VfxKit.embers(fx, Vector2.ZERO, 16, Color(0.92, 0.76, 1.0), Color(0.45, 0.2, 0.8), Vector2(120.0, 240.0), 180.0, Vector2.UP, 0.0, 0.5, Vector2(1.5, 2.5))


## The blast at the impact: flame tongues out of the cracks, embers, a flare and a jolt.
static func erupt(hud: BattleHUD, trap_kind: String = "") -> void:
	var host: Node = _host(hud)
	if host == null: return
	if trap_kind == "blade": TrapFx.strike(hud); return
	var fx: Node2D = VfxKit.root(host, hud.hero_actor.global_position + Vector2(0.0, 6.0), 1.2, 33)
	VfxKit.tongues(fx, Vector2.ZERO, FLAME_A, FLAME_B, 9, SPAN / 9.0, 360.0, 0.6)
	VfxKit.tongues(fx, Vector2(SPAN / 18.0, 0.0), Color(0.9, 0.2, 0.08), FLAME_A, 8, SPAN / 9.0, 230.0, 0.5)
	VfxKit.embers(fx, Vector2(0.0, -20.0), 34, FLAME_B, Color(0.6, 0.08, 0.04), Vector2(140.0, 300.0), 35.0, Vector2.UP, 220.0, 1.0, Vector2(2.0, 3.5))
	VfxKit.flare(fx, fx.global_position + Vector2(0.0, -60.0), Color(1.0, 0.7, 0.3, 0.9), 260.0, 0.4)
	VfxKit.flash(host, Color(1.0, 0.45, 0.15, 0.22), 0.18)
	VfxKit.shake(host, 13.0, 0.26)


## A crack across the floor: pixel-stepped, wandering up and down, the side ones shorter and offset.
static func _jagged(k: int) -> PackedVector2Array:
	var pts := PackedVector2Array()
	var half: float = SPAN * (0.5 if k == 0 else 0.3)
	var x0: float = -half + (0.0 if k == 0 else (-60.0 if k == 1 else 70.0))
	var y: float = 0.0 if k == 0 else (PX * 2.0 if k == 1 else -PX * 2.0)
	var x: float = x0
	while x <= x0 + half * 2.0:
		pts.append(Vector2(snappedf(x, PX), snappedf(y, PX)))
		x += randf_range(18.0, 34.0)
		y = clampf(y + randf_range(-1.0, 1.0) * PX * 1.5, -PX * 3.0, PX * 3.0)
	return pts
