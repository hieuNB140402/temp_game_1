class_name VaelorRiftFx
extends RefCounted
## The arena effects of Sóng Hư Không (Vaelor's skill 3; VaelorRiftHud plays them), in the kit's palette, on a 4 px grid with hard
## edges and ordered dithering:
##   crack  the kit's abyssal_fissure sheet from the blade's bite on the floor toward the hero, drawn on the floor behind both fighters;
##          its size and speed are set so its front reaches the hero's spot in `travel` s and runs on a little past him.
##   tell   the floor under the hero's spot, where a stone column will burst: the crack's end splits into glowing seams, the floor
##          glows dark red to white-hot, grit hops on the trembling floor, embers rise; a white flash as the column bursts.
##   burst  the column's debris: black and grey stone chunks, red-hot shards, embers, dust rolling both ways along the floor.
##   spike  the kit's abyssal_spike_small / _large sheet on the hero's spot.

const CELL: float = 4.0
const FISSURE: String = "res://assets/sprites/vfx/enemy_vaelor/abyssal_fissure"
const SPIKE_SMALL: String = "res://assets/sprites/vfx/enemy_vaelor/abyssal_spike_small"
const SPIKE_LARGE: String = "res://assets/sprites/vfx/enemy_vaelor/abyssal_spike_large"
const FRONT: Array[float] = [15.0, 41.0, 60.0, 86.0, 107.0]   # abyssal_fissure: how far its crack runs left of its pivot, frame by frame (art px)
const FRAME_SEC: float = 0.083                                # its frames (12 fps)
const INK: Color = Color("0b070e")
const SOOT: Color = Color("181318")
const STONE: Array[Color] = [Color("2c2428"), Color("463a3a"), Color("685852")]
const RED: Array[Color] = [Color("360912"), Color("690e1a"), Color("a61822"), Color("db2c2a")]
const ORANGE: Color = Color("ff8a2a")
const GOLD: Color = Color("ffc64a")
const WHITE: Color = Color("fff2c0")
const BAYER: Array[int] = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]


static func dither(x: int, y: int) -> float:
	return (float(BAYER[(y & 3) * 4 + (x & 3)]) + 0.5) / 16.0


## The fissure from `bite` (on the floor) to past `to_x`, its front at to_x after `travel` s. Returns the sheet (null if missing).
static func crack(world: Node2D, behind: Node, bite: Vector2, to_x: float, travel: float) -> AnimatedSprite2D:
	var dist: float = maxf(40.0, bite.x - to_x)
	var px: float = clampf(dist / 86.0, 3.3, 5.0)   # the hero's spot is about 4/5 of the way along it
	var art: float = dist / px
	var f: float = 4.0
	for i: int in range(1, FRONT.size()):
		if FRONT[i] >= art:
			f = float(i - 1) + (art - FRONT[i - 1]) / (FRONT[i] - FRONT[i - 1])
			break
	var speed: float = clampf(f * FRAME_SEC / maxf(0.05, travel), 0.3, 2.5)
	return FxFlip.play(world, FISSURE, bite, {"px": px, "speed": speed, "z": 0, "behind": behind})


## The ground under the hero's spot glowing and cracking for `life` s (big: a wider patch for the large column).
## Drawn twice with one seed: the far half of the patch behind the fighters, the near half (below his soles) in front of them.
static func tell(world: Node2D, behind: Node, at: Vector2, life: float, big: bool) -> void:
	var t: _Tell = null
	for near: bool in [false, true]:
		t = _Tell.new()
		t.life = life
		t.near = near
		t.rx = 165.0 if big else 120.0
		t.build(int(at.x) * 7 + (3 if big else 1))
		world.add_child(t)
		if not near: world.move_child(t, behind.get_index())   # behind the fighters (the arena shares z 0, the tree order decides)
		else: t.z_index = 2
		t.global_position = at
	var e := EnemyFxKit.emitter(world, EnemyFxKit.pixel(), 26 if big else 16, 0.8, Vector2(0, -160), Vector2.UP, 25.0, 60.0, 190.0,
			CELL, CELL * 1.5, EnemyFxKit.steps([WHITE, GOLD, ORANGE, RED[2], Color(RED[1], 0.0)]))
	EnemyFxKit.stream(e)
	e.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	e.emission_rect_extents = Vector2(t.rx * 0.7, 6.0)
	e.z_index = 30
	e.global_position = at + Vector2(0.0, -4.0)
	e.emitting = true
	var tw: Tween = e.create_tween()   # game time, like the FSM: it stops as the column bursts
	tw.tween_interval(life)
	tw.tween_property(e, "emitting", false, 0.0)
	VfxKit.expire(world, e, life + 1.0)


static func burst(world: Node2D, at: Vector2, big: bool) -> void:
	var k: float = 1.5 if big else 1.0
	var px: ImageTexture = EnemyFxKit.pixel()
	var chunks := EnemyFxKit.emitter(world, px, int(16 * k), 1.0, Vector2(0, 1600), Vector2.UP, 32.0, 520.0 * k, 980.0 * k, CELL * 1.5,
			CELL * 3.0, EnemyFxKit.steps([SOOT, STONE[1], INK, STONE[2], STONE[0]]), true)
	var shards := EnemyFxKit.emitter(world, px, int(14 * k), 0.6, Vector2(0, 1300), Vector2.UP, 48.0, 380.0 * k, 860.0 * k, CELL, CELL * 1.75,
			EnemyFxKit.steps([WHITE, GOLD, RED[3], RED[2]]))
	var embers := EnemyFxKit.emitter(world, px, int(20 * k), 1.1, Vector2(0, -70), Vector2.UP, 75.0, 60.0, 240.0 * k, CELL * 0.75, CELL * 1.25,
			EnemyFxKit.fade([GOLD, ORANGE, RED[2], Color(RED[1], 0.0)]))
	for e: CPUParticles2D in [chunks, shards, embers]:
		e.z_index = 36
		e.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
		e.emission_rect_extents = Vector2(30.0 * k, 6.0)
		EnemyFxKit.fire(e, at + Vector2(0.0, -12.0))
		VfxKit.expire(world, e, 1.5)
	for dir: float in [-1.0, 1.0]:
		var d := EnemyFxKit.emitter(world, px, int(12 * k), 0.9, Vector2(0, -30), Vector2(dir, -0.18), 14.0, 110.0, 300.0 * k, CELL * 2.0,
				CELL * 3.5, EnemyFxKit.fade([Color(STONE[1], 0.75), Color(STONE[0], 0.45), Color(STONE[0], 0.0)]))
		d.damping_min = 140.0
		d.damping_max = 190.0
		d.z_index = 35
		EnemyFxKit.fire(d, at + Vector2(dir * 30.0 * k, -6.0))
		VfxKit.expire(world, d, 1.3)


static func spike(world: Node2D, at: Vector2, big: bool, px: float) -> AnimatedSprite2D:
	return FxFlip.play(world, SPIKE_LARGE if big else SPIKE_SMALL, at, {"px": px, "z": 34})


## Glowing seams and a dithered glow on the floor, growing over `life`, a white-hot flash at the end.
class _Tell extends Node2D:
	var life: float = 0.45
	var rx: float = 110.0
	var near: bool = false   # draws only the rows below the floor line (y > 0), else only the rest
	var _t: float = 0.0
	var _seams: Array = []   # [[Vector2i cell, ...] per seam]
	var _grit: Array[Vector3] = []   # x cell, phase, colour index

	func build(seed_i: int) -> void:
		var rng := RandomNumberGenerator.new()
		rng.seed = seed_i
		var main: Array[Vector2i] = []   # the crack arriving from Vaelor's side and running on under the hero
		var y: float = 0.0
		var x: int = roundi(rx * 1.15 / CELL)
		while x > -roundi(rx * 0.8 / CELL):
			y = clampf(y + rng.randf_range(-0.6, 0.6), -2.0, 2.0)
			main.append(Vector2i(x, roundi(y)))
			x -= 1
		_seams.append(main)
		for k: int in range(6):   # branches splitting off it under the hero
			var ang: float = PI * (0.12 + 0.76 * float(k) / 5.0) * (1.0 if k % 2 == 0 else -1.0) + rng.randf_range(-0.2, 0.2)
			var p := Vector2(rng.randf_range(-0.3, 0.3) * rx, 0.0)
			var cells: Array[Vector2i] = []
			for i: int in range(int(rx / CELL * rng.randf_range(0.45, 0.8))):
				p += Vector2(cos(ang), sin(ang) * 0.22) * CELL + Vector2(rng.randf_range(-0.5, 0.5), rng.randf_range(-0.3, 0.3)) * CELL
				var c := Vector2i(roundi(p.x / CELL), roundi(p.y / CELL))
				if cells.is_empty() or cells[cells.size() - 1] != c: cells.append(c)
			_seams.append(cells)
		for g: int in range(12):
			_grit.append(Vector3(float(roundi(rng.randf_range(-0.8, 0.8) * rx / CELL)), rng.randf() * TAU, float(g % 3)))

	func _process(delta: float) -> void:
		_t += delta
		if _t > life + 0.1:
			queue_free()
			return
		queue_redraw()

	func _draw() -> void:
		var u: float = clampf(_t / life, 0.0, 1.0)
		var flash: bool = _t >= life
		var pulse: float = 0.5 + 0.5 * sin(_t * (14.0 + 18.0 * u))
		var r: float = rx * (0.5 + 0.5 * u)
		var ry: float = r * 0.3
		var gx: int = ceili(r / CELL)
		var gy: int = ceili(ry / CELL)
		for yy: int in range(-gy, gy + 1):
			for xx: int in range(-gx, gx + 1):
				var e: float = pow(float(xx) * CELL / r, 2.0) + pow(float(yy) * CELL / maxf(1.0, ry), 2.0)
				if e > 1.0 or (yy > 0) != near: continue
				var d: float = VaelorRiftFx.dither(xx, yy)
				if flash:
					if d < 1.0 - e * 0.6: _cell(xx, yy, WHITE if e < 0.45 else GOLD)
					continue
				var heat: float = clampf(0.25 + u * 1.2 + pulse * 0.25 * u - e * 0.7, 0.0, 1.0)
				if d < 0.35 + 0.6 * u * (1.0 - e * 0.5):
					_cell(xx, yy, RED[mini(3, int(heat * 3.99))] if heat < 0.92 else ORANGE)
		var shown: float = clampf(u * 1.6, 0.0, 1.0)
		for si: int in range(_seams.size()):
			var cells: Array = _seams[si] as Array
			var n: int = cells.size() if si == 0 else int(float(cells.size()) * clampf(shown - 0.15, 0.0, 1.0))
			for i: int in range(n):
				var c: Vector2i = cells[i]
				var hot: bool = flash or (u > 0.6 and pulse > 0.45)
				if (c.y > 0) == near: _cell(c.x, c.y, WHITE if hot else (GOLD if u > 0.35 else RED[3]))
				if (c.y + 1 > 0) == near: _cell(c.x, c.y + 1, INK)
		for g: Vector3 in _grit:   # the floor trembles: grit hops higher as the burst nears
			var hop: int = roundi(absf(sin(_t * 23.0 + g.y)) * (0.5 + 3.0 * u))
			if near: _cell(int(g.x), 2 - hop, STONE[int(g.z)])

	func _cell(x: int, y: int, col: Color) -> void:
		draw_rect(Rect2(Vector2(float(x), float(y)) * CELL - Vector2(CELL, CELL) * 0.5, Vector2(CELL, CELL)), col)
