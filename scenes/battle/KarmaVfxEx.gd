class_name KarmaVfxEx
extends RefCounted
## Effects of the second half of the "Vô Vỏ Chi Kiếm" kit (the first four skills are in KarmaVfx): Huyết Hỏa Đao Khí, Thiên Hỏa Phần Thành, Tàn Tro Hấp Thụ, Nghịch Lân Phản Trảm,
## Bất Diệt Hỏa Thân, Hỏa Ngục Dấu Ấn, Đoạn Hồn Trảm and Khai Mở: A Tu La Giới. Never circles or rings; each effect says what its skill does.
## The attack skills are timed from the START of their action (SkillMotion.play calls start(); the FSM's impact is at 0.34 s and the rig clips are built around it); the self-only
## Bất Diệt Hỏa Thân starts from start_self (its lasting fire and the burn a parry sets off are BodyFire's, through KarmaAura).

const IDS: Array[String] = ["vfx_karma_wave", "vfx_karma_pyre", "vfx_karma_absorb", "vfx_karma_riposte", "vfx_karma_body", "vfx_karma_mark", "vfx_karma_sever", "vfx_karma_realm"]
const IMPACT: float = 0.34
const VIOLET: Color = Color(0.85, 0.45, 1.0)
const PALE: Color = Color(0.86, 0.92, 1.0)
const BLOOD: Color = Color(0.72, 0.08, 0.10)
const GAIN: float = 1.35   # this half of the kit is drawn bigger and clearer: particle counts and sizes go through burst() below
const FIRE_RAMP: Array[Color] = [Color(1.0, 0.97, 0.82), Color(1.0, 0.82, 0.34), Color(1.0, 0.46, 0.10), Color(0.45, 0.06, 0.10), Color(0.2, 0.02, 0.04, 0.0)]
static var own_heal: bool = false   # set while Tàn Tro Hấp Thụ's pixel heal plays: BattleJuiceController then skips its generic heal motes


static func burst(parent: Node, pos: Vector2, count: int, speed: Vector2, life: float, size: Vector2, cols: Array[Color], dir: Vector2 = Vector2.UP, spread: float = 180.0, gravity: Vector2 = Vector2(0.0, -40.0), extents: Vector2 = Vector2.ZERO, explosive: float = 0.92) -> void:
	KarmaVfx.burst(parent, pos, int(float(count) * GAIN), speed, life, size * GAIN, cols, dir, spread, gravity, extents, explosive)


static func has_vfx(vfx_id: String) -> bool:
	return IDS.has(vfx_id)


static func start(actor: UnitActor, enemy: UnitActor, skill: Dictionary) -> void:
	var scene: Node = actor.get_parent()
	var host: Node = scene.get_node_or_null("BattleJuiceController")   # the effects' host: it also owns the camera shake and hit-stop
	if host == null:
		return
	var aura: Node = scene.get_node_or_null("KarmaAura")
	var stacks: int = int(aura.call("stacks")) if aura != null else 0
	var h: Vector2 = actor.global_position
	var e: Vector2 = enemy.global_position - enemy.position + enemy._home_pos   # its stand: it may still be on its way back there
	var big: bool = _big(aura, skill)
	var ctx: Dictionary = {"hero": h, "enemy": e, "tip": KarmaVfx.blade_point(host, 1.0), "hand": KarmaVfx.blade_point(host, 0.12), "stacks": stacks, "hero_node": actor, "enemy_node": enemy, "big": big}
	ctx.merge(WardenHud.fx_ctx, true)
	FxLayers.play(host, str(skill.get("vfxId", "")), ctx)   # pixelfx layers, when rendered
	match str(skill.get("vfxId", "")):
		"vfx_karma_wave": VfxKit.later(host, float(skill.get("impactMs", 340)) / 1000.0 - 0.17, _wave.bind(host, h, e, int(skill.get("hits", 1))))
		"vfx_karma_pyre": _pyre(host)
		"vfx_karma_absorb": _absorb(host, h, e, stacks)
		"vfx_karma_riposte": VfxKit.later(host, float(skill.get("impactMs", 340)) / 1000.0, _riposte.bind(host, e))   # on the blow
		"vfx_karma_mark": KarmaVfxB.mark(host, h, e)
		"vfx_karma_sever": VfxKit.later(host, float(skill.get("impactMs", 380)) / 1000.0, KarmaVfxB.sever.bind(host, e, stacks, skill.get("severFx", {}) as Dictionary, big))   # the cut opens on the blow
		"vfx_karma_realm": _realm(host, h, e)


## Đoạn Hồn Trảm's cut is drawn bigger (its "_big" layers) on an enemy that has lost at least severFx.bigLost of its HP, or when a bonus makes it
## ignore the shield (Hỏa Ngục with 7+ stacks). False for every other skill.
static func _big(aura: Node, skill: Dictionary) -> bool:
	var lost: float = float((skill.get("severFx", {}) as Dictionary).get("bigLost", 0.0))
	var fsm: BattleFSM = aura.get("fsm") as BattleFSM if aura != null else null
	if lost <= 0.0 or fsm == null:
		return false
	var ctx: Dictionary = PlayerActionResolver.ctx(fsm)
	return 1.0 - float(ctx["enemy_ratio"]) >= lost or (fsm.karma != null and bool(fsm.karma.plan(skill, ctx).get("ignoreShield", false)))


## Self-only skills: BattleThemeHelper.play_self_cast calls this at the start of the action (KarmaVfx.play would run 0.58 s late).
static func start_self(actor: UnitActor, skill: Dictionary) -> void:
	var host: Node = actor.get_parent().get_node_or_null("BattleJuiceController")
	if host == null:
		return
	var shield: int = _shield_layers(actor, skill)
	FxLayers.play(host, str(skill.get("vfxId", "")), {"hero": actor.global_position, "tip": KarmaVfx.blade_point(host, 1.0), "shield": shield, "hero_node": actor})
	match str(skill.get("vfxId", "")):
		"vfx_karma_guard": KarmaVfx.guard_start(host, shield)
		"vfx_karma_body":   # the pixel sheets (data/karma_fx.json) draw the plant, the climb and the blaze; here only their shakes
			layer_shakes(host, "vfx_karma_body")
			if not FxLayers.dropped("vfx_karma_body", "plant"):
				VfxKit.later(host, 0.34, _plant_dust.bind(host, Vector2.ZERO))
			if not FxLayers.dropped("vfx_karma_body", "blaze"):
				VfxKit.later(host, 0.52, KarmaVfxB.body.bind(host, actor.global_position))


## The camera beats of a skill's pixel layers: a layer's "shake" at its "shakeT" (s from the action start, else with the layer); persistent layers are not part of the cast.
static func layer_shakes(host: Node, vfx_id: String) -> void:
	for l: Variant in FxLayers.layers(vfx_id):
		var d: Dictionary = l as Dictionary
		if d.has("shake") and not bool(d.get("persistent", false)) and FxFlip.available(str(d.get("fx", ""))):
			VfxKit.later(host, float(d.get("shakeT", d.get("t", 0.0))), VfxKit.shake.bind(host, float(d["shake"]), 0.12))


## How many fire-shield layers this action will give (its karma plan against the state before it): Thế Thủ shows one seal per layer.
static func _shield_layers(actor: UnitActor, skill: Dictionary) -> int:
	var aura: Node = actor.get_parent().get_node_or_null("KarmaAura")
	var fsm: BattleFSM = aura.get("fsm") as BattleFSM if aura != null else null
	if fsm == null or fsm.karma == null:
		return 0
	return int(fsm.karma.plan(skill, PlayerActionResolver.ctx(fsm)).get("shield", 0))


static func tip(host: Node, frac: float, fallback: Vector2) -> Vector2:
	var p: Vector2 = KarmaVfx.blade_point(host, frac)
	return p if p != Vector2.ZERO else fallback


# ---------------------------------------------------------------- Huyết Hỏa Đao Khí: a flat sliver of black-red fire leaves the sweep and runs along the ground through the enemy

static func _wave(host: Node, h: Vector2, e: Vector2, hits: int = 1) -> void:
	if not is_instance_valid(host):
		return
	var from: Vector2 = h + Vector2(96.0, -112.0)
	var to: Vector2 = e + Vector2(-20.0, -120.0)
	var fx: Node2D = VfxKit.root(host, from, 0.9, 32)
	if FxLayers.dropped("vfx_karma_wave", "kite"):   # the pixelfx tracer flies instead of the kite
		VfxKit.later(host, 0.17, _wave_hit.bind(host, to))
		if hits > 1:   # the double: the second blade of the X lands a beat after the first
			VfxKit.later(host, 0.24, _wave_hit.bind(host, to + Vector2(10.0, -14.0)))
		return
	var wave := Node2D.new()
	fx.add_child(wave)
	for k: int in range(4):   # the wave and three fading copies behind it
		var body := Polygon2D.new()
		body.polygon = VfxKit.poly([5, -160, 28, -4, 8, 160, -14, 4])   # a tall flat kite of fire (pointed ends, slightly slanted), not a bar
		body.color = Color(0.42, 0.03, 0.06, 0.92 - 0.24 * float(k))
		body.position = Vector2(-34.0 * float(k), 0.0)
		wave.add_child(body)
	var edge := Line2D.new()
	edge.points = PackedVector2Array([Vector2(5, -160), Vector2(28, -4), Vector2(8, 160)])
	edge.width = 6.0
	edge.default_color = Color(1.0, 0.85, 0.7)
	edge.material = VfxKit.additive()
	wave.add_child(edge)
	var tw: Tween = wave.create_tween()
	tw.tween_property(wave, "position", to - from, 0.17).set_trans(Tween.TRANS_LINEAR)
	tw.tween_callback(wave.queue_free)
	for i: int in range(8):   # the fire it drags along the ground
		var p: Vector2 = from.lerp(to, float(i) / 7.0)
		VfxKit.later(host, 0.021 * float(i), _wave_trail.bind(host, p, h.y))
	VfxKit.later(host, 0.17, _wave_hit.bind(host, to))


static func _wave_trail(host: Node, p: Vector2, ground_y: float) -> void:
	if not is_instance_valid(host):
		return
	var fx: Node2D = VfxKit.root(host, Vector2(p.x, ground_y), 0.7, 29)
	var cols: Array[Color] = [Color(1.0, 0.5, 0.2), Color(0.6, 0.08, 0.1), Color(0.15, 0.02, 0.04, 0.0)]
	burst(fx, Vector2.ZERO, 7, Vector2(50.0, 150.0), 0.45, Vector2(4.0, 8.0), cols, Vector2.UP, 40.0, Vector2(0.0, -40.0), Vector2(8.0, 2.0), 0.6)
	burst(fx, Vector2(0, -110), 5, Vector2(30.0, 110.0), 0.5, Vector2(3.0, 5.0), cols, Vector2.UP, 90.0, Vector2(0.0, -30.0), Vector2(6.0, 60.0), 0.6)


static func _wave_hit(host: Node, at: Vector2) -> void:
	if not is_instance_valid(host):
		return
	var fx: Node2D = VfxKit.root(host, at, 1.0, 32)
	if not FxLayers.dropped("vfx_karma_wave", "scars"):
		KarmaVfx.scar(fx, Vector2(-80, -60), Vector2(80, 60), 0.9)   # the Nghiệp Hỏa it engraves: crossing cuts that smoulder
		KarmaVfx.scar(fx, Vector2(-84, 40), Vector2(84, -40), 0.9)
		KarmaVfx.scar(fx, Vector2(-70, 4), Vector2(74, 10), 0.9)
	VfxKit.flare(fx, Vector2.ZERO, KarmaVfx.WHITE_HOT, 260.0, 0.26)
	ClashVfx.streaks(host, at, 12, 50.0, 140.0, 220.0, Color(1.0, 0.4, 0.2), 0.3, 0.0, 1.4)
	VfxKit.shake(host, 8.0, 0.14)
	VfxKit.hit_stop(host, 0.05, 0.06)


# ---------------------------------------------------------------- Thiên Hỏa Phần Thành: the katana is driven into the stones, a burning crack runs to the enemy and five eruptions
# of fire rise under it, each bigger than the last (pixel sheets, data/karma_fx.json); here only the floor shakes with the strike and with each eruption (the layers' "shake")

static func _pyre(host: Node) -> void:
	for l: Variant in FxLayers.layers("vfx_karma_pyre"):
		var d: Dictionary = l as Dictionary
		if d.has("shake"):   # shakeT: when (s from the action start), else with the layer
			VfxKit.later(host, float(d.get("shakeT", d.get("t", 0.0))), VfxKit.shake.bind(host, float(d["shake"]), 0.12))


## The katana planted (Bất Diệt Hỏa Thân): sparks and dust at the point.
static func _plant_dust(host: Node, fallback: Vector2) -> void:
	if not is_instance_valid(host):
		return
	var p: Vector2 = tip(host, 1.0, fallback)
	if p == Vector2.ZERO:
		return
	var fx: Node2D = VfxKit.root(host, p, 0.8, 31)
	var cols: Array[Color] = [KarmaVfx.WHITE_HOT, KarmaVfx.GOLD, KarmaVfx.FIRE, Color(0.3, 0.05, 0.05, 0.0)]
	burst(fx, Vector2.ZERO, 16, Vector2(80.0, 240.0), 0.5, Vector2(3.0, 6.0), cols, Vector2.UP, 75.0, Vector2(0.0, 40.0), Vector2(6.0, 2.0), 0.9)
	ClashVfx.dust(host, p, 8)
	VfxKit.shake(host, 7.0, 0.12)


# ---------------------------------------------------------------- Tàn Tro Hấp Thụ: the Nghiệp Hỏa is torn out of him in one stream of fire per stack, runs in along the held-out
# katana, stands on the upright blade, is drunk into the chest and flares up his body as the heal (pixel sheets, data/karma_fx.json, played by FxLayers with the stack count);
# here only the shakes of those layers. The old threads and gold flare come back when "drop" no longer lists them.

static func _absorb(host: Node, h: Vector2, e: Vector2, stacks: int) -> void:
	var heal_drawn: bool = false
	for l: Variant in FxLayers.layers("vfx_karma_absorb"):
		var d: Dictionary = l as Dictionary
		if not FxLayers.wanted(d, stacks) or not FxFlip.available(str(d.get("fx", ""))):
			continue
		heal_drawn = heal_drawn or d.has("behind")
		if d.has("shake"):
			VfxKit.later(host, float(d.get("shakeT", d.get("t", 0.0))), VfxKit.shake.bind(host, float(d["shake"]), 0.12))
	if heal_drawn and FxLayers.dropped("vfx_karma_absorb", "heal_motes"):   # the generic green motes only when the gold heal really plays
		own_heal = true
		VfxKit.later(host, 1.6, func() -> void: KarmaVfxEx.own_heal = false)
	var n: int = clampi(stacks, 1, 3)
	if not FxLayers.dropped("vfx_karma_absorb", "threads"):
		for k: int in range(n * 2):
			VfxKit.later(host, 0.12 + 0.07 * float(k), _thread.bind(host, h, e))
	if not FxLayers.dropped("vfx_karma_absorb", "drink"):
		VfxKit.later(host, 0.12 + 0.07 * float(n * 2) + 0.4, _drink.bind(host, h, n))


static func _thread(host: Node, h: Vector2, e: Vector2) -> void:
	if not is_instance_valid(host):
		return
	var start: Vector2 = e + Vector2(-20.0 + randf_range(-18.0, 18.0), -130.0 + randf_range(-50.0, 50.0))
	var end: Vector2 = h + Vector2(60.0, -125.0)
	var fx: Node2D = VfxKit.root(host, start, 0.7, 31)
	var speed: float = start.distance_to(end) / 0.42
	var cols: Array[Color] = [KarmaVfx.GOLD, KarmaVfx.FIRE, Color(0.55, 0.1, 0.06, 0.0)]
	burst(fx, Vector2.ZERO, 16, Vector2(speed * 0.85, speed * 1.05), 0.42, Vector2(4.0, 7.0), cols, (end - start).normalized(), 4.0, Vector2.ZERO, Vector2(10.0, 10.0), 0.3)
	VfxKit.slash(fx, Vector2.ZERO, (end - start) * 0.8, KarmaVfx.FIRE, 7.0, 0.4)   # the thread itself
	VfxKit.slash(fx, Vector2.ZERO, (end - start) * 0.8, KarmaVfx.WHITE_HOT, 2.0, 0.35)


static func _drink(host: Node, h: Vector2, n: int) -> void:
	if not is_instance_valid(host):
		return
	var fx: Node2D = VfxKit.root(host, h + Vector2(60.0, -125.0), 0.9, 32)
	var cols: Array[Color] = [KarmaVfx.WHITE_HOT, KarmaVfx.GOLD, Color(0.8, 0.75, 0.65, 0.0)]
	burst(fx, Vector2.ZERO, 8 + 4 * n, Vector2(40.0, 130.0), 0.7, Vector2(3.0, 5.0), cols, Vector2.UP, 40.0, Vector2(0.0, -40.0), Vector2(14.0, 30.0), 0.5)
	VfxKit.flare(fx, Vector2.ZERO, KarmaVfx.GOLD, 90.0, 0.22)


# ---------------------------------------------------------------- Nghịch Lân Phản Trảm: one violent cut UP against the grain, three scars rising with it

static func _riposte(host: Node, e: Vector2) -> void:
	if not is_instance_valid(host):
		return
	var at: Vector2 = e + Vector2(-20.0, -140.0)
	var fx: Node2D = VfxKit.root(host, at, 1.0, 32)
	var a := Vector2(-170.0, 120.0)
	var b := Vector2(150.0, -230.0)
	if not FxLayers.dropped("vfx_karma_riposte", "slash"):   # the pixelfx slash replaces these
		VfxKit.slash(fx, a, b, KarmaVfx.FIRE, 62.0, 0.36)
		VfxKit.slash(fx, a * 0.9, b * 0.9, KarmaVfx.WHITE_HOT, 20.0, 0.3)
		for o: float in [-40.0, 0.0, 40.0]:
			KarmaVfx.scar(fx, Vector2(-120.0 + o, 90.0), Vector2(110.0 + o, -190.0), 0.9)
		VfxKit.embers(fx, Vector2.ZERO, 14, KarmaVfx.GOLD, KarmaVfx.FIRE, Vector2(80.0, 280.0), 100.0, (b - a).normalized(), 90.0, 0.8, Vector2(1.5, 3.4))
		VfxKit.flare(fx, Vector2.ZERO, KarmaVfx.WHITE_HOT, 340.0, 0.3)
	if not FxLayers.dropped("vfx_karma_riposte", "streaks"):   # the pixel sparks of the cut replace them
		ClashVfx.streaks(host, at, 14, 60.0, 180.0, 260.0, KarmaVfx.GOLD, 0.32, (b - a).angle(), 0.9)
	VfxKit.shake(host, 16.0, 0.2)
	VfxKit.hit_stop(host, 0.1, 0.04)


# ---------------------------------------------------------------- Khai Mở: A Tu La Giới: the gather, the leap's slashes, the tear in the air, the impact and the floor split across the
# arena are pixel sheets (data/karma_fx.json, make_realm_fx.py; the realm's floor while it lasts is RealmFloor's); here only their camera beats: a layer's
# "shake" at "shakeT" for "shakeSecs", and "hitStop" [secs, time scale] at "hitStopT" (s from the action start). The old violet rift stays without the sheets.

static func _realm(host: Node, h: Vector2, e: Vector2) -> void:
	if not FxLayers.dropped("vfx_karma_realm", "rift"):
		VfxKit.later(host, IMPACT, KarmaVfxB.realm.bind(host, h, e))
		return
	for l: Variant in FxLayers.layers("vfx_karma_realm"):
		var d: Dictionary = l as Dictionary
		if bool(d.get("persistent", false)) or not FxFlip.available(str(d.get("fx", ""))):
			continue
		if d.has("shake"):
			VfxKit.later(host, float(d.get("shakeT", d.get("t", 0.0))), VfxKit.shake.bind(host, float(d["shake"]), float(d.get("shakeSecs", 0.12))))
		if d.has("hitStop"):
			var hs: Array = d["hitStop"] as Array
			VfxKit.later(host, float(d.get("hitStopT", d.get("t", 0.0))), VfxKit.hit_stop.bind(host, float(hs[0]), float(hs[1])))
