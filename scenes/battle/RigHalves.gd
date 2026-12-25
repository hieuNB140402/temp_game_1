class_name RigHalves
extends Node
## Syzareth torn in two (his attack Two Halves). A clip with "halves" is played by two rigs: his own keeps the half on the hero's side, a second one, made with the battle and asleep
## until then, plays <clip>_s with the other half. Both are led by the clip, on its clock, so a hit-stop holds both:
##   "halves": {"gold": [[t, x]...], "silver": [[t, x]...], "cut": [[t, 0..1]...], "under": [from, to]}
##   x: pt from the hero's place (REACH = where he himself stands); cut 1 = apart; under: while the silver half passes behind the hero
## Any other clip (he staggers, the fight ends) puts him together again: what was away flies back to him in JOIN s.

const REACH: float = 561.6
const JOIN: float = 0.14
const GOLD: Array[String] = ["thigh_l", "shin_l", "foot_l", "wing_l_arm", "wing_l_mid", "wing_l_tip", "arm_l", "arm_l_in", "forearm_l", "hand_l", "flame_arm_l", "horn_l"]
const MIDDLE: Array[String] = ["pelvis", "belly", "torso", "head", "jaw", "core", "corona"]
const TONES: Array = [["ffc454", "fff2c0", "1a0c06"], ["8f9ce0", "eef2ff", "0a0a1c"]]   # the burning thread, its bright core, the night inside

var actor: UnitActor
var _rv: RigView
var _other: RigView
var _mats: Array = [[], []]
var _apart: bool = false
var _seam: bool = false
var _off: Vector2 = Vector2.ZERO          # of his own rig, pt
var _rest: Dictionary = {}                # node -> its place when he is whole
var _bleed: Array = [null, null]


## For an enemy whose rig has such clips; called as the fight is set up.
static func attach(unit: UnitActor) -> void:
	var rv: RigView = unit.rig_view()
	if rv == null: return
	for a: Variant in (rv.rig.meta.get("anims", {}) as Dictionary).values():
		if not (a as Dictionary).has("halves"): continue
		var h := RigHalves.new()
		h.actor = unit
		h._rv = rv
		rv.add_child(h)
		return


func _ready() -> void:
	process_priority = 5   # after the rig and the shroud have moved
	_make.call_deferred()   # the arena is still being set up


func _make() -> void:
	_other = RigView.attach(actor.get_parent(), "res://assets/sprites/units/%s/rig/rig.json" % actor.unit_id)
	if _other == null: return
	RigForm.wear(_other.rig, "twin")
	_other.rig.playing = false
	_other.visible = false
	_shroud(_other).side = 1
	for i: int in 2:
		for part: String in MIDDLE: (_mats[i] as Array).append(_material(i, part))


func _exit_tree() -> void:
	if is_instance_valid(_other): _other.queue_free()


func _shroud(rv: RigView) -> DreadShroud: return rv.get_node_or_null("DreadShroud") as DreadShroud


func _material(i: int, part: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://assets/shaders/rig_half.gdshader")
	var o: Variant = null
	for p: Variant in _other.rig.meta.get("parts", []) as Array:
		if str((p as Dictionary)["name"]) == part: o = (p as Dictionary)["origin"]
	o = (((_other.rig.meta["forms"] as Dictionary)["twin"] as Dictionary).get("origins", {}) as Dictionary).get(part, o)
	var tex: Texture2D = _other.rig.sprite(part).texture
	var strip: Dictionary = _other.rig.meta.get("flicker", {}) as Dictionary
	var n: float = float(strip.get("frames", 1)) if part in (strip.get("parts", []) as Array) else 1.0
	m.set_shader_parameter("corner", Vector2(float((o as Array)[0]), float((o as Array)[1])))
	m.set_shader_parameter("sheet", tex.get_size())
	m.set_shader_parameter("frame_w", tex.get_size().x / n)
	m.set_shader_parameter("side", float(i))
	for k: int in 3: m.set_shader_parameter(["rim", "glow", "night"][k], Color(str((TONES[i] as Array)[k])))
	return m


## Which parts of a rig show: side 0 or 1, or -1 for all of him; the middle parts wear the tear.
func _wear(rv: RigView, side: int, seam: bool) -> void:
	for v: Variant in rv.rig.meta.get("parts", []) as Array:
		var part: String = str((v as Dictionary)["name"])
		var spr: Sprite2D = rv.rig.sprite(part)
		var k: int = MIDDLE.find(part)
		if k >= 0:
			spr.material = (_mats[maxi(side, 0)] as Array)[k] if seam else null
			spr.use_parent_material = not seam   # the rig's own dissolve otherwise
		else: spr.self_modulate.a = 1.0 if side < 0 or (part in GOLD) == (side == 0) else 0.0


func _hero_x() -> float:
	for n: Node in actor.get_parent().get_children():
		if n is UnitActor and n != actor: return (n as UnitActor).global_position.x + (n as UnitActor)._home_pos.x - (n as UnitActor).position.x
	return actor.global_position.x - REACH


## The picture of his own rig, its shadow and what leaks from it, moved by `off` pt.
func _shift(off: Vector2) -> void:
	_off = off
	var s: Vector2 = _rv.global_transform.get_scale()
	for n: Node in _rv.get_children():
		if not n is Node2D: continue
		if not _rest.has(n): _rest[n] = (n as Node2D).position
		(n as Node2D).position = (_rest[n] as Vector2) + off / s


func _cut(d: float) -> void:
	for l: Array in _mats:
		for m: ShaderMaterial in l: m.set_shader_parameter("cut", d)


func _split(on: bool) -> void:
	_apart = on
	_wear(_rv, 0 if on else -1, on)
	_wear(_other, 1, true)
	_other.visible = on
	if on: _other.view.material = _rv.view.material
	elif _rv.view.material == null: _rv.view.material = _other.view.material
	_shroud(_rv).side = 0 if on else -1
	for i: int in 2:
		if is_instance_valid(_bleed[i]): (_bleed[i] as Node).queue_free()
		_bleed[i] = null
	if not on: return
	for i: int in 2:   # the night that streams out of the open side
		_bleed[i] = FxFlip.play(actor.get_parent(), "res://assets/sprites/vfx/enemy_syzareth/" + ["bleed_g", "bleed_s"][i], Vector2.ZERO, {"px": 4.96, "loop": true, "life": 30.0, "behind": [actor, _other][i], "z": 0})


func _process(delta: float) -> void:
	if _other == null: return
	var rig: CutoutRig = _rv.rig
	var a: Dictionary = (rig.meta.get("anims", {}) as Dictionary).get(rig.current, {}) as Dictionary
	if not a.has("halves"):
		if _apart: _split(false)
		if _seam:
			_seam = false
			_wear(_rv, -1, false)
		if _off != Vector2.ZERO: _shift(_off.move_toward(Vector2.ZERO, delta / JOIN * maxf(_off.length(), 120.0)))
		return
	var h: Dictionary = a["halves"] as Dictionary
	var t: float = rig.time
	var at: Callable = func(key: String) -> float: return float(rig._sample(h[key] as Array, t, 1.0, false, [])[0])
	var cut: float = at.call("cut")
	if cut > 0.0 and cut < 1.0 and not _seam and not _apart:
		_seam = true
		_wear(_rv, -1, true)
	_cut(1.0 if _apart and cut >= 1.0 else cut)
	if (cut >= 1.0) != _apart:
		_split(cut >= 1.0)
		if not _apart: _seam = false
	var hero: float = _hero_x()
	var gold: float = at.call("gold")
	_shift(Vector2(gold - REACH + clampf((REACH - gold) / 200.0, 0.0, 1.0) * (hero + REACH - actor.global_position.x), 0.0))   # near the hero his place counts, not his own
	if not _apart: return
	_other.global_transform = _rv.global_transform
	_other.global_position = Vector2(hero + float(at.call("silver")), _rv.global_position.y)
	_other.rig.seek(rig.current + "_s", t)
	var under: Array = h.get("under", [0.0, -1.0]) as Array
	var low: bool = t >= float(under[0]) and t < float(under[1])
	var arena: Node = actor.get_parent()
	if low and _other.get_index() > _first_unit(): arena.move_child(_other, _first_unit())
	elif not low and _other.get_index() < actor.get_index(): arena.move_child(_other, actor.get_index())
	var mine: Material = (_rv.view.material if _rv.view.material != null else _other.view.material)
	var who: String = str(h.get("strikes", "both"))   # only the half that strikes wears the rim of the warning
	_rv.view.material = null if who == "silver" else mine
	_other.view.material = null if who == "gold" else mine
	for i: int in 2:
		var b: Node2D = _bleed[i] as Node2D
		if not is_instance_valid(b): continue
		b.global_position = ([_rv, _other][i] as RigView).point_world("chest")
		b.rotation = ([_rv, _other][i] as RigView).rig.joint("torso").global_rotation


func _first_unit() -> int:
	var i: int = actor.get_index()
	for n: Node in actor.get_parent().get_children():
		if n is UnitActor: i = mini(i, n.get_index())
	return i
