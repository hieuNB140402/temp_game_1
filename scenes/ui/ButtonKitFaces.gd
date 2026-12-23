class_name ButtonKitFaces
extends RefCounted
## The faces behind ButtonKit (docs/ai_specs/10_redesign.md section 7): the six NORMAL recipes (primary, reward, secondary, danger,
## special and the shared selected face) and the three transforms that make every other state from a normal face: hover (a little
## lighter), pressed (the face sinks, the bevel turns over) and locked (desaturated, dark, no glow, no studs).
## Never call this directly: ButtonKit.box caches what it returns, and a cached box is never changed.

const STUD: Color = Color("8f97ab")
const MARGIN_H: float = 24.0
const MARGIN_V: float = 10.0
## A locked face is the grey of the face it comes from (the same brightness, as seen by the eye), with LOCK_HUE of the colour left,
## then darkened to LOCK_VAL: a locked orange is a dull brown-grey, never an orange.
const LOCK_HUE: float = 0.14
const LOCK_VAL: float = 0.62


## The face of `role` ("primary", "reward", "secondary", "danger", "special" or "selected") in `state`
## ("normal", "hover", "pressed", "locked").
static func build(role: String, state: String) -> ChamferBox:
	var b: ChamferBox = normal(role)
	return b if state == "normal" else derive(b, state)


## The normal faces keep the looks the owner approved: primary = the PLAY button, reward = the gold frame of a waiting reward,
## secondary = the slate side button, special = the violet S chest button, selected = the ember nav tab; danger is the blood red
## of the old EXECUTE and BtnDanger in the same ChamferBox family (rim bevel, studs, glow).
static func normal(role: String) -> ChamferBox:
	var b := ChamferBox.new()
	match role:
		"primary":
			_tone(b, 16.0, Color("f0681e"), Color("9c2a0b"), Color("e9a83a"), Color("ffe69a"), Color("8a4a0c"), 5.0)
			b.grain = 0.28; b.glow = Color("ff6a1e", 0.55); b.glow_px = 14.0
			b.face_glow = Color("ffb35a", 0.45); b.inner = Color(1.0, 0.9, 0.6, 0.22)
		"reward":
			_tone(b, 12.0, Color("c98a22"), Color("7a470d"), Color("e9b23c"), Color("fff0a8"), Color("774608"), 4.0)
			b.grain = 0.22; b.studs = Color("fff0a8"); b.glow = Color("ffbe3c", 0.6); b.glow_px = 12.0
			b.face_glow = Color("ffe08a", 0.4); b.inner = Color(1.0, 0.95, 0.7, 0.18)
		"danger":
			_tone(b, 12.0, Color("c2323f"), Color("66101b"), Color("e2606a"), Color("ffb4ba"), Color("5a0a14"), 4.0)
			b.grain = 0.24; b.studs = Color("ffb4ba"); b.glow = Color("ff3a3a", 0.5); b.glow_px = 10.0
			b.face_glow = Color("ff6a6a", 0.35); b.inner = Color(1.0, 0.85, 0.85, 0.18)
		"special":
			_tone(b, 14.0, Color("8a4fe0"), Color("42207f"), Color("c9a0ff"), Color("f0e0ff"), Color("2a1255"), 4.0)
			b.grain = 0.26; b.glow = Color("a060ff", 0.5); b.glow_px = 11.0
			b.face_glow = Color("c9a0ff", 0.4); b.inner = Color(0.9, 0.8, 1.0, 0.2)
		"selected":
			_tone(b, 12.0, Color("cf5a1c"), Color("6e2008"), Color("e2a23a"), Color("ffe08a"), Color("7a4a0c"), 4.0)
			b.grain = 0.25; b.studs = Color("ffe08a"); b.glow = Color("ff6a1e", 0.45); b.glow_px = 8.0; b.face_glow = Color("ff9d45", 0.35)
		_:
			_tone(b, 12.0, Color("3d4145"), Color("2a2d30"), Color("596073"), Color("8a93a8"), Color("171a22"), 4.0)
			b.grain = 0.28; b.studs = STUD
	b.skin = "button"
	b.content_margin_left = MARGIN_H; b.content_margin_right = MARGIN_H
	b.content_margin_top = MARGIN_V; b.content_margin_bottom = MARGIN_V
	return b


## `src` in `state` ("hover", "pressed" or "locked"); `src` itself is not changed.
static func derive(src: ChamferBox, state: String) -> ChamferBox:
	var b: ChamferBox = src.duplicate() as ChamferBox
	match state:
		"hover":
			b.fill_top = src.fill_top.lightened(0.10); b.fill_bottom = src.fill_bottom.lightened(0.06)
			b.rim = src.rim.lightened(0.08); b.light = 1.14
		"pressed":   # the face sinks (the gradient turns over, darker) and the bevel turns over: a lit bottom-right edge
			b.fill_top = src.fill_bottom.darkened(0.16); b.fill_bottom = src.fill_bottom.lerp(src.fill_top, 0.25)
			b.rim = src.rim.darkened(0.19); b.rim_light = src.rim_dark; b.rim_dark = src.rim_light.darkened(0.16)
			b.glow = Color(src.glow, src.glow.a * 0.5); b.face_glow = Color(src.face_glow, src.face_glow.a * 0.5)
			b.inner = Color(src.inner, src.inner.a * 0.5); b.light = 0.8
		"locked":   # clearly out of use: grey, dark, flat; the rim stays a little lighter than the face so the shape still reads
			b.fill_top = _dull(src.fill_top, 1.0); b.fill_bottom = _dull(src.fill_bottom, 1.0)
			b.rim = _dull(src.rim, 0.8); b.rim_light = _dull(src.rim_light, 0.78); b.rim_dark = _dull(src.rim_dark, 0.9)
			b.glow = Color(0, 0, 0, 0); b.glow_px = 0.0; b.face_glow = Color(0, 0, 0, 0)
			b.studs = Color(0, 0, 0, 0); b.inner = Color(1, 1, 1, 0.04); b.grain = src.grain * 0.6; b.light = 0.62
	return b


## A secondary (slate) face whose rim and studs wear `col`: for a button that carries a colour of its own and no role yet.
static func accent(col: Color) -> ChamferBox:
	var b: ChamferBox = normal("secondary")
	b.rim = col.darkened(0.3); b.rim_light = col.lightened(0.25); b.rim_dark = col.darkened(0.65)
	b.studs = col.lightened(0.15); b.face_glow = Color(col, 0.16)
	return b


## The grey of a locked face; `k` darkens the lit parts of the rim a bit more.
static func _dull(c: Color, k: float) -> Color:
	var l: float = c.get_luminance()
	var g: Color = Color(l, l, l).lerp(c, LOCK_HUE) * (LOCK_VAL * k)
	return Color(g.r, g.g, g.b, c.a)


static func _tone(b: ChamferBox, c: float, top: Color, bottom: Color, rim: Color, light: Color, dark: Color, w: float) -> void:
	b.cut = c; b.fill_top = top; b.fill_bottom = bottom; b.rim = rim; b.rim_light = light; b.rim_dark = dark; b.rim_w = w
