class_name VeyrathGraveFx
extends RefCounted
## The arena effects of Mưa Khí Mộ Địa that are drawn in code (VeyrathGraveHud plays them); the graves, the rain, the wave, the bones, the buried
## and the reaper are sheets (art_src/enemy_veyrath/fx/graveyard.py) played from the attack's "fx":
##   Mist   the grave mist: two banks of the grave_mist shader (behind the fighters, and a thin skin in front of their feet) that roll in
##          from Veyrath's side with a billow on the front, cover the floor through the attack and dither away after it.
##   pour   mist falling off the blade.   drain  a buff losing a turn: a ring of its colour closing on him, motes falling.

const CELL: float = 5.0
const PALE: Color = Color("b4a0be")
const MIST: Array[Color] = [Color("4c2c60"), Color("211729"), Color("130d19")]
const BAYER: Array[int] = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]


static func dither(x: int, y: int) -> float:
	return (float(BAYER[(y & 3) * 4 + (x & 3)]) + 0.5) / 16.0


## The grave mist: a controller (a child of the HUD node) for the two shader banks it adds to the arena.
class Mist extends Node:
	const SHADER: Shader = preload("res://assets/shaders/grave_mist.gdshader")
	const X0: float = -40.0
	const Y0: float = 820.0
	const W: float = 1160.0
	const ROWS: int = 50
	const DOT: float = 4.96   # the hero's pixel
	var front_x: float = 9999.0
	var crest: float = 1.0
	var dens: float = 1.0
	var _mats: Array[ShaderMaterial] = []
	var _layers: Array[Node2D] = []

	func setup(world: Node2D, hero: Node2D) -> void:
		var cells := Vector2i(ceili(W / DOT), ROWS)
		for layer: int in range(2):
			var n := Node2D.new()
			n.name = "GraveMist%d" % layer
			n.z_index = 0 if layer == 0 else 6
			var vp := SubViewport.new()
			vp.size = cells
			vp.transparent_bg = true
			vp.disable_3d = true
			vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			var rect := ColorRect.new()
			rect.size = Vector2(cells)
			var mat := ShaderMaterial.new()
			mat.shader = SHADER
			mat.set_shader_parameter("cells", Vector2(cells))
			mat.set_shader_parameter("floor_row", (hero.global_position.y - Y0) / DOT)
			mat.set_shader_parameter("layer", float(layer))
			rect.material = mat
			vp.add_child(rect)
			n.add_child(vp)
			var spr := Sprite2D.new()
			spr.texture = vp.get_texture()
			spr.centered = false
			spr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			spr.scale = Vector2(DOT, DOT)
			spr.position = Vector2(X0, Y0)
			n.add_child(spr)
			world.add_child(n)
			if layer == 0: world.move_child(n, hero.get_index())   # behind both fighters (the enemy comes after the hero)
			_mats.append(mat)
			_layers.append(n)
		_push()

	## The front rolls from x `from` to `to` in `sec`, and on at that speed off the left of the screen; then the billow settles.
	func roll(from: float, to: float, sec: float) -> void:
		front_x = from
		var speed: float = (from - to) / maxf(0.01, sec)
		var tw: Tween = create_tween()
		tw.tween_property(self, "front_x", X0 - 60.0, (from - X0 + 60.0) / maxf(1.0, speed))
		tw.tween_property(self, "crest", 0.25, 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)

	func clear(sec: float) -> void:
		var tw: Tween = create_tween()
		tw.tween_property(self, "dens", 0.0, sec)
		tw.tween_callback(free_all)

	func free_all() -> void:
		for n: Node2D in _layers:
			if is_instance_valid(n): n.queue_free()
		_layers.clear()
		queue_free()

	func _process(_delta: float) -> void:
		_push()

	func _push() -> void:
		for m: ShaderMaterial in _mats:
			m.set_shader_parameter("front", (front_x - X0) / DOT)
			m.set_shader_parameter("crest", crest)
			m.set_shader_parameter("dens", dens)


## A ring of a buff's colour closing on the hero (a turn drained away).
class _Ring extends Node2D:
	var col: Color = Color.WHITE
	var _t: float = 0.0
	const SEC: float = 0.45

	func _process(delta: float) -> void:
		_t += delta
		if _t > SEC: queue_free()
		else: queue_redraw()

	func _draw() -> void:
		var u: float = _t / SEC
		var r: float = lerpf(170.0, 36.0, u * u)
		var n: int = ceili(r * TAU / CELL)
		for i: int in range(n):
			var a: float = TAU * float(i) / float(n)
			var p := Vector2(cos(a) * r, sin(a) * r * 0.9)
			var c := Vector2i(roundi(p.x / CELL), roundi(p.y / CELL))
			if VeyrathGraveFx.dither(c.x, c.y) > 1.0 - u * 0.8: continue
			draw_rect(Rect2(Vector2(c) * CELL, Vector2(CELL, CELL)), col if i % 3 else PALE)


static func pour(world: Node2D, at: Vector2) -> void:
	var e := EnemyFxKit.emitter(world, EnemyFxKit.pixel(), 36, 0.55, Vector2(0, 1100), Vector2.DOWN, 50.0, 60.0, 260.0, 5.0, 11.0,
			EnemyFxKit.steps([MIST[0], MIST[1], MIST[2], Color(MIST[2], 0.0)]))
	e.explosiveness = 0.35
	e.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	e.emission_rect_extents = Vector2(40.0, 30.0)
	EnemyFxKit.fire(e, at)
	VfxKit.expire(world, e, 1.0)


static func drain(world: Node2D, chest: Vector2, col: Color) -> void:
	var r := _Ring.new()
	r.col = col
	r.z_index = 40
	world.add_child(r)
	r.global_position = chest
	var e := EnemyFxKit.emitter(world, EnemyFxKit.pixel(), 18, 0.8, Vector2(0, 700), Vector2.DOWN, 60.0, 40.0, 180.0, 5.0, 8.0,
			EnemyFxKit.steps([PALE, col, Color(col, 0.0)]))
	e.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	e.emission_rect_extents = Vector2(50.0, 70.0)
	VfxKit.later(world, 0.3, func() -> void: EnemyFxKit.fire(e, chest))
	VfxKit.expire(world, e, 1.4)
