class_name KarmaAura
extends Node2D
## What "Vô Vỏ Chi Kiếm" looks like in the world, besides each skill's own VFX (no circles or rings): the katana's colour follows the stance (rig look), a burst and a floating name when the
## stance changes, flames licking the enemy that grow with its Nghiệp Hỏa (and flare when they burn it), diamond / crack glyphs over its head for Dấu Ấn and Vỡ Giáp, and a wall of cold fire
## in front of the hero for each fire-shield layer. Driven by EventBus.karma_changed / karma_burn; heroes without the mechanic never create it.

const LOOK: Array[String] = ["karma_ash", "karma_inferno", "karma_purgatory", "karma_realm"]
const NAME: Array[String] = ["THẾ TÀN TRO", "THẾ HỎA NGỤC", "THẾ LUYỆN NGỤC", "A TU LA GIỚI"]
const COLOR: Array[Color] = [Color(0.86, 0.78, 0.64), Color(1.0, 0.36, 0.12), Color(0.44, 0.72, 1.0), Color(0.85, 0.45, 1.0)]

var fsm: BattleFSM
var hero: UnitActor
var enemy: UnitActor
var _prev: Dictionary = {}
var _last: Dictionary = {}
var _fire: CPUParticles2D
var _mark: Node2D
var _brittle: Node2D
var _t: float = 0.0


static func attach(scene: Node, fsm_in: BattleFSM) -> void:
	var node: KarmaAura = scene.get_node_or_null("KarmaAura") as KarmaAura
	if node == null:
		node = KarmaAura.new()
		node.name = "KarmaAura"
		node.z_index = 28
		scene.add_child.call_deferred(node)   # the HUD calls this from its _ready, while the scene is still setting up its children
		var bus: Node = scene.get_tree().root.get_node("EventBus")
		bus.connect("karma_changed", node._on_changed)
		bus.connect("karma_burn", node._on_burn)
	node.fsm = fsm_in
	node.hero = scene.get_node_or_null("HeroActor") as UnitActor
	node.enemy = scene.get_node_or_null("EnemyActor") as UnitActor
	node.visible = fsm_in.karma != null
	if fsm_in.karma != null:
		node._on_changed.call_deferred(fsm_in.karma.snapshot())


func last_blast() -> int:
	return int(_last.get("last_blast", 0))


func _process(delta: float) -> void:
	_t += delta
	if enemy == null or hero == null or _fire == null:
		return
	_fire.global_position = enemy.global_position + Vector2(-22.0, -92.0)
	_mark.global_position = enemy.global_position + Vector2(-22.0, -292.0 + 7.0 * sin(_t * 3.0))
	_brittle.global_position = enemy.global_position + Vector2(52.0, -292.0 + 6.0 * sin(_t * 3.4 + 1.0))


func _build() -> void:
	_fire = CPUParticles2D.new()
	_fire.texture = VfxKit.pixel_tex()
	_fire.local_coords = false
	_fire.emitting = false
	_fire.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	_fire.emission_rect_extents = Vector2(32.0, 84.0)
	_fire.direction = Vector2.UP
	_fire.spread = 16.0
	_fire.gravity = Vector2(0.0, -90.0)
	_fire.initial_velocity_min = 50.0
	_fire.initial_velocity_max = 150.0
	_fire.lifetime = 0.8
	_fire.color_ramp = _ramp([Color(1.0, 0.96, 0.7, 1.0), Color(1.0, 0.62, 0.14, 0.95), Color(0.85, 0.2, 0.08, 0.7), Color(0.3, 0.04, 0.04, 0.0)])
	add_child(_fire)
	_mark = _glyph(Color(1.0, 0.84, 0.36), true)
	_brittle = _glyph(Color(1.0, 0.34, 0.30), false)
	add_child(_mark)
	add_child(_brittle)
	_mark.visible = false
	_brittle.visible = false


func _ramp(cols: Array[Color]) -> Gradient:
	var g := Gradient.new()
	var offs := PackedFloat32Array()
	for i: int in range(cols.size()):
		offs.append(float(i) / float(cols.size() - 1))
	g.offsets = offs
	g.colors = PackedColorArray(cols)
	return g


## Dấu Ấn: a diamond with a cross in it. Vỡ Giáp: a diamond broken by a zigzag crack. Both are drawn with lines (additive).
func _glyph(col: Color, whole: bool) -> Node2D:
	var root := Node2D.new()
	var diamond := Line2D.new()
	diamond.points = PackedVector2Array([Vector2(0, -24), Vector2(18, 0), Vector2(0, 24), Vector2(-18, 0)])
	diamond.closed = whole
	diamond.width = 3.0
	diamond.default_color = col
	diamond.material = VfxKit.additive()
	root.add_child(diamond)
	var inner := Line2D.new()
	inner.points = PackedVector2Array([Vector2(0, -20), Vector2(0, 20)]) if whole else PackedVector2Array([Vector2(-10, -34), Vector2(6, -12), Vector2(-8, 4), Vector2(10, 22), Vector2(-3, 38)])
	inner.width = 5.0
	inner.default_color = Color(1.0, 0.96, 0.8) if whole else col.lightened(0.3)
	inner.material = VfxKit.additive()
	root.add_child(inner)
	if whole:
		var bar := Line2D.new()
		bar.points = PackedVector2Array([Vector2(-20, 0), Vector2(20, 0)])
		bar.width = 5.0
		bar.default_color = Color(1.0, 0.96, 0.8)
		bar.material = VfxKit.additive()
		root.add_child(bar)
	return root


func _on_changed(s: Dictionary) -> void:
	if fsm == null or fsm.karma == null or hero == null or enemy == null or not is_inside_tree():
		return
	if _fire == null:
		_build()
	_last = s
	var stance: int = int(s["stance"])
	if _prev.is_empty() or int(_prev["stance"]) != stance:
		hero.set_buff_look(LOOK[stance])
		if not _prev.is_empty():
			_stance_burst(stance)
	var stacks: int = int(s["stacks"])
	_fire.emitting = stacks > 0
	_fire.amount = clampi(6 + stacks * 6, 6, 60)
	_fire.scale_amount_min = 1.0   # the particle texture is 4 px wide: 1.0 = one FX pixel
	_fire.scale_amount_max = 1.5 + 0.18 * float(stacks)
	_fire.lifetime = 0.55 + 0.05 * float(stacks)
	_mark.visible = int(s["mark_turns"]) > 0
	_brittle.visible = int(s["brittle_turns"]) > 0
	_shield_hit(not _prev.is_empty() and int(s["shield"]) < int(_prev.get("shield", 0)))
	_prev = s.duplicate()


func _on_burn(stacks: int, _damage: int) -> void:
	if _fire == null or enemy == null:
		return
	var fx: Node2D = VfxKit.root(self, enemy.global_position + Vector2(-22, 0), 0.9, 29)
	KarmaVfx.burst(fx, Vector2(0, -90), 8 + 3 * stacks, Vector2(80.0, 220.0), 0.6, Vector2(4.0, 9.0), [Color(1.0, 0.95, 0.6), Color(1.0, 0.5, 0.12), Color(0.5, 0.1, 0.05, 0.0)], Vector2.UP, 30.0, Vector2(0.0, -80.0), Vector2(30.0, 70.0), 0.6)
	VfxKit.embers(fx, Vector2(0, -90), 4 + 2 * stacks, Color(1.0, 0.85, 0.4), Color(0.8, 0.15, 0.05), Vector2(40, 160), 90.0, Vector2(0, -1), -30.0, 0.8, Vector2(1.5, 3.2))


func _stance_burst(stance: int) -> void:
	var col: Color = COLOR[stance]
	var fx: Node2D = VfxKit.root(self, hero.global_position, 1.3, 31)
	var ramp: Array[Color] = [col.lightened(0.6), col, col.darkened(0.5), Color(col.darkened(0.7), 0.0)]
	var tip: Vector2 = blade_world(1.0)
	if tip != Vector2.ZERO:   # the stance lives on the katana: its colour flares along the blade (no fire round his body)
		for frac: float in [0.35, 0.7, 1.0]:
			var bfx: Node2D = VfxKit.root(self, blade_world(frac), 0.9, 33)
			KarmaVfx.burst(bfx, Vector2.ZERO, 8, Vector2(50.0, 170.0), 0.55, Vector2(3.0, 5.0), ramp, Vector2.UP, 70.0, Vector2(0.0, -50.0), Vector2(8.0, 3.0), 0.7)
		VfxKit.flare(fx, tip - hero.global_position, col.lightened(0.5), 100.0, 0.24)
	else:   # no rig: a small updraft in the stance's colour
		KarmaVfx.burst(fx, Vector2(0, -90), 14, Vector2(90.0, 200.0), 0.6, Vector2(3.0, 5.0), ramp, Vector2.UP, 12.0, Vector2(0.0, -60.0), Vector2(30.0, 70.0), 0.5)
	var lbl := Label.new()
	lbl.text = NAME[stance]
	lbl.add_theme_font_size_override("font_size", 26)
	lbl.add_theme_color_override("font_color", col.lightened(0.25))
	lbl.add_theme_color_override("font_outline_color", Color(0.05, 0.03, 0.04))
	lbl.add_theme_constant_override("outline_size", 6)
	lbl.position = Vector2(-90.0, -320.0)
	lbl.z_index = 40
	fx.add_child(lbl)
	var tw: Tween = lbl.create_tween().set_ignore_time_scale(true).set_parallel(true)
	tw.tween_property(lbl, "position:y", -360.0, 0.9).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(lbl, "modulate:a", 0.0, 0.4).set_delay(0.6)


## Where a point of the hero's katana is (0 hilt .. 1 tip) in scene space; Vector2.ZERO when the hero has no rig.
func blade_world(frac: float) -> Vector2:
	var rv: Variant = hero.get("_rig") if hero != null else null
	return (rv as RigView).blade_world(frac) if rv != null else Vector2.ZERO


## A fire-shield layer eaten by a hit: the cold fire throws sparks off the katana (the layers themselves are shown by the HUD badge and the cold blade, nothing stands in front of him).
func _shield_hit(broke: bool) -> void:
	if not broke or hero == null:
		return
	var p: Vector2 = blade_world(0.5)
	if p == Vector2.ZERO:
		return
	var fx: Node2D = VfxKit.root(self, p, 0.8, 31)
	KarmaVfx.burst(fx, Vector2.ZERO, 22, Vector2(90.0, 260.0), 0.5, Vector2(3.0, 5.0), [Color(0.95, 0.99, 1.0), Color(0.5, 0.75, 1.0), Color(0.25, 0.38, 0.92, 0.0)], Vector2.UP, 150.0, Vector2(0.0, 30.0), Vector2(30.0, 3.0), 0.9)
	VfxKit.flare(fx, Vector2.ZERO, Color(0.85, 0.94, 1.0), 120.0, 0.24)
