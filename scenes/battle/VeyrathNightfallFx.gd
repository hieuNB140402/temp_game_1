class_name VeyrathNightfallFx
extends Node2D
## The drawn effects of Đêm Tàn Cánh Rách (VeyrathNightfallHud plays them in the battle world). Pixel blocks only, hard edges:
##   blaze(world, rig, point, sec)   a red four-point star burning on a rig point (the scythe's gem), flickering, following the rig
##   split(world, top, foot, sec)    a jagged crack of light from the dark sky down onto the hero: white core, red and violet edges,
##                                   it runs down in a few frames, holds, then breaks up and fades
##   motes(world, from, to)          Hút Hồn: soul motes stream from the hero into Veyrath along an arc

const PX: float = 6.0
const RED: Color = Color("ff245b")
const PINK: Color = Color("ff9ab8")
const VIOLET: Color = Color("c84bff")
const DEEP: Color = Color("5a1f6e")

enum Kind { BLAZE, SPLIT, MOTES }

var kind: Kind = Kind.BLAZE
var life: float = 0.5
var _t: float = 0.0
var _rig: RigView
var _point: String = ""
var _bolt: PackedVector2Array = PackedVector2Array()
var _motes: Array[Vector4] = []   # delay, arc height, x jitter, size
var _from: Vector2
var _to: Vector2


static func blaze(world: Node, rig: RigView, point: String, sec: float) -> void:
	var n := _make(world, Kind.BLAZE, sec, 41)
	n._rig = rig
	n._point = point
	n.global_position = rig.point_world(point)


static func split(world: Node, top: Vector2, foot: Vector2, sec: float) -> void:
	var n := _make(world, Kind.SPLIT, sec, 44)
	n.global_position = Vector2.ZERO
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	var steps: int = 14
	for i: int in range(steps + 1):   # a zigzag from the sky to the hero's feet, wider in the middle
		var u: float = float(i) / float(steps)
		var swing: float = 0.0 if i == 0 or i == steps else rng.randf_range(-1.0, 1.0) * 34.0 * sin(u * PI)
		n._bolt.append(Vector2(lerpf(top.x, foot.x, u) + swing, lerpf(top.y, foot.y, u)))


static func motes(world: Node, from: Vector2, to: Vector2) -> void:
	var n := _make(world, Kind.MOTES, 0.85, 42)
	n.global_position = Vector2.ZERO
	n._from = from
	n._to = to
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	for i: int in range(16):
		n._motes.append(Vector4(float(i) * 0.022, rng.randf_range(60.0, 160.0), rng.randf_range(-40.0, 40.0), 2.0 + float(rng.randi() % 2)))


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
		Kind.SPLIT: _draw_split()
		Kind.MOTES: _draw_motes()


func _block(p: Vector2, s: float, c: Color) -> void:
	draw_rect(Rect2((p / PX).floor() * PX, Vector2(s, s) * PX), c)


func _draw_blaze() -> void:
	var u: float = _t / life
	var arm: int = 3 + int(2.0 * absf(sin(_t * 22.0))) + (2 if u > 0.75 else 0)   # flickers, swells before it bursts
	var o: Vector2 = -global_position.posmod(PX)   # stay on the screen's pixel grid
	for i: int in range(-arm, arm + 1):
		var c: Color = Color.WHITE if absi(i) <= 1 else (PINK if absi(i) * 2 <= arm + 2 else RED)
		_block(o + Vector2(float(i) * PX, 0.0), 1.0, c)
		_block(o + Vector2(0.0, float(i) * PX), 1.0, c)
	for d: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
		_block(o + d * PX, 1.0, RED)
		if arm > 4: _block(o + d * PX * 2.0, 1.0, Color(DEEP, 0.9))


func _draw_split() -> void:
	var grow: float = clampf(_t / 0.07, 0.0, 1.0)
	var fade: float = clampf(1.0 - (_t - life * 0.45) / (life * 0.55), 0.0, 1.0)
	var n: int = _bolt.size()
	var last: float = float(n - 1) * grow
	for i: int in range(n - 1):
		if float(i) > last: break
		var a: Vector2 = _bolt[i]
		var b: Vector2 = _bolt[i + 1] if float(i + 1) <= last else _bolt[i].lerp(_bolt[i + 1], last - float(i))
		var steps: int = maxi(1, int(a.distance_to(b) / PX))
		for k: int in range(steps + 1):
			var p: Vector2 = a.lerp(b, float(k) / float(steps))
			if fade < 0.6 and (k + i) % 3 == 0: continue   # it breaks up as it fades
			_block(p + Vector2(-PX * 3.0, 0.0), 1.0, Color(VIOLET, fade))
			_block(p + Vector2(PX * 2.0, 0.0), 1.0, Color(VIOLET, fade))
			_block(p + Vector2(-PX * 2.0, 0.0), 1.0, Color(RED, fade))
			_block(p + Vector2(PX, 0.0), 1.0, Color(RED, fade))
			_block(p + Vector2(-PX, 0.0), 2.0, Color(Color.WHITE, fade))


func _draw_motes() -> void:
	for m: Vector4 in _motes:
		var u: float = clampf((_t - m.x) / 0.5, 0.0, 1.0)
		if u <= 0.0 or u >= 1.0: continue
		var e: float = u * u * (3.0 - 2.0 * u)
		var p: Vector2 = _from.lerp(_to, e) + Vector2(m.z * (1.0 - e), -m.y * sin(e * PI))
		var c: Color = VIOLET if int(m.w) == 2 else PINK
		_block(p - (_to - _from).normalized() * PX * 2.0, m.w - 1.0, Color(DEEP, 0.85 * (1.0 - u)))   # a dark tail behind each soul
		_block(p, m.w, Color(c, 1.0 - u * 0.3))
		_block(p, 1.0, Color(Color.WHITE, 1.0 - u))
