class_name DreadShroud
extends Node2D
## The living dark around Syzareth (rig.json "shroud"), under his rig's picture and behind it in the arena: a shadow that crawls on the floor and burns at its edge,
## the light of the room that runs into his chest (dread_shroud.gdshader), and the night that leaks from his wings (dread_drip.gdshader). The clip leads it with
## the fx params "dark" (1 = standing), "reach" (the shadow stretched to the hero) and "aloft" (in the air: no shadow) and "dawn" (his death). Missing: 1, 0, 0, 0.
## "depth" 0..1 takes his picture away into the void: smaller about the ring in his chest, darker, at 1 gone. "sink" (rig px): how deep he stands in the floor; what is under it is not drawn.
## "veil" 0..1: only what burns on him is seen (_veil).
## A clip may also throw effects into the arena, where no edge of his own picture cuts them: "arena": [{"t": s, "id": sheet, "at": point, "behind": true, "dy": pt,
## "shake": [amount, s], "stop": s, "dim": [alpha, in, hold, out]}] (EnemyRigLoops draws inside his picture).
##   "shroud": {form: {"rim" | "pool" | "air" | "drip": [colour on the hero's side, on the other]}}

const CELL: float = 4.96                  # the hero's pixel, in points
const SIZE: Vector2 = Vector2(200.0, 150.0)
const FEET: Vector2 = Vector2(100.0, 118.0)

var side: int = -1:                       # 0 / 1: only that half of him is here (RigHalves): both sides in its colours
	set(v):
		side = v
		_form = "?"
var ties: Array = []                      # [effect, the point it hangs on]: RigForm.throw

var _rv: RigView
var _air: ColorRect
var _drip: Sprite2D
var _t: float = 0.0
var _now: Dictionary = {"dark": 0.0, "reach": 0.0, "aloft": 0.0, "dawn": 0.0}
var _form: String = "?"
var _clip: String = ""
var _at: float = -1.0
var _deep: float = 0.0
var _dry: Vector2                         # where the picture is when he is not in the floor
var _full: Transform2D                    # the picture where it belongs


static func attach(rv: RigView) -> void:
	var s := DreadShroud.new()
	s.name = "DreadShroud"
	s._rv = rv
	rv.add_child(s)
	rv.move_child(s, rv.view.get_index())   # under his picture


func _ready() -> void:
	_air = ColorRect.new()
	_air.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_air.size = SIZE
	_air.position = -FEET
	var m := ShaderMaterial.new()
	m.shader = preload("res://assets/shaders/dread_shroud.gdshader")
	m.set_shader_parameter("cells", SIZE)
	m.set_shader_parameter("feet", FEET)
	_air.material = m
	add_child(_air)
	_drip = Sprite2D.new()
	_drip.texture = _rv.view.texture
	_drip.centered = false
	_drip.offset = _rv.view.offset
	_drip.scale = _rv.view.scale
	_drip.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var d := ShaderMaterial.new()
	d.shader = preload("res://assets/shaders/dread_drip.gdshader")
	var grid: float = float(_rv.rig.meta.get("grid", 2)) * 2.0   # two of his pixels: near the hero's
	d.set_shader_parameter("cells", float(_rv.rig.meta.get("size", 1000)) / grid)
	_drip.material = d
	_rv.add_child(_drip)
	_rv.move_child(_drip, _rv.view.get_index())
	_process(0.0)


func _param(key: String, rest: float) -> float:
	var a: Dictionary = (_rv.rig.meta.get("anims", {}) as Dictionary).get(_rv.rig.current, {}) as Dictionary
	var ks: Array = (a.get("fx", {}) as Dictionary).get(key, []) as Array
	return rest if ks.is_empty() else float(_rv.rig._sample(ks, _rv.rig.time, float(a.get("duration", 1.0)), bool(a.get("loop", false)), [])[0])


## The arena rows of the clip whose moment came since the last frame.
func _arena() -> void:
	var rig: CutoutRig = _rv.rig
	if rig.current != _clip or rig.time < _at: _at = -1.0
	_clip = rig.current
	var actor: Node = _rv.get_parent()
	while actor != null and not (actor is UnitActor): actor = actor.get_parent()
	if actor == null: return   # a portrait: no arena
	for v: Variant in ((rig.meta.get("anims", {}) as Dictionary).get(_clip, {}) as Dictionary).get("arena", []) as Array:
		var d: Dictionary = v as Dictionary
		if float(d["t"]) <= _at or float(d["t"]) > rig.time: continue
		if d.has("dim"): FxLayers._dim(actor.get_parent(), d["dim"] as Array)
		if d.has("shake"): EnemyFxKit.shake(self, float((d["shake"] as Array)[0]), float((d["shake"] as Array)[1]), float(d.get("stop", 0.0)))
		if not d.has("id"): continue
		var opts: Dictionary = {"px": float(d.get("px", CELL)), "z": 34}
		if bool(d.get("behind", false)): opts.merge({"behind": actor, "z": 0}, true)
		var away: Transform2D = _rv.view.transform
		if _deep > 0.0: _rv.view.transform = _full   # where he would stand, not where the void has him
		var at: Vector2 = _rv.point_world(str(d["at"]))
		_rv.view.transform = away
		FxFlip.play(actor.get_parent(), str(d["id"]), at + Vector2(0.0, float(d.get("dy", 0.0))), opts)
	_at = rig.time


func _depth() -> void:
	var d: float = clampf(_param("depth", 0.0), 0.0, 1.0)
	if d == 0.0 and _deep == 0.0: return
	var v: Sprite2D = _rv.view
	if _deep == 0.0: _full = v.transform
	_deep = d
	var k: float = 1.0 - 0.64 * d
	var core: Vector2 = _rv.rig.joint("torso").global_position + v.offset
	v.scale = _full.get_scale() * k
	v.position = _full.origin + core * _full.get_scale() * (1.0 - k)
	var lit: float = 1.0 - 0.94 * smoothstep(0.0, 0.8, d)
	v.modulate = Color(lit, lit, lit, 1.0 - smoothstep(0.86, 1.0, d))
	_drip.visible = d == 0.0


## "veil" 0..1: the light leaves him, only what burns on him stays (his eyes, the ring, the flames).
func _veil() -> void:
	var v: float = _param("veil", 0.0)
	var rig: CutoutRig = _rv.rig
	if v <= 0.0 and rig.modulate == Color.WHITE: return
	var k: float = 1.0 - 0.93 * v
	rig.modulate = Color(k, k, k)
	var burning: Array = (rig.meta.get("flicker", {}) as Dictionary).get("parts", []) as Array
	for p: Variant in burning:
		var spr: Sprite2D = rig.sprite(str(p))
		spr.self_modulate = Color(1.0 / k, 1.0 / k, 1.0 / k, spr.self_modulate.a)
	if rig.efx != null and rig.efx._eyes != null: rig.efx._eyes.self_modulate = Color(1.0 / k, 1.0 / k, 1.0 / k)
	if v <= 0.0: rig.modulate = Color.WHITE


func _sink() -> void:
	var v: Sprite2D = _rv.view
	var d: float = _param("sink", 0.0)
	if d <= 0.0 and not v.region_enabled: return
	if not v.region_enabled: _dry = v.position
	v.region_enabled = d > 0.0
	v.position = _dry + Vector2(0.0, d * v.scale.y)
	var ground: float = _rv.rig.joint("ground").global_position.y + 4.0
	if d > 0.0: v.region_rect = Rect2(0.0, 0.0, float(v.texture.get_width()), maxf(1.0, ground - d))
	_drip.visible = d <= 0.0


func _process(delta: float) -> void:
	_t += delta
	_arena()
	_depth()
	_veil()
	_sink()
	ties = ties.filter(func(t: Array) -> bool: return is_instance_valid(t[0]))
	if _deep == 0.0:
		for t: Array in ties:
			if not str(t[1]).is_empty(): (t[0] as Node2D).global_position = _rv.point_world(str(t[1]))
	var follow: float = 1.0 - exp(-delta * 9.0)
	for k: String in _now: _now[k] = lerpf(float(_now[k]), _param(k, 1.0 if k == "dark" else 0.0), follow)
	var g: Vector2 = _rv.global_transform.get_scale()
	if g.x == 0.0 or g.y == 0.0: return
	scale = Vector2(CELL / absf(g.x), CELL / absf(g.y))   # its cells stay the arena's, whatever the unit's scale
	var spec: Dictionary = _rv.rig.meta["shroud"] as Dictionary
	var m: ShaderMaterial = _air.material as ShaderMaterial
	var at: Vector2 = to_local(_rv.view.to_global(_rv.rig.joint("torso").global_position + _rv.view.offset)) + FEET
	m.set_shader_parameter("heart", Vector2(at.x, at.y))
	m.set_shader_parameter("t", _t)
	m.set_shader_parameter("dark", _now["dark"])
	m.set_shader_parameter("reach", _now["reach"])
	m.set_shader_parameter("dawn", _now["dawn"])
	m.set_shader_parameter("ground", 1.0 - float(_now["aloft"]))
	var d: ShaderMaterial = _drip.material as ShaderMaterial
	d.set_shader_parameter("t", _t)
	d.set_shader_parameter("dark", minf(1.25, float(_now["dark"])))
	var f: String = RigForm.worn(_rv.rig)
	if f == _form: return
	_form = f
	var tones: Dictionary = spec[f if not f.is_empty() else "total"] as Dictionary
	for k: String in ["rim", "pool", "air"]:
		for i: int in 2: m.set_shader_parameter(k + ["_l", "_r"][i], Color(str((tones[k] as Array)[i if side < 0 else side])))
	for i: int in 2: d.set_shader_parameter(["drip_l", "drip_r"][i], Color(str((tones["drip"] as Array)[i if side < 0 else side])))
