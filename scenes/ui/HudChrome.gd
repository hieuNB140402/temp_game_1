class_name HudChrome
extends RefCounted
## The battle HUD's kit from the owner's mock-up (2026-12-21): ChamferBox variants (chips, the top band's chips, the bottom panel,
## HP bars, AP crystals), the coloured DODGE / PARRY face, the gold AP diamond of a cost chip, a divider rule, and a status icon with
## its count in the corner (the enemy's shield layers, Nghiệp Hỏa stacks). The button families ("btn" skill buttons = secondary,
## "primary" the basic attack, "danger" EXECUTE, each with _hover, _press and _disabled) are ButtonKit's faces now.

const BAR_INSET: float = 6.0
const BUTTON_FAMILIES: Array[String] = ["btn", "primary", "danger"]


static func make(kind: String) -> ChamferBox:
	if ButtonKit.is_kind_of(kind, BUTTON_FAMILIES):   # a button face: ButtonKit's, as a copy this caller may change
		return ButtonKit.from_kind(kind).duplicate() as ChamferBox
	var b := ChamferBox.new()
	match kind:
		"chip":
			_tone(b, 6.0, Color("100f0e"), Color("0b0a0a"), Color("3d3933"), Color("5f5951"), Color("0e0d0c"), 2.0)
			b.inner = Color(0, 0, 0, 0)
			_margins(b, 14.0, 2.0)
		"topchip":
			_tone(b, 8.0, Color("221e1a"), Color("161310"), Color("5b4a33"), Color("8d7552"), Color("231c13"), 3.0)
			b.skin = "card"; b.fill_top = Color("2b2f33"); b.fill_bottom = Color("1b1e21")
			b.grain = 0.25
			_margins(b, 18.0, 4.0)
		"panel":
			_tone(b, 16.0, Color("1c1a18"), Color("121110"), Color("3a3228"), Color("6e5d46"), Color("14110d"), 3.0)
			b.skin = "card"; b.fill_top = Color("2b2f33"); b.fill_bottom = Color("1b1e21")
			b.grain = 0.22; b.ornate = true; b.inner = Color(0.85, 0.7, 0.5, 0.07)
			_margins(b, 0.0, 0.0)
		"bar_hero", "bar_enemy", "bar_break":
			var deep: Color = {"bar_hero": Color("0f1a14"), "bar_enemy": Color("1d0c0f"), "bar_break": Color("0c1218")}[kind]
			_tone(b, 6.0, deep.lightened(0.04), deep, Color("4a453e"), Color("7a7368"), Color("151412"), 3.0)
			b.inner = Color(0, 0, 0, 0)
			if kind != "bar_break": b.skin = "bar"
		"gem_lit":
			b.shape = "hex"; b.fill_top = Color("f58a2c"); b.fill_bottom = Color("9c3c12"); b.outline = Color("2a0e04")
			b.glow = Color("ff7a22", 0.5); b.glow_px = 6.0; b.inner = Color("ffd98a", 0.95)
		"gem_off":
			b.shape = "hex"; b.fill_top = Color("1f1d1b"); b.fill_bottom = Color("3a3631"); b.outline = Color("0a0908")
			b.inner = Color(0, 0, 0, 0)
	return b


## A big coloured button (DODGE, PARRY): the dark face of its colour, a rim of the accent and a soft glow of it.
static func accent(bg: Color, col: Color, glow_a: float) -> ChamferBox:
	var b := ChamferBox.new()
	_tone(b, 16.0, bg.lightened(0.1), bg.darkened(0.25), col.darkened(0.25), col.lightened(0.2), col.darkened(0.65), 5.0)
	b.skin = "button"; b.fill_top = bg.lerp(col, 0.32); b.fill_bottom = bg.lerp(col, 0.13)
	b.grain = 0.3; b.glow = Color(col, glow_a); b.glow_px = 10.0 if glow_a > 0.0 else 0.0; b.face_glow = Color(col, glow_a * 0.5)
	return b


static func bar_fill(top: Color, bottom: Color) -> ChamferBox:
	var b := ChamferBox.new()
	b.shape = "fill"; b.cut = 3.0; b.inset = BAR_INSET; b.fill_top = top; b.fill_bottom = bottom
	return b


## The faces of a battle button ("btn", "primary" or "danger"; ButtonKit.set_faces: the five stylebox overrides, `btn_role`, the lock dim).
static func states(btn: Button, family: String) -> void:
	ButtonKit.set_faces(btn, family)


static func _tone(b: ChamferBox, c: float, top: Color, bottom: Color, rim: Color, light: Color, dark: Color, w: float) -> void:
	b.cut = c; b.fill_top = top; b.fill_bottom = bottom; b.rim = rim; b.rim_light = light; b.rim_dark = dark; b.rim_w = w


static func _margins(b: StyleBox, h: float, v: float) -> void:
	b.content_margin_left = h; b.content_margin_right = h; b.content_margin_top = v; b.content_margin_bottom = v


## A status icon with its count in the bottom-right corner (no count shown when `n` < 0).
static func status(icon: Control, px: float, col: Color) -> Control:
	var box := Control.new()
	box.custom_minimum_size = Vector2(px + 14.0, px)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	icon.custom_minimum_size = Vector2(px, px)
	icon.size = Vector2(px, px)
	icon.position = Vector2.ZERO
	box.add_child(icon)
	var n := Label.new()
	n.name = "N"
	n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(n, "number", col)
	n.add_theme_font_size_override("font_size", 34)
	n.add_theme_constant_override("outline_size", 8)
	n.position = Vector2(px - 6.0, px * 0.38)
	box.add_child(n)
	return box


static func set_count(chip: Control, n: int) -> void:
	var l: Label = chip.get_node_or_null("N") as Label
	if l != null:
		l.text = str(n) if n > 0 else ""


## The gold diamond of an AP cost (red when the AP cannot pay it).
class Diamond extends Control:
	var dear: bool = false:
		set(v):
			dear = v
			queue_redraw()

	func _init() -> void:
		custom_minimum_size = Vector2(26.0, 30.0)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		size_flags_vertical = Control.SIZE_SHRINK_CENTER

	func _draw() -> void:
		var c: Vector2 = size * 0.5
		var lit: Color = Color("ffd77a") if not dear else Color("e0505a")
		var deep: Color = Color("c9821f") if not dear else Color("7c1820")
		draw_colored_polygon(ChamferBox.diamond(c, 12.0, 14.0), Color("1a0e04") if not dear else Color("1a0507"))
		draw_colored_polygon(ChamferBox.diamond(c, 9.0, 11.0), deep)
		draw_colored_polygon(PackedVector2Array([c + Vector2(0, -11), c + Vector2(9, 0), c, c + Vector2(-9, 0)]), lit)
		draw_colored_polygon(ChamferBox.diamond(c + Vector2(-2.0, -3.0), 2.5, 3.0), Color(1, 1, 1, 0.8 if not dear else 0.35))


## The battle screen's top band: a dark stained-iron strip with a bronze rule and a shadow along its bottom edge.
class Band extends Control:
	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var h: float = size.y
		var steps: int = 8
		for i: int in range(steps):
			var y: float = h * float(i) / float(steps)
			draw_rect(Rect2(0.0, y, size.x, h / float(steps) + 1.0), Color("26292c").lerp(Color("17191b"), float(i) / float(steps - 1)))
		draw_texture_rect(PixelTex.speckle(), Rect2(Vector2.ZERO, Vector2(size.x, h - 6.0)), true, Color(1, 1, 1, 0.22))
		draw_rect(Rect2(0.0, h - 7.0, size.x, 2.0), Color("0a0908"))
		draw_rect(Rect2(0.0, h - 5.0, size.x, 3.0), Color("575655"))
		draw_rect(Rect2(0.0, h - 2.0, size.x, 2.0), Color("242628"))
		for i: int in range(5):
			draw_rect(Rect2(0.0, h + float(i) * 3.0, size.x, 3.0), Color(0, 0, 0, 0.32 * (1.0 - float(i) / 5.0)))


## A thin divider: a dark line with a lighter line under it, fading out at both ends.
class Rule extends Control:
	func _init() -> void:
		custom_minimum_size = Vector2(0.0, 4.0)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var n: int = 24
		for i: int in range(n):
			var t: float = float(i) / float(n - 1)
			var a: float = clampf(minf(t, 1.0 - t) * 6.0, 0.0, 1.0)
			var x: float = size.x * float(i) / float(n)
			var w: float = size.x / float(n) + 1.0
			draw_rect(Rect2(x, 0.0, w, 2.0), Color(0.03, 0.02, 0.02, 0.85 * a))
			draw_rect(Rect2(x, 2.0, w, 1.0), Color(0.55, 0.45, 0.32, 0.4 * a))
