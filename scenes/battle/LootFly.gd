class_name LootFly
extends RefCounted
## The kill's loot, shown instead of a victory dialog: coins and stones burst out of the fallen enemy, then fly into the bag on
## the expedition strip; the bag jolts and its numbers tick as each lands. Pure visuals (square pixel icons, no rings): the loot
## itself is already in ExpeditionManager when this plays.

const ICON_PX: int = 48
const PER_ITEM_MAX: int = 6


## `items`: [{"icon": "coin", "amount": 40}, ...] (amount 0 is skipped). `from` and `to` are in `layer`'s local space.
## `on_land` is called once per icon that arrives (the caller pulses the bag / refreshes the numbers); `on_done` when all have landed.
static func play(layer: Control, from: Vector2, to: Vector2, items: Array[Dictionary], on_land: Callable, on_done: Callable) -> float:
	var icons: Array[String] = []
	var parts: Array[String] = []
	for it: Dictionary in items:
		var amt: int = int(it.get("amount", 0))
		if amt <= 0:
			continue
		parts.append("+%s %s" % [UiKit.fmt_short(amt), str(it.get("label", ""))])
		if str(it.get("icon", "")).is_empty():
			continue   # text only (Hell Ember: no flat icon in the sheet)
		for _i: int in range(clampi(ceili(float(amt) / 10.0), 2, PER_ITEM_MAX)):
			icons.append(str(it.get("icon", "coin")))
	if not parts.is_empty():
		_float_text(layer, from + Vector2(0, -150), "   ".join(parts))
	if icons.is_empty():
		on_done.call()
		return 0.0
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(from) ^ icons.size()
	var last: float = 0.0
	for i: int in range(icons.size()):
		var r: TextureRect = UiKit.icon_rect(icons[i], ICON_PX)
		r.size = Vector2(ICON_PX, ICON_PX)
		r.pivot_offset = r.size * 0.5
		r.position = from - r.size * 0.5
		r.z_index = 20
		layer.add_child(r)
		var burst: Vector2 = from + Vector2(rng.randf_range(-170.0, 170.0), rng.randf_range(-190.0, -40.0)) - r.size * 0.5
		var delay: float = 0.03 * float(i)
		var fly: float = rng.randf_range(0.34, 0.46)
		var tw: Tween = r.create_tween()
		tw.tween_interval(delay)
		tw.tween_property(r, "position", burst, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.parallel().tween_property(r, "rotation", rng.randf_range(-0.5, 0.5), 0.22)
		tw.tween_interval(0.06 + 0.02 * float(i))
		tw.tween_property(r, "position", to - r.size * 0.5, fly).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.parallel().tween_property(r, "scale", Vector2(0.55, 0.55), fly).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.parallel().tween_property(r, "rotation", 0.0, fly)
		tw.tween_callback(on_land)
		tw.tween_callback(r.queue_free)
		last = maxf(last, delay + 0.22 + 0.06 + 0.02 * float(i) + fly)
	layer.get_tree().create_timer(last + 0.02).timeout.connect(on_done)
	return last


## The bag answers a landing: a quick jolt (squash and back), no glow ring.
static func jolt(bag_icon: Control) -> void:
	if bag_icon == null or not is_instance_valid(bag_icon):
		return
	var tw: Tween = bag_icon.create_tween()
	tw.tween_property(bag_icon, "scale", Vector2(1.3, 0.8), 0.05)
	tw.tween_property(bag_icon, "scale", Vector2(0.9, 1.15), 0.06)
	tw.tween_property(bag_icon, "scale", Vector2.ONE, 0.08)


static func _float_text(layer: Control, at: Vector2, txt: String) -> void:
	var l := Label.new()
	l.text = txt
	UiTokens.style(l, "number", UiTokens.GOLD_LIGHT)
	l.add_theme_font_size_override("font_size", 40)
	l.z_index = 21
	layer.add_child(l)
	l.reset_size()
	l.position = at - Vector2(l.size.x * 0.5, 0)
	var tw: Tween = l.create_tween()
	tw.tween_property(l, "position:y", at.y - 70.0, 0.9).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(l, "modulate:a", 0.0, 0.35).set_delay(0.55)
	tw.tween_callback(l.queue_free)
