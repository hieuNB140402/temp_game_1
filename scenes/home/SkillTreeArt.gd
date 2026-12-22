class_name SkillTreeArt
extends RefCounted
## The skill screen's drawn parts (the owner's mock-up, 2026-12-22): the sky with the blood moon and the castle, the title plaque, the
## arrows between skills, and where the skill pictures live. Everything is drawn once, on its own art-pixel grid.

const DIR: String = "res://assets/sprites/ui/skills/"
const AVATAR: String = "res://assets/sprites/ui/avatars/%s.png"
const P: float = 4.0                       # one art pixel of the scenery
const STONE: Array[Color] = [Color("0b090e"), Color("4a3a42"), Color("8b6f70"), Color("211820")]   # ink, body, lit edge, shade
const GOLD: Array[Color] = [Color("ffe9a0"), Color("f0a93c"), Color("8a4a14")]
const BLOOD: Array[Color] = [Color("ff9a8a"), Color("e02a3a"), Color("6a0f1c")]


## The skill's picture: the wide one of a card (`small`) or the big one of the detail panel; null until it exists.
static func picture(skill_id: String, small: bool) -> Texture2D:
	var path: String = DIR + skill_id + ("_s" if small else "") + ".png"
	return load(path) as Texture2D if ResourceLoader.exists(path) else null


static func picture_rect(tex: Texture2D) -> TextureRect:
	var t := TextureRect.new()
	t.texture = tex
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


static func gem(tb: TriBatch, c: Vector2, w: float, h: float, col: Array[Color] = BLOOD) -> void:
	tb.poly(ChamferBox.diamond(c, w + 5.0, h + 6.0), PackedColorArray([STONE[0]]))
	tb.poly(ChamferBox.diamond(c, w + 2.0, h + 3.0), PackedColorArray([STONE[2]]))
	tb.poly(ChamferBox.diamond(c, w, h), PackedColorArray([col[1]]))
	tb.poly(PackedVector2Array([c + Vector2(0, -h), c + Vector2(0, h), c + Vector2(-w, 0)]), PackedColorArray([col[2]]))
	tb.poly(ChamferBox.diamond(c + Vector2(w * 0.1, -h * 0.25), w * 0.32, h * 0.32), PackedColorArray([col[0]]))


## The arrow from a skill down to the one it opens: gold once the upper skill is open, cold stone before.
static func arrow(tb: TriBatch, a: Vector2, b: Vector2, open: bool) -> void:
	var c: Array[Color] = GOLD if open else ([Color("8d8398"), Color("5a5166"), Color("2c2634")] as Array[Color])
	tb.rect(Rect2(a.x - 6.0, a.y, 12.0, b.y - a.y), STONE[0])
	tb.rect(Rect2(a.x - 3.0, a.y, 6.0, b.y - a.y), c[1])
	tb.rect(Rect2(a.x - 3.0, a.y, 2.0, b.y - a.y), c[0])
	tb.rect(Rect2(a.x - 9.0, a.y, 18.0, 7.0), STONE[0])
	tb.rect(Rect2(a.x - 6.0, a.y, 12.0, 4.0), c[1])
	for h: Array in [[15.0, 0.0, STONE[0]], [10.0, 4.0, c[1]], [4.0, 7.0, c[0]]]:   # the head, pointing down
		tb.poly(PackedVector2Array([Vector2(a.x - float(h[0]), b.y - 18.0 + float(h[1]) * 0.6), Vector2(a.x + float(h[0]), b.y - 18.0 + float(h[1]) * 0.6), Vector2(a.x, b.y - float(h[1]))]), PackedColorArray([h[2] as Color]))


## A picture's frame, laid over its edges.
static func over(kind: String) -> Panel:
	var p := Panel.new()
	p.add_theme_stylebox_override("panel", StoneFrame.make(kind + "_open"))
	p.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p


## A big button inside the thorned plaque of the mock-up.
static func big_button(row: Control, handler: Callable, role: String, w: float) -> Button:
	var pl := Plaque.new()
	pl.gem_on = false
	pl.custom_minimum_size = Vector2(w, 132.0)
	pl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(pl)
	var b := Button.new()
	b.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	b.offset_left = 72.0; b.offset_right = -72.0; b.offset_top = 14.0; b.offset_bottom = -14.0
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 30)
	ButtonKit.style(b, role)
	b.pressed.connect(handler)
	pl.add_child(b)
	return b


static func branch_color(tree: Dictionary, branch_id: String) -> Color:
	for b: Dictionary in tree.get("branches", []):
		if str(b.get("id", "")) == branch_id: return Color.html(str(b.get("color", "#CCCCCC")))
	return Color(0.8, 0.8, 0.8)


## The sky behind the header: a gradient, the blood moon, two rows of castle towers and a fade into the stone below.
class NightSky extends Control:
	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var tb := TriBatch.new()
		var p: float = SkillTreeArt.P
		var bands: int = 12
		for i: int in range(bands):
			tb.rect(Rect2(0, size.y * float(i) / bands, size.x, size.y / bands + 1.0), Color("0e0a16").lerp(Color("4a1a34"), float(i) / bands))
		var c := Vector2(roundf(size.x * 0.87 / p) * p, roundf(size.y * 0.6 / p) * p)
		var rows: int = 26
		for halo: int in range(3):
			tb.poly(_disc(c, (float(rows) + 7.0 + 6.0 * halo) * p), PackedColorArray([Color("d8304a", 0.09)]))
		for j: int in range(-rows, rows):
			var half: float = roundf(sqrt(maxf(0.0, float(rows * rows) - (j + 0.5) * (j + 0.5)))) * p
			tb.rect(Rect2(c.x - half, c.y + j * p, half * 2.0, p), Color("c22c42"))
			tb.rect(Rect2(c.x - half, c.y + j * p, half * 1.55, p), Color("e8485a"))
		var rng := RandomNumberGenerator.new()
		rng.seed = 4
		for i: int in range(26):
			var at := Vector2.from_angle(rng.randf() * TAU) * sqrt(rng.randf()) * 20.0
			tb.rect(Rect2(c + at.round() * p, Vector2(rng.randi_range(2, 7), rng.randi_range(1, 2)) * p), Color("a11f36"))
		for layer: Array in [[Color("5a1f3a"), 0.62, 17.0, 11], [Color("2c1226"), 0.78, 23.0, 5], [Color("120a14"), 0.94, 31.0, 8]]:
			rng.seed = int(layer[3])
			var x: float = -20.0
			while x < size.x:
				var w: float = roundf(rng.randf_range(4.0, 11.0)) * p
				var top: float = roundf((size.y * float(layer[1]) - rng.randf_range(0.0, float(layer[2])) * p) / p) * p
				tb.rect(Rect2(x, top, w, size.y - top), layer[0] as Color)
				var spire: int = int(w / p / 2.0)
				if rng.randf() < 0.55:   # a pointed roof, one art pixel a step
					for s: int in range(spire): tb.rect(Rect2(x + s * p, top - (s + 1) * 2.0 * p, w - 2.0 * s * p, 2.0 * p), layer[0] as Color)
				elif rng.randf() < 0.6:  # battlements
					for s: int in range(0, int(w / p), 2): tb.rect(Rect2(x + s * p, top - p, p, p), layer[0] as Color)
				if float(layer[1]) > 0.7 and w > 6.0 * p and rng.randf() < 0.5: tb.rect(Rect2(x + w * 0.5, top + 4.0 * p, p, 2.0 * p), Color("ff8a4a", 0.8))
				x += w + roundf(rng.randf_range(0.0, 3.0)) * p
		for i: int in range(16): tb.rect(Rect2(0, size.y - (16 - i) * 6.0, size.x, 6.0), Color("0c090f", (i + 1) / 16.0))
		tb.flush(get_canvas_item())

	func _disc(c: Vector2, r: float) -> PackedVector2Array:
		var pts := PackedVector2Array()
		for i: int in 36: pts.append(c + Vector2.from_angle(TAU * i / 36.0) * r)
		return pts


## A plaque with pointed ends and thorns, a red gem on top: the screen's title. `gem_on` false: the frame around the big buttons.
class Plaque extends Control:
	var gem_on: bool = true

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		StoneFrame.make("plaque" if gem_on else "plate").draw(get_canvas_item(), Rect2(Vector2(30.0, 0.0), size - Vector2(60.0, 0.0)))
		if not gem_on: return
		var tb := TriBatch.new()
		SkillTreeArt.gem(tb, Vector2(size.x * 0.5, 0.0), 17.0, 26.0)
		tb.flush(get_canvas_item())
