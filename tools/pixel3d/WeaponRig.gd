class_name WeaponRig
extends Node3D
## 3D katana + FX layer for the 2D/3D hybrid: a gently curved blade (heat shader), voxel flames following it, spark cubes and an
## optional swept-arc trail. It is rendered by an orthographic side camera whose pixels map 1:1 onto the 2D sprite canvas
## (see render_weapon.gd): one world unit = PPU logical pixels = PPU * 4 canvas pixels.

const BLADE_SHADER: Shader = preload("res://tools/pixel3d/blade_heat.gdshader")
const TOON: Shader = preload("res://tools/pixel3d/pixel_toon.gdshader")
const BLADE_LEN: float = 1.05
const GUARD_X: float = 0.17
const SEGMENTS: int = 6
const CURVE_DEG: float = 1.1
const FLAME_COLS: int = 22
const FLAME_MAX_H: int = 10
const CUBE: float = 0.052
const SPARKS: int = 22
const TRAIL: int = 46
const AURA: int = 30
const DRIP: int = 20
const RING: int = 64
const RAMPS: Dictionary = {
	"fire": ["#7a2412", "#c8340e", "#f46212", "#ff9a1e", "#ffd042", "#fff096"],
	"blood": ["#4a0c1c", "#8a1428", "#c01c34", "#e8404f", "#ff8f93", "#ffd9d9"],
}

var katana: Node3D
var _segs: Array[Node3D] = []
var _seg_meshes: Array[BoxMesh] = []
var _seg_mats: Array[ShaderMaterial] = []
var _flames: Array[MeshInstance3D] = []
var _flame_mats: Array[ShaderMaterial] = []
var _ramp_sets: Dictionary = {}
var _aura: Array[MeshInstance3D] = []
var _drip: Array[MeshInstance3D] = []
var _ring: Array[MeshInstance3D] = []
var _sparks: Array[MeshInstance3D] = []
var _trail: Array[MeshInstance3D] = []
var _mats: Dictionary = {}
var _length: float = BLADE_LEN


func build() -> void:
	katana = Node3D.new()
	add_child(katana)
	_box(katana, Vector3(0.30, 0.045, 0.045), Vector3(0.02, 0.0, 0.0), _toon("wood", "#462c1e", "#704628", "#a06e3c"))
	_box(katana, Vector3(0.018, 0.115, 0.115), Vector3(GUARD_X - 0.01, 0.0, 0.0), _toon("gold", "#7a5414", "#c88c1e", "#ffc83c"))
	_box(katana, Vector3(0.035, 0.06, 0.06), Vector3(-0.14, 0.0, 0.0), _toon("gold", "#7a5414", "#c88c1e", "#ffc83c"))
	var parent: Node3D = katana
	for i: int in range(SEGMENTS):
		var seg := Node3D.new()
		seg.position = Vector3(GUARD_X if i == 0 else 0.0, 0.0, 0.0)
		if i > 0:
			seg.rotation_degrees = Vector3(0.0, 0.0, CURVE_DEG)
		parent.add_child(seg)
		var mat := ShaderMaterial.new()
		mat.shader = BLADE_SHADER
		mat.set_shader_parameter("seg_start", float(i) / float(SEGMENTS))
		mat.set_shader_parameter("seg_span", 1.0 / float(SEGMENTS))
		var bm := BoxMesh.new()
		var mi := MeshInstance3D.new()
		mi.mesh = bm
		mi.material_override = mat
		mi.rotation_degrees = Vector3(18.0, 0.0, 0.0)   # tilt around the blade axis so the top edge catches the light
		seg.add_child(mi)
		_segs.append(seg)
		_seg_meshes.append(bm)
		_seg_mats.append(mat)
		parent = seg
	for ramp: String in RAMPS.keys():
		var hexes: Array = RAMPS[ramp]
		var mats: Array[ShaderMaterial] = []
		for k: int in [5, 4, 3, 2, 1]:
			mats.append(_toon("flame_%s_%d" % [ramp, k], str(hexes[k]), str(hexes[k]), str(hexes[k]), true))
		_ramp_sets[ramp] = mats
	_flame_mats = _ramp_sets["fire"]
	for i: int in range(FLAME_COLS * FLAME_MAX_H):
		_flames.append(_cube(CUBE))
	for i: int in range(SPARKS):
		_sparks.append(_cube(0.034))
	for i: int in range(TRAIL):
		_trail.append(_cube(0.06))
	for i: int in range(AURA):
		_aura.append(_cube(0.045))
	for i: int in range(DRIP):
		_drip.append(_cube(0.04))
	for i: int in range(RING):
		_ring.append(_cube(0.05))


func _cube(sz: float) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(sz, sz, sz)
	mi.mesh = bm
	mi.visible = false
	add_child(mi)
	return mi


func _toon(key: String, dark: String, mid: String, light: String, emissive: bool = false) -> ShaderMaterial:
	if _mats.has(key):
		return _mats[key] as ShaderMaterial
	var m := ShaderMaterial.new()
	m.shader = TOON
	m.set_shader_parameter("c_dark", Color(dark))
	m.set_shader_parameter("c_mid", Color(mid))
	m.set_shader_parameter("c_light", Color(light))
	m.set_shader_parameter("emissive", emissive)
	_mats[key] = m
	return m


func _box(parent: Node3D, size: Vector3, pos: Vector3, mat: Material) -> void:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = mat
	mi.position = pos
	parent.add_child(mi)


## f: hilt (Vector3 world), angle (deg, screen plane), scale (blade length multiplier), front, level, flame, seed, sparks (0..1),
## trail_from / trail_to (deg) or trail_on = false.
func apply(f: Dictionary) -> void:
	var angle: float = float(f["angle"])
	katana.position = f["hilt"] as Vector3
	katana.rotation_degrees = Vector3(0.0, 0.0, angle)
	_length = BLADE_LEN * float(f["scale"])
	var seg_len: float = _length / float(SEGMENTS)
	for i: int in range(SEGMENTS):
		var taper: float = lerpf(0.115, 0.06, float(i) / float(SEGMENTS - 1))
		_seg_meshes[i].size = Vector3(seg_len, taper, 0.036)
		(_segs[i].get_child(0) as MeshInstance3D).position = Vector3(seg_len * 0.5, 0.0, 0.0)
		if i > 0:
			_segs[i].position = Vector3(seg_len, 0.0, 0.0)
		_seg_mats[i].set_shader_parameter("blade_len", seg_len)
		_seg_mats[i].set_shader_parameter("front", float(f["front"]))
		_seg_mats[i].set_shader_parameter("level", float(f["level"]))
	var ramp: String = str(f.get("ramp", "fire"))
	_flame_mats = _ramp_sets[ramp]
	var hexes: Array = RAMPS[ramp]
	for i: int in range(SEGMENTS):
		for k: int in range(6):
			_seg_mats[i].set_shader_parameter("f%d" % k, Color(str(hexes[k])))
	var seed_val: int = int(f["seed"])
	_pose_aura(f, seed_val)
	_pose_drip(f, seed_val)
	_pose_ring(f, seed_val)
	_pose_flames(float(f["front"]), float(f["level"]), float(f["flame"]), seed_val)
	_pose_sparks(float(f["front"]), float(f["level"]), float(f["sparks"]), seed_val)
	_pose_trail(f)


## World position of a point `s` (0..1) along the curved blade.
func blade_point(s: float) -> Vector3:
	var seg_len: float = _length / float(SEGMENTS)
	var idx: int = clampi(int(s * float(SEGMENTS)), 0, SEGMENTS - 1)
	var frac: float = s * float(SEGMENTS) - float(idx)
	return _segs[idx].to_global(Vector3(frac * seg_len, 0.0, 0.0))


func _pose_flames(front: float, level: float, flame: float, seed_val: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_val
	var idx: int = 0
	for col: int in range(FLAME_COLS):
		var s: float = (float(col) + 0.5) / float(FLAME_COLS)
		var heat: float = 0.0
		if s <= front:
			heat = level * (1.0 - 0.35 * (front - s) / maxf(front, 0.01))
		var tall: int = 0
		if heat >= 0.25 and flame > 0.0:
			var wob: float = sin(float(seed_val) * 1.7 + float(col) * 0.9)
			tall = mini(FLAME_MAX_H, int(maxf(2.0, (1.5 + rng.randf() * 3.5 + 2.0 * wob * wob) * heat * flame * 0.7)))
		var base: Vector3 = blade_point(s)
		for k: int in range(FLAME_MAX_H):
			var mi: MeshInstance3D = _flames[idx]
			idx += 1
			if k >= tall:
				mi.visible = false
				continue
			var frac: float = float(k) / float(maxi(1, tall - 1))
			mi.visible = true
			mi.material_override = _flame_mats[mini(4, int(frac * 4.0 + (1.0 - heat) * 1.2))]
			mi.global_position = base + Vector3(0.015 * float(k) * sin(float(col) + float(seed_val)), 0.07 + float(k) * CUBE * 0.95, rng.randf_range(0.02, 0.05))


func _pose_sparks(front: float, level: float, amount: float, seed_val: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_val + 77
	var n: int = int(float(SPARKS) * clampf(amount, 0.0, 1.0))
	for i: int in range(SPARKS):
		var mi: MeshInstance3D = _sparks[i]
		if i >= n or front <= 0.05 or level < 0.3:
			mi.visible = false
			continue
		var base: Vector3 = blade_point(rng.randf() * front)
		mi.visible = true
		mi.material_override = _flame_mats[rng.randi_range(0, 2)]
		mi.global_position = base + Vector3(rng.randf_range(-0.07, 0.09), rng.randf_range(0.14, 0.46), 0.06)


## Blood dripping down from `drip_from` (world): stretched cubes at random heights of the fall.
func _pose_drip(f: Dictionary, seed_val: int) -> void:
	var amount: float = clampf(float(f.get("drip", 0.0)), 0.0, 1.0)
	var src: Vector3 = f.get("drip_from", Vector3.ZERO) as Vector3
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_val + 919
	var n: int = int(float(DRIP) * amount)
	for i: int in range(DRIP):
		var mi: MeshInstance3D = _drip[i]
		if i >= n:
			mi.visible = false
			continue
		var t: float = rng.randf()
		mi.visible = true
		mi.material_override = _flame_mats[2 + (i % 2)]
		mi.global_position = src + Vector3(rng.randf_range(-0.06, 0.06), -t * 0.95, 0.05)
		mi.scale = Vector3(0.9, lerpf(2.2, 1.0, t), 0.9)


## Ground seal: two concentric dotted ellipses that reveal progressively and slowly turn (centre / radii in world units).
func _pose_ring(f: Dictionary, seed_val: int) -> void:
	var amount: float = clampf(float(f.get("ring", 0.0)), 0.0, 1.0)
	var c: Vector3 = f.get("ring_center", Vector3.ZERO) as Vector3
	var rx: float = float(f.get("ring_rx", 0.8))
	var ry: float = float(f.get("ring_ry", 0.2))
	var spin: float = float(seed_val % 97) * 0.06
	for i: int in range(RING):
		var mi: MeshInstance3D = _ring[i]
		var inner: bool = i % 2 == 1
		var k: float = float(i / 2) / float(RING / 2)
		if k > amount or amount <= 0.0:
			mi.visible = false
			continue
		var a: float = k * TAU * (-1.0 if inner else 1.0) + spin
		var s: float = 0.74 if inner else 1.0
		mi.visible = true
		mi.material_override = _flame_mats[2 if inner else 3]
		mi.global_position = c + Vector3(cos(a) * rx * s, sin(a) * ry * s, 0.0)
		mi.scale = Vector3.ONE * (0.8 if inner else 1.1)


## Rage aura: cubes drifting up around a body (centre/radii in world units), colours from the current ramp.
func _pose_aura(f: Dictionary, seed_val: int) -> void:
	var amount: float = clampf(float(f.get("aura", 0.0)), 0.0, 1.0)
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_val + 313
	var c: Vector3 = f.get("aura_center", Vector3.ZERO) as Vector3
	var rx: float = float(f.get("aura_rx", 0.4))
	var ry: float = float(f.get("aura_ry", 0.6))
	var n: int = int(float(AURA) * amount)
	for i: int in range(AURA):
		var mi: MeshInstance3D = _aura[i]
		if i >= n:
			mi.visible = false
			continue
		var a: float = rng.randf() * TAU
		var rise: float = rng.randf()
		mi.visible = true
		mi.material_override = _flame_mats[clampi(1 + int(rise * 3.5), 0, 4)]
		mi.global_position = c + Vector3(cos(a) * rx * (0.55 + 0.45 * rng.randf()), (rise - 0.35) * ry * 1.7, -0.05)
		mi.scale = Vector3.ONE * lerpf(1.3, 0.5, rise)


func _pose_trail(f: Dictionary) -> void:
	var on: bool = bool(f.get("trail_on", false))
	var hilt: Vector3 = f["hilt"] as Vector3
	var a0: float = float(f.get("trail_from", 0.0))
	var a1: float = float(f.get("trail_to", 0.0))
	var radius: float = GUARD_X + _length * 0.82
	for i: int in range(TRAIL):
		var mi: MeshInstance3D = _trail[i]
		var t: float = float(i) / float(TRAIL - 1)
		if not on or (i % 3 == 2 and t < 0.5):
			mi.visible = false
			continue
		var a: float = deg_to_rad(lerpf(a0, a1, t))
		var r: float = radius + (0.06 if i % 2 == 0 else -0.05)
		mi.visible = true
		mi.material_override = _flame_mats[clampi(4 - int(t * 4.5), 0, 4)]
		mi.global_position = hilt + Vector3(cos(a) * r, sin(a) * r, 0.0)
		mi.scale = Vector3.ONE * lerpf(0.5, 1.2, t)
