class_name TriBatch
extends RefCounted
## Collects convex shapes and lines into ONE triangle array, so a frame made of many of them is one draw call: the 2D renderer never
## batches polygons, and an antialiased polyline alone is three draws. `polyline` copies the engine's antialiased line (a solid core
## and a 1.25 px feather centred on each edge, mitred joints).

const FEATHER: float = 1.25
const PAD: int = 2                            # the grain tile's own edge repeated around it, so a filtered texel never bleeds

static var _sheet: ImageTexture = null        # the stone grain (PixelTex.speckle) and a white block for the plain shapes
static var _tile: float = 0.0
static var _white: Vector2 = Vector2.ZERO

var _pts := PackedVector2Array()
var _cols := PackedColorArray()
var _idx := PackedInt32Array()
var _uvs := PackedVector2Array()


## A convex polygon: one colour, or one per point.
func poly(pts: PackedVector2Array, cols: PackedColorArray) -> void:
	var n: int = pts.size()
	if n < 3:
		return
	var base: int = _pts.size()
	_pts.append_array(pts)
	if cols.size() == n:
		_cols.append_array(cols)
	else:
		for i: int in n: _cols.append(cols[0])
	for i: int in n: _uvs.append(_white)
	for i: int in range(1, n - 1):
		_idx.append(base); _idx.append(base + i); _idx.append(base + i + 1)


## The stone grain over `r`, tiled from its top left corner, as quads of this same batch.
func grain(r: Rect2, tint: Color) -> void:
	var size: float = float(_sheet.get_width())
	var y: float = r.position.y
	while y < r.end.y - 0.01:
		var h: float = minf(_tile, r.end.y - y)
		var x: float = r.position.x
		while x < r.end.x - 0.01:
			var w: float = minf(_tile, r.end.x - x)
			var base: int = _pts.size()
			for c: Vector2 in [Vector2.ZERO, Vector2(w, 0.0), Vector2(w, h), Vector2(0.0, h)]:
				_pts.append(Vector2(x, y) + c); _cols.append(tint); _uvs.append((Vector2(PAD, PAD) + c) / size)
			for i: int in [0, 1, 2, 0, 2, 3]: _idx.append(base + i)
			x += _tile
		y += _tile


static func _make_sheet() -> void:
	var src: Image = PixelTex.speckle().get_image()
	var n: int = src.get_width()
	var img: Image = Image.create(n + PAD * 2 + 8, n + PAD * 2 + 8, false, Image.FORMAT_RGBA8)
	for y: int in n + PAD * 2:
		for x: int in n + PAD * 2:
			img.set_pixel(x, y, src.get_pixel(posmod(x - PAD, n), posmod(y - PAD, n)))
	img.fill_rect(Rect2i(n + PAD * 2, n + PAD * 2, 8, 8), Color.WHITE)
	_sheet = ImageTexture.create_from_image(img)
	_tile = float(n)
	_white = Vector2.ONE * (float(n + PAD * 2) + 4.0) / float(img.get_width())


func _init() -> void:
	if _sheet == null: _make_sheet()


func rect(r: Rect2, col: Color) -> void:
	poly(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]), PackedColorArray([col]))


## A line through `pts`, antialiased unless `feather` is 0; closed when the last point repeats the first.
func polyline(pts: PackedVector2Array, col: Color, width: float, feather: float = FEATHER) -> void:
	var n: int = pts.size()
	if n < 2:
		return
	var closed: bool = n > 2 and pts[0].is_equal_approx(pts[n - 1])
	var half: float = width * 0.5
	var border: float = minf(width, feather) * 0.5
	var clear := Color(col, 0.0)
	var base: int = _pts.size()
	for i: int in n:
		var before: Vector2 = _dir(pts, i - 1, closed)
		var after: Vector2 = _dir(pts, i, closed)
		if before == Vector2.ZERO: before = after
		if after == Vector2.ZERO: after = before
		var nb := Vector2(-before.y, before.x)
		var na := Vector2(-after.y, after.x)
		var m: Vector2 = (nb + na).normalized()
		if m == Vector2.ZERO: m = na
		var off: Vector2 = m / maxf(0.25, m.dot(na))   # the mitre keeps the width through the corner
		_pts.append(pts[i] + off * (half + border)); _cols.append(clear)
		_pts.append(pts[i] + off * (half - border)); _cols.append(col)
		_pts.append(pts[i] - off * (half - border)); _cols.append(col)
		_pts.append(pts[i] - off * (half + border)); _cols.append(clear)
	for i: int in n * 4: _uvs.append(_white)
	for i: int in range(n - 1):
		var a: int = base + i * 4
		for k: int in 3:
			_idx.append(a + k); _idx.append(a + k + 1); _idx.append(a + k + 5)
			_idx.append(a + k); _idx.append(a + k + 5); _idx.append(a + k + 4)


## The direction of segment `i` (from point i to i + 1); zero past an open end.
func _dir(pts: PackedVector2Array, i: int, closed: bool) -> Vector2:
	var segs: int = pts.size() - 1
	if i < 0 or i >= segs:
		if not closed: return Vector2.ZERO
		i = posmod(i, segs)
	return (pts[i + 1] - pts[i]).normalized()


## Draws what was collected on `ci` and starts empty again.
func flush(ci: RID) -> void:
	if not _idx.is_empty():
		RenderingServer.canvas_item_add_triangle_array(ci, _idx, _pts, _cols, _uvs, PackedInt32Array(), PackedFloat32Array(), _sheet.get_rid())
	_pts = PackedVector2Array(); _cols = PackedColorArray(); _idx = PackedInt32Array(); _uvs = PackedVector2Array()
