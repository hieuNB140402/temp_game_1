class_name HudFx
extends RefCounted
## Battle HUD motion, pure UI driven by BattleHUD: bars that show what was lost (a bright trail that drains) or gained (a green segment and a shine sweep),
## numbers that count up or down, AP orbs that pop with sparks when they fill and shrink when spent, a card that shakes and flashes when hit.

const TRAIL_HOLD: float = 0.28
const TRAIL_DRAIN: float = 0.50
const GAIN_TIME: float = 0.55


## A transparent Control laid over a ProgressBar: the damage trail, the heal segment, the shine and the flash.
class BarFx extends Control:
	var bar: ProgressBar
	var mirror: bool = false
	var trail: float = -1.0        # value the lost segment still reaches (-1: none)
	var glow_from: float = -1.0    # a heal: the segment between this value and the bar's
	var glow: float = 0.0          # 0..1 opacity of the heal segment
	var shine: float = -1.0        # 0..1 position of the sweep (-1: off)
	var flash: float = 0.0         # 0..1 white pulse over the filled part
	var gaining: bool = false      # a heal tween is moving bar.value
	var ticks: int = 0             # tick marks every 1/ticks of the bar (0: none)
	var inset: float = 2.0         # the bar's rim: the segments are drawn inside it
	var _tw: Tween

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_process(false)
		bar.resized.connect(_fit)   # covers the bar exactly (anchors on a script-made child came out 0 high)
		_fit()

	func _fit() -> void:
		position = Vector2.ZERO
		size = bar.size
		var fs: ChamferBox = bar.get_theme_stylebox("fill") as ChamferBox
		inset = fs.inset if fs != null else 2.0

	func _process(_delta: float) -> void:
		queue_redraw()

	func _ratio(v: float) -> float:
		return clampf(v / bar.max_value, 0.0, 1.0) if bar.max_value > 0.0 else 0.0

	## Ratios a..b as a rectangle inside the 2 px border (a mirrored bar fills from the right).
	func _seg(a: float, b: float) -> Rect2:
		var w: float = size.x - inset * 2.0
		var lo: float = minf(a, b)
		var hi: float = maxf(a, b)
		return Rect2(inset + (w * (1.0 - hi) if mirror else w * lo), inset, w * (hi - lo), size.y - inset * 2.0)

	func _draw() -> void:
		if bar == null or size.x < 8.0:
			return
		var cur: float = _ratio(bar.value)
		for i: int in range(1, ticks):
			draw_rect(Rect2(3.0 + (size.x - 6.0) * float(i) / float(ticks), 6.0, 3.0, size.y - 12.0), Color(0, 0, 0, 0.32))
		if trail > bar.value:
			draw_rect(_seg(cur, _ratio(trail)), Color(1.0, 0.92, 0.70, 0.95))
		if glow > 0.0 and glow_from >= 0.0 and bar.value > glow_from:
			draw_rect(_seg(_ratio(glow_from), cur), Color(0.72, 1.0, 0.82, 0.85 * glow))
		if flash > 0.0 and cur > 0.0:
			draw_rect(_seg(0.0, cur), Color(1.0, 1.0, 1.0, 0.55 * flash))
		if shine >= 0.0 and cur > 0.0:
			var w: float = size.x - 4.0
			var x: float = w * cur * shine
			var sliver: Rect2 = _seg(0.0, cur)
			var lo: float = maxf(x - 7.0, 0.0)
			var hi: float = minf(x + 7.0, w * cur)
			if hi > lo:
				var r: Rect2 = Rect2(sliver.position.x + (lo if not mirror else sliver.size.x - hi), sliver.position.y, hi - lo, sliver.size.y)
				draw_rect(r, Color(1.0, 1.0, 1.0, 0.7))

	func _begin() -> Tween:
		if _tw != null and _tw.is_valid():
			_tw.kill()
		_tw = create_tween()
		gaining = false
		set_process(true)
		_tw.finished.connect(func() -> void:
			set_process(false)
			gaining = false
			trail = -1.0
			glow = 0.0
			shine = -1.0
			flash = 0.0
			queue_redraw())
		return _tw

	## The bar already holds the new, lower value: the old part stays bright, then drains away.
	func lose(old_v: float, new_v: float) -> void:
		var start: float = maxf(trail, old_v)
		var tw: Tween = _begin()
		trail = start
		flash = 1.0
		tw.tween_property(self, "flash", 0.0, 0.22)
		tw.parallel().tween_property(self, "trail", new_v, TRAIL_DRAIN).set_delay(TRAIL_HOLD).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)

	## The bar climbs to the new value; the gained part glows green while a shine sweeps along the fill.
	func gain(old_v: float, new_v: float) -> void:
		var tw: Tween = _begin()
		gaining = true
		trail = -1.0
		glow_from = old_v
		glow = 1.0
		shine = 0.0
		tw.tween_property(bar, "value", new_v, GAIN_TIME).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.parallel().tween_property(self, "shine", 1.0, GAIN_TIME + 0.1)
		tw.parallel().tween_property(self, "glow", 0.0, 0.6).set_delay(0.25)

	func reset(v: float) -> void:
		if _tw != null and _tw.is_valid():
			_tw.kill()
		set_process(false)
		trail = -1.0
		glow = 0.0
		shine = -1.0
		flash = 0.0
		bar.value = v
		queue_redraw()


## Lays a BarFx over `bar` (a mirrored bar fills from the right, like the enemy's).
static func attach(bar: ProgressBar, mirror: bool) -> BarFx:
	var fx: BarFx = BarFx.new()
	fx.bar = bar
	fx.mirror = mirror
	if mirror:
		bar.fill_mode = ProgressBar.FILL_END_TO_BEGIN
	bar.add_child(fx)
	return fx


## Sets a bar to `new_v`: a drop leaves the trail, a rise tweens with the glow, a small change is instant.
static func set_bar(fx: BarFx, new_v: float, max_v: float) -> void:
	var bar: ProgressBar = fx.bar
	if not is_equal_approx(max_v, bar.max_value):
		bar.max_value = max_v
		fx.reset(minf(new_v, max_v))
		return
	var old_v: float = bar.value
	if new_v < old_v - 0.5:
		bar.value = new_v
		fx.lose(old_v, new_v)
	elif new_v > old_v + 0.5:
		fx.gain(old_v, new_v)
	elif fx.gaining:
		fx.gain(old_v, new_v)   # a running heal tween would otherwise carry the bar back to its old target
	else:
		bar.value = new_v


## Counts a label's number from `from_v` to `to_v`; `fmt` turns the running int into the text.
static func count_label(lbl: Label, from_v: int, to_v: int, fmt: Callable) -> void:
	if lbl.has_meta("count_tw"):
		var old: Variant = lbl.get_meta("count_tw")
		if old is Tween and (old as Tween).is_valid():
			(old as Tween).kill()
	if from_v == to_v or not lbl.is_inside_tree():
		lbl.text = str(fmt.call(to_v))
		return
	var tw: Tween = lbl.create_tween()
	lbl.set_meta("count_tw", tw)
	tw.tween_method(func(v: float) -> void: lbl.text = str(fmt.call(roundi(v))), float(from_v), float(to_v), 0.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.finished.connect(func() -> void: lbl.text = str(fmt.call(to_v)))


## A card knocked sideways and flashed red (damage taken).
static func shake(ctrl: Control, amount: float = 9.0) -> void:
	var base: float = float(ctrl.get_meta("shake_base", ctrl.position.x))
	ctrl.set_meta("shake_base", base)
	var tw: Tween = ctrl.create_tween()
	for k: float in [1.0, -0.75, 0.45, -0.2, 0.0]:
		tw.tween_property(ctrl, "position:x", base + amount * k, 0.045)
	ctrl.modulate = Color(1.35, 0.72, 0.72)
	tw.parallel().tween_property(ctrl, "modulate", Color.WHITE, 0.3)


## A soft colour pulse on a control (heal, AP gained).
static func pulse(ctrl: Control, col: Color) -> void:
	ctrl.modulate = col
	ctrl.create_tween().tween_property(ctrl, "modulate", Color.WHITE, 0.4).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


## Square sparks (never a ring) bursting from a point of `layer`.
static func sparks(layer: Control, at: Vector2, count: int, col: Color) -> void:
	for i: int in range(count):
		var s: ColorRect = ColorRect.new()
		s.color = col
		s.size = Vector2(8.0, 8.0)
		s.mouse_filter = Control.MOUSE_FILTER_IGNORE
		layer.add_child(s)
		s.global_position = at - Vector2(4.0, 4.0)
		var ang: float = TAU * (float(i) + randf() * 0.6) / float(count)
		var to: Vector2 = s.global_position + Vector2(cos(ang), sin(ang) - 0.4) * randf_range(26.0, 54.0)
		var tw: Tween = s.create_tween()
		tw.tween_property(s, "global_position", to, 0.42).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.parallel().tween_property(s, "modulate:a", 0.0, 0.42)
		tw.parallel().tween_property(s, "scale", Vector2(0.3, 0.3), 0.42)
		tw.finished.connect(s.queue_free)


## An AP orb that has just filled: it pops from small, with sparks. `delay` staggers several orbs.
static func ap_gain(layer: Control, orb: Panel, delay: float) -> void:
	orb.scale = Vector2(0.35, 0.35)
	var tw: Tween = orb.create_tween()
	tw.tween_interval(delay)
	tw.tween_callback(sparks.bind(layer, orb.global_position + orb.size * 0.5, 6, Color(1.0, 0.88, 0.38)))
	tw.tween_property(orb, "scale", Vector2(1.6, 1.6), 0.12).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(orb, "scale", Vector2.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## AP went from `prev` to `cur`: the orbs between pop or flash one after another, and the AP label pulses.
static func ap_changed(layer: Control, orbs: Array[Panel], label: Label, prev: int, cur: int) -> void:
	if prev < 0 or prev == cur:
		return
	for k: int in range(absi(cur - prev)):
		var i: int = mini(prev, cur) + k
		if i < orbs.size():
			if cur > prev:
				ap_gain(layer, orbs[i], 0.07 * float(k))
			else:
				ap_spend(orbs[i], 0.05 * float(k))
	pulse(label, Color(1.5, 1.3, 0.7) if cur > prev else Color(0.8, 0.8, 0.9))


## An AP orb that has just been spent: a white flash and a shrink.
static func ap_spend(orb: Panel, delay: float) -> void:
	var tw: Tween = orb.create_tween()
	tw.tween_interval(delay)
	tw.tween_callback(func() -> void: orb.modulate = Color(2.2, 2.2, 2.2))
	tw.tween_property(orb, "scale", Vector2(0.45, 0.45), 0.10)
	tw.parallel().tween_property(orb, "modulate", Color.WHITE, 0.2)
	tw.tween_property(orb, "scale", Vector2.ONE, 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
