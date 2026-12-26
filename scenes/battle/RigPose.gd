class_name RigPose
extends RefCounted
## Where the joints of a CutoutRig are at a time of a clip. This runs every frame for every fighter, so a clip is laid out once (its tracks by joint number, its keys as packed
## numbers), each track remembers the key it was at, and a joint that did not move is not touched.

const NIL: float = 0.00001
const N: int = 5   # numbers a joint: dx, dy, rot (degrees), sx, sy


class Clip:
	var joints: PackedInt32Array = []            # track -> joint number
	var keys: Array[PackedFloat64Array] = []     # track -> its keys (RigPack), empty for a wave alone
	var waves: Array[PackedFloat64Array] = []    # track -> [dx, dy, rot, sx, sy, harm, phase], or empty
	var gone: PackedByteArray = []               # joint -> 1: a "hidden" part this clip does not name


var _nodes: Array[Node2D] = []
var _rest: PackedVector2Array = []
var _number: Dictionary = {}                     # part -> joint number
var _hidden: Array = []
var _clips: Dictionary = {}                      # clip data -> Clip
var _clip: Clip = null
var _name: String = ""
var _t: float = 0.0
var _at: PackedInt32Array = []                   # track -> the key it was at
var _still: PackedFloat64Array = []              # the pose of a rig no track moves
var _cur: PackedFloat64Array = []                # last pose worked out
var _from: PackedFloat64Array = []               # the pose when the clip started
var _fresh: bool = false                         # it still has to be brought within half a turn of the clip (_unwind)
var _shown: PackedFloat64Array = []              # what the nodes were last given
var _faded: PackedByteArray = []                 # and which were hidden then


func _init(joints: Dictionary, rest: Dictionary, hidden: Array) -> void:
	for part: String in joints:
		_number[part] = _nodes.size()
		_nodes.append(joints[part] as Node2D)
		_rest.append(rest[part] as Vector2)
		_still.append_array(PackedFloat64Array([0.0, 0.0, 0.0, 1.0, 1.0]))
	_hidden = hidden


## The clip about to play blends from the pose the rig is in; false when there is none yet.
func start() -> bool:
	_from = _cur.duplicate()
	_fresh = true
	return not _from.is_empty()


func _lay_out(name: String, a: Dictionary) -> void:
	_clip = _clips.get(name) as Clip
	if _clip == null:
		_clip = Clip.new()
		_clip.gone.resize(_nodes.size())
		for part: Variant in _hidden:
			if _number.has(str(part)): _clip.gone[int(_number[str(part)])] = 1
		for tr: Variant in a.get("tracks", []) as Array:
			var track: Dictionary = tr as Dictionary
			var part: String = str(track.get("part", ""))
			if not _number.has(part): continue
			_clip.joints.append(int(_number[part]))
			_clip.gone[int(_number[part])] = 0
			_clip.keys.append(track["keys"] as PackedFloat64Array if track.has("keys") else PackedFloat64Array())
			var wave: PackedFloat64Array = []
			if track.has("wave"):
				for k: String in ["dx", "dy", "rot", "sx", "sy", "harm", "phase"]: wave.append(float((track["wave"] as Dictionary).get(k, 1.0 if k == "harm" else 0.0)))
			_clip.waves.append(wave)
		_clips[name] = _clip
	_at.resize(_clip.joints.size())
	_at.fill(0)


## Puts the joints where clip `name` (`a`) has them at t; w < 1 is still that far on the way from the pose start() kept.
func put(name: String, a: Dictionary, t: float, dur: float, looped: bool, w: float) -> void:
	if name != _name or _clip == null:
		_name = name
		_lay_out(name, a)
	if t < _t: _at.fill(0)   # back in time: a loop starts again
	_t = t
	var p: PackedFloat64Array = _still.duplicate()
	for i: int in range(_clip.joints.size()):
		var b: int = _clip.joints[i] * N
		var k: PackedFloat64Array = _clip.keys[i]
		if not k.is_empty():
			var last: int = k.size() - RigPack.STRIDE
			var k0: int = _at[i]
			while k0 < last and t >= k[k0 + RigPack.STRIDE]: k0 += RigPack.STRIDE
			_at[i] = k0
			var k1: int = k0 + RigPack.STRIDE
			var t1: float = 0.0
			if k0 >= last:
				k1 = 0 if looped else k0
				t1 = k[0] + dur
			else: t1 = k[k1]
			if k1 == k0 and not looped:
				for c: int in range(N): p[b + c] = k[k0 + 1 + c]
			else:
				var u: float = curve(clampf((t - k[k0]) / maxf(0.0001, t1 - k[k0]), 0.0, 1.0), int(k[k1 + 6]))
				for c: int in range(1, N + 1): p[b + c - 1] = k[k0 + c] + (k[k1 + c] - k[k0 + c]) * u
		var v: PackedFloat64Array = _clip.waves[i]
		if not v.is_empty():
			var s: float = sin(TAU * (t / dur * v[5] + v[6]))
			for c: int in range(N): p[b + c] += v[c] * s
	if w < 1.0 and _from.size() == p.size():
		if _fresh: _unwind(p)
		for c: int in range(p.size()): p[c] = lerpf(_from[c], p[c], w)
	_cur = p
	_give(p)


## A joint at -360 degrees looks as it does at 0, but blended by the numbers it would spin once round on its way there: whole turns are taken out before the blend, so
## that every joint goes the short way. A joint within half a turn of the clip is left as it is.
func _unwind(to: PackedFloat64Array) -> void:
	_fresh = false
	for r: int in range(2, to.size(), N):
		var d: float = to[r] - _from[r]
		if absf(d) > 180.0: _from[r] += 360.0 * roundf(d / 360.0)


func _give(p: PackedFloat64Array) -> void:
	var all: bool = _shown.size() != p.size()
	var gone: PackedByteArray = _clip.gone
	for j: int in range(_nodes.size()):
		var b: int = j * N
		if not all and p[b] == _shown[b] and p[b + 1] == _shown[b + 1] and p[b + 2] == _shown[b + 2] and p[b + 3] == _shown[b + 3] and p[b + 4] == _shown[b + 4] and gone[j] == _faded[j]: continue
		var size := Vector2(p[b + 3], p[b + 4]) if gone[j] == 0 else Vector2.ZERO
		if is_zero_approx(size.x): size.x = NIL   # as Node2D.scale does: a joint of size 0 has no inverse, and effects ask for it
		if is_zero_approx(size.y): size.y = NIL
		_nodes[j].transform = Transform2D(deg_to_rad(p[b + 2]), size, 0.0, _rest[j] + Vector2(p[b], p[b + 1]))
	_shown = p
	_faded = gone


static func curve(u: float, kind: int) -> float:
	match kind:
		1: return u
		2: return u * u * u
		3: return 1.0 - pow(1.0 - u, 3.0)
		4:
			var c1: float = 1.70158
			var c3: float = c1 + 1.0
			return 1.0 + c3 * pow(u - 1.0, 3.0) + c1 * pow(u - 1.0, 2.0)
	return u * u * (3.0 - 2.0 * u)


## One value of a clip's own keys ([[t, value, ease], ...], as rig.json has its "fx") at t.
static func value(keys: Array, t: float, dur: float, looped: bool) -> float:
	var last: int = keys.size() - 1
	var i: int = 0
	while i < last and t >= float((keys[i + 1] as Array)[0]): i += 1
	var k0: Array = keys[i] as Array
	var v0: float = _num(k0, 1)
	if i == last and not looped: return v0
	var k1: Array = (keys[0] if i == last else keys[i + 1]) as Array
	var t1: float = float(k1[0]) + (dur if i == last else 0.0)
	var kind: int = 0
	for v: Variant in k1:
		if v is String: kind = maxi(0, RigPack.EASES.find(v as String))
	var u: float = curve(clampf((t - float(k0[0])) / maxf(0.0001, t1 - float(k0[0])), 0.0, 1.0), kind)
	return v0 + (_num(k1, 1) - v0) * u


static func _num(k: Array, i: int) -> float:
	return float(k[i]) if k.size() > i and not k[i] is String else 0.0
