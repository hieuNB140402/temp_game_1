class_name StoneScroll
extends ScrollContainer
## A vertical scroll, and the angular bar every scroll of the game has (UiTheme takes its faces from `Face`): a dark cut channel with a pointed end each way, and a thumb shaped like
## the big buttons, a bevelled stone blade with a gold face and a red gem. The bar shows only when there is more to read.

const BAR_W: float = 32.0          # the strip the bar takes: a gap, then the bar
const GAP: float = 8.0


static func make(child: Control = null) -> StoneScroll:
	var s := StoneScroll.new()
	if child != null: s.add_child(child)
	return s


func _init() -> void:
	horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	size_flags_vertical = Control.SIZE_EXPAND_FILL


class Face extends StyleBox:
	@export var thumb: bool = false
	@export var lit: float = 0.0

	static func blade(new_lit: float) -> Face:
		var f := Face.new()
		f.thumb = true; f.lit = new_lit
		return f

	func _init() -> void:
		content_margin_left = BAR_W * 0.5; content_margin_right = BAR_W * 0.5
		content_margin_top = 0.0; content_margin_bottom = 0.0

	func _get_minimum_size() -> Vector2:
		return Vector2(BAR_W, 56.0 if thumb else 0.0)

	func _draw(ci: RID, rect: Rect2) -> void:
		var r := Rect2(rect.position.round(), rect.size.round())
		r = r.grow_individual(-GAP, 0.0, 0.0, 0.0)
		if r.size.x < 12.0 or r.size.y < 30.0: return
		var tb := TriBatch.new()
		if thumb: _blade(tb, r)
		else: _channel(tb, r)
		tb.flush(ci)

	func _channel(tb: TriBatch, r: Rect2) -> void:
		var c := Rect2(r.position + Vector2(r.size.x * 0.5 - 6.0, 0.0), Vector2(12.0, r.size.y))
		tb.poly(_spike(c, 9.0), PackedColorArray([SkillTreeArt.STONE[1]]))
		tb.poly(_spike(c.grow_individual(-2.5, -4.0, -2.5, -4.0), 6.0), PackedColorArray([Color("09070b")]))

	## Ink, a bevelled rim (lit left, dark right), the gold face, a gem in the middle.
	func _blade(tb: TriBatch, r: Rect2) -> void:
		tb.poly(_spike(r, 13.0), PackedColorArray([Color("0b0a09")]))
		var rim: Rect2 = r.grow_individual(-2.0, -3.0, -2.0, -3.0)
		var p: PackedVector2Array = _spike(rim, 11.0)
		var light: Color = SkillTreeArt.STONE[2].lightened(0.25 + lit)
		tb.poly(PackedVector2Array([p[0], Vector2(p[0].x, p[3].y), p[4], p[5]]), PackedColorArray([light]))
		tb.poly(PackedVector2Array([p[0], p[1], p[2], p[3]]), PackedColorArray([SkillTreeArt.STONE[1].lightened(lit)]))
		var face: PackedVector2Array = _spike(rim.grow_individual(-4.0, -6.0, -4.0, -6.0), 8.0)
		var cols := PackedColorArray()
		for v: Vector2 in face: cols.append(Color("d9a13a").lerp(Color("8a5414"), clampf((v.y - r.position.y) / r.size.y, 0.0, 1.0)).lightened(lit))
		tb.poly(face, cols)
		var g: Vector2 = r.get_center().round()
		for d: Array in [[11.0, 14.0, Color("0b0a09")], [8.0, 11.0, Color("c2202c")], [4.0, 6.0, Color("ff7a70")]]:
			tb.poly(ChamferBox.diamond(g, float(d[0]), float(d[1])), PackedColorArray([d[2] as Color]))

	## A tall box with a point at the top and at the bottom: top, right shoulder, right foot, bottom, left foot, left shoulder.
	func _spike(b: Rect2, k: float) -> PackedVector2Array:
		var x: float = b.get_center().x
		return PackedVector2Array([Vector2(x, b.position.y), Vector2(b.end.x, b.position.y + k), Vector2(b.end.x, b.end.y - k),
			Vector2(x, b.end.y), Vector2(b.position.x, b.end.y - k), Vector2(b.position.x, b.position.y + k)])
