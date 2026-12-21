class_name CursedButton
extends HomeChrome.HangTab
## The CURSED tab under the stage banner (Cursed Expedition, CursedRun): shown on a cleared stage once the mode is open; a tap
## opens the Curse sheet. A violet face, a skull and its caption; it breathes slowly so it reads as live without pulling the eye
## off PLAY.

const WIDTH: float = 360.0
const SHOWN: float = 60.0   # how far the tab hangs below the banner


func _init() -> void:
	super("tab_cursed")
	name = "CursedBtn"
	hang = HomeStageView.TAB_TOUCH - SHOWN
	var ic: TextureRect = UiKit.icon_rect("skull", 44)
	ic.modulate = Color("d9b8ff")
	row.add_child(ic)
	var l := Label.new()
	l.text = "CURSED"
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(l, 28, Color("c9a2ff"), 5)
	row.add_child(l)
	var go := TextureRect.new()
	go.texture = UiKit.chevron(1)
	go.texture_filter = UiKit.ICON_FILTER
	go.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	go.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	go.custom_minimum_size = Vector2(22.0, 30.0)
	go.modulate = Color("c9a2ff")
	go.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(go)


func _ready() -> void:
	UiLive.breathe(_body, 0.16, 2.6)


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
