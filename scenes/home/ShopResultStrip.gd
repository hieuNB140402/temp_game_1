class_name ShopResultStrip
extends PanelContainer
## The strip under the two chests: what the last opening gave (its icon in a cell framed in the rank's colour, the rank, the item's
## name, PITY! when the pity count paid it), or why nothing opened. Before the first opening it holds a hint.

const HINT: String = "Open a chest to forge new Dark Fantasy gear."

var result_lbl: Label
var from_lbl: Label

var _cell: GearCell
var _hint_icon: TextureRect


func _init() -> void:
	name = "ResultStrip"
	add_theme_stylebox_override("panel", ShopStyle.card_box("slate"))
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 22)
	add_child(hb)
	var holder := Control.new()
	holder.custom_minimum_size = Vector2(128.0, 128.0)
	holder.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(holder)
	_hint_icon = UiKit.icon_rect("chest", 112)
	_hint_icon.position = Vector2(8.0, 8.0)
	holder.add_child(_hint_icon)
	_cell = GearCell.new()
	_cell.name = "ResultCell"
	_cell.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_cell.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_cell.visible = false
	holder.add_child(_cell)
	var vb := VBoxContainer.new()
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	vb.add_theme_constant_override("separation", 4)
	hb.add_child(vb)
	from_lbl = Label.new()   # "FROM THE S CHEST"
	from_lbl.name = "FromLbl"
	from_lbl.visible = false
	UiKit.style_label(from_lbl, 24, UiTokens.TEXT_MUTED, 4)
	vb.add_child(from_lbl)
	result_lbl = Label.new()
	result_lbl.name = "ResultLbl"
	result_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	result_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiKit.style_label(result_lbl, 34, UiKit.CYAN, 5)
	result_lbl.text = HINT
	vb.add_child(result_lbl)


## What an opening gave: `res` is InventoryManager.open_lootbox's answer, `box_name` the chest that was opened;
## `of_count` above 1 says it is the best of that many.
func show_result(res: Dictionary, box_name: String = "", of_count: int = 1) -> void:
	if not bool(res.get("opened", false)):
		show_message("Not enough keys or currency to open this chest." if str(res.get("reason", "")) == "PAYMENT_FAILED" else "The chest stays sealed. Try again.")
		return
	var item: Dictionary = res["item"] as Dictionary
	var tmpl: Dictionary = (Engine.get_main_loop() as SceneTree).root.get_node("DataManager").call("get_equipment", str(item["templateId"])) as Dictionary
	var rank: String = str(res["rank"])
	result_lbl.text = "%s  %s%s" % [rank, Loc.t(str(tmpl.get("name", ""))), ("  " + Loc.t("PITY!")) if bool(res.get("wasPity", false)) else ""]
	result_lbl.add_theme_color_override("font_color", RankStyle.gear_color(rank).lightened(0.2))
	from_lbl.text = (Loc.t("BEST OF %d FROM THE %s") % [of_count, Loc.up(box_name)]) if of_count > 1 else (Loc.t("FROM THE %s") % Loc.up(box_name))
	from_lbl.visible = not box_name.is_empty()
	_hint_icon.visible = false
	_cell.visible = true
	_cell.set_item(item, "", "")
	UiMotion.pulse(_cell, 0.12)


func show_message(text: String) -> void:
	result_lbl.text = text
	result_lbl.add_theme_color_override("font_color", UiKit.CYAN)
	from_lbl.visible = false
	_cell.visible = false
	_hint_icon.visible = true
