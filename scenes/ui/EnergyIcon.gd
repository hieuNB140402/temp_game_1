class_name EnergyIcon
extends TextureRect
## The energy (AP) icon, the owner's blue swirl, wherever AP is shown (art_src/ui_energy): "energy" the big one with its sparks, "point" one point of
## the AP row, "orb" beside a cost, "small" for a line of text.

const DIR: String = "res://assets/sprites/ui/energy/"
const ORB: Vector2 = Vector2(32.0, 41.0)
const POINT: Vector2 = Vector2(48.0, 61.0)
const SPENT: Color = Color(0.30, 0.31, 0.42, 0.75)   # an empty point of AP
const DEAR: Color = Color(0.55, 0.52, 0.62)          # a cost the hero cannot pay
const SPARK: Color = Color(0.45, 0.85, 1.0)

static var _boxes: Dictionary = {}

var dear: bool = false:
	set(v):
		dear = v
		self_modulate = DEAR if v else Color.WHITE


static func make(kind: String = "orb") -> EnergyIcon:
	var t := EnergyIcon.new()
	t.texture = load(DIR + kind + ".png") as Texture2D
	t.custom_minimum_size = t.texture.get_size()
	t.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return t


## The face of one point in the AP row.
static func orb(lit: bool) -> StyleBoxTexture:
	if not _boxes.has(lit):
		var b := StyleBoxTexture.new()
		b.texture = load(DIR + "point.png") as Texture2D
		b.modulate_color = Color.WHITE if lit else SPENT
		_boxes[lit] = b
	return _boxes[lit] as StyleBoxTexture


## The icon inside a RichTextLabel, kept on the line of the word before it.
static func inline() -> String:
	return char(0xA0) + "[img]" + DIR + "small.png[/img]"
