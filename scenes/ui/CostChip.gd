class_name CostChip
extends PanelContainer
## An amount of a resource without words: its icon and the number in a small dark frame. Used for what the player has (the wallet row of
## a dialog) and for a price inside a button; a price the player cannot pay is red.

const SHORT_COL: Color = Color("ff8a78")

var value_label: Label
var _pic: TextureRect
var _sign: String = ""
var _amount: int = 0
var _price: bool = false


## `currency` is a save-file currency id (UiKit.CURRENCY_ICONS). `text_size`: 32 for a wallet, 28 in a wide button, 22 in a narrow one; the
## icon and the frame follow it. `plus` puts a "+" before the number (what an ad pays).
func setup(currency: String, amount: int, text_size: int = 32, short: bool = false, plus: bool = false) -> CostChip:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_sign = "+" if plus else ""
	var k: float = float(text_size - 22) / 10.0
	var box: ChamferBox = HomeChrome.make("chip")
	box.content_margin_left = lerpf(8.0, 18.0, k)
	box.content_margin_right = lerpf(10.0, 22.0, k)
	box.content_margin_top = lerpf(3.0, 8.0, k)
	box.content_margin_bottom = box.content_margin_top
	add_theme_stylebox_override("panel", box)
	var hb := HBoxContainer.new()
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_theme_constant_override("separation", roundi(lerpf(5.0, 12.0, k)))
	add_child(hb)
	_pic = UiKit.currency_icon(currency, roundi(lerpf(32.0, 48.0, k))) as TextureRect
	hb.add_child(_pic)
	value_label = Label.new()
	value_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	value_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	value_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	UiKit.style_label(value_label, text_size, SHORT_COL if short else UiKit.CREAM, 4)
	hb.add_child(value_label)
	set_amount(amount)
	return self


func set_currency(currency: String) -> void: _pic.texture = UiKit.currency_tex(currency)


func set_amount(amount: int) -> void:
	_amount = amount
	value_label.text = _sign + UiKit.fmt_short(amount, _price)


## What something costs: rounded up, never down.
func as_price() -> CostChip:
	_price = true
	set_amount(_amount)
	return self


## The row over a dialog with what the player has: one wide chip for each of `currencies`. Returns currency id -> its chip.
static func wallet(parent: Control, currencies: Array[String]) -> Dictionary:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	parent.add_child(row)
	var chips: Dictionary = {}
	for cur: String in currencies:
		var chip: CostChip = CostChip.new().setup(cur, 0)
		chip.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(chip)
		chips[cur] = chip
	return chips
