class_name HudLive
extends RefCounted
## Living parts of the battle HUD: a low-HP alarm on a side, and a shimmer running over the lit AP crystals. (The framed
## portraits went with the 2026-12-21 layout.)


## HP reads at a glance: the hero's bar turns from jade to gold under 60 % and to blood under a third, and while it is
## that low the bar and the number beat red like a pulse.
class LowHp extends Node:
	var bar: ProgressBar
	var card: Control
	var hero: bool = true
	var t: float = 0.0
	var _tone: int = -1
	var _fills: Array[ChamferBox] = [HudChrome.bar_fill(UiTokens.JADE_LIGHT, UiTokens.JADE), HudChrome.bar_fill(UiTokens.GOLD_LIGHT, UiTokens.GOLD_DARK), HudChrome.bar_fill(UiTokens.BLOOD_LIGHT, UiTokens.BLOOD)]

	func _process(delta: float) -> void:
		if bar == null or card == null or bar.max_value <= 0.0:
			return
		var ratio: float = bar.value / bar.max_value
		if hero:
			var tone: int = 0 if ratio >= 0.6 else (1 if ratio >= 0.34 else 2)
			if tone != _tone:
				_tone = tone
				bar.add_theme_stylebox_override("fill", _fills[tone])
		var low: bool = bar.value > 0.0 and ratio < 0.34
		t = t + delta if low else 0.0
		var beat: float = pow(maxf(0.0, sin(t * 5.2)), 6.0) if low else 0.0
		bar.self_modulate = Color.WHITE.lerp(Color(1.7, 0.5, 0.45), beat * 0.8)   # the side has no frame now: the bar beats
		var num: Label = null
		for c: Node in bar.get_children():
			if c is Label:
				num = c as Label
		if num != null:
			num.self_modulate = Color.WHITE.lerp(Color(1.0, 0.45, 0.42), beat)


## Every few seconds a glint runs across the lit AP crystals; at full AP they glow and the count pulses.
class GemShimmer extends Node:
	var row: Control
	var label: Label
	var t: float = 0.0
	var _was_full: bool = false

	func _ready() -> void:
		row = get_parent() as Control
		row.draw.connect(_paint)

	func _process(delta: float) -> void:
		t += delta
		row.queue_redraw()
		var lit: Array[Panel] = _lit()
		var full: bool = lit.size() > 0 and lit.size() == _count()
		if full and not _was_full and label != null:
			UiMotion.pulse(label, 0.2)
		_was_full = full

	func _count() -> int:
		var n: int = 0
		for c: Node in row.get_children():
			if c is Panel:
				n += 1
		return n

	func _lit() -> Array[Panel]:
		var out: Array[Panel] = []
		for c: Node in row.get_children():
			var p: Panel = c as Panel
			if p != null and p.get_theme_stylebox("panel") is PixelBarBox and (p.get_theme_stylebox("panel") as PixelBarBox).top == UiTokens.GOLD_LIGHT:
				out.append(p)
		return out

	func _paint() -> void:
		var lit: Array[Panel] = _lit()
		var ph: float = fmod(t, 3.2)
		for i: int in range(lit.size()):
			var k: float = clampf(1.0 - absf(ph - 0.2 - float(i) * 0.07) / 0.12, 0.0, 1.0)
			var p: Panel = lit[i]
			var c: Vector2 = p.position + p.size * Vector2(0.38, 0.32)
			if k > 0.0:
				UiLive.star(row, c, k)
			if lit.size() == _count():   # full: a soft ember rim on each crystal
				var a: float = 0.25 + 0.15 * sin(t * 4.0 + float(i))
				row.draw_rect(Rect2(p.position + Vector2(-3, -3), p.size + Vector2(6, 6)), Color(UiTokens.EMBER_LIGHT, a * 0.45), false, 3.0)
