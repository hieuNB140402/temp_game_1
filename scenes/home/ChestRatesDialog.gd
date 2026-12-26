class_name ChestRatesDialog
extends GearSheet
## The odds of one chest, opened by the "more" button on its card: a row per gear rank, best first (badge, a bar, the percent), then, for a
## chest with a pity, its rule and every item it can give then (all the gear of that rank, each equally likely). A tap on one tells its name.


func open_for(box: Dictionary) -> void:
	name = "ChestRatesDialog"
	_build_dialog(Loc.t("%s  DROP RATES") % Loc.up(str(box.get("name", ""))), 1010.0)
	var weights: Dictionary = box.get("dropWeights", {}) as Dictionary
	for i: int in range(RankStyle.GEAR_ORDER.size() - 1, -1, -1):
		var rank: String = RankStyle.GEAR_ORDER[i]
		if float(weights.get(rank, 0.0)) > 0.0:
			body.add_child(_row(rank, float(weights[rank])))
	var pity: Dictionary = box.get("pityConfig", {}) as Dictionary
	if int(pity.get("maxPulls", 0)) > 0:
		var note: Label = _label(Loc.t("%d openings: 1 %s for sure") % [int(pity["maxPulls"]), str(pity["guaranteedRank"])], 28, UiTokens.TEXT_MUTED)
		note.name = "PityNote"
		note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		body.add_child(note)
		_add_items(str(pity["guaranteedRank"]))
	var close_btn: SlateButton = _button("CLOSE", "slate", 96)
	close_btn.name = "CloseBtn"
	close_btn.pressed.connect(close)
	body.add_child(close_btn)


## Every item of `rank`, eight in a row, and a line with the name of the one tapped.
func _add_items(rank: String) -> void:
	var grid := GridContainer.new()
	grid.name = "RankItems"
	grid.columns = 8
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 8)
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	body.add_child(grid)
	var picked: Label = _label("", 28, RankStyle.gear_color(rank).lightened(0.25))
	picked.name = "PickedName"
	picked.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	body.add_child(picked)
	for tmpl: Dictionary in (get_tree().root.get_node("DataManager").call("get_all_equipment") as Array):
		if str(tmpl.get("rank", "")) != rank:
			continue
		var cell := GearCell.new()
		cell.inked = true   # no rank and level on each: they are all the same
		cell.custom_minimum_size = Vector2(UiTokens.TOUCH, UiTokens.TOUCH)
		cell.set_item({"templateId": str(tmpl["id"]), "level": 1})
		cell.pressed.connect(func() -> void:
			for c: Node in grid.get_children(): (c as GearCell).set_selected(c == cell)
			picked.text = str(tmpl["name"]))
		grid.add_child(cell)


func _row(rank: String, pct: float) -> Control:
	var col: Color = RankStyle.gear_color(rank)
	var hb := HBoxContainer.new()
	hb.name = "Rate_%s" % rank
	hb.custom_minimum_size.x = 824.0   # as wide as the items below: clear of the dialog's rim
	hb.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	hb.add_theme_constant_override("separation", 22)
	var holder := CenterContainer.new()
	holder.custom_minimum_size = Vector2(110.0, 64.0)
	holder.add_child(RankStyle.badge(rank, true, 52.0))
	hb.add_child(holder)
	hb.add_child(ShopStyle.pity_bar(100, ceili(pct), col))
	var val: Label = _label(percent(pct), 38, col.lightened(0.25))
	val.name = "Percent"
	val.custom_minimum_size.x = 140.0
	val.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	hb.add_child(val)
	return hb


## "19.2%", "3%".
static func percent(pct: float) -> String:
	return "%s%%" % String.num(pct, 1).trim_suffix(".0")


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and is_inside_tree() and not is_queued_for_deletion(): close()   # the phone's Back
