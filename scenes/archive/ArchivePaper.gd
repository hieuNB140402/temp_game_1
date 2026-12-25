class_name ArchivePaper
extends RefCounted
## The papers of the ARCHIVE's inner pages, pinned on the wooden wall: a large sheet of any size, small ones with a dark window, wax seals, and writing in ink.
## The sheet is painted by art_src/ui_modes/archive_papers.py; one art pixel is 4 px.

const SHEET: String = "res://assets/sprites/ui/archive_papers.png"
const WOOD: String = "res://assets/sprites/ui/scene_wall.png"
const CRYPT: String = "res://assets/sprites/ui/scene_crypt.png"
const PX: float = 4.0
const INK: Color = Color("35190f")
const RED: Color = Color("6d1d14")
const FADED: Color = Color(0.21, 0.1, 0.06, 0.5)
const CELLS: Dictionary = {   # CELLS of archive_papers.py
	"PAGE": Rect2(0, 0, 256, 520), "SMALL_1": Rect2(256, 0, 84, 97), "SMALL_2": Rect2(256, 97, 84, 97), "SMALL_3": Rect2(256, 194, 84, 97),
	"SEAL": Rect2(256, 291, 26, 26), "SEAL_OFF": Rect2(282, 291, 26, 26),
}


static func _part(cell: String) -> AtlasTexture:
	var part := AtlasTexture.new()
	part.atlas = load(SHEET) as Texture2D
	part.region = CELLS[cell]
	return part


## A large sheet; `fit` gives it its place. Its torn edge keeps its pixels, a longer one repeats the middle.
static func make() -> NinePatchRect:
	var n := NinePatchRect.new()
	n.name = "Paper"
	n.texture = _part("PAGE")
	n.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	n.patch_margin_left = 20; n.patch_margin_right = 20; n.patch_margin_top = 16; n.patch_margin_bottom = 12
	n.axis_stretch_horizontal = NinePatchRect.AXIS_STRETCH_MODE_TILE
	n.axis_stretch_vertical = NinePatchRect.AXIS_STRETCH_MODE_TILE
	n.scale = Vector2(PX, PX)
	n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return n


static func fit(paper: NinePatchRect, r: Rect2) -> void:
	paper.position = r.position
	paper.size = (r.size / PX).floor()


## A cell of the sheet at its own size.
static func art(cell: String) -> TextureRect:
	var t := TextureRect.new()
	t.texture = _part(cell)
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.size = (CELLS[cell] as Rect2).size * PX
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


## A framed opening in a sheet with the dark of the crypt in it. What is put into the returned control is cut at its edge.
static func window(frame: Panel) -> Control:
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var s := StyleBoxFlat.new()
	s.bg_color = Color("120b0b"); s.border_color = Color("3a1f16")
	s.set_border_width_all(8); s.set_corner_radius_all(0)
	frame.add_theme_stylebox_override("panel", s)
	var hole := Control.new()
	hole.name = "Hole"
	hole.clip_contents = true
	hole.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hole.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 8)
	frame.add_child(hole)
	var wall := TextureRect.new()
	wall.texture = load(CRYPT) as Texture2D
	wall.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	wall.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	wall.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	wall.modulate = Color(0.95, 0.85, 0.85)
	wall.mouse_filter = Control.MOUSE_FILTER_IGNORE
	wall.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hole.add_child(wall)
	return hole


## Writing on a sheet, dark and without an outline; `gothic` in the letters of the titles. One line, made smaller until it fits `r`.
static func ink(host: Node, text: String, px: int, r: Rect2, col: Color = INK, gothic: bool = false, centred: bool = true) -> Label:
	var l: Label = ArchiveArt.text(text, px, col, centred)
	_dry(l, col, gothic)
	ScenePage.put(host, l, r)
	UiKit.fit_font(l, r.size.x, px, 20)
	l.size = r.size
	return l


## A passage in ink, as large as `r` lets it be.
static func passage(host: Node, text: String, px: int, r: Rect2) -> Label:
	var l: Label = ArchiveArt.text(text, px, INK, false, true)
	_dry(l, INK, false)
	l.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	ScenePage.put(host, l, r)
	var font: Font = l.get_theme_font("font")
	var at: int = px
	while at > 24 and font.get_multiline_string_size(l.atr(text), HORIZONTAL_ALIGNMENT_LEFT, r.size.x, at).y > r.size.y: at -= 1
	l.add_theme_font_size_override("font_size", at)
	l.size = r.size
	return l


static func _dry(l: Label, col: Color, gothic: bool) -> void:
	if gothic: l.add_theme_font_override("font", UiTokens.title_font())
	l.add_theme_constant_override("outline_size", 0)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_shadow_color", Color(1.0, 0.93, 0.75, 0.3))


static func rule(host: Node, r: Rect2) -> void:
	var c := ColorRect.new()
	c.color = Color(INK, 0.4)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ScenePage.put(host, c, r)
