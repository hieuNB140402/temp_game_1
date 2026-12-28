class_name NodeStep
extends Control
## Between two nodes: the road of the run comes up large over the arena while the fallen enemy goes and the next one comes in, the fire runs from the node just done to the next
## one, whose plate is struck and named, then the road shrinks into the small one of the top band (RunRail). It takes no time of its own: the fight below begins meanwhile (ExpeditionOverlay.once_fallen).

const IN_SECS: float = 0.18
const RUN_SECS: float = 0.50
const STAY_SECS: float = 0.50
const OUT_SECS: float = 0.24


static func play(host: ExpeditionOverlay, small: RunRail, from: int, to: int, named: String) -> NodeStep:
	var old: Node = host.get_node_or_null("NodeStep")
	if old != null: old.name = "OldStep"; old.queue_free()
	var s := NodeStep.new()
	s.name = "NodeStep"
	host.add_child(s)
	s._show(host, small, from if from <= to else to, to, named)   # a new stretch of the road begins at its first plate
	return s


func _show(host: ExpeditionOverlay, small: RunRail, from: int, to: int, named: String) -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	z_index = 5
	small.held = true
	var hud: BattleHUD = host._hud as BattleHUD
	hud.state_banner_bg.visible = false
	var n: int = small.kinds.size()
	var wide: float = minf(minf(host.size.x, 1080.0) - 70.0, 150.0 * float(n) + 40.0)
	size = Vector2(wide, 256.0 if not named.is_empty() else 158.0)
	position = Vector2(roundf((host.size.x - wide) * 0.5), hud.state_banner_bg.get_global_rect().position.y + 18.0)
	pivot_offset = Vector2.ZERO
	var shade := FadeStrip.new()
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade.offset_left = -position.x; shade.offset_right = position.x
	add_child(shade)
	var rail := RunRail.new()
	rail.side = 92.0
	rail.kinds = small.kinds.duplicate()
	rail.size = Vector2(wide, 130.0); rail.position.y = 14.0
	add_child(rail)
	rail.at = from; rail.won = true; rail._head = float(from)
	var word := Label.new()
	word.name = "Word"
	word.text = named
	UiTokens.style(word, "title", UiTokens.GOLD_LIGHT)
	word.add_theme_font_size_override("font_size", 50)
	word.add_theme_color_override("font_outline_color", Color("1a0a05")); word.add_theme_constant_override("outline_size", 12)
	word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	word.modulate.a = 0.0
	add_child(word)
	word.reset_size()
	word.position = Vector2(clampf(rail.spot(float(to)).x - word.size.x * 0.5, 0.0, wide - word.size.x), 142.0)
	rail.arrived.connect(func() -> void: word.create_tween().tween_property(word, "modulate:a", 1.0, 0.12))
	modulate.a = 0.0
	var tw: Tween = create_tween()
	tw.tween_property(self, "modulate:a", 1.0, IN_SECS)
	tw.tween_callback(rail.go.bind(to, RUN_SECS))
	tw.tween_interval(RUN_SECS + STAY_SECS)
	tw.tween_callback(func() -> void:
		shade.visible = false; word.visible = false)
	tw.tween_property(self, "scale", Vector2.ONE * (small.size.x / wide), OUT_SECS).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.parallel().tween_property(self, "position", small.global_position - host.global_position, OUT_SECS).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(func() -> void:
		small.held = false; small.won = false; small.put(to); small._strike(to)
		queue_free())


## A dark band behind the road that fades at both ends.
class FadeStrip extends Control:
	func _init() -> void: mouse_filter = Control.MOUSE_FILTER_IGNORE
	func _draw() -> void:
		var tb := TriBatch.new()
		var dark := Color(0.03, 0.02, 0.03, 0.72)
		var none := Color(dark, 0.0)
		var x: Array[float] = [0.0, size.x * 0.14, size.x * 0.86, size.x]
		var y: Array[float] = [0.0, size.y * 0.16, size.y * 0.84, size.y]
		for i: int in range(3):
			for j: int in range(3):
				var c: Callable = func(a: int, b: int) -> Color: return dark if a in [1, 2] and b in [1, 2] else none
				tb.poly(PackedVector2Array([Vector2(x[i], y[j]), Vector2(x[i + 1], y[j]), Vector2(x[i + 1], y[j + 1]), Vector2(x[i], y[j + 1])]), PackedColorArray([c.call(i, j), c.call(i + 1, j), c.call(i + 1, j + 1), c.call(i, j + 1)]))
		tb.flush(get_canvas_item())
