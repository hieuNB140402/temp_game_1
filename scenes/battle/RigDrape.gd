class_name RigDrape
extends RefCounted
## The long skirt of a hero's rig (Althea): rig.json "drape": {part: {"top", "rows", "sway", "lift", "speed", "phase", "side", "mid", "half"}} in art px of the part's own picture,
## and "drape_floor" the rows left under the lowest hem. Waves run down the cloth all the time; when she moves it is left behind on a spring and swings home; a clip's fx "drape"
## (0..1) lets a draught open it and "drape_x" (art px) blows it aside; as she sinks it gathers over the floor. No extra pictures (rig_drape.gdshader). RigZ.apply calls it.

const SHADER: Shader = preload("res://assets/shaders/rig_drape.gdshader")
const DRAG: float = 0.05         # s: how far behind her it hangs, for her speed
const PULL := Vector2(10.0, 7.0) # art px at most
const STIFF: float = 95.0
const DAMP: float = 7.5

var _mats: Array[ShaderMaterial] = []
var _hips: Node2D
var _rest: Vector2
var _was: Vector2 = Vector2.INF
var _pull: Vector2 = Vector2.ZERO
var _v: Vector2 = Vector2.ZERO
var _open: float = 0.0
var _frame: int = -1


static func apply(rig: CutoutRig, clip: Dictionary, t: float) -> void:
	var d: RigDrape = rig.get_meta("drape_on") as RigDrape if rig.has_meta("drape_on") else null
	if d == null:
		d = RigDrape.new(); d._setup(rig); rig.set_meta("drape_on", d)
	d._step(rig, clip, t)


func _setup(rig: CutoutRig) -> void:
	_hips = rig.joint("hips"); _rest = _hips.position
	var ash: Dictionary = rig.meta.get("ash", {}) as Dictionary
	for part: String in rig.meta["drape"] as Dictionary:
		var m := ShaderMaterial.new()
		m.shader = SHADER
		m.set_shader_parameter("cell", float(rig.meta.get("grid", 6)))
		var set_to: Dictionary = (rig.meta["drape"] as Dictionary)[part] as Dictionary
		for k: String in set_to: m.set_shader_parameter(k, float(set_to[k]))
		if not ash.is_empty():
			m.set_shader_parameter("ash_top", float(ash["top"])); m.set_shader_parameter("ash_bottom", float(ash["bottom"]))
			for i: int in range(3): m.set_shader_parameter("edge_%d" % i, Color(str((ash["edge"] as Array)[i])))
		rig.sprite(part).material = m
		rig.sprite(part).set_meta("drape", m)   # RigSwap: it turns to ash by itself
		_mats.append(m)


func _step(rig: CutoutRig, clip: Dictionary, t: float) -> void:
	if _frame == Engine.get_process_frames(): return
	_frame = Engine.get_process_frames()
	var g: float = float(rig.meta.get("grid", 6))
	var dt: float = clampf(rig.get_process_delta_time(), 0.001, 0.05)
	var fx: Dictionary = clip.get("fx", {}) as Dictionary
	var dur: float = float(clip.get("duration", 1.0))
	var open: float = RigPose.value(fx["drape"] as Array, t, dur, false) if fx.has("drape") else 0.0
	var aside: float = RigPose.value(fx["drape_x"] as Array, t, dur, false) if fx.has("drape_x") else 0.0
	var at: Vector2 = (rig.position + _hips.position) / g
	var rv: RigView = rig.get_viewport().get_parent() as RigView if rig.is_inside_tree() else null
	if rv != null and rv.view != null and absf(rv.view.global_scale.x) > 0.001: at += rv.view.global_position / (rv.view.global_scale * g)
	var vel: Vector2 = Vector2.ZERO if _was == Vector2.INF or at.distance_to(_was) > 60.0 else (at - _was) / dt   # a step through the shadows is not a wind
	_was = at
	var want: Vector2 = (-vel * DRAG).clamp(-PULL, PULL) + Vector2(aside, 0.0)
	_v += ((want - _pull) * STIFF - _v * DAMP) * dt
	_pull = (_pull + _v * dt).clamp(-PULL * 1.2, PULL * 1.2)
	_open = lerpf(_open, open, 1.0 - exp(-dt * 14.0))
	var sunk: float = (rig.position.y + _hips.position.y - _rest.y) / g - float(rig.meta.get("drape_floor", 0.0))
	for m: ShaderMaterial in _mats:
		m.set_shader_parameter("pull", _pull)
		m.set_shader_parameter("open", _open)
		m.set_shader_parameter("sunk", sunk)
		m.set_shader_parameter("gust", clampf(_v.length() * 0.012 + _open * 0.6, 0.0, 1.0))
