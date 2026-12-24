class_name ExpCardFx
extends Control
## The light of the ExpCard, one draw call (TriBatch) added over the card. The filling bar sheds a few embers. When it is full its fire flows along an arc into
## the portrait, which warms up slowly, glows with a fire's flicker and cools down while embers rise from it and sway. Nothing pops: every light
## grows and dies. It stops drawing when all of it is gone.

const HOT := Color("ffe9a8")
const GOLD := Color("ffb63f")
const RED := Color("d8481c")
const PX: float = 5.0              # one pixel of an ember
const FLOW_SECS: float = 0.5       # from the bar to the portrait
const GLOW_SECS: float = 1.7       # warming up and cooling down
const RISE_SECS: float = 1.0       # embers leave the portrait for this long

var head := Vector2.ZERO
var _feeding: bool = false
var _embers: Array[Dictionary] = []   # rising: {"p", "v", "t", "life", "s", "w" (its own sway)}
var _motes: Array[Dictionary] = []    # flowing: {"a", "b", "c", "t", "life", "s"}
var _face := Rect2()
var _age: float = 99.0             # since the fire left the bar
var _clock: float = 0.0
var _owed: float = 0.0
var _owed_rise: float = 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	material = add
	set_process(false)


func feed(on: bool) -> void:
	_feeding = on
	set_process(true)


## The bar is full: its fire goes to the portrait (`face`, in the card).
func flow(face: Rect2) -> void:
	_face = face
	_age = 0.0
	for i: int in range(26):
		var from: Vector2 = head + Vector2(randf_range(-150.0, 4.0), randf_range(-14.0, 14.0))
		var to: Vector2 = face.get_center() + Vector2(randf_range(-0.3, 0.3) * face.size.x, randf_range(-0.2, 0.4) * face.size.y)
		var arc := Vector2(lerpf(from.x, to.x, randf_range(0.35, 0.65)), minf(from.y, to.y) - randf_range(20.0, 130.0))
		_motes.append({"a": from, "b": arc, "c": to, "t": -randf_range(0.0, 0.22), "life": FLOW_SECS * randf_range(0.8, 1.15), "s": randi_range(1, 2)})
	set_process(true)


func _ember(p: Vector2, v: Vector2, life: float, s: int) -> void: _embers.append({"p": p, "v": v, "t": 0.0, "life": life, "s": s, "w": randf() * TAU})


## How strong the portrait's light is: nothing until the fire arrives, a slow swell, a long cooling.
func _glow() -> float:
	var t: float = _age - FLOW_SECS * 0.6
	if t <= 0.0 or t >= GLOW_SECS: return 0.0
	var up: float = smoothstep(0.0, 0.4, t)
	var down: float = 1.0 - smoothstep(0.55, GLOW_SECS, t)
	return up * down * (0.88 + 0.08 * sin(_clock * 13.0) + 0.04 * sin(_clock * 29.0))


func _process(delta: float) -> void:
	_age += delta
	_clock += delta
	if _feeding:
		_owed += delta * 16.0
		while _owed >= 1.0:
			_owed -= 1.0
			_ember(head + Vector2(randf_range(-8.0, 2.0), randf_range(-12.0, 8.0)), Vector2(randf_range(-26.0, 14.0), randf_range(-70.0, -25.0)), randf_range(0.4, 0.9), 1)
	var rising: float = _age - FLOW_SECS * 0.7
	if rising > 0.0 and rising < RISE_SECS:
		_owed_rise += delta * 46.0 * sin(PI * rising / RISE_SECS)
		while _owed_rise >= 1.0:
			_owed_rise -= 1.0
			_ember(Vector2(randf_range(_face.position.x - 6.0, _face.end.x + 6.0), _face.end.y - randf() * _face.size.y * 0.7), Vector2(randf_range(-16.0, 16.0), randf_range(-150.0, -60.0)), randf_range(0.7, 1.5), 1 if randf() < 0.65 else 2)
	for e: Dictionary in _embers:
		e["t"] = float(e["t"]) + delta
		var v: Vector2 = e["v"] as Vector2
		e["p"] = (e["p"] as Vector2) + Vector2(v.x + 26.0 * sin(_clock * 3.1 + float(e["w"])), v.y * (1.0 - 0.45 * float(e["t"]) / float(e["life"]))) * delta
	for m: Dictionary in _motes: m["t"] = float(m["t"]) + delta
	_embers = _embers.filter(func(e: Dictionary) -> bool: return float(e["t"]) < float(e["life"]))
	_motes = _motes.filter(func(m: Dictionary) -> bool: return float(m["t"]) < float(m["life"]))
	queue_redraw()
	if not _feeding and _embers.is_empty() and _motes.is_empty() and _age > GLOW_SECS + FLOW_SECS: set_process(false)


func _draw() -> void:
	var b := TriBatch.new()
	var g: float = _glow()
	if g > 0.0:
		_light(b, _face.get_center() + Vector2(0.0, _face.size.y * 0.1), Vector2(290.0, 210.0), Color(RED, 0.34 * g))
		_light(b, _face.get_center() + Vector2(0.0, _face.size.y * 0.15), Vector2(150.0, 140.0), Color(GOLD, 0.5 * g))
	for m: Dictionary in _motes:
		var t: float = float(m["t"]) / float(m["life"])
		if t < 0.0: continue
		for tail: int in range(3):
			var k: float = clampf(t - 0.045 * float(tail), 0.0, 1.0)
			k = k * k * (3.0 - 2.0 * k)
			var p: Vector2 = (m["a"] as Vector2).lerp(m["b"] as Vector2, k).lerp((m["b"] as Vector2).lerp(m["c"] as Vector2, k), k)
			_dot(b, p, int(m["s"]), Color(HOT if tail == 0 else GOLD, (0.85 - 0.27 * float(tail)) * sin(PI * clampf(t, 0.05, 0.95))))
	for e: Dictionary in _embers:
		var k: float = float(e["t"]) / float(e["life"])
		_dot(b, e["p"] as Vector2, int(e["s"]) if k < 0.6 else 1, Color(HOT.lerp(GOLD, k * 2.5) if k < 0.4 else GOLD.lerp(RED, (k - 0.4) / 0.6), smoothstep(0.0, 0.12, k) * (1.0 - k * k)))
	b.flush(get_canvas_item())


func _dot(b: TriBatch, p: Vector2, s: int, col: Color) -> void: b.rect(Rect2((p / PX).floor() * PX, Vector2(PX, PX) * float(s)), col)


## A soft light: full in the middle, gone at the edge, with a softer shoulder between.
func _light(b: TriBatch, at: Vector2, r: Vector2, col: Color) -> void:
	var n: int = 28
	for i: int in range(n):
		var d0: Vector2 = Vector2.from_angle(TAU * float(i) / float(n)) * r
		var d1: Vector2 = Vector2.from_angle(TAU * float(i + 1) / float(n)) * r
		var mid := Color(col, col.a * 0.4)
		var out := Color(col, 0.0)
		b.poly(PackedVector2Array([at, at + d0 * 0.45, at + d1 * 0.45]), PackedColorArray([col, mid, mid]))
		b.poly(PackedVector2Array([at + d0 * 0.45, at + d0, at + d1, at + d1 * 0.45]), PackedColorArray([mid, out, out, mid]))
