class_name ShopResultStrip
extends PanelContainer
## The strip over the plinth of the Shop: why a chest did not open. What an opening gave is told by ChestShow alone (the owner, 2026-12-29).

var result_lbl: Label


func _init() -> void:
	name = "ResultStrip"
	add_theme_stylebox_override("panel", ShopStyle.card_box("slate"))
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 22)
	add_child(hb)
	var pic: TextureRect = UiKit.icon_rect("chest", 112)
	pic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(pic)
	result_lbl = Label.new()
	result_lbl.name = "ResultLbl"
	result_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	result_lbl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	result_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiKit.style_label(result_lbl, 34, UiKit.CYAN, 5)
	hb.add_child(result_lbl)


## `reason`: that of InventoryManager.open_lootbox's answer.
func show_reason(reason: String) -> void:
	result_lbl.text = "Not enough keys or currency to open this chest." if reason == "PAYMENT_FAILED" else "The chest stays sealed. Try again."
