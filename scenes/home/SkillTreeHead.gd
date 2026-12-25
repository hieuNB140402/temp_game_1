class_name SkillTreeHead
extends VBoxContainer
## The top of the skill screen: the wallet, then BACK level with the name of the hero whose tree this is.

signal back_pressed

const COINS: Array = [["gold", UiKit.GOLD], ["gems", UiKit.CYAN], ["hellEmber", UiKit.EMBER]]

const NAME_ROOM: float = 560.0   # BACK and the ends of the ribbon stay clear

var _chips: Dictionary = {}


func setup(hero_name: String) -> void:
	add_theme_constant_override("separation", 22)
	var row := HBoxContainer.new()
	row.custom_minimum_size = Vector2(0.0, 76.0)
	row.add_theme_constant_override("separation", 12)
	add_child(row)
	for c: Array in COINS:
		var chip: CurrencyChip = CurrencyChip.new().setup(UiKit.currency_icon(str(c[0]), 46), c[1] as Color)
		row.add_child(chip)
		_chips[c[0]] = chip
	var head: Control = TabHeader.with_back(hero_name.to_upper(), func() -> void: back_pressed.emit())
	var title: Label = head.find_children("*", "Label", true, false)[0]
	title.name = "HeroName"
	UiKit.fit_font(title, NAME_ROOM, title.get_theme_font_size("font_size"), 34)
	add_child(head)


func set_wallet(have: Dictionary) -> void:
	for c: String in _chips: (_chips[c] as CurrencyChip).set_value(UiKit.fmt_int(int(have.get(c, 0))))
