class_name StoneSkin
extends RefCounted
## The stone interface kit (the owner's seven pieces, 2026-12-23): draws one patch of assets/sprites/ui/stone_kit.png at any size. The
## corners keep their shape and the marked columns and rows repeat, whole art pixels at a time, so nothing is ever stretched or
## smeared. A patch with a face layer takes a colour (a button's role, an item's rank). Everything is one draw call.
## art_src/ui_stone/make_stone.py cuts the sheet and prints PATCH; make_bar.py adds the progress bars, make_ribbon.py the title ribbon with short ends.

const SHEET: String = "res://assets/sprites/ui/stone_kit.png"
const PX: float = 2.0                          # one art pixel, in layout units
const NEUTRAL: float = 0.62                    # the grey of a face that comes out as the colour asked for
## name -> [place in the sheet, columns that repeat, rows that repeat, what lies outside the box (left, top, right, bottom), offset of the face layer or 0]
const PATCH: Dictionary = {
	"panel": [Rect2i(0, 0, 256, 146), [[66, 190]], [[62, 83]], Vector4(0, 0, 0, 0), 0],
	"ribbon": [Rect2i(0, 148, 256, 57), [[64, 84], [171, 191]], [[26, 27]], Vector4(31, 11, 31, 15), 0],
	"ribbon_s": [Rect2i(0, 650, 234, 57), [[53, 73], [160, 180]], [[26, 27]], Vector4(20, 11, 20, 15), 0],   # its ends tucked in (make_ribbon.py)
	"button": [Rect2i(0, 207, 112, 41), [[22, 90]], [[17, 18], [22, 23]], Vector4(0, 0, 0, 0), 114],
	"small": [Rect2i(0, 250, 100, 30), [[16, 84]], [[12, 13]], Vector4(0, 0, 0, 0), 102],
	"slot": [Rect2i(0, 282, 120, 118), [[29, 48], [72, 91]], [[29, 48], [71, 90]], Vector4(0, 0, 0, 0), 122],
	"card": [Rect2i(0, 402, 100, 100), [[16, 84]], [[16, 84]], Vector4(0, 0, 0, 0), 102],
	"frame": [Rect2i(0, 504, 100, 100), [[16, 84]], [[16, 84]], Vector4(0, 0, 0, 0), 102],
	"bar": [Rect2i(0, 606, 76, 17), [[8, 24], [52, 68]], [[8, 9]], Vector4(1, 2, 1, 2), 0],   # the progress bars (StoneBar, make_bar.py)
	"bar_r": [Rect2i(78, 606, 76, 17), [[8, 24], [52, 68]], [[8, 9]], Vector4(1, 2, 1, 2), 0],
	"thin": [Rect2i(156, 606, 60, 9), [[4, 20], [40, 56]], [[4, 5]], Vector4(1, 1, 1, 1), 0],
	"thin_r": [Rect2i(218, 606, 60, 9), [[4, 20], [40, 56]], [[4, 5]], Vector4(1, 1, 1, 1), 0],
}

const RIBBON: Vector2 = Vector2(154.0, 31.0)     # the ribbon without its ends, in art pixels: the narrowest it goes, and its height

static var _tex: Texture2D = null


## Draws `kind` over `r`. `top` / `bottom`: the face colour (alpha 0 keeps the stone of the sheet); `light` multiplies the frame;
## `ring` is the line along the inside of the frame (an item's rank, a picked card).
static func draw(ci: RID, kind: String, r: Rect2, top: Color = Color(0, 0, 0, 0), bottom: Color = Color(0, 0, 0, 0), light: float = 1.0, px: float = PX, ring: Color = Color(0, 0, 0, 0)) -> void:
	if r.size.x < 4.0 or r.size.y < 4.0:
		return
	sheet()
	var p: Array = PATCH[kind]
	var src: Rect2i = p[0]
	var o: Vector4 = p[3]
	var gx: Array = p[1]
	var gy: Array = p[2]
	if kind.begins_with("ribbon"): r = ribbon_rect(r); px = r.size.y / RIBBON.y
	var body := Vector2(float(src.size.x) - o.x - o.z, float(src.size.y) - o.y - o.w)
	var least := Vector2(body.x - _grow(gx), body.y - _grow(gy))
	var k: float = minf(px, minf(r.size.x / least.x, r.size.y / least.y))   # a box smaller than the corners: the whole patch shrinks
	var out := Rect2(r.position - Vector2(o.x, o.y) * k, r.size + Vector2(o.x + o.z, o.y + o.w) * k)
	var xs: Array[Vector4] = _cells(src.size.x, gx, out.size.x, k)
	var ys: Array[Vector4] = _cells(src.size.y, gy, out.size.y, k)
	var pts := PackedVector2Array()
	var uvs := PackedVector2Array()
	var cols := PackedColorArray()
	var idx := PackedInt32Array()
	var frame := Color(light, light, light, 1.0)
	var layers: Array = [[0.0, frame, frame]]
	if int(p[4]) > 0 and top.a > 0.0:
		layers.append([float(p[4]), Color(top.r / NEUTRAL, top.g / NEUTRAL, top.b / NEUTRAL, top.a), Color(bottom.r / NEUTRAL, bottom.g / NEUTRAL, bottom.b / NEUTRAL, bottom.a)])
	if int(p[4]) > 0 and ring.a > 0.0:
		layers.append([float(p[4]) * 2.0, ring, ring])
	var dims: Vector2 = _tex.get_size()
	for l: Array in layers:
		var from := Vector2(src.position) + Vector2(float(l[0]), 0.0)
		for y: Vector4 in ys:
			var ca: Color = (l[1] as Color).lerp(l[2] as Color, y.x / out.size.y)
			var cb: Color = (l[1] as Color).lerp(l[2] as Color, y.y / out.size.y)
			for x: Vector4 in xs:
				var b: int = pts.size()
				pts.append(out.position + Vector2(x.x, y.x)); pts.append(out.position + Vector2(x.y, y.x))
				pts.append(out.position + Vector2(x.y, y.y)); pts.append(out.position + Vector2(x.x, y.y))
				uvs.append((from + Vector2(x.z, y.z)) / dims); uvs.append((from + Vector2(x.w, y.z)) / dims)
				uvs.append((from + Vector2(x.w, y.w)) / dims); uvs.append((from + Vector2(x.z, y.w)) / dims)
				cols.append(ca); cols.append(ca); cols.append(cb); cols.append(cb)
				for i: int in [0, 1, 2, 0, 2, 3]: idx.append(b + i)
	RenderingServer.canvas_item_add_triangle_array(ci, idx, pts, cols, uvs, PackedInt32Array(), PackedFloat32Array(), _tex.get_rid())


## The title ribbon is never drawn taller than its art: its split ends and its lace would be pulled out of shape. It takes the largest whole pixel that fits
## the height asked for, stands in the middle of it, and only grows to the sides (never narrower than its two corners and its skull need).
static func ribbon_rect(r: Rect2) -> Rect2:
	var k: float = maxf(1.0, floorf(r.size.y / RIBBON.y))
	if r.size.x < RIBBON.x * k and RIBBON.y * (k - 1.0) > r.size.y * 0.75: k -= 1.0   # a little smaller rather than wider than its place
	var s := Vector2(maxf(r.size.x, RIBBON.x * k), RIBBON.y * k)
	return Rect2((r.get_center() - s * 0.5).round(), s)


static func sheet() -> Texture2D:
	if _tex == null: _tex = load(SHEET) as Texture2D
	return _tex


static func _grow(spans: Array) -> float:
	var n: float = 0.0
	for s: Array in spans: n += float(s[1]) - float(s[0])
	return n


## One axis cut into pieces: (from, to) on the screen and (from, to) in the patch. The spans share the free room; each repeats its art.
static func _cells(length: int, spans: Array, want: float, k: float) -> Array[Vector4]:
	var res: Array[Vector4] = []
	var room: float = maxf(0.0, want - (float(length) - _grow(spans)) * k)
	var at: float = 0.0
	var src: float = 0.0
	for i: int in spans.size() + 1:
		var stop: float = float((spans[i] as Array)[0]) if i < spans.size() else float(length)
		if stop > src:
			res.append(Vector4(at, at + (stop - src) * k, src, stop))
			at += (stop - src) * k
		if i == spans.size():
			break
		src = float((spans[i] as Array)[1])
		var left: float = roundf(room * float(i + 1) / float(spans.size()) / k) * k - roundf(room * float(i) / float(spans.size()) / k) * k
		if i == spans.size() - 1: left = room - roundf(room * float(i) / float(spans.size()) / k) * k
		while left > 0.01:
			var w: float = minf(left, (src - stop) * k)
			res.append(Vector4(at, at + w, stop, stop + w / k))
			at += w; left -= w
	return res
