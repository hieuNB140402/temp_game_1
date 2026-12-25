class_name PipRail
extends Control
## The points in one stat as marks on a rail, one for each point a hero can ever have: burning ones are spent, green ones are set aside.

const PIP: Vector2 = Vector2(16.0, 24.0)
const EMPTY: Color = Color("23262d")
const LOW: Color = Color("a8431c")
const HOT: Color = Color("f08a34")
const TIP: Color = Color("ffd27a")
const NEW_LOW: Color = Color("3c7a4a")
const NEW: Color = Color("7fce86")

var total: int = 29
var spent: int = 0
var aside: int = 0


func _init(count: int) -> void:
	total = count
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(0.0, PIP.y)


func show_points(spent_now: int, set_aside: int) -> void:
	if spent == spent_now and aside == set_aside: return
	spent = spent_now; aside = set_aside
	queue_redraw()


func _draw() -> void:
	var step: float = size.x / float(total)
	var w: float = minf(PIP.x, floorf(step - 4.0))
	for i: int in range(total):
		var at := Vector2(floorf(float(i) * step), 0.0)
		if i >= spent + aside:
			draw_rect(Rect2(at, Vector2(w, PIP.y)), EMPTY)
			continue
		var fresh: bool = i >= spent
		draw_rect(Rect2(at, Vector2(w, PIP.y)), NEW_LOW if fresh else LOW)
		draw_rect(Rect2(at, Vector2(w, PIP.y - 8.0)), NEW if fresh else HOT)
		draw_rect(Rect2(at, Vector2(w, 4.0)), TIP)
