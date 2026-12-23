class_name CutoutRig
extends Node2D
## Runtime cut-out rig (parts and keyframes come from assets/sprites/units/<hero>/rig/rig.json, built by art_src/<hero>/rig/build_rig.py).
## Joints are Node2Ds placed at the part pivots, each with a Sprite2D child; animations are keyframe tracks evaluated every frame, so motion is
## as smooth as the display rate and no frames are baked. Draw it inside a SubViewport (see RigView) with nearest filtering.
##
## Track forms in an animation's "tracks" list (the part "" is the whole rig):
##   {"part": "torso", "keys": [[t, dx, dy, rot_deg, sx, sy, ease], ...]}   absolute offset from rest; missing fields default to 0,0,0,1,1
##   {"part": "head", "wave": {"dy": 1.0, "rot": 0.8, "sy": 0.01, "phase": 0.1, "harm": 1}}   added on top: amp * sin(TAU * (t/duration * harm + phase))
## ease (of the segment that ends at that key): "s" smooth (default), "l" linear, "i" ease-in, "o" ease-out, "b" ease-out with overshoot.
## An animation may also carry "ramp" ("fire" | "blood") and "fx": {param: [[t, value, ease], ...]} for the katana / flame FX (see RigFx).
## play() blends from the pose the rig is in, so switching animations never pops.

signal animation_finished(anim_name: String)

var current: String = ""
var time: float = 0.0
var playing: bool = false
var meta: Dictionary = {}
var fx: RigFx = null
var efx: EnemyRigFx = null   # enemy rigs (meta "weapon"): trail, impact, eyes, smoke, dissolve
var hold: String = ""   # a held clip (an enemy attack) plays through: telegraph / strike / idle requests wait for it to end (see play_held)
var speed: float = 1.0
var _queued: String = ""
var _look: String = ""    # buff look kept while a self-buff lasts (see BuffLook)
var _z_rest: Dictionary = {}   # part -> draw order from rig.json (a clip may override some, see _apply_z)
var _carry: String = ""   # look carried from a skill clip into the telegraph / strike that follow it
var _anims: Dictionary = {}
var _joints: Dictionary = {}
var _sprites: Dictionary = {}
var _rest: Dictionary = {}
var _cur: Dictionary = {}    # part -> last applied [dx, dy, rot, sx, sy]
var _from: Dictionary = {}   # pose captured when the current animation started
var _blend_dur: float = 0.0
var _blend_t: float = 0.0


func load_rig(json_path: String) -> bool:
	meta = RigFile.read(json_path)
	if meta.is_empty():
		return false
	_anims = meta.get("anims", {}) as Dictionary
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR if str(meta.get("filter", "nearest")) == "linear" else CanvasItem.TEXTURE_FILTER_NEAREST
	var parts: Array = meta.get("parts", [])
	var pivots: Dictionary = {}
	for p: Variant in parts:
		pivots[str((p as Dictionary)["name"])] = _v2((p as Dictionary)["pivot"])
	_joints[""] = self
	_rest[""] = Vector2.ZERO
	for _pass: int in range(4):   # parents may be listed after their children: create joints until all exist
		for p: Variant in parts:
			var d: Dictionary = p as Dictionary
			var pname: String = str(d["name"])
			var parent: String = str(d.get("parent", ""))
			if _joints.has(pname) or not _joints.has(parent):
				continue
			var joint := Node2D.new()
			var rest: Vector2 = pivots[pname] - (pivots[parent] as Vector2 if parent != "" else Vector2.ZERO)
			joint.position = rest
			(_joints[parent] as Node2D).add_child(joint)
			var spr := Sprite2D.new()
			spr.texture = load(json_path.get_base_dir() + "/" + str(d["texture"])) as Texture2D
			spr.centered = false
			spr.offset = _v2(d["origin"]) - pivots[pname]
			spr.z_as_relative = false
			spr.z_index = int(d.get("z", 0))
			joint.add_child(spr)
			_joints[pname] = joint
			_sprites[pname] = spr
			_z_rest[pname] = spr.z_index
			_rest[pname] = rest
	if _joints.size() != parts.size() + 1:
		return false
	if meta.has("blade") and _joints.has("blade"):
		fx = RigFx.new()
		add_child(fx)
		fx.setup(self)
	elif meta.has("weapon"):
		efx = EnemyRigFx.new()
		add_child(efx)
		efx.setup(self)
	return true


func joint(part: String) -> Node2D:
	return _joints.get(part) as Node2D


func sprite(part: String) -> Sprite2D:
	return _sprites.get(part) as Sprite2D


func has_anim(anim_name: String) -> bool:
	return _anims.has(anim_name)


func is_steady() -> bool:   # the clip playing says "steady": a parry does not throw him back (ClashFx)
	return bool((_anims.get(current, {}) as Dictionary).get("steady", false))


func duration(anim_name: String) -> float:
	return float((_anims.get(anim_name, {}) as Dictionary).get("duration", 0.0))


func set_look(look: String) -> void:
	_look = look


## Where a point of the blade (0 = hilt, 1 = tip) is, in rig space.
func blade_point(frac: float) -> Vector2:
	var bj: Node2D = joint("blade")
	return bj.to_global(fx._tip * frac) if (bj != null and fx != null) else Vector2.ZERO


func play(anim_name: String, blend: float = 0.1) -> void:
	if hold != "" and current == hold and playing and anim_name in ["telegraph", "strike", "idle"]:
		return   # the held clip has its own windup and strike; it goes to idle by itself
	hold = ""
	speed = 1.0
	_queued = ""
	blend = float((_anims.get(anim_name, {}) as Dictionary).get("blend", blend))   # a clip may ask for a hard cut (a parry must snap, not fade in)
	var prev: Dictionary = _anims.get(current, {}) as Dictionary
	if prev.has("carry"):
		_carry = str(prev["carry"])
	elif anim_name == "idle":
		_carry = ""
	_from = _cur.duplicate(true)
	_blend_dur = blend if not _from.is_empty() else 0.0
	_blend_t = 0.0
	current = anim_name
	time = 0.0
	playing = true
	_apply_z(anim_name)
	evaluate(0.0)


## An attack clip that runs through the telegraph and the strike at `spd` (Frenzy), then returns to idle.
func play_held(anim_name: String, spd: float = 1.0) -> void:
	play(anim_name)
	hold = anim_name
	speed = spd
	_queued = "idle"


func has_fx(anim_name: String, param: String) -> bool:
	return ((_anims.get(anim_name, {}) as Dictionary).get("fx", {}) as Dictionary).has(param)


## Jump to a time without advancing (previews, tests).
func seek(anim_name: String, t: float) -> void:
	current = anim_name
	time = t
	playing = false
	_blend_dur = 0.0
	_apply_z(anim_name)
	evaluate(t)


## A clip may carry "z": {part: order} to draw a part above or below its usual place while it plays (the free hand over the blade); every other clip restores the rig.json order.
func _apply_z(anim_name: String) -> void:
	var over: Dictionary = (_anims.get(anim_name, {}) as Dictionary).get("z", {}) as Dictionary
	for part: String in _z_rest:
		(_sprites[part] as Sprite2D).z_index = int(over.get(part, _z_rest[part]))


func _process(delta: float) -> void:
	if not playing or not _anims.has(current):
		return
	var a: Dictionary = _anims[current] as Dictionary
	var dur: float = float(a.get("duration", 1.0))
	time += delta * speed
	_blend_t += delta * speed
	if time >= dur and not bool(a.get("loop", false)):
		time = dur
		playing = false
		evaluate(time)
		animation_finished.emit(current)
		if _queued != "" and hold == current:
			var q: String = _queued
			_queued = ""
			hold = ""
			play(q, 0.25)
		elif a.has("next"):   # a one-shot that hands over to its own follow-up (a stagger to its stunned loop, a recovery to idle)
			play(str(a["next"]), 0.15)
		return
	evaluate(fposmod(time, dur) if bool(a.get("loop", false)) else time)


func evaluate(t: float) -> void:
	var a: Dictionary = _anims.get(current, {}) as Dictionary
	var dur: float = maxf(0.001, float(a.get("duration", 1.0)))
	var looped: bool = bool(a.get("loop", false))
	var xf: Dictionary = {}   # part -> [dx, dy, rot_deg, sx, sy]
	for tr: Variant in a.get("tracks", []):
		var track: Dictionary = tr as Dictionary
		var part: String = str(track.get("part", ""))
		var v: Array = xf.get(part, [0.0, 0.0, 0.0, 1.0, 1.0]) as Array
		if track.has("keys"):
			v = _sample(track["keys"] as Array, t, dur, looped, v)
		if track.has("wave"):
			var w: Dictionary = track["wave"] as Dictionary
			var s: float = sin(TAU * (t / dur * float(w.get("harm", 1.0)) + float(w.get("phase", 0.0))))
			v[0] = float(v[0]) + float(w.get("dx", 0.0)) * s
			v[1] = float(v[1]) + float(w.get("dy", 0.0)) * s
			v[2] = float(v[2]) + float(w.get("rot", 0.0)) * s
			v[3] = float(v[3]) + float(w.get("sx", 0.0)) * s
			v[4] = float(v[4]) + float(w.get("sy", 0.0)) * s
		xf[part] = v
	var w: float = 1.0
	if _blend_dur > 0.0 and _blend_t < _blend_dur:
		var u: float = _blend_t / _blend_dur
		w = u * u * (3.0 - 2.0 * u)
	for part: Variant in _joints.keys():
		var j: Node2D = _joints[part] as Node2D
		var v: Array = xf.get(part, [0.0, 0.0, 0.0, 1.0, 1.0]) as Array
		if w < 1.0 and _from.has(part):
			var f: Array = _from[part] as Array
			var m: Array = []
			for c: int in range(5):
				m.append(lerpf(float(f[c]), float(v[c]), w))
			v = m
		_cur[part] = v
		j.position = (_rest[part] as Vector2) + Vector2(float(v[0]), float(v[1]))
		j.rotation = deg_to_rad(float(v[2]))
		j.scale = Vector2(float(v[3]), float(v[4]))
	RigZ.apply(self, a, t)   # timed draw order ("zt") and default-hidden parts (rig.json "hidden")
	if efx != null:
		var ep: Dictionary = {}
		var et: Dictionary = a.get("fx", {}) as Dictionary
		for k: Variant in et.keys():
			ep[k] = float(_sample(et[k] as Array, t, dur, looped, [])[0])
		efx.apply(ep)
	if fx != null:
		var tracks: Dictionary = a.get("fx", {}) as Dictionary
		var look: String = _carry if _carry != "" else _look
		var lk: Dictionary = RigFx.LOOKS.get(look, {}) as Dictionary
		var params: Dictionary = (lk.get("p", {}) as Dictionary).duplicate()   # the buff / carried look first, the clip's own fx on top
		for k: Variant in tracks.keys():
			params[k] = float(_sample(tracks[k] as Array, t, dur, looped, [])[0])
		var ramp: String = str(a.get("ramp", "fire")) if (tracks.has("heat") or lk.is_empty()) else str(lk["ramp"])   # a clip without `heat` keeps the katana's look
		fx.apply(params, ramp, not params.is_empty())


func _sample(keys: Array, t: float, dur: float, looped: bool, base: Array) -> Array:
	var n: int = keys.size()
	var i: int = 0
	while i < n - 1 and t >= float((keys[i + 1] as Array)[0]):
		i += 1
	var k0: Array = _fill(keys[i] as Array)
	var k1: Array
	var t1: float
	if i >= n - 1:
		if not looped:
			return k0.slice(1, 6)
		k1 = _fill(keys[0] as Array)
		t1 = float(k1[0]) + dur
	else:
		k1 = _fill(keys[i + 1] as Array)
		t1 = float(k1[0])
	var t0: float = float(k0[0])
	var u: float = clampf((t - t0) / maxf(0.0001, t1 - t0), 0.0, 1.0)
	u = _ease(u, str(k1[6]))
	var out: Array = []
	for c: int in range(1, 6):
		out.append(lerpf(float(k0[c]), float(k1[c]), u))
	return out


func _fill(k: Array) -> Array:
	var out: Array = [0.0, 0.0, 0.0, 0.0, 1.0, 1.0, "s"]
	var slot: int = 0
	for v: Variant in k:   # numbers fill t, dx, dy, rot, sx, sy in order; a string anywhere is the ease
		if typeof(v) == TYPE_STRING:
			out[6] = v
		elif slot < 6:
			out[slot] = float(v)
			slot += 1
	return out


func _ease(u: float, kind: String) -> float:
	match kind:
		"l": return u
		"i": return u * u * u
		"o": return 1.0 - pow(1.0 - u, 3.0)
		"b":
			var c1: float = 1.70158
			var c3: float = c1 + 1.0
			return 1.0 + c3 * pow(u - 1.0, 3.0) + c1 * pow(u - 1.0, 2.0)
	return u * u * (3.0 - 2.0 * u)


func _v2(a: Variant) -> Vector2:
	var arr: Array = a as Array
	return Vector2(float(arr[0]), float(arr[1]))
