class_name ChestTenDialog
extends GearSheet
## What ten openings gave: ten cells in two rows, best rank first, each with its rank badge under it; a tap on one names it.
## The cells land one after the other.

const COLS: int = 5
const CELL: float = 146.0
const STEP_SEC: float = 0.05

var _picked: Label
var _things: Array[Dictionary] = []   # {"item", "cell"} in the order shown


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
	_picked = _label("", 30, UiKit.CREAM)
	_picked.name = "PickedName"
	_picked.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	body.add_child(_picked)
	var btn: SlateButton = _button("CONTINUE", "play", 104)
	btn.name = "ContinueBtn"
	btn.pressed.connect(close)
	body.add_child(btn)


## The ten pieces where they lie now, for Harvest.
func things() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for t: Dictionary in _things: out.append({"item": t["item"], "rect": Harvest.rect_of(t["cell"] as Control)})
	return out


func _item(res: Dictionary, index: int) -> Control:
	var vb := VBoxContainer.new()
	vb.custom_minimum_size.x = CELL
	vb.add_theme_constant_override("separation", 10)
	var cell := GearCell.new()
	cell.name = "Cell"
	cell.inked = true   # the rank stands over the name, not on the frame
	cell.custom_minimum_size = Vector2(CELL, CELL)
	cell.pressed.connect(func() -> void:
		for c: Node in body.find_children("Cell*", "GearCell", true, false): (c as GearCell).set_selected(c == cell)
		_picked.text = str(GearInfo.template(res["item"] as Dictionary).get("name", "")))
	vb.add_child(cell)
	var item: Dictionary = res["item"] as Dictionary
	cell.set_item(item)
	_things.append({"item": item, "cell": cell})
	var rank: String = str(res["rank"])
	var hold := CenterContainer.new()
	hold.add_child(RankStyle.badge(rank, true, 40.0))
	vb.add_child(hold)
	vb.modulate.a = 0.0
	var tw: Tween = vb.create_tween()
	tw.tween_interval(0.1 + STEP_SEC * float(index))
	tw.tween_property(vb, "modulate:a", 1.0, 0.12)
	return vb


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and is_inside_tree() and not is_queued_for_deletion(): close()   # the phone's Back
