class_name WarmLight
extends Panel
## Candlelight round something that waits to be taken (a gift or a milestone on a hero's or an enemy's page): it swells and dies down slowly.

var _t: float = 0.0


func _init(spread: int = 26) -> void:
	name = "WarmLight"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var s := StyleBoxFlat.new()
	s.bg_color = Color("ffb340")
	s.shadow_color = Color(1.0, 0.5, 0.08, 0.85)
	s.shadow_size = spread
	add_theme_stylebox_override("panel", s)


func _process(delta: float) -> void:
	if not is_visible_in_tree(): return
	_t += delta
	modulate.a = 0.78 + 0.22 * sin(_t * 2.2)
