class_name WardRig
extends Node3D
## Ring of voxel flame columns around the hero plus orbiting embers, for the Burning Ward clip. It is rendered in two passes
## (front / back half of the ring) so the back half can sit behind the 2D body and the front half in front of it
## (see render_weapon.gd and skill_ward_hybrid/build_ward.py). Same camera and pixel mapping as WeaponRig.

const TOON: Shader = preload("res://tools/pixel3d/pixel_toon.gdshader")
const COLS: int = 56
const MAX_H: int = 14
const EMBERS: int = 18
const FIRE: Array = ["#7a2412", "#c8340e", "#f46212", "#ff9a1e", "#ffd042", "#fff096"]

var _mats: Array[ShaderMaterial] = []   # lightest first
var _flames: Array[MeshInstance3D] = []   # COLS * MAX_H, column-major
var _embers: Array[MeshInstance3D] = []


func build() -> void:
	for k: int in [5, 4, 3, 2, 1]:
		var m := ShaderMaterial.new()
		m.shader = TOON
		for key: String in ["c_dark", "c_mid", "c_light"]:
			m.set_shader_parameter(key, Color(str(FIRE[k])))
		m.set_shader_parameter("emissive", true)
		_mats.append(m)
	for i: int in range(COLS * MAX_H):
		_flames.append(_cube())
	for i: int in range(EMBERS):
		_embers.append(_cube())


func _cube() -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3.ONE
	mi.mesh = bm
	mi.visible = false
	add_child(mi)
	return mi


## f: ward (0..1 growth), ward_center (world, ring centre on the ground), ward_rx / ward_ry / ward_h (world), ward_spin (rad),
## ward_seed, ward_front (height factor of the near half, default 0.45), ward_pass ("front" | "back"); orbit (0..1), orbit_center, orbit_rx, orbit_ry for the chest-height ember ellipse.
func apply(f: Dictionary) -> void:
	var amount: float = clampf(float(f.get("ward", 0.0)), 0.0, 1.0)
	var c: Vector3 = f.get("ward_center", Vector3.ZERO) as Vector3
	var rx: float = float(f.get("ward_rx", 0.8))
	var ry: float = float(f.get("ward_ry", 0.2))
	var h: float = float(f.get("ward_h", 0.9))
	var spin: float = float(f.get("ward_spin", 0.0))
	var want_front: bool = str(f.get("ward_pass", "front")) == "front"
	var rng := RandomNumberGenerator.new()
	rng.seed = int(f.get("ward_seed", 1))
	var front_k: float = float(f.get("ward_front", 0.45))
	var step: float = h / float(MAX_H)
	for i: int in range(COLS):
		var a: float = spin + float(i) / float(COLS) * TAU
		var tongue: float = 0.55 + 0.45 * absf(sin(a * 4.5 + spin * 2.0 + rng.randf() * 0.6))   # always drawn: both passes stay in step
		var near: bool = sin(a) < 0.0
		var n: int = roundi(float(MAX_H) * amount * tongue * (front_k if near else 1.0))
		var show_col: bool = near == want_front
		for j: int in range(MAX_H):
			var mi: MeshInstance3D = _flames[i * MAX_H + j]
			if not show_col or j >= n:
				mi.visible = false
				continue
			var t: float = float(j) / float(maxi(n - 1, 1))
			var lean: float = cos(a) * rx * 0.12 * t   # tongues lean inwards: a cage that closes towards the top
			mi.visible = true
			mi.material_override = _mats[clampi(int(t * 4.99), 0, 4)]
			mi.position = c + Vector3(cos(a) * rx - lean + sin(spin * 3.0 + float(j) * 0.9 + float(i)) * 0.012, sin(a) * ry + float(j) * step, 0.0)
			mi.scale = Vector3.ONE * lerpf(0.10, 0.035, pow(t, 0.8))
	var orbit: float = clampf(float(f.get("orbit", 0.0)), 0.0, 1.0)
	var oc: Vector3 = f.get("orbit_center", Vector3.ZERO) as Vector3
	for e: int in range(EMBERS):
		var mi: MeshInstance3D = _embers[e]
		var k: float = float(e) / float(EMBERS)
		var a: float = -spin * 1.6 + k * TAU
		if orbit <= 0.0 or k >= orbit or (sin(a) < 0.0) != want_front:
			mi.visible = false
			continue
		mi.visible = true
		mi.material_override = _mats[e % 2]
		mi.position = oc + Vector3(cos(a) * float(f.get("orbit_rx", 0.6)), sin(a) * float(f.get("orbit_ry", 0.15)) + sin(a * 3.0) * 0.012, 0.0)
		mi.scale = Vector3.ONE * (0.046 if e % 3 else 0.062)
