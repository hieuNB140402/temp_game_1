@tool
class_name ChamferBox
extends StyleBox
## The battle HUD's frames from the owner's mock-up (2026-12-21): a box with cut corners, an ink outline, a bevelled iron rim
## (lit along the top and left, dark along the bottom and right), a face with a vertical gradient and faint stone grain, an
## engraved inner line, and optionally an outer glow (the basic attack's ember edge) or an inner glow along the rim. "panel"
## adds corner brackets and a notch at the top; shape "hex" is an AP crystal; shape "fill" is the lit part of a bar.

@export var shape: String = "oct"
@export var cut: float = 10.0
@export var fill_top: Color = Color("2b2926")
@export var fill_bottom: Color = Color("1a1918")
@export var rim: Color = Color("4a463f")
@export var rim_light: Color = Color("6f6a61")
@export var rim_dark: Color = Color("1f1d1b")
@export var rim_w: float = 3.0
@export var outline: Color = Color("0b0a09")
@export var inner: Color = Color(1, 1, 1, 0.05)
@export var glow: Color = Color(0, 0, 0, 0)
@export var glow_px: float = 0.0
@export var face_glow: Color = Color(0, 0, 0, 0)
@export var grain: float = 0.0
@export var ornate: bool = false
## Corner studs (the Home hub's riveted frames): a small lit square inside each corner; alpha 0 leaves them out.
@export var studs: Color = Color(0, 0, 0, 0)
## A "fill" box is drawn this far inside its rect, so the bar's rim stays visible over the lit part.
@export var inset: float = 0.0
## The stone kit's patch this box is drawn with (StoneSkin: "button", "slot", "card", "panel", "bar"); "" draws the old chamfered frame.
## The face takes fill_top / fill_bottom; `ring` is a line in `rim` along the face (an item's rank, a picked card).
@export var skin: String = ""
@export var light: float = 1.0
@export var ring: bool = false


func _draw(ci: RID, rect: Rect2) -> void:
	var r := Rect2(rect.position.round(), rect.size.round())
	if r.size.x < 4.0 or r.size.y < 4.0:
		return
	if not skin.is_empty():
		_draw_stone(ci, r)
		return
	match shape:
		"fill": _draw_fill(ci, r.grow(-inset))
		"hex": _draw_hex(ci, r)
		_: _draw_oct(ci, r)


func _draw_stone(ci: RID, r: Rect2) -> void:
	var kind: String = skin
	if skin == "button":   # a low button keeps its room for the label: no outer frame. A tall or square one takes the slot's plates
		if r.size.y < 78.0: kind = "small"
		elif r.size.y > 128.0 and r.size.x < r.size.y * 2.2 or r.size.x < 110.0: kind = "slot"
	var big: bool = kind == "button" and r.size.y >= 140.0
	if glow.a > 0.0 and glow_px > 0.0:
		var tb := TriBatch.new()
		for i: int in range(5):
			var g: float = glow_px * (1.0 - float(i) / 5.0)
			tb.poly(oct(r.grow(g), 8.0 + g * 0.6), PackedColorArray([Color(glow, glow.a * 0.2)]))
		tb.flush(ci)
	StoneSkin.draw(ci, kind, r, fill_top, fill_bottom, light, 3.0 if big or skin == "ribbon" else StoneSkin.PX, rim if ring else Color(0, 0, 0, 0))


func _draw_oct(ci: RID, r: Rect2) -> void:
	if minf(r.size.x, r.size.y) < 7.0 + 4.0 * rim_w:   # too small for the bevel: its polygons would fold over (a cell not yet laid out)
		return
	var tb := TriBatch.new()   # the whole frame in one draw call
	var c: float = minf(cut, minf(r.size.x, r.size.y) * 0.35)
	if glow.a > 0.0 and glow_px > 0.0:
		for i: int in range(5):   # stacked soft layers: brightest at the rim
			var g: float = glow_px * (1.0 - float(i) / 5.0)
			tb.poly(oct(r.grow(g), c + g * 0.6), PackedColorArray([Color(glow, glow.a * 0.2)]))
	tb.poly(oct(r, c), PackedColorArray([outline]))
	var band := r.grow(-1.0)
	tb.poly(oct(band, c - 0.4), PackedColorArray([rim]))
	if rim_w > 0.0:
		var mid: PackedVector2Array = oct(band.grow(-rim_w * 0.5), maxf(1.0, c - rim_w * 0.2))
		tb.polyline(PackedVector2Array([mid[6], mid[7], mid[0], mid[1]]), rim_light, rim_w * 0.7)
		tb.polyline(PackedVector2Array([mid[2], mid[3], mid[4], mid[5]]), rim_dark, rim_w * 0.7)
	var face := band.grow(-rim_w)
	var fc: float = maxf(1.0, c - rim_w * 0.4)
	var pts: PackedVector2Array = oct(face, fc)
	var cols := PackedColorArray()
	for p: Vector2 in pts:
		cols.append(fill_top.lerp(fill_bottom, clampf((p.y - face.position.y) / maxf(1.0, face.size.y), 0.0, 1.0)))
	tb.poly(pts, cols)
	if grain > 0.0 and face.size.x > fc * 2.0 + 4.0:
		var tint := Color(1, 1, 1, grain)
		tb.grain(Rect2(face.position + Vector2(fc, 0.0), Vector2(face.size.x - fc * 2.0, face.size.y)), tint)
		for x: float in [face.position.x, face.end.x - fc]:
			tb.grain(Rect2(Vector2(x, face.position.y + fc), Vector2(fc, face.size.y - fc * 2.0)), tint)
	if face_glow.a > 0.0:
		for i: int in range(4):
			var gl: PackedVector2Array = oct(face.grow(-1.5 - float(i) * 3.0), maxf(1.0, fc - float(i)))
			gl.append(gl[0])
			tb.polyline(gl, Color(face_glow, face_glow.a * (1.0 - float(i) / 4.0)), 3.0)
	if inner.a > 0.0 and face.size.y > 20.0:
		var il: PackedVector2Array = oct(face.grow(-4.0), maxf(1.0, fc - 2.0))
		il.append(il[0])
		tb.polyline(il, inner, 1.5)
	if ornate:
		_ornaments(tb, r, c)
	if studs.a > 0.0 and face.size.x > 40.0 and face.size.y > 40.0:
		var o: float = rim_w + 6.0
		for at: Vector2 in [r.position + Vector2(o, o), Vector2(r.end.x - o - 6.0, r.position.y + o), Vector2(r.position.x + o, r.end.y - o - 6.0), r.end - Vector2(o + 6.0, o + 6.0)]:
			tb.rect(Rect2(at + Vector2(1.0, 1.0), Vector2(6.0, 6.0)), Color(outline, 0.85))
			tb.rect(Rect2(at, Vector2(5.0, 5.0)), studs)
			tb.rect(Rect2(at, Vector2(2.0, 2.0)), studs.lightened(0.45))
	tb.flush(ci)


## Corner brackets and a small diamond notch at the top centre (the bottom panel's frame).
func _ornaments(tb: TriBatch, r: Rect2, c: float) -> void:
	var arm: float = c + 22.0
	var o: float = rim_w + 7.0
	for sx: float in [1.0, -1.0]:
		for sy: float in [1.0, -1.0]:
			var corner := Vector2(r.position.x if sx > 0.0 else r.end.x, r.position.y if sy > 0.0 else r.end.y)
			var a := corner + Vector2(o * sx, (o + arm) * sy)
			var b := corner + Vector2(o * sx, (o + c * 0.5) * sy)
			var d := corner + Vector2((o + c * 0.5) * sx, o * sy)
			var e := corner + Vector2((o + arm) * sx, o * sy)
			tb.polyline(PackedVector2Array([a, b, d, e]), rim_light, 2.0)
			var k := corner + Vector2((o + 9.0) * sx, (o + 9.0) * sy)
			tb.poly(diamond(k, 4.0, 4.0), PackedColorArray([rim_light]))
	var top := Vector2(r.position.x + r.size.x * 0.5, r.position.y + 1.0)
	tb.poly(diamond(top, 12.0, 7.0), PackedColorArray([outline]))
	tb.poly(diamond(top, 8.0, 4.5), PackedColorArray([rim_light]))


## An AP crystal: a tall hexagon, an ink edge, a darker rim, the body and (lit) a bright core with a soft glow around it.
func _draw_hex(ci: RID, r: Rect2) -> void:
	var tb := TriBatch.new()
	if glow.a > 0.0 and glow_px > 0.0:
		for i: int in range(4):
			var g: float = glow_px * (1.0 - float(i) / 4.0)
			tb.poly(hexa(r.grow(g)), PackedColorArray([Color(glow, glow.a * 0.22)]))
	tb.poly(hexa(r), PackedColorArray([outline]))
	tb.poly(hexa(r.grow(-1.5)), PackedColorArray([fill_bottom]))
	tb.poly(hexa(r.grow(-3.5)), PackedColorArray([fill_top]))
	if inner.a > 0.0 and r.size.x > 14.0:
		tb.poly(hexa(r.grow(-6.5)), PackedColorArray([inner]))
	tb.flush(ci)


## The lit part of a bar: a gradient with a bright top line and a dark bottom line, its ends slightly cut.
func _draw_fill(ci: RID, r: Rect2) -> void:
	if r.size.x < 1.0 or r.size.y < 2.0:
		return
	var tb := TriBatch.new()
	var c: float = minf(cut, r.size.x * 0.5)
	var pts: PackedVector2Array = oct(r, c)
	var cols := PackedColorArray()
	for p: Vector2 in pts:
		cols.append(fill_top.lerp(fill_bottom, clampf((p.y - r.position.y) / r.size.y, 0.0, 1.0)))
	tb.poly(pts, cols)
	tb.rect(Rect2(r.position + Vector2(c, 1.0), Vector2(maxf(0.0, r.size.x - c * 2.0), 2.0)), Color(fill_top.lightened(0.35), 0.55))
	tb.rect(Rect2(Vector2(r.position.x + c, r.end.y - 3.0), Vector2(maxf(0.0, r.size.x - c * 2.0), 2.0)), Color(fill_bottom.darkened(0.4), 0.6))
	tb.flush(ci)


static func oct(r: Rect2, c: float) -> PackedVector2Array:
	c = minf(c, minf(r.size.x, r.size.y) * 0.5 - 0.5)   # never two points in one place (the triangulation fails)
	if c < 0.5:
		return PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)])
	var x0: float = r.position.x
	var y0: float = r.position.y
	var x1: float = r.end.x
	var y1: float = r.end.y
	return PackedVector2Array([Vector2(x0 + c, y0), Vector2(x1 - c, y0), Vector2(x1, y0 + c), Vector2(x1, y1 - c),
		Vector2(x1 - c, y1), Vector2(x0 + c, y1), Vector2(x0, y1 - c), Vector2(x0, y0 + c)])


static func hexa(r: Rect2) -> PackedVector2Array:
	var cx: float = r.position.x + r.size.x * 0.5
	var k: float = r.size.y * 0.24
	return PackedVector2Array([Vector2(cx, r.position.y), Vector2(r.end.x, r.position.y + k), Vector2(r.end.x, r.end.y - k),
		Vector2(cx, r.end.y), Vector2(r.position.x, r.end.y - k), Vector2(r.position.x, r.position.y + k)])


static func diamond(c: Vector2, w: float, h: float) -> PackedVector2Array:
	return PackedVector2Array([c + Vector2(0.0, -h), c + Vector2(w, 0.0), c + Vector2(0.0, h), c + Vector2(-w, 0.0)])


static func make(kind: String) -> ChamferBox:
	return HudChrome.make(kind)
