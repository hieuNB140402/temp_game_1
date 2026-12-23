class_name InfoCard
extends PanelContainer
## Framed feature card: big pixel icon, title, description and an action button (icon + label). Used by the Modes and Talents tabs.
## The button is a ButtonKit button of `role` (primary: OPEN, HUNT, START...; reward: a [WATCH AD] card); locked, the kit dims it.

var title_label: Label
var desc_label: Label
var button: Button
var button_label: Label
var body: VBoxContainer


func setup(icon_name: String, title: String, desc: String, button_text: String, button_icon: String = "sword", role: String = "primary") -> InfoCard:
	theme_type_variation = "Card"
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 22)
	add_child(hb)
	var ic: TextureRect = UiKit.icon_rect(icon_name, 96)
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(ic)
	body = VBoxContainer.new()
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation", 8)
	hb.add_child(body)
	title_label = Label.new()
	title_label.text = title
	UiTokens.style(title_label, "heading", UiTokens.GOLD_LIGHT)
	body.add_child(title_label)
	desc_label = Label.new()
	desc_label.text = desc
	desc_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiTokens.style(desc_label, "small", UiTokens.TEXT_MUTED)
	body.add_child(desc_label)
	button = Button.new()
	button.custom_minimum_size = Vector2(250.0, 104.0)
	button.size_flags_vertical = Control.SIZE_SHRINK_CENTER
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
	hb.add_child(button)
	return self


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


func set_enabled(on: bool) -> void:
	button.disabled = not on   # the kit's lock hook dims the button's content
