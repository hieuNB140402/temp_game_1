class_name VeyrathNightfallFx
extends Node2D
## The drawn effects of Đêm Tàn Cánh Rách (VeyrathNightfallHud plays them in the battle world), in blocks of the hero's pixel, hard edges:
##   Sun                             the black sun over the arena, behind the fighters: it opens, burns, is cut in two (split) or closes (shut)
##   blaze(world, rig, point, sec)   a four-point star burning on a rig point (the scythe's gem), flickering, following the rig
##   motes(world, from, to)          Hút Hồn: little souls stream from the hero into Veyrath along an arc

const PX: float = 4.96
const DIR: String = "res://assets/sprites/vfx/enemy_veyrath/"
const INK: Color = Color("0c0810")
const DEEP: Color = Color("341448")
const MID: Color = Color("7c2268")
const HOT: Color = Color("d0549e")
const PALE: Color = Color("faceec")

enum Kind { BLAZE, MOTES }

var kind: Kind = Kind.BLAZE
var life: float = 0.5
var _t: float = 0.0
var _rig: RigView
var _point: String = ""
var _motes: Array[Vector4] = []   # delay, arc height, x jitter, size
var _from: Vector2
var _to: Vector2


class Sun extends Node2D:
	var _shot: Node2D
	var _turn: int = 0   # counts the sheets: a call that waits knows by it whether its own is still the last (the sheet itself frees itself when it ends)

	static func rise(world: Node, at: Vector2, before: Node) -> Sun:
		var n := Sun.new()
		world.add_child(n)
		world.move_child(n, before.get_index())   # over the arena, behind both fighters
		n.global_position = at
		n._play("night_moon_rise", 0.5, "night_moon")
		return n

	func _play(id: String, sec: float, then: String = "") -> void:
		if is_instance_valid(_shot): _shot.queue_free()
		_turn += 1
		_shot = FxFlip.play(self, DIR + id, global_position, {"px": PX, "z": 0, "loop": then.is_empty() and sec <= 0.0, "life": 30.0 if sec <= 0.0 else sec + 0.05}) as Node2D
		if not then.is_empty(): _after(sec, _play.bind(then, 0.0))

	func _after(sec: float, what: Callable) -> void:
		var mine: int = _turn
		get_tree().create_timer(sec).timeout.connect(func() -> void:
			if is_inside_tree() and _turn == mine: what.call())

	## It ends: cut in two by the finisher, or just closed.
	func go(cut: bool) -> void:
		_play("night_moon_split" if cut else "night_moon_shut", 1.2 if cut else 0.36)
		VfxKit.expire(get_parent(), self, 1.4)


static func blaze(world: Node, rig: RigView, point: String, sec: float) -> void:
	var n := _make(world, Kind.BLAZE, sec, 41)
	n._rig = rig
	n._point = point
	n.global_position = rig.point_world(point)


static func motes(world: Node, from: Vector2, to: Vector2) -> void:
	var n := _make(world, Kind.MOTES, 0.85, 42)
	n.global_position = Vector2.ZERO
	n._from = from
	n._to = to
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	for i: int in range(12):
		n._motes.append(Vector4(float(i) * 0.03, rng.randf_range(60.0, 160.0), rng.randf_range(-40.0, 40.0), 2.0 + float(rng.randi() % 2)))


static func _make(world: Node, k: Kind, sec: float, z: int) -> VeyrathNightfallFx:
	var n := VeyrathNightfallFx.new()
	n.kind = k
	n.life = sec
	n.z_index = z
	n.z_as_relative = false
	n.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	world.add_child(n)
	return n


func _process(delta: float) -> void:
	_t += delta
	if _t >= life:
		queue_free()
		return
	if kind == Kind.BLAZE and _rig != null and is_instance_valid(_rig): global_position = _rig.point_world(_point)
	queue_redraw()


func _draw() -> void:
	match kind:
		Kind.BLAZE: _draw_blaze()
		Kind.MOTES: _draw_motes()


func _block(p: Vector2, s: float, c: Color) -> void:
	draw_rect(Rect2((p / PX).floor() * PX, Vector2(s, s) * PX), c)


func _draw_blaze() -> void:
	var u: float = _t / life
	var arm: int = 4 + int(2.0 * absf(sin(_t * 22.0))) + (3 if u > 0.75 else 0)   # flickers, swells before it bursts
	var o: Vector2 = -global_position.posmod(PX)   # stay on the screen's pixel grid
	for i: int in range(-arm - 1, arm + 2):   # the outline first
		for d: Vector2 in [Vector2(i, 1), Vector2(i, -1), Vector2(1, i), Vector2(-1, i), Vector2(i, 0), Vector2(0, i)]: _block(o + d * PX, 1.0, INK)
	for i: int in range(-arm, arm + 1):
		var c: Color = PALE if absi(i) <= 1 else (HOT if absi(i) * 2 <= arm + 1 else MID)
		_block(o + Vector2(float(i) * PX, 0.0), 1.0, c)
		_block(o + Vector2(0.0, float(i) * PX), 1.0, c)
	for d: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]: _block(o + d * PX, 1.0, HOT)


func _draw_motes() -> void:
	for m: Vector4 in _motes:
		var u: float = clampf((_t - m.x) / 0.5, 0.0, 1.0)
		if u <= 0.0 or u >= 1.0: continue
		for k: int in range(3, -1, -1):   # a small soul and the rags behind it
			var e: float = clampf(u - 0.035 * float(k), 0.0, 1.0)
			e = e * e * (3.0 - 2.0 * e)
			var p: Vector2 = _from.lerp(_to, e) + Vector2(m.z * (1.0 - e), -m.y * sin(e * PI))
			if k > 0:
				_block(p, 2.0 if k == 1 else 1.0, DEEP if k > 1 else MID)
			else:
				_block(p - Vector2(PX, PX), m.w + 2.0, INK)
				_block(p, m.w, HOT if int(m.w) == 2 else PALE)
