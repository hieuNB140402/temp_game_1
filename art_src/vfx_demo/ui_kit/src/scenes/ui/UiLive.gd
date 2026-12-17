class_name UiLive
extends RefCounted
## Idle life for the UI, drawn into the target's own canvas item (so it follows its scale, fade and visibility):
## a breathing glow with a square halo, a light sweep with a spark at its head, embers that cool from yellow to red as
## they rise and sway, four-point twinkles with drifting dust, and a light running along a panel's gold trim.
## Squares and crosses only: no rings.


class Effect extends Node:
	var target: Control
	var t: float = 0.0
	var rng := RandomNumberGenerator.new()

	func _ready() -> void:
		target = get_parent() as Control
		target.draw.connect(_paint)

	func _process(delta: float) -> void:
		if not target.is_visible_in_tree():
			return
		t += delta
		_step(delta)
		target.queue_redraw()

	func _step(_delta: float) -> void:
		pass

	func _paint() -> void:
		pass


## A slanted band of light crossing the control every `period` s (first ~1 s after it shows), a spark riding its head.
class Shine extends Effect:
	var period: float = 3.6
	var travel: float = 0.55
	var offset: float = 0.0
	var inset_x: float = 0.0   # keep the band off pointed ends (plaques)

	func _paint() -> void:
		var ph: float = fmod(t + period - 1.1 + offset, period)
		if ph > travel:
			return
		var p: float = UiTokens.PX
		var w: float = target.size.x
		var h: float = target.size.y - p * 2.0
		var lo: float = p * 2.0 + inset_x
		var hi: float = w - p * 2.0 - inset_x
		var slant: float = 0.55
		var bw: float = p * 7.0
		var x0: float = lerpf(-h * slant - bw + lo, hi + bw, ph / travel)
		var y: float = p * 2.0
		while y < h - p * 2.0:
			var xa: float = snappedf(x0 + (h - y) * slant, p)
			for band: Array in [[xa, bw, 0.32], [xa + bw + p * 2.0, p * 2.0, 0.18], [xa - p * 3.0, p, 0.12]]:
				var a: float = maxf(float(band[0]), lo)
				var b: float = minf(float(band[0]) + float(band[1]), hi)
				if b > a:
					target.draw_rect(Rect2(a, y, b - a, p), Color(1.0, 0.98, 0.85, float(band[2])))
			y += p
		var head := Vector2(x0 + h * slant * 0.5 + bw * 0.5, h * 0.5)
		if head.x > lo and head.x < hi:
			UiLive.star(target, head, sin(ph / travel * PI))


## Square embers lifting off the top edge, swaying, cooling from pale gold to ember to deep red, some with a cross glow.
class Embers extends Effect:
	var parts: Array = []
	var spawn: float = 0.0

	func _step(delta: float) -> void:
		var p: float = UiTokens.PX
		spawn -= delta
		while spawn <= 0.0:
			spawn += 0.05
			var life: float = rng.randf_range(0.8, 1.6)
			parts.append({"pos": Vector2(rng.randf_range(0.06, 0.94) * target.size.x, rng.randf_range(0.0, 0.3) * target.size.y),
				"vel": Vector2(rng.randf_range(-10.0, 10.0), rng.randf_range(-95.0, -45.0)), "life": life, "max": life,
				"size": p * float(1 + rng.randi() % 3), "phase": rng.randf() * TAU, "hot": rng.randf() < 0.2})
		for prt: Dictionary in parts:
			var v: Vector2 = prt["vel"] as Vector2
			v.x += sin(t * 5.0 + float(prt["phase"])) * 60.0 * delta
			prt["vel"] = v
			prt["pos"] = (prt["pos"] as Vector2) + v * delta
			prt["life"] = float(prt["life"]) - delta
		parts = parts.filter(func(prt: Dictionary) -> bool: return float(prt["life"]) > 0.0)

	func _paint() -> void:
		var p: float = UiTokens.PX
		for prt: Dictionary in parts:
			var k: float = clampf(float(prt["life"]) / float(prt["max"]), 0.0, 1.0)
			var col: Color = UiTokens.GOLD_LIGHT.lerp(UiTokens.EMBER_MID, clampf((1.0 - k) * 1.6, 0.0, 1.0))
			col = col.lerp(UiTokens.BLOOD, clampf((0.5 - k) * 2.0, 0.0, 1.0))
			col.a = minf(1.0, k * 1.4) * (0.7 + 0.3 * sin(t * 28.0 + float(prt["phase"]) * 3.0))
			var s: float = float(prt["size"])
			var at: Vector2 = (prt["pos"] as Vector2).snappedf(p)
			target.draw_rect(Rect2(at + Vector2(0.0, s), Vector2(s, s)), Color(col, col.a * 0.3))
			target.draw_rect(Rect2(at, Vector2(s, s)), col)
			if bool(prt["hot"]) and k > 0.4:
				for d: Vector2 in [Vector2(-p, 0), Vector2(s, 0), Vector2(0, -p), Vector2(0, s)]:
					target.draw_rect(Rect2(at + d, Vector2(p, p)), Color(UiTokens.GOLD_LIGHT, col.a * 0.4))


## Four-point twinkles of varied size and tint, and dust motes drifting slowly up through the rect.
class Twinkle extends Effect:
	var stars: Array = []
	var motes: Array = []
	var next: float = 0.2
	var life: float = 0.65

	func _step(delta: float) -> void:
		var m: float = UiTokens.PX * 6.0
		next -= delta
		if next <= 0.0:
			next = rng.randf_range(0.25, 0.7)
			stars.append({"pos": Vector2(rng.randf_range(m, target.size.x - m), rng.randf_range(m, target.size.y - m)), "age": 0.0,
				"big": rng.randf() < 0.3})
		if motes.size() < 7 and rng.randf() < delta * 4.0:
			motes.append({"pos": Vector2(rng.randf_range(m, target.size.x - m), target.size.y - m), "age": 0.0, "sp": rng.randf_range(18.0, 40.0)})
		for s: Dictionary in stars:
			s["age"] = float(s["age"]) + delta
		for d: Dictionary in motes:
			d["age"] = float(d["age"]) + delta
			d["pos"] = (d["pos"] as Vector2) + Vector2(sin(float(d["age"]) * 3.0) * 8.0 * delta, -float(d["sp"]) * delta)
		stars = stars.filter(func(s: Dictionary) -> bool: return float(s["age"]) < life)
		motes = motes.filter(func(d: Dictionary) -> bool: return (d["pos"] as Vector2).y > m and float(d["age"]) < 3.0)

	func _paint() -> void:
		var p: float = UiTokens.PX
		for d: Dictionary in motes:
			var a: float = 0.55 * sin(clampf(float(d["age"]) / 3.0, 0.0, 1.0) * PI)
			target.draw_rect(Rect2((d["pos"] as Vector2).snappedf(p), Vector2(p, p)), Color(UiTokens.GOLD_LIGHT, a))
		for s: Dictionary in stars:
			var k: float = sin(float(s["age"]) / life * PI)
			UiLive.star(target, s["pos"] as Vector2, k * (1.4 if bool(s["big"]) else 0.8))


## Every few seconds a bright segment runs around a PixelBox panel's gold trim; the corners flash as it passes.
class TrimRun extends Effect:
	var next: float = 1.0
	var age: float = -1.0
	var dur: float = 1.4

	func _step(delta: float) -> void:
		if age >= 0.0:
			age += delta
			if age > dur:
				age = -1.0
		else:
			next -= delta
			if next <= 0.0:
				next = rng.randf_range(2.5, 4.5)
				age = 0.0

	func _paint() -> void:
		if age < 0.0:
			return
		var p: float = UiTokens.PX
		var r := Rect2(Vector2(p * 5.0, p * 5.0), target.size - Vector2(p * 10.0, p * 11.0))
		var per: float = (r.size.x + r.size.y) * 2.0
		var head: float = age / dur * per
		for i: int in range(10):
			var d: float = head - float(i) * p
			if d < 0.0:
				break
			target.draw_rect(Rect2(UiLive.on_rect(r, d).snappedf(p), Vector2(p, p)), Color(1.0, 0.95, 0.7, 0.9 - float(i) * 0.08))
		for c: Vector2 in [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]:
			var dist: float = UiLive.on_rect(r, head).distance_to(c)
			if dist < p * 6.0:
				UiLive.star(target, c, 1.0 - dist / (p * 6.0))


## A square halo around the control: three rings of rects, breathing with the glow (no round shapes).
class Halo extends Effect:
	func _paint() -> void:
		var p: float = UiTokens.PX
		var k: float = 0.5 + 0.5 * sin(t * TAU / 1.9)
		for i: int in range(3):
			var g: float = p * float(i + 1)
			var col := Color(UiTokens.EMBER_LIGHT, (0.28 - float(i) * 0.08) * (0.4 + 0.6 * k))
			var r := Rect2(Vector2(-g, -g), target.size + Vector2(g, g) * 2.0)
			target.draw_rect(Rect2(r.position + Vector2(p * 2.0, 0), Vector2(r.size.x - p * 4.0, p)), col)
			target.draw_rect(Rect2(Vector2(r.position.x + p * 2.0, r.end.y - p), Vector2(r.size.x - p * 4.0, p)), col)
			target.draw_rect(Rect2(r.position + Vector2(0, p * 2.0), Vector2(p, r.size.y - p * 4.0)), col)
			target.draw_rect(Rect2(Vector2(r.end.x - p, r.position.y + p * 2.0), Vector2(p, r.size.y - p * 4.0)), col)


## A point `d` units along the perimeter of `r` (clockwise from the top-left corner).
static func on_rect(r: Rect2, d: float) -> Vector2:
	var per: float = (r.size.x + r.size.y) * 2.0
	d = fposmod(d, per)
	if d < r.size.x:
		return r.position + Vector2(d, 0)
	d -= r.size.x
	if d < r.size.y:
		return Vector2(r.end.x, r.position.y + d)
	d -= r.size.y
	if d < r.size.x:
		return Vector2(r.end.x - d, r.end.y)
	return Vector2(r.position.x, r.end.y - (d - r.size.x))


## Draws a four-point pixel star of strength k (0..1.5) centred on `at`.
static func star(c: CanvasItem, at: Vector2, k: float) -> void:
	var p: float = UiTokens.PX
	var arm: int = roundi(k * 3.0)
	if arm <= 0:
		return
	var o: Vector2 = at.snappedf(p)
	c.draw_rect(Rect2(o, Vector2(p, p)), Color(1, 1, 1, 0.95))
	for i: int in range(1, arm + 1):
		var col := Color(UiTokens.GOLD_LIGHT, clampf(1.0 - float(i - 1) * 0.25, 0.2, 1.0) * minf(1.0, k))
		for d: Vector2 in [Vector2(i, 0), Vector2(-i, 0), Vector2(0, i), Vector2(0, -i)]:
			c.draw_rect(Rect2(o + d * p, Vector2(p, p)), col)
	if arm >= 3:
		for d: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
			c.draw_rect(Rect2(o + d * p, Vector2(p, p)), Color(UiTokens.GOLD_LIGHT, 0.45 * minf(1.0, k)))


static func shine(c: Control, offset: float = 0.0, inset_x: float = 0.0) -> void:
	var e := Shine.new()
	e.offset = offset
	e.inset_x = inset_x
	c.add_child(e)


static func embers(c: Control) -> void:
	c.add_child(Embers.new())


static func twinkle(c: Control) -> void:
	c.add_child(Twinkle.new())


static func glints(c: Control) -> void:
	c.add_child(TrimRun.new())


static func halo(c: Control) -> void:
	c.add_child(Halo.new())


## A slow brightness swell on the control's own drawing (loops forever).
static func breathe(c: CanvasItem, amount: float = 0.24, period: float = 1.9) -> void:
	var tw: Tween = c.create_tween().set_loops()
	tw.tween_property(c, "self_modulate", Color(1.0 + amount, 1.0 + amount * 0.75, 1.0 + amount * 0.4), period * 0.5).set_trans(Tween.TRANS_SINE)
	tw.tween_property(c, "self_modulate", Color.WHITE, period * 0.5).set_trans(Tween.TRANS_SINE)


## A dialog title on a plaque with pointed ends ("blood" red or "iron" dark), with a light sweeping across it.
static func plaque(lbl: Label, tone: String = "blood") -> void:
	var box: PixelBox = PixelBox.make("plaque")
	if tone == "iron":
		box.fill_top = UiTokens.STONE_600
		box.fill_bottom = UiTokens.STONE_900
	lbl.add_theme_stylebox_override("normal", box)
	lbl.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	shine(lbl, 1.7, 40.0)
