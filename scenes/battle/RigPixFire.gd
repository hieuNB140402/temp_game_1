class_name RigPixFire
extends Node2D
## Pixel fire for a rig drawn on an art-pixel grid (rig.json "grid": rig px per art px): flame tongues lick up off the katana and embers drift away,
## every particle a whole art pixel snapped to the grid and coloured from the clip's ramp (hot at the root, dark at the tip). On these rigs it stands in
## for RigFx's soft particle flames, so the fire has the same pixels as the samurai. A drawn-away blade (scaled to 0) leaks its fire at the scabbard mouth.

const MAX: int = 220
var flame: float = 0.0                 # the fx "flame" value (0 .. ~2)
var embers: float = 0.0                # the fx "sparks" value
var cols: Array[Color] = []            # the ramp, dark -> white-hot (6)
var _g: float = 6.0
var _blade: Node2D
var _tip: Vector2
var _p: Array[PackedFloat32Array] = []   # x, y, vx, vy, age, life, kind (0 tongue, 1 ember), seed
var _acc: Vector2 = Vector2.ZERO
var _rng := RandomNumberGenerator.new()
var _t: float = 0.0


func setup(blade: Node2D, tip: Vector2, grid: float) -> void:
	_blade = blade
	_tip = tip
	_g = grid
	z_as_relative = false
	z_index = 18
	_rng.seed = 1234


func _process(delta: float) -> void:
	_t += delta
	var burning: bool = not _p.is_empty()
	_acc += Vector2(flame * 110.0, embers * 30.0) * delta
	while _acc.x >= 1.0:
		_acc.x -= 1.0
		_spawn(0)
	while _acc.y >= 1.0:
		_acc.y -= 1.0
		_spawn(1)
	var i: int = 0
	while i < _p.size():
		var q: PackedFloat32Array = _p[i]
		q[4] += delta
		if q[4] >= q[5]:
			_p.remove_at(i)
			continue
		q[0] += q[2] * delta
		q[1] += q[3] * delta
		if q[6] > 0.5:   # embers wander as they rise
			q[2] += sin(_t * 9.0 + q[7]) * _g * 30.0 * delta
		_p[i] = q
		i += 1
	if burning or not _p.is_empty() or flame > 0.0:   # burning: once more after the last one dies, or it would stay on the screen
		queue_redraw()


func _spawn(kind: int) -> void:
	if _p.size() >= MAX or not is_instance_valid(_blade):
		return
	var at: Vector2 = to_local(_blade.to_global(_tip * _rng.randf_range(0.22, 1.0)))
	var g: float = _g
	if kind == 0:
		_p.append(PackedFloat32Array([at.x, at.y, _rng.randf_range(-2.5, 2.5) * g, -_rng.randf_range(9.0, 20.0) * g, 0.0, _rng.randf_range(0.16, 0.32), 0.0, _rng.randf() * 6.0]))
	else:
		_p.append(PackedFloat32Array([at.x, at.y, _rng.randf_range(-4.0, 4.0) * g, -_rng.randf_range(6.0, 14.0) * g, 0.0, _rng.randf_range(0.5, 0.95), 1.0, _rng.randf() * 6.0]))


func _draw() -> void:
	if cols.size() < 6:
		return
	var g: float = _g
	for q: PackedFloat32Array in _p:
		var u: float = q[4] / q[5]
		var cell := Vector2(floorf(q[0] / g) * g, floorf(q[1] / g) * g)
		if q[6] < 0.5:   # a tongue: 1-3 px tall, white-hot root fading to dark red as it rises and dies
			var h: int = 3 if u < 0.35 else (2 if u < 0.7 else 1)
			for k: int in range(h):
				var c: int = clampi(5 - int(u * 4.0) - k, 0, 5)
				draw_rect(Rect2(cell + Vector2(0.0, -g * float(k)), Vector2(g, g)), cols[c])
		else:            # an ember: one pixel, blinks out at the end
			if u > 0.7 and int(_t * 16.0 + q[7]) % 2 == 0:
				continue
			draw_rect(Rect2(cell, Vector2(g, g)), cols[clampi(5 - int(u * 4.0), 1, 5)])
