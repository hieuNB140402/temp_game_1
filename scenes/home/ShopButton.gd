class_name ShopButton
extends Button
## A button of the Shop (OPEN, BUY, WATCH AD): one line, a word, an icon and a text (OPEN x1, a key, 3/1), in a ButtonKit face ("play" ember for the
## primary actions, "gold" for a reward, "violet" for the S chest, "slate", or a role name). When it cannot be used (`disabled`) it
## shows the locked face and ButtonKit dims its caption, icon and text, so a price the wallet cannot pay reads as greyed.

const SIDE: float = 34.0   # the stone rim at each end
const GAP: int = 10

var caption: Label
var label: Label

var _icon: TextureRect
var _lead: TextureRect
var _apart: Control
var _base_size: int = 32


func setup(caption_text: String, icon_name: String, text_: String, family: String = "play", font_size: int = 32) -> ShopButton:
	focus_mode = Control.FOCUS_NONE
	_base_size = font_size
	resized.connect(_fit_label)
	custom_minimum_size = Vector2(0.0, UiTokens.TOUCH)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ShopStyle.states(self, family)
	var row := HBoxContainer.new()   # one line: the face inside the stone rim has no room for a second
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	row.offset_left = SIDE; row.offset_right = -SIDE; row.offset_top = 4.0; row.offset_bottom = -4.0
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", GAP)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(row)
	_lead = UiKit.icon_rect("chest", 52)
	_lead.visible = false
	row.add_child(_lead)
	caption = Label.new()
	caption.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	caption.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(caption, font_size, Color(1.0, 0.93, 0.78), 6)
	row.add_child(caption)
	_apart = Control.new()   # what is opened, then its price
	_apart.custom_minimum_size.x = 12.0
	_apart.mouse_filter = Control.MOUSE_FILTER_IGNORE   # or a strip in the middle of the button took no tap
	_apart.visible = false
	row.add_child(_apart)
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
	if label == null or size.x < 40.0: return
	var room: float = size.x - SIDE * 2.0 - (44.0 + GAP if _icon.visible else 0.0) - (float(GAP) if caption.visible else 0.0)
	if _lead.visible: room -= 64.0 + GAP * 2
	var full: float = _wide(label, _base_size) + (_wide(caption, _base_size) if caption.visible else 0.0)
	var px: int = _base_size if full <= room else clampi(ceili(float(_base_size) * room / full) + 1, mini(18, _base_size), _base_size)   # as UiKit.near_px: a size that is only tried stays in memory
	while px > 18 and _wide(label, px) + (_wide(caption, px) if caption.visible else 0.0) > room: px -= 1
	for l: Label in [caption, label]: l.add_theme_font_size_override("font_size", px)


static func _wide(l: Label, px: int) -> float:
	return l.get_theme_font("font").get_string_size(l.tr(l.text), HORIZONTAL_ALIGNMENT_LEFT, -1, px).x + 8.0


## "chest x10" before the price: a picture (an atlas name, or `tex`) and a count instead of words.
func set_lead(picture: String, text_: String, tex: Texture2D = null) -> void:
	_lead.texture = tex if tex != null else UiKit.icon(picture)
	_lead.visible = true
	_apart.visible = true
	caption.text = text_
	caption.visible = true
	_fit_label()


## What it costs after the lead; "" for nothing more to pay than the lead says.
func set_price(currency: String, text_: String) -> void:
	label.text = text_
	set_currency_icon(currency)
	for c: Control in [_icon, label, _apart]: c.visible = not text_.is_empty()
	_fit_label()


## A currency icon with its own tint (the special key is gold-tinted).
func set_currency_icon(currency: String) -> void:
	_icon.visible = true
	_icon.texture = UiKit.icon(str(UiKit.CURRENCY_ICONS.get(currency, "coin")))
	_icon.modulate = Color.WHITE
	_fit_label()
