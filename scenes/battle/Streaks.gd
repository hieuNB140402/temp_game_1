class_name Streaks
extends Node2D
## A burst of spark streaks (ClashVfx.streaks) as one node and one drawing. Each used to be a line with a material, a gradient and four tweens of its own: a
## counter threw 70 of them in one picture, 20 to 30 ms on the phone.

var _life: float = 0.3
var _head: Color = Color.WHITE
var _tail: Color = Color.TRANSPARENT
var _all: Array[Array] = []   # start, direction, way, length, width


static func burst(host: Node, head: Color, life: float) -> Streaks:
	var s := Streaks.new()
	s._life = life; s._head = head
	s._tail = Color(head.r, head.g * 0.55, head.b * 0.2, 0.0)
	s.z_index = 62
	s.material = VfxKit.additive()
	host.add_child(s)
	return s


func add(from: Vector2, dir: Vector2, way: float, length: float, width: float) -> void: _all.append([from, dir, way, length, width])


## In real time, through a hit-stop too.
func fly() -> void:
	var tw: Tween = create_tween().set_ignore_time_scale(true)
	tw.tween_method(_at, 0.0, 1.0, _life)
	tw.tween_callback(queue_free)
	_at(0.0)


## `u` of the life: thrown out fast and slowing, shrinking all the while, going out in the last 55 percent.
func _at(u: float) -> void:
	var out: float = 1.0 if u >= 1.0 else 1.0 - pow(2.0, -10.0 * u)
	var a: float = clampf(1.0 - (u - 0.55) / 0.45, 0.0, 1.0)
	var pts := PackedVector2Array()
	var cols := PackedColorArray()
	var idx := PackedInt32Array()
	var tail := Color(_tail, 0.0)
	var head := Color(_head, _head.a * a)
	for s: Array in _all:
		var d: Vector2 = s[1] as Vector2
		var p: Vector2 = (s[0] as Vector2) + d * (float(s[2]) * out)
		var q: Vector2 = p + d * (float(s[3]) * lerpf(1.0, 0.2, u))
		var side: Vector2 = Vector2(-d.y, d.x) * (float(s[4]) * 0.5)
		var b: int = pts.size()
		pts.append(p - side); pts.append(p + side); pts.append(q + side); pts.append(q - side)
		cols.append(tail); cols.append(tail); cols.append(head); cols.append(head)
		for i: int in [0, 1, 2, 0, 2, 3]: idx.append(b + i)
	var ci: RID = get_canvas_item()
	RenderingServer.canvas_item_clear(ci)
	if not idx.is_empty(): RenderingServer.canvas_item_add_triangle_array(ci, idx, pts, cols)
