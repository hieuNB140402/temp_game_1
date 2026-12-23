class_name ChestTenDialog
extends GearSheet
## What ten openings gave: ten cells in two rows, best rank first, each framed in its rank's colour with the item's name under it; a pull the
## pity paid says PITY!. The cells land one after the other.

const COLS: int = 5
const CELL: float = 146.0
const STEP_SEC: float = 0.05


func open_for(results: Array[Dictionary], box_name: String) -> void:
	name = "ChestTenDialog"
	_build_dialog("%s  ×%d" % [Loc.up(box_name), results.size()], 1000.0)
	var sorted: Array[Dictionary] = results.duplicate()
	sorted.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return RankStyle.gear_index(str(a["rank"])) > RankStyle.gear_index(str(b["rank"])))
	var grid := GridContainer.new()
	grid.name = "Items"
	grid.columns = COLS
	grid.add_theme_constant_override("h_separation", 18)
	grid.add_theme_constant_override("v_separation", 18)
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	body.add_child(grid)
	for i: int in sorted.size():
		grid.add_child(_item(sorted[i], i))
	var btn: SlateButton = _button("CONTINUE", "play", 104)
	btn.name = "ContinueBtn"
	btn.pressed.connect(close)
	body.add_child(btn)


func _item(res: Dictionary, index: int) -> Control:
	var vb := VBoxContainer.new()
	vb.custom_minimum_size.x = CELL
	vb.add_theme_constant_override("separation", 4)
	var cell := GearCell.new()
	cell.name = "Cell"
	cell.custom_minimum_size = Vector2(CELL, CELL)
	cell.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(cell)
	var item: Dictionary = res["item"] as Dictionary
	cell.set_item(item)
	var rank: String = str(res["rank"])
	var l: Label = _label("", 22, RankStyle.gear_color(rank).lightened(0.25))
	l.name = "ItemName"
	l.text = Loc.t(str(GearInfo.template(item).get("name", ""))) + ("\n" + Loc.t("PITY!") if bool(res.get("wasPity", false)) else "")
	l.custom_minimum_size = Vector2(CELL, 62.0)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	vb.add_child(l)
	vb.modulate.a = 0.0
	var tw: Tween = vb.create_tween()
	tw.tween_interval(0.1 + STEP_SEC * float(index))
	tw.tween_property(vb, "modulate:a", 1.0, 0.12)
	return vb
