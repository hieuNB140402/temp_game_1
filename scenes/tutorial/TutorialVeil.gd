class_name TutorialVeil
extends Control
## The dark over the screen while the tutorial waits for a press: the places in `holes` stay bright and take the finger, those in `lights` only stay bright, everything
## else swallows it (but for `free`: pause and skip). Corners and a small arrow point at the holes. Under it the line of the step (TutorialLine).

const PX: float = 6.0            # the corners and the arrow are drawn in steps of that
const REACH: float = 40.0
const GOLD: Color = Color("ffd77a")
const RIM: Color = Color("2a1406")

var dark: float = 0.62
var holes: Array[Rect2] = []
var lights: Array[Rect2] = []
var free: Array[Control] = []
var framed: bool = false         # nothing to press: the corners stand round what is only shown
var colour: Color = GOLD
var _on: float = 0.0
var _t: float = 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false


func _ready() -> void: set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _has_point(p: Vector2) -> bool:
	var at: Vector2 = p + global_position
	for r: Rect2 in holes: if r.has_point(at): return false
	for c: Control in free: if is_instance_valid(c) and c.is_visible_in_tree() and c.get_global_rect().has_point(at): return false
	return true


func open(at: Array[Rect2], lit: Array[Rect2], how_dark: float, col: Color = GOLD) -> void:
	if visible and at == holes and lit == lights: return
	if not visible: _on = 0.0; _t = 0.0
	holes = at; lights = lit; dark = how_dark; colour = col; visible = true
	queue_redraw()


## A finger that was already tapping when the lesson came up must not answer it before its words are seen.
func is_read() -> bool: return visible and _t >= 0.35


func close() -> void:
	visible = false
	holes = []; lights = []


## `secs`: real time, also while the fight stands still.
func step(secs: float) -> void:
	if not visible: return
	_t += secs
	_on = minf(1.0, _on + secs / 0.16)
	queue_redraw()


func _draw() -> void:
	var tb := TriBatch.new()
	var all: Array[Rect2] = holes + lights
	var ys: Array[float] = [0.0, size.y]
	for r: Rect2 in all: ys.append(clampf(r.position.y, 0.0, size.y)); ys.append(clampf(r.end.y, 0.0, size.y))
	ys.sort()
	for i: int in range(ys.size() - 1):   # the screen in bands, each one dark between the bright places
		if ys[i + 1] - ys[i] < 0.5: continue
		var mid: float = (ys[i] + ys[i + 1]) * 0.5
		var gaps: Array[Rect2] = all.filter(func(r: Rect2) -> bool: return r.position.y < mid and r.end.y > mid)
		gaps.sort_custom(func(a: Rect2, b: Rect2) -> bool: return a.position.x < b.position.x)
		var x: float = 0.0
		for g: Rect2 in gaps:
			if g.position.x > x: tb.rect(Rect2(x, ys[i], g.position.x - x, ys[i + 1] - ys[i]), Color(0.012, 0.01, 0.02, dark * _on))
			x = maxf(x, g.end.x)
		if x < size.x: tb.rect(Rect2(x, ys[i], size.x - x, ys[i + 1] - ys[i]), Color(0.012, 0.01, 0.02, dark * _on))
	var beat: float = roundf((0.5 + 0.5 * sin(_t * 5.2)) * 2.0) * PX
	for r: Rect2 in holes: _corners(tb, r.grow(PX + beat))
	if framed: for r: Rect2 in lights: _corners(tb, r.grow(PX + beat))
	if holes.size() == 1: _arrow(tb, Vector2(holes[0].get_center().x, holes[0].position.y - PX * 5.0 - beat))
	tb.flush(get_canvas_item())


func _corners(tb: TriBatch, r: Rect2) -> void:
	var col := Color(colour, _on)
	var edge := Color(RIM, _on)
	for sx: float in [0.0, 1.0]:
		for sy: float in [0.0, 1.0]:
			var c := Vector2(lerpf(r.position.x, r.end.x, sx), lerpf(r.position.y, r.end.y, sy))
			var d := Vector2(1.0 - 2.0 * sx, 1.0 - 2.0 * sy)
			for pass_: int in [1, 0]:
				var g: float = PX * 0.67 * float(pass_)
				tb.rect(_abs(c, Vector2(REACH, PX) * d).grow(g), edge if pass_ == 1 else col)
				tb.rect(_abs(c, Vector2(PX, REACH) * d).grow(g), edge if pass_ == 1 else col)


func _abs(at: Vector2, by: Vector2) -> Rect2: return Rect2(at, by).abs()


## A stepped arrow head, its point at `tip`.
func _arrow(tb: TriBatch, tip: Vector2) -> void:
	for pass_: int in [1, 0]:
		var g: float = PX * 0.67 * float(pass_)
		for i: int in range(5):
			var w: float = PX * float(1 + 2 * i)
			tb.rect(Rect2(tip.x - w * 0.5, tip.y - PX * float(i + 1), w, PX).grow(g), Color(RIM if pass_ == 1 else (colour if i < 4 else colour.darkened(0.25)), _on))
