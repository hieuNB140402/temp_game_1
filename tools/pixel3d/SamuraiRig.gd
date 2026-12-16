class_name SamuraiRig
extends Node3D
## Blocky 3D Hellfire Samurai for the 3D -> pixel pipeline: a joint hierarchy (hips / chest / head), 2-bone IK limbs that
## stretch to reach, a heat-shaded katana and voxel flames. Faces +X; the camera-side (near) shoulder is +Z.
## `apply(pose)` poses everything; the renderer interpolates key poses and renders each frame at low resolution.

const TOON: Shader = preload("res://tools/pixel3d/pixel_toon.gdshader")
const BLADE_SHADER: Shader = preload("res://tools/pixel3d/blade_heat.gdshader")
const THIGH: float = 0.46
const SHIN: float = 0.46
const ARM_UP: float = 0.30
const ARM_LOW: float = 0.30
const BLADE_LEN: float = 1.05
const GUARD_X: float = 0.17
const FLAME_COLS: int = 20
const FLAME_MAX_H: int = 9
const CUBE: float = 0.052

var hips: Node3D
var chest: Node3D
var head: Node3D
var katana: Node3D
var blade_mat: ShaderMaterial

var _mats: Dictionary = {}
var _arms: Array[Dictionary] = []
var _legs: Array[Dictionary] = []
var _hand_main: MeshInstance3D
var _hand_wipe: MeshInstance3D
var _flames: Array[MeshInstance3D] = []
var _flame_mats: Array[ShaderMaterial] = []


func build() -> void:
	hips = Node3D.new()
	add_child(hips)
	_box(hips, Vector3(0.32, 0.22, 0.42), Vector3.ZERO, _m("coal", "#15131a", "#2a272d", "#4c484f"))
	_box(hips, Vector3(0.35, 0.05, 0.45), Vector3(0.0, 0.07, 0.0), _m("plate", "#201d23", "#3f3b42", "#6a656d"))
	for z: float in [-0.14, 0.0, 0.14]:
		_box(hips, Vector3(0.365, 0.035, 0.08), Vector3(0.0, 0.07, z), _m("lava", "#f46212", "#ff9a1e", "#ffb83a", true))
	_box(hips, Vector3(0.06, 0.32, 0.38), Vector3(0.19, -0.22, 0.0), _m("plate", "#201d23", "#3f3b42", "#6a656d"), Vector3(0.0, 0.0, -6.0))
	for z: float in [-0.24, 0.24]:
		_box(hips, Vector3(0.28, 0.30, 0.05), Vector3(0.0, -0.21, z), _m("plate", "#201d23", "#3f3b42", "#6a656d"))
	_box(hips, Vector3(0.06, 0.32, 0.40), Vector3(-0.19, -0.22, 0.0), _m("coal", "#15131a", "#2a272d", "#4c484f"), Vector3(0.0, 0.0, 6.0))
	chest = Node3D.new()
	chest.position = Vector3(0.0, 0.12, 0.0)
	hips.add_child(chest)
	_box(chest, Vector3(0.40, 0.54, 0.54), Vector3(0.0, 0.27, 0.0), _m("coal", "#15131a", "#2a272d", "#4c484f"))
	_box(chest, Vector3(0.06, 0.42, 0.46), Vector3(0.22, 0.28, 0.0), _m("plate", "#201d23", "#3f3b42", "#6a656d"))
	_box(chest, Vector3(0.04, 0.17, 0.17), Vector3(0.26, 0.32, 0.0), _m("core", "#ff9a1e", "#ffd042", "#fff096", true))
	for y: float in [0.10, 0.17]:
		_box(chest, Vector3(0.42, 0.05, 0.52), Vector3(0.0, y, 0.0), _m("plate", "#201d23", "#3f3b42", "#6a656d"))
	_box(chest, Vector3(0.02, 0.18, 0.02), Vector3(0.265, 0.44, 0.12), _m("lava", "#f46212", "#ff9a1e", "#ffb83a", true), Vector3(0.0, 0.0, 20.0))
	_box(chest, Vector3(0.02, 0.14, 0.02), Vector3(0.265, 0.20, -0.13), _m("lava", "#f46212", "#ff9a1e", "#ffb83a", true), Vector3(0.0, 0.0, -25.0))
	for z: float in [-0.37, 0.37]:
		_box(chest, Vector3(0.34, 0.09, 0.30), Vector3(0.0, 0.54, z), _m("plate", "#201d23", "#3f3b42", "#6a656d"), Vector3(0.0, 0.0, 0.0))
		_box(chest, Vector3(0.36, 0.09, 0.32), Vector3(0.0, 0.45, z), _m("coal", "#15131a", "#2a272d", "#4c484f"))
	_box(chest, Vector3(0.16, 0.10, 0.16), Vector3(0.0, 0.58, 0.0), _m("coal", "#15131a", "#2a272d", "#4c484f"))
	_build_head()
	_build_katana()
	for side: int in range(2):
		_arms.append({
			"up": _limb(Vector3(0.17, 1.0, 0.17), _m("coal", "#15131a", "#2a272d", "#4c484f")),
			"low": _limb(Vector3(0.16, 1.0, 0.16), _m("plate", "#201d23", "#3f3b42", "#6a656d")),
		})
		_legs.append({
			"up": _limb(Vector3(0.22, 1.0, 0.22), _m("coal", "#15131a", "#2a272d", "#4c484f")),
			"low": _limb(Vector3(0.18, 1.0, 0.18), _m("plate", "#201d23", "#3f3b42", "#6a656d")),
			"foot": _foot(),
		})
	var steel: ShaderMaterial = _m("steel", "#464c5c", "#788094", "#b4bccc")
	_hand_main = _box(self, Vector3(0.14, 0.14, 0.14), Vector3.ZERO, steel)
	_hand_wipe = _box(self, Vector3(0.17, 0.095, 0.14), Vector3.ZERO, steel)
	_build_flames()


func _build_head() -> void:
	head = Node3D.new()
	head.position = Vector3(0.0, 0.62, 0.0)
	chest.add_child(head)
	_box(head, Vector3(0.27, 0.28, 0.29), Vector3(0.0, 0.14, 0.0), _m("coal", "#15131a", "#2a272d", "#4c484f"))
	_box(head, Vector3(0.035, 0.18, 0.25), Vector3(0.15, 0.10, 0.0), _m("plate", "#201d23", "#3f3b42", "#6a656d"))
	for z: float in [-0.075, 0.075]:
		_box(head, Vector3(0.025, 0.045, 0.07), Vector3(0.175, 0.16, z), _m("eye", "#ff9a1e", "#ffd042", "#fff096", true))
	_box(head, Vector3(0.025, 0.06, 0.05), Vector3(0.17, 0.25, 0.0), _m("lava", "#f46212", "#ff9a1e", "#ffb83a", true))
	_box(head, Vector3(0.35, 0.14, 0.36), Vector3(-0.01, 0.32, 0.0), _m("plate", "#201d23", "#3f3b42", "#6a656d"))
	_box(head, Vector3(0.06, 0.12, 0.16), Vector3(0.17, 0.32, 0.0), _m("plate", "#201d23", "#3f3b42", "#6a656d"))
	_box(head, Vector3(0.06, 0.26, 0.44), Vector3(-0.19, 0.10, 0.0), _m("coal", "#15131a", "#2a272d", "#4c484f"), Vector3(0.0, 0.0, 14.0))
	for sgn: float in [-1.0, 1.0]:
		_box(head, Vector3(0.05, 0.42, 0.05), Vector3(0.0, 0.56, sgn * 0.16), _m("horn", "#201d23", "#3f3b42", "#6a656d"), Vector3(sgn * 26.0, 0.0, 10.0))


func _build_katana() -> void:
	katana = Node3D.new()
	add_child(katana)
	_box(katana, Vector3(0.30, 0.04, 0.04), Vector3(0.02, 0.0, 0.0), _m("wood", "#462c1e", "#704628", "#a06e3c"))
	_box(katana, Vector3(0.015, 0.10, 0.10), Vector3(GUARD_X - 0.01, 0.0, 0.0), _m("gold", "#7a5414", "#c88c1e", "#ffc83c"))
	_box(katana, Vector3(0.03, 0.05, 0.05), Vector3(-0.13, 0.0, 0.0), _m("gold", "#7a5414", "#c88c1e", "#ffc83c"))
	blade_mat = ShaderMaterial.new()
	blade_mat.shader = BLADE_SHADER
	blade_mat.set_shader_parameter("blade_len", BLADE_LEN)
	var bm := BoxMesh.new()
	bm.size = Vector3(BLADE_LEN, 0.10, 0.034)
	var blade := MeshInstance3D.new()
	blade.mesh = bm
	blade.material_override = blade_mat
	blade.position = Vector3(GUARD_X + BLADE_LEN * 0.5, 0.0, 0.0)
	katana.add_child(blade)


func _build_flames() -> void:
	var cols: Array[String] = ["#fff096", "#ffd042", "#ff9a1e", "#f46212", "#c8340e"]
	for c: String in cols:
		_flame_mats.append(_m("flame_" + c, c, c, c, true))
	for i: int in range(FLAME_COLS * FLAME_MAX_H):
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(CUBE, CUBE, CUBE)
		mi.mesh = bm
		mi.visible = false
		add_child(mi)
		_flames.append(mi)


func _limb(size: Vector3, mat: ShaderMaterial) -> Node3D:
	var n := Node3D.new()
	add_child(n)
	_box(n, size, Vector3(0.0, -0.5, 0.0), mat)
	return n


func _foot() -> Node3D:
	var n := Node3D.new()
	add_child(n)
	_box(n, Vector3(0.38, 0.15, 0.22), Vector3(0.09, -0.02, 0.0), _m("coal", "#15131a", "#2a272d", "#4c484f"))
	_box(n, Vector3(0.14, 0.06, 0.18), Vector3(0.22, -0.07, 0.0), _m("plate", "#201d23", "#3f3b42", "#6a656d"))
	return n


func _m(key: String, dark: String, mid: String, light: String, emissive: bool = false) -> ShaderMaterial:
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


func _box(parent: Node3D, size: Vector3, pos: Vector3, mat: Material, rot_deg: Vector3 = Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = mat
	mi.position = pos
	mi.rotation_degrees = rot_deg
	parent.add_child(mi)
	return mi


# ------------------------------------------------------------------ posing

## pose keys: hip_x, drop, lean, twist, head, blade, hand (Vector3), wipe_s, wipe_w, wipe_free (Vector3), wipe_lift (Vector3),
## foot_f (Vector3), foot_b (Vector3), front, level, flame, seed
func apply(p: Dictionary) -> void:
	hips.position = Vector3(float(p["hip_x"]), 1.0 - float(p["drop"]), 0.0)
	chest.rotation = Vector3(0.0, deg_to_rad(float(p["twist"])), -deg_to_rad(float(p["lean"])))
	head.rotation = Vector3(0.0, 0.0, -deg_to_rad(float(p["head"])))
	var hand: Vector3 = p["hand"]
	var th: float = deg_to_rad(float(p["blade"]))
	var d := Vector3(cos(th), sin(th), 0.0)
	var up := Vector3(-sin(th), cos(th), 0.0)
	katana.global_transform = Transform3D(Basis(d, up, Vector3(0.0, 0.0, 1.0)), hand)
	var on_blade: Vector3 = hand + d * (GUARD_X + float(p["wipe_s"]) * BLADE_LEN) + Vector3(0.0, 0.0, 0.11)
	var wipe: Vector3 = (p["wipe_free"] as Vector3).lerp(on_blade, float(p["wipe_w"])) + (p["wipe_lift"] as Vector3)
	_hand_main.global_position = hand
	_hand_wipe.global_transform = Transform3D(Basis(d, up, Vector3(0.0, 0.0, 1.0)), wipe)
	_pose_arm(0, chest.to_global(Vector3(0.0, 0.46, 0.34)), hand, Vector3(-0.3, -1.0, 0.7))
	_pose_arm(1, chest.to_global(Vector3(0.0, 0.46, -0.34)), wipe, Vector3(-0.4, -1.0, -0.5))
	_pose_leg(0, hips.to_global(Vector3(0.0, -0.06, 0.12)), p["foot_f"] as Vector3)
	_pose_leg(1, hips.to_global(Vector3(0.0, -0.06, -0.12)), p["foot_b"] as Vector3)
	blade_mat.set_shader_parameter("front", float(p["front"]))
	blade_mat.set_shader_parameter("level", float(p["level"]))
	_pose_flames(hand, d, float(p["front"]), float(p["level"]), float(p["flame"]), int(p["seed"]))


func _pose_arm(idx: int, shoulder: Vector3, target: Vector3, pole: Vector3) -> void:
	var ik: Dictionary = _ik(shoulder, target, ARM_UP, ARM_LOW, pole)
	var elbow: Vector3 = ik["joint"]
	_aim(_arms[idx]["up"] as Node3D, shoulder, elbow, Vector3(0.0, 0.0, 1.0))
	_aim(_arms[idx]["low"] as Node3D, elbow, target, Vector3(0.0, 0.0, 1.0))


func _pose_leg(idx: int, hip: Vector3, ankle_target: Vector3) -> void:
	var ik: Dictionary = _ik(hip, ankle_target, THIGH, SHIN, Vector3(1.0, 0.15, 0.0))
	var knee: Vector3 = ik["joint"]
	_aim(_legs[idx]["up"] as Node3D, hip, knee, Vector3(0.0, 0.0, 1.0))
	_aim(_legs[idx]["low"] as Node3D, knee, ankle_target, Vector3(0.0, 0.0, 1.0))
	(_legs[idx]["foot"] as Node3D).global_transform = Transform3D(Basis.IDENTITY, ankle_target)


## Two-bone IK. If the target is out of reach the limb stretches (like the 2D pilot arm) instead of snapping.
func _ik(root: Vector3, target: Vector3, l1: float, l2: float, pole: Vector3) -> Dictionary:
	var to_t: Vector3 = target - root
	var dist: float = maxf(to_t.length(), 0.001)
	var stretch: float = maxf(1.0, dist / ((l1 + l2) * 0.985))
	var a: float = l1 * stretch
	var b: float = l2 * stretch
	var dir: Vector3 = to_t / dist
	var x: float = (a * a - b * b + dist * dist) / (2.0 * dist)
	var h: float = sqrt(maxf(a * a - x * x, 0.0))
	var perp: Vector3 = (pole - dir * pole.dot(dir)).normalized()
	return {"joint": root + dir * x + perp * h, "a": a, "b": b}


## Orient a limb node so its local -Y runs from `from` to `to` (mesh is a unit-length box hanging along -Y, scaled by length).
func _aim(n: Node3D, from: Vector3, to: Vector3, side_hint: Vector3) -> void:
	var length: float = maxf(from.distance_to(to), 0.001)
	var y: Vector3 = (from - to) / length
	var x: Vector3 = (side_hint - y * side_hint.dot(y)).normalized()
	var z: Vector3 = x.cross(y)
	n.global_transform = Transform3D(Basis(x, y * length, z), from)


func _pose_flames(hand: Vector3, d: Vector3, front: float, level: float, flame: float, seed_val: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_val
	var idx: int = 0
	for col: int in range(FLAME_COLS):
		var s: float = (float(col) + 0.5) / float(FLAME_COLS)
		var heat: float = 0.0
		if s <= front:
			heat = level * (1.0 - 0.35 * (front - s) / maxf(front, 0.01))
		var tall: int = 0
		if heat >= 0.25:
			tall = int(maxf(2.0, (2.0 + rng.randf() * 4.0 + 2.5 * sin(float(seed_val) * 1.7 + float(col) * 0.9) * sin(float(seed_val) * 1.7 + float(col) * 0.9)) * heat * flame))
		tall = mini(tall, FLAME_MAX_H)
		for k: int in range(FLAME_MAX_H):
			var mi: MeshInstance3D = _flames[idx]
			idx += 1
			if k >= tall:
				mi.visible = false
				continue
			var frac: float = float(k) / float(maxi(1, tall - 1))
			mi.visible = true
			mi.material_override = _flame_mats[mini(4, int(frac * 4.0 + (1.0 - heat) * 1.2))]
			var base: Vector3 = hand + d * (GUARD_X + s * BLADE_LEN)
			mi.global_position = base + Vector3(0.015 * float(k) * sin(float(col) + float(seed_val)), 0.07 + float(k) * CUBE * 0.95, rng.randf_range(-0.012, 0.012))
