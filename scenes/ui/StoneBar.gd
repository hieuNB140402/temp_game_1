class_name StoneBar
extends StyleBox
## Every progress bar of the game (the owner's picture, 2026-12-23): `lit` false is the frame, a slim bronze and steel rail with corner
## plates and studs over a dark trough; `lit` true is the molten fill in the bar's own colour, dark where it starts and white hot at its
## tip, with cracks. The frame reaches a little outside the control (`inset` is where the fill starts inside it), so a bar keeps its
## height and its fill. A mirrored bar fills from the right. Art: art_src/ui_stone/make_bar.py, on the stone kit's sheet.

const CRACKS := Rect2(280, 606, 96, 20)
const CRUST := Rect2(0, 628, 96, 20)
const WHITE := Vector2(100, 630)
const PX: float = 2.0
const RAIL: float = 5.0        # the frame's rail, in art pixels (2 for a thin bar)
const THIN_H: float = 20.0     # a bar lower than this has the thin frame

@export var lit: bool = false
@export var top: Color = UiTokens.EMBER_LIGHT
@export var bottom: Color = UiTokens.EMBER
@export var inset: float = 3.0
@export var mirror: bool = false


static func frame(inset_px: float, mirrored: bool = false) -> StoneBar:
	var b := StoneBar.new()
	b.inset = inset_px; b.mirror = mirrored
	return b


static func fill(top_col: Color, bottom_col: Color, inset_px: float, mirrored: bool = false) -> StoneBar:
	var b: StoneBar = frame(inset_px, mirrored)
	b.lit = true; b.top = top_col; b.bottom = bottom_col
	return b


## Both faces of `bar` at once.
static func dress(bar: ProgressBar, top_col: Color, bottom_col: Color, inset_px: float, mirrored: bool = false) -> void:
	bar.add_theme_stylebox_override("background", frame(inset_px, mirrored))
	bar.add_theme_stylebox_override("fill", fill(top_col, bottom_col, inset_px, mirrored))


func _draw(ci: RID, rect: Rect2) -> void:
	var r := Rect2(rect.position.round(), rect.size.round())
	if lit:
		_molten(ci, r.grow(-inset))
		return
	var low: bool = r.size.y < THIN_H
	var out: float = (2.0 if low else RAIL) * PX - inset   # the rail ends where the fill starts
	StoneSkin.draw(ci, ("thin" if low else "bar") + ("_r" if mirror else ""), r.grow(out))


func _molten(ci: RID, r: Rect2) -> void:
	if r.size.x < 1.0 or r.size.y < 2.0:
		return
	var b := Batch.new()
	var w: float = r.size.x
	var h: float = r.size.y
	var dark: Color = bottom.darkened(0.4)
	var hot: Color = top.lightened(0.35)
	var white: Color = top.lightened(0.75)
	var row: float = PX if h >= 14.0 else 1.0
	var stops: Array = [[0.0, dark], [0.5, bottom], [0.9, bottom.lerp(top, 0.7)], [1.0, top]]
	for i: int in stops.size() - 1:
		b.quad(_at(r, w * float(stops[i][0]), w * float(stops[i + 1][0]), 0.0, h), WHITE, WHITE, _pair(stops[i][1], stops[i + 1][1]))
	var rows: float = minf(CRACKS.size.y, floorf(h / PX))
	if h >= 14.0:
		_tile(b, r, CRUST, rows, Color(0, 0, 0, 0.95), Color(0, 0, 0, 0.45))
	var core: float = minf(w * 0.45, h * 3.6)                          # the fire running into the tip, brightest along the middle
	var mid: float = snappedf(h * 0.5, 1.0)
	for k: Array in [[0.3, 0.55], [0.12, 0.7]]:
		b.quad(_at(r, w - core * float(k[1]) * 1.4, w, mid - h * float(k[0]), mid + h * float(k[0])), WHITE, WHITE, _pair(Color(hot, 0.0), Color(hot, k[1])))
	b.quad(_at(r, 0.0, w, 0.0, row), WHITE, WHITE, _pair(Color(top, 0.3), Color(hot, 0.5)))   # the rim of the melt
	b.quad(_at(r, 0.0, w, h - row, h), WHITE, WHITE, _pair(Color(0, 0, 0, 0.35), Color(0, 0, 0, 0.2)))
	if h >= 14.0:
		_tile(b, r, CRACKS, rows, Color(top, 0.55), Color(hot, 0.95))
		if w > 40.0:                                                   # a glint near the start
			b.quad(_at(r, 6.0, 14.0, row * 2.0, row * 3.0), WHITE, WHITE, _pair(Color(1, 1, 1, 0.45), Color(1, 1, 1, 0.45)))
			b.quad(_at(r, 14.0, 36.0, row * 2.0, row * 3.0), WHITE, WHITE, _pair(Color(1, 1, 1, 0.22), Color(1, 1, 1, 0.12)))
	b.quad(_at(r, maxf(0.0, w - 4.0), w, 0.0, h), WHITE, WHITE, _pair(Color(hot, 0.6), Color(hot, 0.9)))
	b.quad(_at(r, maxf(0.0, w - 10.0), w, mid - h * 0.2, mid + h * 0.2), WHITE, WHITE, _pair(Color(white, 0.5), Color(white, 1.0)))   # the white hot tip
	b.flush(ci)


## A texture of the fill, repeated along it, tinted from `c0` at the start to `c1` at the tip.
func _tile(b: Batch, r: Rect2, art: Rect2, rows: float, c0: Color, c1: Color) -> void:
	var w: float = r.size.x
	var x: float = 0.0
	while x < w:
		var part: float = minf(art.size.x * PX, w - x)
		b.quad(_at(r, x, x + part, 0.0, rows * PX), art.position, art.position + Vector2(part / PX, rows), _pair(c0.lerp(c1, x / w), c0.lerp(c1, (x + part) / w)))
		x += part


## A piece of the fill from `x0` to `x1` counted from where the bar starts; its width is negative when mirrored.
func _at(r: Rect2, x0: float, x1: float, y0: float, y1: float) -> Rect2:
	if mirror:
		return Rect2(r.end.x - x0, r.position.y + y0, x0 - x1, y1 - y0)
	return Rect2(r.position.x + x0, r.position.y + y0, x1 - x0, y1 - y0)


static func _pair(a: Color, b: Color) -> PackedColorArray:
	return PackedColorArray([a, b])


## Textured, shaded quads on the kit's sheet, in one draw call.
class Batch:
	var pts := PackedVector2Array()
	var uvs := PackedVector2Array()
	var cols := PackedColorArray()
	var idx := PackedInt32Array()

	func quad(q: Rect2, uv0: Vector2, uv1: Vector2, c: PackedColorArray) -> void:
		var n: int = pts.size()
		pts.append(q.position); pts.append(q.position + Vector2(q.size.x, 0.0)); pts.append(q.position + q.size); pts.append(q.position + Vector2(0.0, q.size.y))
		uvs.append(uv0); uvs.append(Vector2(uv1.x, uv0.y)); uvs.append(uv1); uvs.append(Vector2(uv0.x, uv1.y))
		cols.append(c[0]); cols.append(c[1]); cols.append(c[1]); cols.append(c[0])
		for i: int in [0, 1, 2, 0, 2, 3]: idx.append(n + i)

	func flush(ci: RID) -> void:
		var tex: Texture2D = StoneSkin.sheet()
		var size: Vector2 = tex.get_size()
		for i: int in uvs.size(): uvs[i] /= size
		RenderingServer.canvas_item_add_triangle_array(ci, idx, pts, cols, uvs, PackedInt32Array(), PackedFloat32Array(), tex.get_rid())
