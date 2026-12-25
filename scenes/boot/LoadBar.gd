class_name LoadBar
extends RefCounted
## The bar of the splash screen and of the LoadingScreen, and its number. Kept apart from both: the splash must not wait for the scripts of a fight.

const Responsive = preload("res://scenes/ui/ResponsiveLayout.gd")
const DARK: Color = Color("0a090d")   # the ground of both screens and of the engine's own first picture (project.godot boot_splash/bg_color)


static func bar() -> ProgressBar:
	var b := ProgressBar.new()
	b.show_percentage = false
	b.max_value = 1.0
	b.step = 0.001
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	StoneBar.dress(b, UiTokens.EMBER_LIGHT, UiTokens.EMBER, 4.0)
	return b


static func percent() -> Label:
	var l := Label.new()
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	UiKit.style_label(l, 44, UiTokens.GOLD_LIGHT, 8)
	l.add_theme_font_override("font", UiTokens.number_font())
	return l


## At the foot of `on`, over the phone's own edge, the number on top of the bar.
static func place(on: Control, b: ProgressBar, pct: Label) -> void:
	var foot: float = float(Responsive.get_column_margins(on)["bottom"]) if on.is_inside_tree() else 0.0
	var w: float = minf(on.size.x - 200.0, 820.0)
	b.size = Vector2(w, 34.0)
	b.position = Vector2((on.size.x - w) * 0.5, on.size.y - foot - 130.0)
	pct.size = Vector2(w, 50.0)
	pct.position = b.position - Vector2(0.0, 62.0)


static func show(b: ProgressBar, pct: Label, v: float) -> void:
	b.value = v
	pct.text = "%d%%" % floori(v * 100.0)
