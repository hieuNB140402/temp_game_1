class_name CursedButton
extends Button
## The square CURSED button beside PLAY (Cursed Expedition, CursedRun): shown on a cleared stage once the mode is open. A violet
## lacquer face, a skull and its caption; it breathes slowly so it reads as live without pulling the eye off PLAY.

const SIZE: float = 150.0


func _ready() -> void:
	name = "CursedBtn"
	focus_mode = Control.FOCUS_NONE
	theme_type_variation = "BtnCursed"
	UiLive.breathe(self, 0.14, 2.6)
	UiLive.shine(self, 0.5)
	var vb := VBoxContainer.new()
	vb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 0)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(vb)
	var ic: TextureRect = UiKit.icon_rect("skull", 72)
	ic.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(ic)
	var l := Label.new()
	l.text = "CURSED"
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(l, 24, Color("f0e2ff"), 5)
	vb.add_child(l)


## The stage's best Curse count as small violet skulls (1-3) for the stage banner's tag row.
static func add_marks(row: HBoxContainer, count: int) -> void:
	if count <= 0: return
	for i: int in range(count):
		var s: TextureRect = UiKit.icon_rect("skull", 44)
		s.modulate = Color("e9d2ff")   # a light violet wash: the bone stays readable on the dark banner
		row.add_child(s)
	var l := Label.new()
	l.text = "CURSED x%d" % count
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	UiKit.style_label(l, 24, CursedOverlay.VIOLET, 5)
	row.add_child(l)
