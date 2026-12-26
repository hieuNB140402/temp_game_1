class_name TutorialLine
extends Control
## The words of a step or of a cutscene: a dark band across the screen that fades out to both sides, with one or two lines in the middle. It takes no finger.

const PX: int = 46
const PAD: float = 26.0

var _text: RichTextLabel
var _shown: String = ""
var _want: float = 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_mode = Node.PROCESS_MODE_ALWAYS
	modulate.a = 0.0


func _ready() -> void:
	_text = SkillText.label("", PX)
	_text.add_theme_color_override("default_color", UiTokens.TEXT)
	_text.add_theme_color_override("font_outline_color", Color("0a0608"))
	_text.add_theme_constant_override("outline_size", 10)
	_text.fit_content = true
	add_child(_text)


## `txt` in English (its Vietnamese from the table); `top`: where the band begins.
func say(txt: String, top: float, width: float) -> void:
	_want = 0.0 if txt.is_empty() else 1.0
	if txt.is_empty(): return
	if txt != _shown:
		_shown = txt
		_text.text = "[center]%s[/center]" % SkillText.bbcode(Loc.t(txt))
	var w: float = minf(width - 60.0, 960.0)
	_text.size = Vector2(w, 10.0)
	var rows: int = _text.get_line_count()
	while rows == 2 and w > 420.0:      # two lines of about the same length, never one word alone in the second
		_text.size = Vector2(w - 40.0, 10.0)
		if _text.get_line_count() > rows: break
		w -= 40.0
	_text.size = Vector2(w, 10.0)
	var h: float = _text.get_content_height() + PAD * 2.0
	size = Vector2(width, h)
	position = Vector2(0.0, top)
	_text.position = Vector2((width - w) * 0.5, PAD)
	_text.size = Vector2(w, h - PAD * 2.0)
	queue_redraw()


func step(secs: float) -> void: modulate.a = move_toward(modulate.a, _want, secs / 0.18)
func said() -> String: return _shown if _want > 0.0 else ""


func _draw() -> void:
	var ink := Color(0.03, 0.022, 0.032, 0.9)
	var out := Color(ink, 0.0)
	var gold := Color("b98a3a")
	for part: Array in [[Rect2(0.0, 0.0, size.x, size.y), ink, out], [Rect2(0.0, 0.0, size.x, 3.0), gold, Color(gold, 0.0)], [Rect2(0.0, size.y - 3.0, size.x, 3.0), gold, Color(gold, 0.0)]]:
		var r: Rect2 = part[0]
		var a: float = r.size.x * 0.22
		var x: Array[float] = [r.position.x, r.position.x + a, r.end.x - a, r.end.x]
		var c: Array[Color] = [part[2], part[1], part[1], part[2]]
		for i: int in range(3):
			draw_polygon(PackedVector2Array([Vector2(x[i], r.position.y), Vector2(x[i + 1], r.position.y), Vector2(x[i + 1], r.end.y), Vector2(x[i], r.end.y)]), PackedColorArray([c[i], c[i + 1], c[i + 1], c[i]]))
