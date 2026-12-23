class_name EnemyRigGlow
extends Node2D
## A passive shown on the rig itself (rig.json meta "glow": {"parts": [...], "tips": [fx_points]}): Malvok's Spined Carapace. While `on` the
## parts burn ember-hot in a slow pulse and thin embers stream up off their tips; glance() is a leap skill glancing off them (sparks spray
## from every tip). Lives in the rig's SubViewport (a child of EnemyRigFx), so it keeps the pixel look and follows every clip. No rings.

const K = preload("res://scenes/battle/EnemyFxKit.gd")
const HOT_TINT: Color = Color(2.2, 1.05, 0.5)   # >1 brightens the bone and the red of the spines towards a forge glow

var on: bool = false:
	set(v):
		on = v
		_refresh()
var lit: bool = false:   # a clip lights them for a while (its fx "spines": the howl), braced or not
	set(v):
		if v == lit: return
		lit = v
		_refresh()
var _sprites: Array[Sprite2D] = []
var _tips: Array[Array] = []   # [joint, offset in joint space]
var _streams: Array[CPUParticles2D] = []
var _sparks: Array[CPUParticles2D] = []
var _t: float = 0.0


func setup(rig: CutoutRig) -> void:
	var g: Dictionary = rig.meta.get("glow", {}) as Dictionary
	var pts: Dictionary = rig.meta.get("fx_points", {}) as Dictionary
	var cell: float = float(rig.meta.get("grid", 4))
	var px: ImageTexture = K.pixel()
	for n: Variant in g.get("parts", []):
		var s: Sprite2D = rig.sprite(str(n))
		if s != null: _sprites.append(s)
	for n: Variant in g.get("tips", []):
		var p: Array = pts.get(str(n), []) as Array
		var j: Node2D = rig.joint(str(p[0])) if p.size() == 2 else null
		if j == null: continue
		_tips.append([j, K.v2(p[1])])
		var e: CPUParticles2D = K.stream(K.emitter(self, px, 7, 0.75, Vector2(0, -40), Vector2(0.35, -1.0), 22.0, 25.0, 55.0, cell, cell,
				K.steps([K.HOT, K.EMBER, K.EMBER, Color(K.BLOOD, 0.0)])))
		K.place(e, 26)
		_streams.append(e)
		var sp: CPUParticles2D = K.emitter(self, px, 14, 0.45, Vector2(0, 320), Vector2(0.45, -1.0), 70.0, 140.0, 300.0, cell, cell * 1.5,
				K.fade([Color.WHITE, K.HOT, K.EMBER, Color(K.EMBER, 0.0)]))
		K.place(sp, 27)
		_sparks.append(sp)


func _tip(i: int) -> Vector2:
	return (_tips[i][0] as Node2D).to_global(_tips[i][1] as Vector2)


func _process(delta: float) -> void:
	for i: int in range(_tips.size()):
		_streams[i].global_position = _tip(i)
	if not (on or lit): return
	_t += delta
	var c: Color = Color.WHITE.lerp(HOT_TINT, 0.6 + 0.4 * sin(_t * 5.5))
	for s: Sprite2D in _sprites:
		s.modulate = Color(c.r, c.g, c.b, s.modulate.a)


func _refresh() -> void:
	for e: CPUParticles2D in _streams:
		e.emitting = on or lit
	if on or lit: return
	for s: Sprite2D in _sprites:
		s.modulate = Color(1, 1, 1, s.modulate.a)


## A leap skill landed on the braced spines: sparks spray off every tip and the glow flares white for a beat.
func glance() -> void:
	for i: int in range(_tips.size()):
		K.fire(_sparks[i], _tip(i))
	_t = PI * 0.5 / 5.5   # the pulse at its peak
