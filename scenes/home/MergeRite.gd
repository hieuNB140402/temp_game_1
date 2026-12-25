class_name MergeRite
extends Node2D
## What MERGE looks like on the altar: the three pieces burn away block by block, their embers run to the plinth, and the new piece takes shape there
## from the foot up, glowing, and cools. The merge itself is already done: this is only the picture. One triangle batch a frame.

signal spent      # nothing is left of the three
signal formed     # the new piece has cooled: its own picture takes over
signal finished

const PX: float = 6.0
const BURN: float = 0.62      # the last block of a piece has caught fire
const FLY: Vector2 = Vector2(0.42, 0.7)
const FORM: float = 0.8       # the new piece starts to show
const FORM_FOR: float = 0.62
const COOL: float = 0.5
const FORMED: float = FORM + FORM_FOR + COOL
const TOTAL: float = FORMED + 0.55   # a beat to look at it
const HOT: Array[Color] = [Color("ffd489"), Color("f59a3c"), Color("c9501c"), Color("6e2210"), Color("2a1410")]   # hottest first

var _t: float = 0.0
var _motes: Array[Dictionary] = []    # a block of a spent piece: at, to, lift, from (when it lets go), fly (how long), col, ash
var _forms: Array[Dictionary] = []    # a block of the new piece: at, when, col
var _sparks: Array[Dictionary] = []   # what rises off it at the end
var _batch := TriBatch.new()


func _init() -> void: name = "Rite"


## `cells` are the three pieces' cells, `result` the cell the new piece appears in. Their pictures are hidden by the altar meanwhile.
func start(cells: Array[GearCell], result: GearCell) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var goal: Rect2 = result.picture_rect()
	for i: int in range(cells.size()):
		for b: Array in _blocks(cells[i]):
			var at: Vector2 = b[0]
			var up: float = 1.0 - float(b[2])   # 0 at the foot: the fire climbs
			_motes.append({"at": at, "col": b[1], "from": 0.04 + (BURN - 0.12) * (up * 0.7 + rng.randf() * 0.3) + float(i) * 0.03, "fly": rng.randf_range(FLY.x, FLY.y),
				"to": Vector2(rng.randf_range(goal.position.x + 20.0, goal.end.x - 20.0), goal.end.y - rng.randf() * goal.size.y * 0.5),
				"lift": Vector2(rng.randf_range(-34.0, 34.0), rng.randf_range(-46.0, 20.0)), "ash": rng.randf() < 0.25, "side": PX * (1.5 if rng.randf() < 0.3 else 1.0)})
			if rng.randf() < 0.7: _motes.append(_ember(_motes[-1], rng))
	for b: Array in _blocks(result):
		_forms.append({"at": b[0], "col": b[1], "when": FORM + FORM_FOR * ((1.0 - float(b[2])) * 0.75 + rng.randf() * 0.25)})
	for i: int in range(16):
		_sparks.append({"x": rng.randf_range(goal.position.x, goal.end.x), "y": goal.end.y - rng.randf() * goal.size.y * 0.7, "when": FORM + 0.25 + rng.randf() * 0.7, "for": rng.randf_range(0.5, 0.8), "sway": rng.randf() * TAU})
	set_process(true)


## A second ember off the same block, a little later: the stream is thicker than the piece had blocks.
static func _ember(m: Dictionary, rng: RandomNumberGenerator) -> Dictionary:
	var out: Dictionary = m.duplicate()
	out["from"] = float(m["from"]) + rng.randf_range(0.02, 0.14)
	out["lift"] = (m["lift"] as Vector2) * -0.7
	out["ash"] = false; out["late"] = true; out["side"] = PX
	return out


## The picture of a cell as blocks: [middle, colour, how far down 0..1].
static func _blocks(cell: GearCell) -> Array[Array]:
	var out: Array[Array] = []
	var tex: Texture2D = cell.picture()
	var img: Image = tex.get_image() if tex != null else null
	if img == null or img.is_empty(): return out
	img = img.duplicate() as Image
	if img.is_compressed(): img.decompress()
	img.clear_mipmaps()
	var r: Rect2 = cell.picture_rect()
	var n: int = maxi(4, roundi(r.size.x / PX))
	img.resize(n, n, Image.INTERPOLATE_BILINEAR)
	for y: int in range(n):
		for x: int in range(n):
			var c: Color = img.get_pixel(x, y)
			if c.a > 0.45: out.append([r.position + (Vector2(x, y) + Vector2(0.5, 0.5)) * PX, Color(c, 1.0), float(y) / float(n - 1)])
	return out


## The warmth on the plinth and the new piece's frame: it grows with what arrives and dies away.
func warmth() -> float: return smoothstep(0.3, 1.05, _t) * (1.0 - smoothstep(1.25, TOTAL - 0.2, _t))


func _process(delta: float) -> void:
	var was: float = _t
	_t += delta
	if was < BURN + 0.12 and _t >= BURN + 0.12: spent.emit()
	if was < FORMED and _t >= FORMED: formed.emit()
	queue_redraw()
	if _t >= TOTAL: finish()


func finish() -> void:
	set_process(false)
	finished.emit()


func _dot(p: Vector2, side: float, c: Color) -> void:
	_batch.rect(Rect2((p - Vector2(side, side) * 0.5).snapped(Vector2(2.0, 2.0)), Vector2(side, side)), c)


func _draw() -> void:
	for m: Dictionary in _motes:
		var t: float = _t - float(m["from"])
		var at: Vector2 = m["at"]
		if t < 0.0 and m.has("late"): continue
		if t < 0.0:   # still part of the piece; the edge of the fire glows
			_dot(at, PX, (m["col"] as Color).lerp(HOT[1], clampf(1.0 + t / 0.1, 0.0, 1.0)))
			continue
		if bool(m["ash"]):   # burns out where it is
			var a: float = t / 0.5
			if a < 1.0: _dot(at + Vector2(sin(t * 9.0 + at.x) * 5.0, -46.0 * a), PX if a < 0.5 else PX * 0.66, HOT[mini(1 + floori(a * 4.0), 4)])
			continue
		var f: float = t / float(m["fly"])
		if f >= 1.0: continue
		var e: float = f * f * (1.6 - 0.6 * f)   # slow to let go, quick at the end
		var p: Vector2 = at.lerp(m["to"] as Vector2, e) + (m["lift"] as Vector2) * sin(f * PI) + Vector2(0.0, sin(e * PI) * 40.0)
		_dot(p, float(m["side"]), HOT[2] if f < 0.25 else (HOT[1] if f < 0.7 else HOT[0]))
	for b: Dictionary in _forms if _t < FORMED else ([] as Array[Dictionary]):
		var t: float = _t - float(b["when"])
		if t < 0.0: continue
		var k: float = floorf(minf(t / COOL, 1.0) * 5.0) / 5.0
		_dot(b["at"] as Vector2, PX, HOT[0].lerp(HOT[1], k * 1.6).lerp(b["col"] as Color, k) if k < 0.6 else HOT[2].lerp(b["col"] as Color, k))
	for s: Dictionary in _sparks:
		var t: float = (_t - float(s["when"])) / float(s["for"])
		if t > 0.0 and t < 1.0: _dot(Vector2(float(s["x"]) + sin(t * 5.0 + float(s["sway"])) * 14.0, float(s["y"]) - 150.0 * t), PX if t < 0.6 else PX * 0.66, HOT[mini(floori(t * 4.0), 3)])
	_batch.flush(get_canvas_item())
