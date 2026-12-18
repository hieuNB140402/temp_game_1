class_name EnemyWave
extends Node2D
## A roar's shockwave in the battle world (outside the enemy's rig viewport, so it can cross the whole arena): straight wind streaks fly
## from the mouth past the hero in a band that widens toward the floor, and dust kicks up along the floor where the front passes. No rings.
## spawn(world, from, to_x, sec): the front reaches to_x after `sec` (the blow lands then), keeps going and fades.

const PX: float = 3.0   # the battle's pixel step on screen
const LIFE: float = 0.75
const STREAKS: int = 34
const WIND: Color = Color(0.94, 0.9, 0.84)
const DUST: Color = Color(0.62, 0.55, 0.46)

var _from: Vector2
var _floor_y: float
var _speed: float
var _t: float = 0.0
var _streaks: Array[Vector4] = []   # x offset behind the front, y, length, alpha
var _dust: Array[Vector4] = []      # x, born at, size, drift


static func spawn(world: Node, from: Vector2, floor_y: float, to_x: float, sec: float) -> EnemyWave:
	var w := EnemyWave.new()
	w._from = from
	w._floor_y = floor_y
	w._speed = absf(from.x - to_x) / maxf(sec, 0.05) * signf(to_x - from.x)
	w.z_index = 40
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	for i: int in range(STREAKS):
		var y: float = lerpf(from.y, floor_y - PX * 2.0, pow(rng.randf(), 0.7))
		w._streaks.append(Vector4(rng.randf_range(0.0, 120.0), y, rng.randf_range(40.0, 150.0), rng.randf_range(0.6, 1.0) * (1.0 if i % 3 else -1.0)))
	for i: int in range(18):
		w._dust.append(Vector4(lerpf(from.x, to_x - (from.x - to_x) * 0.4, float(i) / 17.0), -1.0, rng.randf_range(2.0, 4.0), rng.randf_range(-1.0, 1.0)))
	world.add_child(w)
	return w


func _process(delta: float) -> void:
	_t += delta
	if _t >= LIFE + 0.3:
		queue_free()
		return
	var front: float = _from.x + _speed * _t
	for i: int in range(_dust.size()):
		var d: Vector4 = _dust[i]
		if d.y < 0.0 and (front - d.x) * signf(_speed) >= 0.0:
			_dust[i] = Vector4(d.x, _t, d.z, d.w)
	queue_redraw()


func _draw() -> void:
	var front: float = _from.x + _speed * _t
	var dir: float = signf(_speed)
	var fade: float = clampf(1.0 - (_t - LIFE * 0.55) / (LIFE * 0.45), 0.0, 1.0)
	var grow: float = clampf(_t / 0.12, 0.0, 1.0)
	for s: Vector4 in _streaks:
		var head: float = front - dir * s.x
		if (head - _from.x) * dir < 0.0: continue   # this streak has not left the mouth yet
		var length: float = minf(s.z * grow, absf(head - _from.x))
		var x0: float = _snap(head - dir * length)
		var x1: float = _snap(head)
		var y: float = _snap(s.y)
		var a: float = absf(s.w) * fade
		var thick: float = PX * (2.0 if s.w < 0.0 else 1.0)   # every third streak is a heavier gust
		draw_rect(Rect2(minf(x0, x1), y, absf(x1 - x0), thick), Color(WIND, a * 0.85))
		draw_rect(Rect2(x1 - (PX * 4.0 if dir > 0.0 else 0.0), y, PX * 4.0, thick), Color(1, 1, 1, a))
	for d: Vector4 in _dust:
		if d.y < 0.0: continue
		var age: float = _t - d.y
		var k: float = clampf(age / 0.55, 0.0, 1.0)
		var size: float = PX * d.z * (1.0 + k)
		var p := Vector2(_snap(d.x + dir * 30.0 * k + d.w * 6.0 * k), _snap(_floor_y - size - 22.0 * k))
		draw_rect(Rect2(p, Vector2(size, size)), Color(DUST, 0.7 * (1.0 - k)))


func _snap(v: float) -> float:
	return floorf(v / PX) * PX
