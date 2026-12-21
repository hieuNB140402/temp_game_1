class_name ShopButton
extends Button
## A button of the Shop (OPEN, BUY, WATCH AD): a small caption over an icon and a text, in a ButtonKit face ("play" ember for the
## primary actions, "gold" for a reward, "violet" for the S chest, "slate", or a role name). When it cannot be used (`disabled`) it
## shows the locked face and ButtonKit dims its caption, icon and text, so a price the wallet cannot pay reads as greyed.

var caption: Label
var label: Label

var _icon: TextureRect
var _base_size: int = 32


func setup(caption_text: String, icon_name: String, text_: String, family: String = "play", font_size: int = 32) -> ShopButton:
	focus_mode = Control.FOCUS_NONE
	_base_size = font_size
	resized.connect(_fit_label)
	custom_minimum_size = Vector2(0.0, UiTokens.TOUCH)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ShopStyle.states(self, family)
	var vb := VBoxContainer.new()
	vb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vb.offset_left = 10.0; vb.offset_right = -10.0; vb.offset_top = 4.0; vb.offset_bottom = -4.0
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", -2)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(vb)
	caption = Label.new()
	caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caption.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(caption, 22, Color(1.0, 0.93, 0.78, 0.9), 4)
	vb.add_child(caption)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 8)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(row)
	_icon = UiKit.icon_rect("coin", 44)
	row.add_child(_icon)
	label = Label.new()
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(label, font_size, UiKit.CREAM, 6)
	row.add_child(label)
	set_content(caption_text, icon_name, text_)
	return self


## The three parts at once: the caption (hidden when empty), the icon (an atlas name, hidden when empty) and the text.
func set_content(caption_text: String, icon_name: String, text_: String) -> void:
	caption.text = caption_text
	caption.visible = not caption_text.is_empty()
	_icon.visible = not icon_name.is_empty()
	if _icon.visible:
		_icon.texture = UiKit.icon(icon_name)
		_icon.modulate = Color.WHITE
	label.text = text_
	_fit_label()


## A text that is wider than the button (a long Vietnamese word) is set smaller; one that fits keeps the size it was made with.
func _fit_label() -> void:
	if label != null and size.x > 40.0:
		UiKit.fit_font(label, size.x - 20.0 - (52.0 if _icon.visible else 0.0), _base_size, 18)


## A currency icon with its own tint (the special key is gold-tinted).
func set_currency_icon(currency: String) -> void:
	_icon.visible = true
	_icon.texture = UiKit.icon(str(UiKit.CURRENCY_ICONS.get(currency, "coin")))
	_icon.modulate = Color(1.0, 0.82, 0.35) if currency == "goldenKeys" else Color.WHITE
	_fit_label()
