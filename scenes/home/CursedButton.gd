class_name CursedButton
extends HomeIconButton
## The CURSED button beside PLAY (Cursed Expedition, CursedRun): shown on a cleared stage once the mode is open; a tap opens the
## Curse sheet. A violet face, a skull and its caption.

const WIDTH: float = 172.0


func _init() -> void:
	name = "CursedBtn"
	icon_name = "skull"
	caption = "CURSED"
	icon_px = 84
	font_size = 20
	frame_name = "special"


func _ready() -> void:
	super()
	icon_view.modulate = Color("e9d2ff")


## The stage's best Curse count as small violet skulls (1-3) for the stage banner's tag row.
static func add_marks(tags: HBoxContainer, count: int) -> void:
	if count <= 0: return
	for i: int in range(count):
		var s: TextureRect = UiKit.icon_rect("skull", 44)
		s.modulate = Color("e9d2ff")   # a light violet wash: the bone stays readable on the dark banner
		tags.add_child(s)
	var l := Label.new()
	l.text = Loc.t("CURSED x%d") % count
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	UiKit.style_label(l, 24, CursedOverlay.VIOLET, 5)
	tags.add_child(l)
