class_name AdPips
extends Control
## How many ads of an offer are left today, without words: a gem each, burning while it is left and dead once it is spent.

const STEP: float = 54.0

var left: int = 0
var limit: int = 0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(0.0, 44.0)


func show_left(new_left: int, new_limit: int) -> void:
	left = new_left; limit = new_limit
	queue_redraw()


func _draw() -> void:
	for i: int in limit:
		var on: bool = i < left
		var c := Vector2(size.x * 0.5 + (float(i) - float(limit - 1) * 0.5) * STEP, size.y * 0.5).round()
		_gem(c, 20.0, UiTokens.INK)
		_gem(c, 17.0, UiTokens.GOLD if on else UiTokens.IRON)
		_gem(c, 12.0, UiTokens.EMBER_MID if on else UiTokens.STONE_800)
		if on: draw_colored_polygon(PackedVector2Array([c + Vector2(0.0, -12.0), c, c + Vector2(-12.0, 0.0)]), UiTokens.EMBER_LIGHT)


func _gem(c: Vector2, r: float, col: Color) -> void:
	draw_colored_polygon(PackedVector2Array([c + Vector2(0.0, -r), c + Vector2(r, 0.0), c + Vector2(0.0, r), c + Vector2(-r, 0.0)]), col)
