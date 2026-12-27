class_name SkillActions
extends HBoxContainer
## What can be done with the skill on show: a closed one has one button, the price that opens it; an open one EQUIP / UNEQUIP and the
## next level with its price. A price the wallet cannot pay is red.

signal unlock
signal equip
signal level_up

const H: float = 108.0

var _unlock_btn: ShopButton
var _equip_btn: ShopButton
var _level_btn: ShopButton


func _init() -> void:
	custom_minimum_size = Vector2(0.0, H)
	add_theme_constant_override("separation", 14)
	_unlock_btn = ShopButton.new().setup("", "", "", "primary", 38)
	_unlock_btn.pressed.connect(unlock.emit)
	var ember: Control = UiKit.currency_icon("hellEmber", 52)
	_unlock_btn.set_lead("", "", (ember as TextureRect).texture)   # the Embers, then the Gold
	ember.free()
	_equip_btn = ShopButton.new().setup("", "", "", "primary", 32)
	_equip_btn.size_flags_stretch_ratio = 0.62
	_equip_btn.pressed.connect(equip.emit)
	_level_btn = ShopButton.new().setup("", "", "", "reward", 38)
	_level_btn.pressed.connect(level_up.emit)
	for b: Array in [[_unlock_btn, "UnlockBtn"], [_equip_btn, "EquipBtn"], [_level_btn, "LevelBtn"]]:
		(b[0] as Button).name = str(b[1])
		add_child(b[0] as Button)


## `st`: {level, on (in the loadout), full (the loadout), cost ({hellEmber, gold} to open it), ready (can be opened now), price (the next
## level in Gold, 0 at the top), have (the wallet)}
func show_for(st: Dictionary) -> void:
	var level: int = int(st["level"])
	var have: Dictionary = st["have"] as Dictionary
	_unlock_btn.visible = level == 0
	_equip_btn.visible = level > 0
	_level_btn.visible = level > 0
	if level == 0:
		var cost: Dictionary = st["cost"] as Dictionary
		_unlock_btn.set_content(UiKit.fmt_short(int(cost.get("hellEmber", 0)), true), "coin", UiKit.fmt_short(int(cost.get("gold", 0)), true))
		_unlock_btn.disabled = not bool(st["ready"])
		_price(_unlock_btn.caption, int(have.get("hellEmber", 0)) >= int(cost.get("hellEmber", 0)))
		_price(_unlock_btn.label, int(have.get("gold", 0)) >= int(cost.get("gold", 0)))
		return
	var on: bool = bool(st["on"])
	var full: bool = bool(st["full"])
	ShopStyle.states(_equip_btn, "secondary" if on or full else "primary")   # EQUIP is the primary, UNEQUIP and LOADOUT FULL are not
	_equip_btn.set_content("", "", "UNEQUIP" if on else ("LOADOUT FULL" if full else "EQUIP"))
	_equip_btn.disabled = not on and full
	var price: int = int(st["price"])
	if price > 0: _level_btn.set_content(Loc.t("Lv.%d") % (level + 1), "coin", UiKit.fmt_short(price, true))
	else: _level_btn.set_content("", "", "MAX LEVEL")
	_level_btn.disabled = price <= 0 or int(have.get("gold", 0)) < price
	_price(_level_btn.label, price <= 0 or int(have.get("gold", 0)) >= price)


func _price(l: Label, enough: bool) -> void:
	l.add_theme_color_override("font_color", UiKit.CREAM if enough else SkillTreeDetail.SHORT)
