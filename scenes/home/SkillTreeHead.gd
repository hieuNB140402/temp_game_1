class_name SkillTreeHead
extends VBoxContainer
## The top of the skill screen: the wallet, then BACK level with the title, as on every screen opened from Home.

signal back_pressed

const COINS: Array = [["gold", UiKit.GOLD], ["gems", UiKit.CYAN], ["hellEmber", UiKit.EMBER]]

var _chips: Dictionary = {}


func setup() -> void:
	add_theme_constant_override("separation", 22)
	var row := HBoxContainer.new()
	row.custom_minimum_size = Vector2(0.0, 76.0)
	row.add_theme_constant_override("separation", 12)
	add_child(row)
	for c: Array in COINS:
		var chip: CurrencyChip = CurrencyChip.new().setup(UiKit.currency_icon(str(c[0]), 46), c[1] as Color)
		row.add_child(chip)
		_chips[c[0]] = chip
	add_child(TabHeader.with_back("SKILLS", func() -> void: back_pressed.emit()))


func set_wallet(have: Dictionary) -> void:
	for c: String in _chips: (_chips[c] as CurrencyChip).set_value(UiKit.fmt_int(int(have.get(c, 0))))
