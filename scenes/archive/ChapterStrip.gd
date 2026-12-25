class_name ChapterStrip
extends ArchiveKit.Tap
## A chapter of the chronicle as a wide picture of its place (the fights' own background), its name and how many of its passages are told. A chapter with
## none yet is dark: a lock and the stage that opens it.

const HIGH: float = 236.0
const RIM: float = 10.0
const LOOK: float = 560.0          # how far down the 1080 x 1920 picture the strip looks
const DARK: Color = Color(0.24, 0.24, 0.29)

var _view: AtlasTexture
var _pic: TextureRect


func setup(ch: int, parts: Array) -> ChapterStrip:
	name = "Chapter_%d" % ch
	custom_minimum_size = Vector2(0.0, HIGH)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var told: int = parts.filter(func(p: Dictionary) -> bool: return ArchiveBook.is_told(p)).size()
	disabled = told == 0
	_view = AtlasTexture.new()
	_view.atlas = load("res://assets/sprites/backgrounds/%s.png" % _place_of(ch)) as Texture2D
	_pic = TextureRect.new()
	_pic.texture = _view
	_pic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_pic.modulate = DARK if told == 0 else Color(0.86, 0.86, 0.9)
	_pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_pic)
	_pic.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, int(RIM))
	var shade := TextureRect.new()   # the words stand on the dark side
	var fall := GradientTexture2D.new()
	fall.width = 64; fall.height = 1
	fall.gradient = Gradient.new()
	fall.gradient.colors = PackedColorArray([Color(0.02, 0.02, 0.04, 0.8), Color(0.02, 0.02, 0.04, 0.0)])
	shade.texture = fall
	shade.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shade)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, int(RIM))
	shade.anchor_right = 0.6
	var word: Label = ArchiveKit.title(Loc.t("CHAPTER %d") % ch if ch > 0 else "PROLOGUE", 52)
	_words(word, -58.0 if ch > 0 else -36.0, 70.0)
	if ch > 0:
		var count: Label = ArchiveArt.text("%d / %d" % [told, parts.size()], 34, UiKit.CREAM, false)
		_words(count, 10.0, 48.0)
	if told == 0: _shut(str((parts[0] as Dictionary).get("stage", "")))
	resized.connect(_look)
	return self


## A line at the left, `down` from the middle of the strip.
func _words(l: Label, down: float, high: float) -> void:
	add_child(l)
	l.set_anchors_and_offsets_preset(Control.PRESET_HCENTER_WIDE)
	l.offset_left = 40.0; l.offset_right = -200.0; l.offset_top = down; l.offset_bottom = down + high


static func _place_of(ch: int) -> String:
	if ch == 0: return "bg_home"
	var dm: Node = (Engine.get_main_loop() as SceneTree).root.get_node("DataManager")
	return str((dm.call("get_stage", ch, 1) as Dictionary).get("background", BattleBackdrop.PLACES[0]))


func _shut(stage: String) -> void:
	var box := VBoxContainer.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	add_child(box)
	box.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
	box.offset_left = -190.0; box.offset_right = -40.0
	var lock: TextureRect = UiKit.icon_rect("lock", 84)
	lock.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	box.add_child(lock)
	box.add_child(ArchiveArt.text(stage, 34, UiKit.CREAM))


## The strip looks at the picture through a window of its own size, so that a pixel of the picture keeps its size.
func _look() -> void:
	var k: float = float(_view.atlas.get_width()) / 1080.0
	var w: float = size.x - RIM * 2.0
	_view.region = Rect2((1080.0 - w) * 0.5 * k, LOOK * k, w * k, (size.y - RIM * 2.0) * k)
