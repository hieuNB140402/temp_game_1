class_name EnemyRigBursts
extends Node2D
## The ground and contact effects of an enemy rig's clips (a child of EnemyRigFx). Which fx param fires which kind, and where, is data:
## rig.json "bursts": {param: {"kind": k, "at": point}}; a point is "tip" (the weapon's tip) or a name in "fx_points" ([joint, [x, y]]).
## A burst fires once when its param rises past 0.5; a stream runs while it stays above. No rings or domes: chips, sparks, dust and streaks.
##   cleave  the weapon bites the floor: stone chips in a fan, dust rolling both ways, a jagged crack with an ember core, a white-hot streak
##           along the floor, a heavy shake and a hit-stop
##   slam    a foot stamps the floor: the same without the streak, a shorter crack, a lighter shake
##   gore    sparks and bone flakes thrown forward and up off the horns
##   scrape  (stream) sparks where the weapon's tip drags along the floor
##   run     (stream) dust kicked up behind the feet
##   sweep   (stream) dust raised along the floor under the point (the tail)
##   roar    a rumble (shake); the shockwave crosses the arena outside the rig (EnemyWave, hit "waveMs")

const K = preload("res://scenes/battle/EnemyFxKit.gd")

var rig: CutoutRig
var _cell: float = 4.0
var _ground_y: float = 600.0
var _spec: Dictionary = {}
var _last: Dictionary = {}
var _points: Dictionary = {}
var _weapon: Node2D
var _tip: Vector2
var _chips: CPUParticles2D
var _sparks: CPUParticles2D
var _dust: Array[CPUParticles2D] = []
var _flakes: CPUParticles2D
var _drag: CPUParticles2D
var _kick: CPUParticles2D
var _floor: CPUParticles2D
var _crack: Line2D
var _crack_core: Line2D
var _crack_t: float = 0.0
var _flash: Line2D
var _flash_t: float = 0.0


func setup(owner_rig: CutoutRig, weapon: Node2D, tip: Vector2) -> void:
	rig = owner_rig
	_weapon = weapon
	_tip = tip
	_cell = float(rig.meta.get("grid", 4))
	_ground_y = float((rig.meta.get("ground", [0, 600]) as Array)[1])
	_spec = rig.meta.get("bursts", {"impact": {"kind": "cleave", "at": "tip"}}) as Dictionary
	_points = rig.meta.get("fx_points", {}) as Dictionary
	var c: float = _cell
	var px: ImageTexture = K.pixel()
	_chips = K.emitter(self, px, 30, 0.9, Vector2(0, 1100), Vector2.UP, 60.0, 190.0, 430.0, c, c * 3.0, K.steps([K.SAND, K.BONE, K.EARTH, K.DARK]), true)
	_sparks = K.emitter(self, px, 20, 0.32, Vector2(0, 700), Vector2.UP, 75.0, 220.0, 420.0, c * 0.75, c, K.fade([K.HOT, K.EMBER]))
	for dir: float in [-1.0, 1.0]:
		var d: CPUParticles2D = K.emitter(self, px, 22, 1.2, Vector2(0, -30), Vector2(dir, -0.16), 12.0, 80.0, 240.0, c * 2.5, c * 4.5,
				K.fade([Color(K.SAND, 0.65), Color(K.EARTH, 0.35)]))
		d.damping_min = 110.0
		d.damping_max = 150.0
		d.scale_amount_curve = K.curve(0.6, 1.5)
		_dust.append(d)
	_flakes = K.emitter(self, px, 18, 0.45, Vector2(0, 900), Vector2(-1, -0.45), 32.0, 260.0, 520.0, c * 0.75, c * 1.5, K.fade([K.HOT, K.EMBER, Color(K.BLOOD, 0.0)]))
	_drag = K.stream(K.emitter(self, px, 26, 0.3, Vector2(0, 900), Vector2(1, -1.2), 30.0, 140.0, 300.0, c * 0.5, c, K.fade([K.HOT, K.EMBER])))
	_kick = K.stream(K.emitter(self, px, 30, 0.55, Vector2(0, 160), Vector2(1, -0.5), 25.0, 120.0, 260.0, c * 1.5, c * 3.0, K.fade([Color(K.SAND, 0.7), Color(K.EARTH, 0.0)])))
	_floor = K.stream(K.emitter(self, px, 34, 0.6, Vector2(0, 120), Vector2.UP, 70.0, 60.0, 180.0, c * 1.5, c * 3.0, K.fade([Color(K.SAND, 0.7), Color(K.EARTH, 0.0)])))
	_crack = K.line(self, c * 1.5, K.DARK, -1)
	_crack_core = K.line(self, c * 0.5, K.EMBER, -1)
	_flash = K.line(self, c * 1.5, Color.WHITE, 25)
	_flash.gradient = K.fade([Color(1.0, 0.6, 0.3, 0.0), Color(1.0, 0.95, 0.8), Color(1.0, 0.95, 0.8), Color(1.0, 0.6, 0.3, 0.0)])


func apply(p: Dictionary) -> void:
	for param: Variant in _spec.keys():
		var s: Dictionary = _spec[param] as Dictionary
		var v: float = float(p.get(param, 0.0))
		var on: bool = v >= 0.5
		var was: bool = float(_last.get(param, 0.0)) >= 0.5
		_last[param] = v
		var at: Vector2 = _point(str(s.get("at", "tip")))
		var rise: bool = on and not was
		match str(s.get("kind", "")):
			"cleave":
				if rise: _ground(at, 8, 5, true, 16.0, 0.09)
			"slam":
				if rise: _ground(at, 4, 4, false, 11.0, 0.06)
			"gore":
				if rise: _gore(at)
			"scrape":
				_run(_drag, on, Vector2(at.x, minf(at.y, _ground_y) - 2.0), Vector2(-_fwd(), -1.2))
			"run":
				_run(_kick, on, Vector2(at.x, _ground_y - 4.0), Vector2(-_fwd(), -0.5))
			"sweep":
				_run(_floor, on, Vector2(at.x, _ground_y - 4.0), Vector2.UP)
			"roar":   # the shockwave itself crosses the arena outside the rig (EnemyWave, hit "waveMs")
				if rise: K.shake(self, 7.0, 0.7)


func _process(delta: float) -> void:
	if _crack_t > 0.0:
		_crack_t = maxf(0.0, _crack_t - delta)
		_crack.modulate.a = minf(1.0, _crack_t / 0.5)
		_crack_core.modulate.a = minf(1.0, _crack_t / 0.9) * minf(1.0, _crack_t)
	if _flash_t > 0.0:
		_flash_t = maxf(0.0, _flash_t - delta)
		_flash.modulate.a = _flash_t / 0.22


## -1 while he faces the hero (left), +1 while a spin has turned his back on it.
func _fwd() -> float:
	return -1.0 if rig.scale.x >= 0.0 else 1.0


func _point(name: String) -> Vector2:
	if name == "tip":
		return _weapon.to_global(_tip) if _weapon != null else Vector2(0, _ground_y)
	var fp: Array = _points.get(name, []) as Array
	var j: Node2D = rig.joint(str(fp[0])) if fp.size() == 2 else null
	return j.to_global(K.v2(fp[1])) if j != null else Vector2(0, _ground_y)


func _run(e: CPUParticles2D, on: bool, at: Vector2, dir: Vector2) -> void:
	if on:
		e.global_position = at
		e.direction = dir.normalized()
	if e.emitting != on:
		e.emitting = on


## Chips, sparks, dust both ways and a crack along the floor (the long branch toward the target); the streak for a blade.
func _ground(at: Vector2, long_n: int, short_n: int, streak: bool, shake: float, stop: float) -> void:
	var p := Vector2(at.x, minf(at.y, _ground_y) - 2.0)
	for e: CPUParticles2D in [_chips, _sparks] + _dust:
		K.fire(e, p)
	_crack.clear_points()
	_crack_core.clear_points()
	var pts: Array[Vector2] = []
	for side: float in [_fwd(), -_fwd()]:
		var q: Vector2 = p + Vector2(0, 2)
		var branch: Array[Vector2] = [q]
		for i: int in range(long_n if side == _fwd() else short_n):
			q += Vector2(side * _cell * randf_range(2.5, 4.5), _cell * randf_range(-0.7, 1.0))
			branch.append(q)
		if pts.is_empty():
			branch.reverse()
			pts.append_array(branch)
		else:
			pts.append_array(branch.slice(1))
	for v: Vector2 in pts:
		_crack.add_point(v)
		_crack_core.add_point(v + Vector2(0, -_cell * 0.25))
	_crack_t = 1.6 if streak else 1.1
	if streak:
		var f: float = _fwd()
		_flash.points = PackedVector2Array([p + Vector2(f * 26.0 * _cell, 1.0), p + Vector2(f * 6.0 * _cell, 0.0), p + Vector2(-f * 4.0 * _cell, 0.0), p + Vector2(-f * 14.0 * _cell, 1.0)])
		_flash_t = 0.22
	K.shake(self, shake, 0.3, stop)


func _gore(at: Vector2) -> void:
	_flakes.direction = Vector2(_fwd(), -0.45).normalized()
	K.fire(_flakes, at)
	K.fire(_sparks, at)
	K.shake(self, 6.0, 0.15, 0.04)
