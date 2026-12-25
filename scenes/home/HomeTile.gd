class_name HomeTile
extends Button
## One of the four screens on Home as a wide poster (art_src/ui_modes/home_posters.py): the picture, the name on its dark foot, a note in the corner
## (what is left there today) and a red dot while something waits. The whole tile is the button.

const SHEET: String = "res://assets/sprites/ui/home_posters.png"
const CELL: Vector2 = Vector2(172.0, 76.0)
const ORDER: Array[String] = ["HERO", "MODES", "SHOP", "ARCHIVE"]
const PX: float = ModePoster.PX
const RIM: float = 16.0   # the stone of the frame shows round the picture

var dot: TextureRect
var note: Label
var _poster: ModePoster
var _at: int = 0


func _init(id: String) -> void:
	name = "%sBtn" % id.capitalize()
	focus_mode = Control.FOCUS_NONE
	clip_contents = true
	_at = ORDER.find(id)
	ButtonKit.set_faces(self, "slate")
	_poster = ModePoster.new().cut(SHEET, CELL, 2, _at)
	add_child(_poster)
	var title: Label = ArchiveArt.text(id, 38, UiTokens.GOLD_LIGHT)
	title.name = "Title"
	UiTokens.style(title, "title", UiTokens.GOLD_LIGHT)
	title.add_theme_font_size_override("font_size", 40)
	title.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	title.offset_top = -72.0; title.offset_bottom = -10.0
	add_child(title)
	note = ArchiveArt.text("", 22, UiKit.CREAM)
	note.name = "Note"
	note.add_theme_stylebox_override("normal", _plate())
	note.position = Vector2(14.0, 14.0)
	note.visible = false
	add_child(note)
	dot = ArchiveArt.dot(self, false)


func _ready() -> void:
	for state: String in ["normal", "hover", "pressed", "disabled", "hover_pressed"]:   # the thin frame of a card, as on MODES and in the ARCHIVE
		add_theme_stylebox_override(state, get_theme_stylebox("panel", "Card"))
	button_down.connect(func() -> void: modulate = Color(0.72, 0.72, 0.78))
	button_up.connect(func() -> void: modulate = Color.WHITE)
	resized.connect(_fit)
	_fit()


## A lower tile shows fewer rows of the picture: the sky goes, the foot with the name stays.
func _fit() -> void:
	var part: AtlasTexture = _poster.texture as AtlasTexture
	var shown := Vector2(minf(CELL.x, floorf((size.x - RIM) / PX)), minf(CELL.y, floorf((size.y - RIM) / PX)))
	if shown.x <= 0.0 or shown.y <= 0.0: return
	var cell := Vector2(CELL.x * float(_at % 2), CELL.y * floorf(float(_at) / 2.0))
	part.region = Rect2(cell + Vector2(floorf((CELL.x - shown.x) * 0.5), CELL.y - shown.y), shown)
	_poster.size = shown * PX
	_poster.position = ((size - _poster.size) * 0.5).round()


func set_note(text: String) -> void:
	note.text = text
	note.visible = not text.is_empty()
	note.reset_size()


func _plate() -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0.05, 0.04, 0.05, 0.86)
	s.border_color = Color("8a6a34")
	s.set_border_width_all(2)
	s.content_margin_left = 12.0; s.content_margin_right = 12.0; s.content_margin_top = 2.0; s.content_margin_bottom = 4.0
	return s
