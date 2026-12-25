@tool
class_name PixelBox
extends StyleBox
## Pixel-gothic frame drawn in code at any size on a grid of `px` layout units, so it never smears when stretched:
## ink outline with cut or chipped corners, a bevelled metal band with nicks, an optional gold trim, a stepped gradient
## fill with stone grain / masonry / molten flecks, carved branching cracks, a two-row top bevel, an engraved inner line,
## iron end caps with rivets (buttons), a bottom lip (the 3D edge of a button) and corner rivets or gothic brackets.

@export var px: float = UiTokens.PX
@export var fill_top: Color = UiTokens.STONE_700
## The stone kit's patch this box is drawn with (StoneSkin); `face_on` tints its face with the fill colours.
@export var skin: String = ""
## What a title ribbon keeps free above and below for its skull and its lace.
const RIBBON_AIR: Vector2 = Vector2(10.0, 20.0)
@export var face_on: bool = false
@export var ring: bool = false
@export var fill_bottom: Color = UiTokens.STONE_900
@export var band: Color = UiTokens.IRON
@export var band_light: Color = UiTokens.IRON_LIGHT
@export var band_dark: Color = UiTokens.IRON_DARK
@export var band_px: int = 2
@export var trim: Color = Color(0, 0, 0, 0)
@export var lip: Color = Color(0, 0, 0, 0)
@export var lip_px: int = 0
@export var inner_light: Color = Color(1, 1, 1, 0.10)
## "none", "rivet" or "bracket".
@export var corners: String = "rivet"
@export var corner_col: Color = UiTokens.GOLD
## Inset look (cards, slots): the bevel is reversed so the surface reads as sunk into its parent.
@export var inset: bool = false
## Texture strengths over the fill (0 = none): stone grain, masonry blocks, molten flecks (lower half).
@export var stone: float = 0.0
@export var masonry: float = 0.0
@export var flecks: float = 0.0
## Carved cracks and nicks in the band (deterministic per size, so they never flicker).
@export var cracks: int = 0
@export var nicks: int = 0
## Corner cut of the outline in art pixels (1 = slight rounding, 2-3 = chipped stone).
@export var chip: int = 1
## Buttons: iron end caps with a rivet, and an engraved line inside the face.
@export var caps: bool = false
@export var engrave: Color = Color(0, 0, 0, 0)
## "box" or "plaque" (a title banner with pointed ends).
@export var shape: String = "box"


func _draw(ci: RID, rect: Rect2) -> void:
	if not skin.is_empty():
		var r := Rect2(rect.position.round(), rect.size.round())
		if skin == "ribbon": r = r.grow_individual(0.0, -RIBBON_AIR.x, 0.0, -RIBBON_AIR.y)
		StoneSkin.draw(ci, "ribbon_s" if skin == "ribbon" else skin, r, fill_top if face_on else Color(0, 0, 0, 0), fill_bottom, 1.0, StoneSkin.PX, band if ring else Color(0, 0, 0, 0))
		return
	var p: float = px
	var r := Rect2(rect.position.snappedf(1.0), rect.size.snappedf(1.0))
	if r.size.x < p * 10.0 or r.size.y < p * 6.0:
		return
	if shape == "plaque":
		_draw_plaque(ci, r, p)
		return
	var rs := RenderingServer
	var rng := RandomNumberGenerator.new()
	rng.seed = int(r.size.x) * 31 + int(r.size.y) * 7 + cracks * 3 + nicks
	var body := Rect2(r.position, Vector2(r.size.x, r.size.y - float(lip_px) * p))
	if lip_px > 0 and lip.a > 0.0:
		_frame_rect(ci, Rect2(r.position + Vector2(0, float(lip_px) * p), body.size), UiTokens.INK, p, chip)
		rs.canvas_item_add_rect(ci, Rect2(r.position + Vector2(p * 2.0, float(lip_px) * p + p), body.size - Vector2(p * 4.0, p * 2.0)), lip)
		rs.canvas_item_add_rect(ci, Rect2(Vector2(r.position.x + p * 2.0, r.end.y - p * 2.0), Vector2(r.size.x - p * 4.0, p)), lip.darkened(0.4))
	_frame_rect(ci, body, UiTokens.INK, p, chip)
	# metal band with bevel
	var b := body.grow(-p)
	var bp: float = float(band_px) * p
	var light: Color = band_dark if inset else band_light
	var dark: Color = band_light if inset else band_dark
	rs.canvas_item_add_rect(ci, b, band)
	rs.canvas_item_add_rect(ci, Rect2(b.position, Vector2(b.size.x, p)), light)
	rs.canvas_item_add_rect(ci, Rect2(b.position, Vector2(p, b.size.y)), light)
	rs.canvas_item_add_rect(ci, Rect2(b.position + Vector2(0, b.size.y - p), Vector2(b.size.x, p)), dark)
	rs.canvas_item_add_rect(ci, Rect2(b.position + Vector2(b.size.x - p, 0), Vector2(p, b.size.y)), dark)
	if chip >= 2:
		for cpos: Vector2 in [b.position, Vector2(b.end.x - p, b.position.y), Vector2(b.position.x, b.end.y - p), b.end - Vector2(p, p)]:
			rs.canvas_item_add_rect(ci, Rect2(cpos, Vector2(p, p)), UiTokens.INK)
	for i: int in range(nicks):   # bites out of the band's outer edge
		var along: float = rng.randf_range(0.12, 0.88)
		var n_len: float = p * float(rng.randi_range(1, 3))
		match i % 4:
			0: rs.canvas_item_add_rect(ci, Rect2(Vector2(b.position.x + along * b.size.x, b.position.y), Vector2(n_len, p)), UiTokens.INK)
			1: rs.canvas_item_add_rect(ci, Rect2(Vector2(b.position.x + along * b.size.x, b.end.y - p), Vector2(n_len, p)), UiTokens.INK)
			2: rs.canvas_item_add_rect(ci, Rect2(Vector2(b.position.x, b.position.y + along * b.size.y), Vector2(p, n_len)), UiTokens.INK)
			3: rs.canvas_item_add_rect(ci, Rect2(Vector2(b.end.x - p, b.position.y + along * b.size.y), Vector2(p, n_len)), UiTokens.INK)
	var inner := b.grow(-bp)
	if trim.a > 0.0:
		_outline(ci, inner, trim, p)
		inner = inner.grow(-p)
	# stepped gradient fill and its textures
	var steps: int = maxi(1, int(inner.size.y / (p * 2.0)))
	var step_h: float = snappedf(inner.size.y / float(steps), p)
	var y: float = inner.position.y
	for i: int in range(steps):
		var h: float = step_h if i < steps - 1 else inner.end.y - y
		rs.canvas_item_add_rect(ci, Rect2(Vector2(inner.position.x, y), Vector2(inner.size.x, h)), fill_top.lerp(fill_bottom, float(i) / float(maxi(1, steps - 1))))
		y += h
	if masonry > 0.0:
		rs.canvas_item_add_texture_rect(ci, inner, PixelTex.bricks().get_rid(), true, Color(1, 1, 1, masonry))
	if stone > 0.0:
		rs.canvas_item_add_texture_rect(ci, inner, PixelTex.speckle().get_rid(), true, Color(1, 1, 1, stone))
	if flecks > 0.0:
		var low := Rect2(inner.position + Vector2(0, snappedf(inner.size.y * 0.45, p)), Vector2(inner.size.x, inner.size.y - snappedf(inner.size.y * 0.45, p)))
		rs.canvas_item_add_texture_rect(ci, low, PixelTex.flecks().get_rid(), true, Color(1, 1, 1, flecks))
	for c: int in range(cracks):
		_crack(ci, inner, p, rng, c)
	if inner_light.a > 0.0:
		var hl_y: float = inner.end.y - p if inset else inner.position.y
		rs.canvas_item_add_rect(ci, Rect2(Vector2(inner.position.x, hl_y), Vector2(inner.size.x, p)), inner_light)
		if not inset:
			rs.canvas_item_add_rect(ci, Rect2(Vector2(inner.position.x, hl_y + p), Vector2(inner.size.x, p)), Color(inner_light, inner_light.a * 0.45))
	var face := inner
	if caps and inner.size.x > p * 16.0:
		var cw: float = p * 4.0
		for cx: float in [inner.position.x, inner.end.x - cw]:
			var cap := Rect2(Vector2(cx, inner.position.y), Vector2(cw, inner.size.y))
			for j: int in range(int(cap.size.y / p)):
				var col: Color = UiTokens.IRON_LIGHT.lerp(UiTokens.IRON_DARK, float(j) / maxf(1.0, cap.size.y / p - 1.0))
				rs.canvas_item_add_rect(ci, Rect2(cap.position + Vector2(0, float(j) * p), Vector2(cw, p)), col)
			var seam_x: float = cap.end.x if cx == inner.position.x else cap.position.x - p
			rs.canvas_item_add_rect(ci, Rect2(Vector2(seam_x, cap.position.y), Vector2(p, cap.size.y)), UiTokens.INK)
			var rv := Vector2(cap.position.x + p, snappedf(cap.position.y + cap.size.y * 0.5 - p, p))
			rs.canvas_item_add_rect(ci, Rect2(rv, Vector2(p * 2.0, p * 2.0)), UiTokens.IRON_DARK.darkened(0.3))
			rs.canvas_item_add_rect(ci, Rect2(rv, Vector2(p, p)), UiTokens.IRON_LIGHT.lightened(0.3))
		face = Rect2(inner.position + Vector2(cw + p, 0), Vector2(inner.size.x - (cw + p) * 2.0, inner.size.y))
	if engrave.a > 0.0 and face.size.y > p * 8.0:
		_outline(ci, face.grow(-p * 2.0), engrave, p)
	match corners:
		"rivet":
			for cpos: Vector2 in [b.position, Vector2(b.end.x - bp, b.position.y), Vector2(b.position.x, b.end.y - bp), b.end - Vector2(bp, bp)]:
				var c0: Vector2 = cpos + Vector2(maxf(0.0, bp - p * 2.0) * 0.5, maxf(0.0, bp - p * 2.0) * 0.5)
				rs.canvas_item_add_rect(ci, Rect2(c0, Vector2(p * 2.0, p * 2.0)), corner_col.darkened(0.45))
				rs.canvas_item_add_rect(ci, Rect2(c0, Vector2(p, p)), corner_col.lightened(0.35))
		"bracket":
			var arm: float = p * 5.0
			for sx: float in [1.0, -1.0]:
				for sy: float in [1.0, -1.0]:
					var o := Vector2(inner.position.x if sx > 0.0 else inner.end.x - p, inner.position.y if sy > 0.0 else inner.end.y - p)
					rs.canvas_item_add_rect(ci, Rect2(Vector2(o.x if sx > 0.0 else o.x - arm + p, o.y), Vector2(arm, p)), corner_col)
					rs.canvas_item_add_rect(ci, Rect2(Vector2(o.x, o.y if sy > 0.0 else o.y - arm + p), Vector2(p, arm)), corner_col)
					rs.canvas_item_add_rect(ci, Rect2(o + Vector2(p * 2.0 * sx, p * 2.0 * sy), Vector2(p, p)), corner_col.lightened(0.4))


## A carved crack from the top or bottom edge: two pixels wide near its mouth, tapering, with a lit chiselled edge,
## a faint shadow on the other side and one branch.
func _crack(ci: RID, inner: Rect2, p: float, rng: RandomNumberGenerator, idx: int) -> void:
	var cols: int = int(inner.size.x / p)
	var rows: int = int(inner.size.y / p)
	if cols < 8 or rows < 6:
		return
	var dark: Color = fill_bottom.darkened(0.65)
	var lit: Color = Color(fill_top.lightened(0.3), 0.6)
	var shadow: Color = Color(0, 0, 0, 0.22)
	var from_top: bool = idx % 2 == 0
	var x: int = rng.randi_range(int(cols * 0.08), int(cols * 0.3)) if idx % 4 < 2 else rng.randi_range(int(cols * 0.7), int(cols * 0.92))
	var yy: int = 0 if from_top else rows - 1
	var dy: int = 1 if from_top else -1
	var length: int = rng.randi_range(6, maxi(7, mini(16, int(rows * 0.6))))
	var branch_at: int = length / 2
	var bx: int = -1
	var by: int = 0
	for k: int in range(length):
		var cell := func(cx: int, cy: int, col: Color) -> void:
			if cx >= 0 and cx < cols and cy >= 0 and cy < rows:
				RenderingServer.canvas_item_add_rect(ci, Rect2(inner.position + Vector2(float(cx), float(cy)) * p, Vector2(p, p)), col)
		cell.call(x - 1, yy, shadow)
		cell.call(x, yy, dark)
		if k < length / 3:
			cell.call(x + 1, yy, dark)
			cell.call(x + 2, yy, lit)
		else:
			cell.call(x + 1, yy, lit)
		if k == branch_at:
			bx = x
			by = yy
		yy += dy
		x = clampi(x + rng.randi_range(-1, 1), 1, cols - 3)
	if bx >= 0:
		var sx: int = 1 if rng.randf() < 0.5 else -1
		for k: int in range(length / 2):
			bx += sx
			by += dy if k % 2 == 0 else 0
			if bx < 1 or bx > cols - 2 or by < 0 or by >= rows:
				break
			RenderingServer.canvas_item_add_rect(ci, Rect2(inner.position + Vector2(float(bx), float(by)) * p, Vector2(p, p)), dark)
			RenderingServer.canvas_item_add_rect(ci, Rect2(inner.position + Vector2(float(bx), float(by + 1)) * p, Vector2(p, p)), Color(lit, 0.35))


## Filled rect whose corners are cut by `cut` art pixels in steps (1 = chunky rounding, 2-3 = chipped stone).
static func _frame_rect(ci: RID, r: Rect2, col: Color, p: float, cut: int = 1) -> void:
	var rs := RenderingServer
	var n: int = maxi(1, cut)
	var c: float = float(n) * p
	rs.canvas_item_add_rect(ci, Rect2(r.position + Vector2(c, 0), Vector2(r.size.x - c * 2.0, r.size.y)), col)
	for i: int in range(n):
		var inset_y: float = float(n - i) * p
		for x: float in [r.position.x + float(i) * p, r.end.x - float(i + 1) * p]:
			rs.canvas_item_add_rect(ci, Rect2(Vector2(x, r.position.y + inset_y), Vector2(p, r.size.y - inset_y * 2.0)), col)


static func _outline(ci: RID, r: Rect2, col: Color, p: float) -> void:
	var rs := RenderingServer
	rs.canvas_item_add_rect(ci, Rect2(r.position, Vector2(r.size.x, p)), col)
	rs.canvas_item_add_rect(ci, Rect2(Vector2(r.position.x, r.end.y - p), Vector2(r.size.x, p)), col)
	rs.canvas_item_add_rect(ci, Rect2(r.position, Vector2(p, r.size.y)), col)
	rs.canvas_item_add_rect(ci, Rect2(Vector2(r.end.x - p, r.position.y), Vector2(p, r.size.y)), col)


## Title banner: an ink-edged hexagon with pointed ends, gold rim and a stepped fill.
func _draw_plaque(ci: RID, r: Rect2, p: float) -> void:
	var rows: int = int(r.size.y / p)
	var mid: float = float(rows - 1) * 0.5
	for k: int in range(3):
		for j: int in range(k, rows - k):
			var ins: float = (absf(float(j) - mid) + float(k)) * p
			var col: Color = UiTokens.INK if k == 0 else trim
			if k == 2:
				col = fill_top.lerp(fill_bottom, float(j - k) / float(maxi(1, rows - 2 * k - 1)))
				if j == k:
					col = col.lightened(0.25)
			RenderingServer.canvas_item_add_rect(ci, Rect2(Vector2(r.position.x + ins, r.position.y + float(j) * p), Vector2(r.size.x - ins * 2.0, p)), col)
	if stone > 0.0:
		var core := Rect2(r.position + Vector2(r.size.y * 0.5, p * 3.0), Vector2(r.size.x - r.size.y, r.size.y - p * 6.0))
		RenderingServer.canvas_item_add_texture_rect(ci, core, PixelTex.speckle().get_rid(), true, Color(1, 1, 1, stone))


## The variants every screen uses.
static func make(kind: String) -> PixelBox:
	return PixelKinds.make(kind)
