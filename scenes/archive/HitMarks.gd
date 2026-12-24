class_name HitMarks
extends Control
## One mark a hit of an attack, in the order they come: gold can be parried or dodged, hollow gold only parried (Syzareth), red only dodged.

const STEP: float = 38.0
var _hits: Array = []

func _init(hits: Array) -> void:
	_hits = hits
	custom_minimum_size = Vector2(STEP * float(hits.size()), 44.0)
	size_flags_vertical = Control.SIZE_SHRINK_CENTER
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func _draw() -> void:
	var tb := TriBatch.new()
	for i: int in range(_hits.size()):
		var c := Vector2(STEP * (float(i) + 0.5), size.y * 0.5)
		var col: Color = Color("f2c44a") if bool((_hits[i] as Dictionary).get("canParry", false)) else Color("e0382e")
		var mid: Color = col.lightened(0.5) if bool((_hits[i] as Dictionary).get("canDodge", true)) else UiTokens.INK
		for d: Array in [[16.0, UiTokens.INK], [12.0, col], [5.0 if mid != UiTokens.INK else 7.0, mid]]:
			tb.poly(ChamferBox.diamond(c, float(d[0]), float(d[0])), PackedColorArray([d[1] as Color]))
	tb.flush(get_canvas_item())
