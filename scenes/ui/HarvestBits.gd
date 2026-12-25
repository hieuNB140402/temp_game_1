class_name HarvestBits
extends Control
## The flying part of a Harvest. Icons jump out of a place, fall back a little under their weight, then are drawn one after another into their chip, faster and
## faster; a few sparks drop from the chip where one goes in. All icons are drawn by this one node out of the same sheet. A piece of gear or a Relic is its own
## cell: it comes up, stands a moment to be seen, and goes into the bag.

signal landed(cur: String, worth: int)

const PX: float = 62.0
const JUMP: float = 0.4        # the leap, before the first one is drawn in
const STEP: float = 0.045      # from one icon to the next
const FLY: float = 0.4
const FALL: float = 2500.0
const THING: float = 170.0
const STAND: float = 0.55
const SPARK: Dictionary = {"gold": Color("ffcf5a"), "gems": Color("7fc8f0"), "hellEmber": Color("ff8a3c"), "upgradeStones": Color("b9b3c6"),
		"standardKeys": Color("d8b070"), "goldenKeys": Color("c58cf0"), "gear": Color("e0b070"), "relic": Color("c58cf0")}


class Bit:
	var cur: String
	var worth: int = 1
	var tex: Texture2D
	var cell: Control          # a thing: its cell, else null
	var start: Vector2
	var p: Vector2
	var v: Vector2
	var t: float = 0.0
	var stay: float = JUMP
	var from: Vector2          # where the flight began
	var over: Vector2          # the bend of its way
	var off: bool = false
	var k: float = 1.0
	var turn: float = 0.0
	var spin: float = 0.0


var aim: Dictionary = {}       # currency id -> where its chip's icon is

var _bits: Array[Bit] = []
var _sparks: Array[Array] = []   # [place, speed, age, colour]
var _rng := RandomNumberGenerator.new()


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = UiKit.ICON_FILTER


func is_empty() -> bool: return _bits.is_empty()
func count_of(cur: String) -> int: return _bits.filter(func(b: Bit) -> bool: return b.cur == cur).size()


## `n` icons of a currency, worth `amount` together, out of `from`.
func burst(cur: String, amount: int, n: int, from: Rect2) -> void:
	var tex: Texture2D = (load(EmberIcon.SHEET_PATH) as Texture2D) if cur == "hellEmber" else UiKit.icon(str(UiKit.CURRENCY_ICONS.get(cur, "coin")))
	var late: float = 0.06 * float(aim_order(cur))
	for i: int in range(n):
		var b := Bit.new()
		b.cur = cur
		b.worth = floori(float(amount) / float(n)) + (1 if i < amount % n else 0)
		b.tex = tex
		b.start = from.get_center() + Vector2(_rng.randf_range(-0.22, 0.22) * minf(from.size.x, 420.0), _rng.randf_range(-0.2, 0.2) * minf(from.size.y, 160.0))
		b.p = b.start
		var side: float = (float(i) + 0.5) / float(n) * 2.0 - 1.0
		b.v = Vector2(side * 620.0 + _rng.randf_range(-70.0, 70.0), _rng.randf_range(-980.0, -680.0))
		b.spin = _rng.randf_range(-2.2, 2.2)
		b.stay = JUMP + late + STEP * float(i)
		_bits.append(b)


## How many kinds are on their way already: the next kind leaves a little later.
func aim_order(cur: String) -> int:
	var kinds: Dictionary = {}
	for b: Bit in _bits: kinds[b.cur] = true
	kinds.erase(cur)
	return kinds.size()


## A piece of gear ({"item"}) or a Relic ({"relic"}), number `i` of them.
func throw_thing(t: Dictionary, cur: String, from: Rect2, i: int) -> void:
	var b := Bit.new()
	b.cur = cur
	if cur == "relic":
		var r := RelicCell.new()
		r.set_relic(str(t["relic"]), -1)
		b.cell = r
	else:
		var g := GearCell.new()
		g.inked = true
		g.set_item(t["item"] as Dictionary)
		b.cell = g
	b.cell.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var there: Rect2 = t.get("rect", Rect2()) as Rect2
	var lies: bool = there.size.x > 0.0   # it already lies on the screen: no coming up
	b.start = (there if lies else from).get_center()
	b.stay = (0.12 if lies else STAND) + 0.07 * float(i)
	b.t = 0.2 if lies else 0.0
	if lies: b.stay += 0.2
	b.p = b.start
	b.cell.size = there.size if lies else Vector2(THING, THING)
	b.cell.pivot_offset = b.cell.size * 0.5
	add_child(b.cell)
	_bits.append(b)
	_put(b)


func _process(delta: float) -> void:
	if _bits.is_empty() and _sparks.is_empty(): return
	var d: float = minf(delta, 0.05)   # a slow frame must not throw anything far
	var home: Array[Bit] = []
	for b: Bit in _bits:
		b.t += d
		if b.t < b.stay: _rise(b, d)
		else:
			if not b.off: _set_off(b)
			var u: float = clampf((b.t - b.stay) / FLY, 0.0, 1.0)
			var e: float = u * u * (1.6 - 0.6 * u)
			var to: Vector2 = aim.get(b.cur, b.from) as Vector2
			b.p = b.from.lerp(b.over, e).lerp(b.over.lerp(to, e), e)
			b.k = lerpf(1.0, 0.72 if b.cell == null else 0.3, e)
			b.turn = lerp_angle(b.turn, 0.0, u)
			if u >= 1.0: home.append(b)
		if b.cell != null: _put(b)
	for b: Bit in home:
		_bits.erase(b)
		if b.cell != null: b.cell.queue_free()
		for i: int in range(4): _sparks.append([b.p + Vector2(_rng.randf_range(-16.0, 16.0), 10.0), Vector2(_rng.randf_range(-130.0, 130.0), _rng.randf_range(-160.0, 20.0)), 0.0, SPARK.get(b.cur, Color.WHITE)])
		landed.emit(b.cur, b.worth)
	for s: Array in _sparks:
		s[1] = (s[1] as Vector2) + Vector2(0.0, 900.0 * d)
		s[0] = (s[0] as Vector2) + (s[1] as Vector2) * d
		s[2] = float(s[2]) + d
	_sparks = _sparks.filter(func(s: Array) -> bool: return float(s[2]) < 0.42)
	queue_redraw()


## Before the flight: an icon leaps and falls back, a thing comes up and stands.
func _rise(b: Bit, d: float) -> void:
	if b.cell != null:
		var u: float = clampf(b.t / 0.2, 0.0, 1.0)
		b.k = 1.0 - pow(1.0 - u, 3.0) * 0.6
		b.cell.modulate.a = u
		b.p = b.start + Vector2(0.0, -26.0 * (1.0 - pow(1.0 - u, 2.0)))
		return
	b.v += Vector2(-b.v.x * 2.2, FALL) * d
	if b.v.y > 90.0: b.v.y = lerpf(b.v.y, 90.0, 1.0 - exp(-14.0 * d))   # it hangs in the air until it is drawn in
	b.p += b.v * d
	b.k = clampf(0.45 + b.t / 0.14 * 0.55, 0.45, 1.0)
	b.turn += b.spin * d


func _set_off(b: Bit) -> void:
	b.off = true
	b.from = b.p
	var to: Vector2 = aim.get(b.cur, b.p) as Vector2
	b.over = b.p.lerp(to, 0.25) + Vector2((b.p.x - b.start.x) * 1.1, 60.0)


func _put(b: Bit) -> void:
	b.cell.position = b.p - b.cell.size * 0.5
	b.cell.scale = Vector2(b.k, b.k)


func _draw() -> void:
	for b: Bit in _bits:
		if b.cell != null: continue
		draw_set_transform(b.p, b.turn, Vector2(b.k, b.k))
		var box := Rect2(Vector2(-PX, -PX) * 0.5, Vector2(PX, PX))
		if b.cur == "hellEmber": draw_texture_rect_region(b.tex, box, Rect2(2.0, 2.0, 64.0, 64.0))
		else: draw_texture_rect(b.tex, box, false)
	draw_set_transform(Vector2.ZERO)
	for s: Array in _sparks:
		var px: float = 8.0 if float(s[2]) < 0.2 else 4.0
		draw_rect(Rect2(((s[0] as Vector2) / 4.0).round() * 4.0, Vector2(px, px)), s[3] as Color)
