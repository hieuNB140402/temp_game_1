class_name UiMotion
extends RefCounted
## Small, consistent UI motions (all on the control's own tween, safe to call again while running).

const POP_SEC: float = 0.2
const FADE_SEC: float = 0.16


## A dialog card arriving: grows from 88 % with a slight overshoot and fades in.
static func pop_in(card: Control) -> void:
	card.pivot_offset = card.size * 0.5
	card.scale = Vector2(0.88, 0.88)
	card.modulate.a = 0.0
	var tw: Tween = card.create_tween().set_parallel(true)
	tw.tween_property(card, "scale", Vector2.ONE, POP_SEC).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(card, "modulate:a", 1.0, POP_SEC * 0.7)


## A dialog leaving: shrinks a little and fades, then hides (and calls `done` if given).
static func pop_out(card: Control, done: Callable = Callable()) -> void:
	UiTap.turn()
	card.pivot_offset = card.size * 0.5
	var tw: Tween = card.create_tween().set_parallel(true)
	tw.tween_property(card, "scale", Vector2(0.94, 0.94), 0.12).set_ease(Tween.EASE_IN)
	tw.tween_property(card, "modulate:a", 0.0, 0.12)
	tw.chain().tween_callback(func() -> void:
		card.visible = false
		card.scale = Vector2.ONE
		card.modulate.a = 1.0
		if done.is_valid():
			done.call())


## What fills the screen and stops touches is a page: it takes no tap for a moment (UiTap).
static func fade_in(c: CanvasItem, sec: float = FADE_SEC) -> void:
	var page: Control = c as Control
	if page != null and page.mouse_filter == Control.MOUSE_FILTER_STOP and page.is_inside_tree() and page.size.x >= page.get_viewport_rect().size.x * 0.6 and page.size.y >= page.get_viewport_rect().size.y * 0.6: UiTap.view(page)
	c.modulate.a = 0.0
	c.create_tween().tween_property(c, "modulate:a", 1.0, sec)


## A screen or tab arriving: fades in while sliding `dist` units up into place.
static func slide_in(c: Control, dist: float = 36.0, sec: float = 0.2) -> void:
	var y0: float = c.position.y
	c.position.y = y0 + dist
	c.modulate.a = 0.0
	var tw: Tween = c.create_tween().set_parallel(true)
	tw.tween_property(c, "position:y", y0, sec).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(c, "modulate:a", 1.0, sec * 0.8)


## Children of a list arriving one after another.
static func stagger_in(parent: Control, step: float = 0.04) -> void:
	var i: int = 0
	for ch: Node in parent.get_children():
		var c: Control = ch as Control
		if c == null or not c.visible:
			continue
		c.modulate.a = 0.0
		var tw: Tween = c.create_tween()
		tw.tween_interval(step * float(i))
		tw.tween_property(c, "modulate:a", 1.0, 0.14)
		i += 1


## Number label counting from one value to another (currencies, rewards).
static func count_to(lbl: Label, from: int, to: int, fmt: String = "%d", sec: float = 0.45) -> void:
	var tw: Tween = lbl.create_tween()
	tw.tween_method(func(v: float) -> void: lbl.text = fmt % roundi(v), float(from), float(to), sec).set_ease(Tween.EASE_OUT)


## A quick attention pulse (scale bump + brighten).
static func pulse(c: Control, strength: float = 0.08) -> void:
	c.pivot_offset = c.size * 0.5
	var tw: Tween = c.create_tween()
	tw.tween_property(c, "scale", Vector2.ONE * (1.0 + strength), 0.08).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(c, "modulate", Color(1.25, 1.2, 1.1), 0.08)
	tw.tween_property(c, "scale", Vector2.ONE, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(c, "modulate", Color.WHITE, 0.2)
