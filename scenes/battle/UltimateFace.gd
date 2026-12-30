class_name UltimateFace
extends Control
## The face of EXECUTE, the hero's ultimate (CombatMechHud lays the button on the deck): his own ultimate as a wide picture on coal, its name, a rim of hot gold, and a fire that
## burns behind it and licks over its upper edge. As it comes up the fire leaps and a light runs over it. Pictures and fire: art_src/ui_skill_tree/ultimate.py.

const FIRE: String = "res://assets/sprites/ui/ultimate_fire.png"
const CELL: Vector2 = Vector2(128.0, 24.0)
const COLS: int = 4
const FRAMES: int = 24
const FPS: float = 14.0
const PX: float = 5.0
const REACH: float = 30.0      # how far the fire stands over the button's upper edge: under the names on the cards
const LEAP: float = 0.5        # seconds of the entrance
const RIM: float = 12.0
const PIC: float = 640.0 / 260.0   # the pictures' shape

var _fire: Node2D
var _tex: Texture2D
var _flash: ColorRect
var _rim: Control
var _t: float = 0.0
var _up: float = 9.0
var _frame: int = -1


## Dresses `btn`; `sk` is the ultimate's data.
static func dress(btn: Button, sk: Dictionary) -> UltimateFace:
	HudChrome.states(btn, "primary")   # its role: an attack
	for st: String in ["normal", "hover", "pressed", "focus"]:
		if not btn.has_theme_stylebox_override(st) or not btn.get_theme_stylebox(st) is ChamferBox: continue
		var b: ChamferBox = btn.get_theme_stylebox(st).duplicate() as ChamferBox
		b.fill_top = Color("5a1a0c") if st != "pressed" else Color("2c0c06"); b.fill_bottom = Color("1c0705")
		b.rim = Color("e0982e"); b.rim_light = Color("ffe9a8"); b.rim_dark = Color("7a3c10")
		b.glow = Color(1.0, 0.42, 0.08, 0.55); b.glow_px = 14.0
		btn.add_theme_stylebox_override(st, b)
	var f := UltimateFace.new()
	f.name = "Face"
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	f.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	btn.add_child(f)
	f._build(sk)
	return f


func _build(sk: Dictionary) -> void:
	_tex = load(FIRE) as Texture2D
	_fire = Node2D.new()
	_fire.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_fire.show_behind_parent = true
	_fire.draw.connect(_draw_fire)
	get_parent().add_child(_fire)
	var box := Control.new()
	box.name = "Art"
	box.clip_contents = true
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, int(RIM))
	add_child(box)
	var path: String = SkillTreeArt.DIR + str(sk.get("id", "")) + "_w.png"
	if ResourceLoader.exists(path):
		var pic: TextureRect = SkillTreeArt.picture_rect(load(path) as Texture2D)
		box.add_child(pic)
		var dusk := TextureRect.new()   # the picture goes over into the coal under the words
		dusk.texture = _dusk()
		dusk.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		dusk.mouse_filter = Control.MOUSE_FILTER_IGNORE
		box.add_child(dusk)
		var coal := ColorRect.new()
		coal.color = Color("2a0b06")
		coal.mouse_filter = Control.MOUSE_FILTER_IGNORE
		box.add_child(coal)
		box.resized.connect(func() -> void:
			pic.size = Vector2(box.size.y * PIC, box.size.y)
			dusk.size = pic.size
			coal.position.x = pic.size.x; coal.size = Vector2(maxf(0.0, box.size.x - pic.size.x), box.size.y))
	var col := VBoxContainer.new()
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", -12)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(col)
	SkillPlate.marks(self, sk, Vector2(RIM + 4.0, RIM + 4.0))
	var big := Label.new()
	big.text = "EXECUTE"
	UiTokens.style(big, "title", Color("ffe9a8"))
	big.add_theme_font_size_override("font_size", 60)
	var small := Label.new()
	small.text = str(sk.get("name", ""))
	small.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	small.max_lines_visible = 2
	UiTokens.style(small, "body", UiTokens.TEXT)
	small.add_theme_font_override("font", UiTokens.bold_font())
	small.add_theme_font_size_override("font_size", 28)
	small.add_theme_constant_override("line_spacing", -6)
	for l: Label in [big, small]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		l.add_theme_color_override("font_outline_color", Color("1a0503")); l.add_theme_constant_override("outline_size", 12)
		col.add_child(l)
	resized.connect(func() -> void:   # a low button (a short screen) gets smaller words
		big.add_theme_font_size_override("font_size", clampi(int(size.y * 0.37), 38, 60))
		small.add_theme_font_size_override("font_size", clampi(int(size.y * 0.18), 22, 28))
		var x: float = clampf((size.y - RIM * 2.0) * PIC * 0.92, size.x * 0.3, size.x * 0.46)
		col.position = Vector2(x, 0.0); col.size = Vector2(size.x - x - 22.0, size.y - 10.0))
	_rim = Control.new()
	_rim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, int(RIM) - 2)
	_rim.draw.connect(func() -> void:
		var tb := TriBatch.new()
		var o := Rect2(Vector2.ZERO, _rim.size)
		for e: Array in [[0.0, 5.0, Color("ffcf62")], [5.0, 3.0, Color("a8481a")]]:   # hot gold, then its glow on the coal
			var b: Rect2 = o.grow(-float(e[0])); var w: float = float(e[1]); var c: Color = e[2] as Color
			tb.rect(Rect2(b.position, Vector2(b.size.x, w)), c); tb.rect(Rect2(b.position + Vector2(0.0, b.size.y - w), Vector2(b.size.x, w)), c)
			tb.rect(Rect2(b.position, Vector2(w, b.size.y)), c); tb.rect(Rect2(b.position + Vector2(b.size.x - w, 0.0), Vector2(w, b.size.y)), c)
		tb.flush(_rim.get_canvas_item()))
	add_child(_rim)
	_flash = ColorRect.new()
	_flash.color = Color("ffd98a"); _flash.modulate.a = 0.0
	_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_flash.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, int(RIM))
	add_child(_flash)


## It comes up: the button swells out of the fire.
func enter() -> void:
	_up = 0.0
	var btn: Button = get_parent() as Button
	btn.pivot_offset = btn.size * Vector2(0.5, 1.0)
	btn.scale = Vector2(0.9, 0.7)
	var tw: Tween = btn.create_tween().set_ignore_time_scale(true)
	tw.tween_property(btn, "scale", Vector2.ONE, 0.26).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_flash.modulate.a = 0.7
	_flash.create_tween().set_ignore_time_scale(true).tween_property(_flash, "modulate:a", 0.0, 0.4).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func _process(delta: float) -> void:
	if not is_visible_in_tree(): return
	_t += delta; _up += delta
	var now: int = int(_t * FPS) % FRAMES
	if now == _frame and _up > LEAP + 0.1: return
	_frame = now
	_rim.modulate = Color(1.0, 1.0, 1.0).lerp(Color(1.35, 1.2, 1.0), 0.5 + 0.5 * sin(_t * 4.4))   # it glows and dims like a coal
	_fire.queue_redraw()


@warning_ignore("integer_division")
func _draw_fire() -> void:
	if _frame < 0 or size.x < 10.0: return
	var k: float = clampf(_up / LEAP, 0.0, 1.0)
	var high: float = REACH * (minf(1.0, k * 3.0) + 0.75 * sin(k * PI))   # it leaps, then settles
	var src := Rect2(Vector2(float(_frame % COLS), float(_frame / COLS)) * CELL, CELL)
	var h: float = CELL.y * PX * maxf(1.0, high / REACH * 0.8)
	var y: float = -high   # its bed stays behind the button, only the tongues look over it
	var x: float = 0.0
	while x < size.x - 0.5:
		var w: float = minf(CELL.x * PX, size.x - x)
		_fire.draw_texture_rect_region(_tex, Rect2(x, y, w, h), Rect2(src.position, Vector2(w / PX, CELL.y)))
		x += w


static var _shade: GradientTexture2D

static func _dusk() -> GradientTexture2D:
	if _shade == null:
		var g := Gradient.new()
		g.set_color(0, Color("1c070500")); g.set_color(1, Color("2a0b06ff"))
		g.set_offset(0, 0.62); g.set_offset(1, 1.0)
		_shade = GradientTexture2D.new()
		_shade.gradient = g; _shade.width = 128; _shade.height = 4
	return _shade
