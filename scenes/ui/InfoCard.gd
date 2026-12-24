class_name InfoCard
extends PanelContainer
## A game mode as a tile, every one the same size: its poster (ModePoster), name and progress (`info`, two lines at most) over the button that starts it, and in
## the corner a "more" button for its rules (`more_pressed`; ModeInfoDialog). Used by the Modes screen.
## The start button is a ButtonKit button of `role` (primary: OPEN, HUNT, START...; reward: a [WATCH AD] card); locked, the kit dims it.

signal more_pressed

const HEIGHT: float = 502.0
const TEXT_W: float = 446.0   # what a line may take inside the frame
const EDGE: float = 12.0     # the stone frame

var icon: String = ""
var desc: String = ""
var title_label: Label
var poster: ModePoster
var info: Label
var button: Button
var button_label: Label


func setup(mode: String, icon_name: String, title: String, desc_text: String, button_text: String, info_color: Color, button_icon: String = "sword", role: String = "primary") -> InfoCard:
	icon = icon_name
	desc = desc_text
	theme_type_variation = "Card"
	custom_minimum_size.y = HEIGHT
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	poster = ModePoster.new().setup(mode)
	var back := Control.new()   # the poster reaches to the stone frame, past the panel's margins
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	back.add_child(poster)
	add_child(back)
	back.resized.connect(func() -> void: poster.position = Vector2((back.size.x - ModePoster.CELL * ModePoster.PX) * 0.5, EDGE - back.position.y))
	var col := VBoxContainer.new()
	col.alignment = BoxContainer.ALIGNMENT_END
	col.add_theme_constant_override("separation", 2)
	add_child(col)
	title_label = Label.new()
	title_label.text = title
	title_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiTokens.style(title_label, "title", UiTokens.GOLD_LIGHT)
	col.add_child(title_label)
	var lines := VBoxContainer.new()   # two lines of room also while there is less to say: the buttons of a row stand level
	lines.custom_minimum_size.y = 72.0
	col.add_child(lines)
	info = Label.new()
	info.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiTokens.style(info, "small", info_color)
	lines.add_child(info)
	var more: MoreButton = MoreButton.make("MoreBtn", func() -> void: more_pressed.emit())
	more.size_flags_horizontal = Control.SIZE_SHRINK_END
	more.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	add_child(more)
	button = Button.new()
	button.custom_minimum_size = Vector2(400.0, 104.0)
	button.focus_mode = Control.FOCUS_NONE
	ButtonKit.assign(button, role)
	var bh := HBoxContainer.new()
	bh.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bh.alignment = BoxContainer.ALIGNMENT_CENTER
	bh.add_theme_constant_override("separation", 10)
	bh.mouse_filter = Control.MOUSE_FILTER_IGNORE
	button.add_child(bh)
	if not button_icon.is_empty():
		bh.add_child(UiKit.icon_rect(button_icon, 48))
	button_label = Label.new()
	button_label.text = button_text
	button_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	button_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(button_label, 28, UiKit.CREAM, 6)
	bh.add_child(button_label)
	button.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	col.add_child(button)
	return self


func _ready() -> void:
	UiKit.fit_font(title_label, TEXT_W, title_label.get_theme_font_size("font_size"), 30)   # a long name must not widen its column


## A long caption (NEW MAP IN 4H 41M) is set smaller and without its icon, so it stays inside the button; a short one is left alone.
func fit_label() -> void:
	var icons: Array[Node] = button.find_children("*", "TextureRect", true, false)
	for ic: Node in icons:
		(ic as TextureRect).visible = true
	button_label.add_theme_font_size_override("font_size", 28)
	if button_label.get_minimum_size().x + 58.0 <= button.custom_minimum_size.x - 28.0:
		return
	button_label.add_theme_font_size_override("font_size", 22)
	UiKit.fit_font(button_label, button.custom_minimum_size.x - 48.0, 22, 18)   # inside the stone frame
	for ic: Node in icons:
		(ic as TextureRect).visible = false


## The progress lines: set smaller when one is longer than the tile.
func set_info(text: String, shown: bool) -> void:
	info.text = text
	info.visible = shown
	var size_px: int = 26
	var font: Font = info.get_theme_font("font")
	while size_px > 19 and font.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_CENTER, -1, size_px).x > TEXT_W: size_px -= 1
	info.add_theme_font_size_override("font_size", size_px)


func set_enabled(on: bool) -> void:
	poster.set_open(on)
	button.disabled = not on   # the kit's lock hook dims the button's content
