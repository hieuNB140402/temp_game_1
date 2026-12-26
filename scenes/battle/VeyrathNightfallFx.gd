class_name VeyrathNightfallFx
extends Node2D
## The drawn effects of Đêm Tàn Cánh Rách (VeyrathNightfallHud plays them in the battle world), in blocks of the hero's pixel, hard edges:
##   blaze(world, rig, point, sec)   shreds of the dark spiralling into a rig point (the scythe's gem), following the rig
##   motes(world, from, to)          Hút Hồn: little souls stream from the hero into Veyrath along an arc

const PX: float = 4.96
const INK: Color = Color("0c0810")
const DEEP: Color = Color("211729")
const MID: Color = Color("4c2c60")
const HOT: Color = Color("aa968a")
const PALE: Color = Color("e0d0b8")

enum Kind { BLAZE, MOTES }

var kind: Kind = Kind.BLAZE
var life: float = 0.5
var _t: float = 0.0
var _rig: RigView
var _point: String = ""
var _motes: Array[Vector4] = []   # delay, arc height, x jitter, size
var _from: Vector2
var _to: Vector2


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
	var o: Vector2 = -global_position.posmod(PX)   # stay on the screen's pixel grid
	for i: int in range(14):   # shreds of the dark on their way in, each on its own spiral
		var k: float = fposmod(_t * 2.6 + float(i) * 0.381, 1.0)
		var a: float = float(i) * 2.4 + k * 3.4
		var r: float = (1.0 - k * k) * 13.0 * PX
		var p: Vector2 = o + Vector2(cos(a), sin(a) * 0.8) * r
		_block(p, 2.0 if k < 0.6 else 1.0, INK)
		_block(p, 1.0, MID if i % 3 else HOT)
	var core: float = 2.0 + floorf(2.0 * u)
	_block(o - Vector2(core, core) * 0.5 * PX, core + 1.0, INK)
	_block(o, 1.0, Color("e860b0") if int(_t * 18.0) % 3 else Color("78225a"))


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
