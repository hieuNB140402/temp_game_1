class_name MergeScreen
extends GearSheet
## The merge screen (the bag's MERGE button). Under it, every group of three or more items of one slot and rank (GearInfo.merge_groups): a tap puts
## an item in or takes it out, a tap in another group starts there. On top, the three that would be spent, an arrow and the result, one rank up at
## level 1: it is the kind of the one of the three that is tapped (`keep_id`). A group starts with the three not worn and lowest in level.

const COLUMNS: int = 6
const FIRST_CELLS: int = 18   # made at once; the rest a few a frame
const NEXT_CELLS: int = 6

var hero_id: String = ""
var group_key: String = ""
var keep_id: String = ""
var merge_btn: SlateButton
var picked: Array[String] = []   # up to three instance ids of the group on show

var _list: VBoxContainer
var _preview: VBoxContainer
var _groups: Dictionary = {}     # key -> group
var _worn: Dictionary = {}
var _cells: Dictionary = {}      # instance id -> its GearCell in the list
var _todo: Array[Array] = []     # [grid, item, group key] still to be made


func open_for(new_hero_id: String) -> void:
	hero_id = new_hero_id
	_build_screen("MERGE GEAR  3 > 1")
	body.add_child(_wrapped("Any three items of one slot and rank become one item a rank up, at level 1. Upgrade after merging.", 26, UiTokens.TEXT_MUTED))
	_preview = VBoxContainer.new()
	_preview.add_theme_constant_override("separation", 12)
	body.add_child(_preview)
	body.add_child(_label("CHOOSE THREE ITEMS", 28, UiKit.GOLD))
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	body.add_child(scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 12)
	scroll.add_child(_list)
	_refresh()


func _wrapped(text_: String, size_: int, col: Color) -> Label:
	var l: Label = _label(text_, size_, col)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return l


func _clear(box: Control) -> void:
	for c: Node in box.get_children():
		box.remove_child(c)
		c.queue_free()


## The bag changed: the groups again, and the three on offer (the same group when it still has three).
func _refresh() -> void:
	_worn = GearInfo.worn_by()
	_groups.clear(); _cells.clear(); _todo.clear()
	_clear(_list)
	var first: String = ""
	for g: Dictionary in GearInfo.merge_groups():
		_groups[str(g["key"])] = g
		if first.is_empty(): first = str(g["key"])
		_add_section(g)
	_make_cells(FIRST_CELLS)
	if not _groups.has(group_key): group_key = first
	if _groups.is_empty():
		picked.clear()
		var none: Label = _wrapped("Nothing to merge yet.\nCollect three items of one slot and rank.", 30, UiTokens.TEXT_MUTED)
		none.custom_minimum_size = Vector2(0.0, 200.0)
		_list.add_child(none)
	else:
		_offer(group_key)
	_show_pick()


## Takes the first three of a group, `with_id` among them when given.
func _offer(key: String, with_id: String = "") -> void:
	group_key = key
	picked.clear()
	if not with_id.is_empty(): picked.append(with_id)
	for it: Variant in (_groups[key] as Dictionary)["items"] as Array:
		var iid: String = str((it as Dictionary)["instanceId"])
		if picked.size() < 3 and not picked.has(iid): picked.append(iid)
	keep_id = picked[0]


func _add_section(g: Dictionary) -> void:
	var up: String = RankStyle.GEAR_ORDER[RankStyle.gear_index(str(g["rank"])) + 1]
	var items: Array = g["items"]
	_list.add_child(_label("%s   %s > %s   x%d" % [Loc.t(GearInfo.slot_label(str(g["slot"]))), g["rank"], up, items.size()], 26, GearInfo.RANK_COL.get(g["rank"], UiKit.CREAM) as Color))
	var grid := GridContainer.new()
	grid.name = "Group_%s" % str(g["key"]).replace("|", "_")
	grid.columns = COLUMNS
	grid.add_theme_constant_override("h_separation", GearBag.CELL_GAP)
	grid.add_theme_constant_override("v_separation", 24)
	var page := MarginContainer.new()
	for side: String in ["margin_left", "margin_right"]: page.add_theme_constant_override(side, GearBag.SIDE_GAP)
	page.add_child(grid)
	_list.add_child(page)
	for it: Variant in items: _todo.append([grid, it, str(g["key"])])


func _make_cells(budget: int) -> void:
	while budget > 0 and not _todo.is_empty():
		budget -= 1
		var job: Array = _todo.pop_front()
		var item: Dictionary = job[1] as Dictionary
		var iid: String = str(item["instanceId"])
		var c := GearCell.new()
		c.name = "Pick_%s" % iid
		c.custom_minimum_size = Vector2(0.0, 122.0)
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.set_item(item, str(_worn.get(iid, "")), hero_id)
		c.set_selected(picked.has(iid))
		c.pressed.connect(_on_pick.bind(iid, str(job[2])))
		(job[0] as GridContainer).add_child(c)
		_cells[iid] = c
	set_process(not _todo.is_empty())


func _process(_delta: float) -> void:
	_make_cells(NEXT_CELLS)


func _on_pick(iid: String, key: String) -> void:
	if key != group_key:
		_offer(key, iid)
	elif picked.has(iid):
		picked.erase(iid)
	else:
		if picked.size() >= 3:   # full: it takes the place of the last one that is not the one to keep
			picked.remove_at(2 if picked[2] != keep_id else 1)
		picked.append(iid)
	if not picked.has(keep_id): keep_id = picked[0] if not picked.is_empty() else ""
	_show_pick()


## The top of the screen for what is picked now, and the marks in the list.
func _show_pick() -> void:
	for iid: String in _cells: (_cells[iid] as GearCell).set_selected(picked.has(iid))
	_clear(_preview)
	merge_btn = null
	if _groups.is_empty(): return
	var im: Node = get_tree().root.get_node("InventoryManager")
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 14)
	_preview.add_child(row)
	var any_worn: bool = false
	for i: int in range(3):
		var c := GearCell.new()
		c.custom_minimum_size = Vector2(150.0, 150.0)
		row.add_child(c)
		if i >= picked.size():
			c.set_empty(str((_groups[group_key] as Dictionary)["slot"]))
			c.mouse_filter = Control.MOUSE_FILTER_IGNORE
			continue
		var iid: String = picked[i]
		c.name = "Keep_%d" % i
		c.set_item(im.call("get_item_instance", iid) as Dictionary, str(_worn.get(iid, "")), hero_id)
		c.set_selected(iid == keep_id)
		c.pressed.connect(func() -> void:
			keep_id = iid
			_show_pick())
		any_worn = any_worn or _worn.has(iid)
	row.add_child(_label(">", 64, UiKit.GOLD))
	var result := GearCell.new()
	result.name = "ResultCell"
	result.custom_minimum_size = Vector2(150.0, 150.0)
	result.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(result)
	if keep_id.is_empty():
		result.set_empty(str((_groups[group_key] as Dictionary)["slot"]))
	else:
		var out: Dictionary = {"instanceId": "", "templateId": GearInfo.merges_into(str((im.call("get_item_instance", keep_id) as Dictionary)["templateId"])), "level": 1}
		result.set_item(out)
		var words := PackedStringArray()
		for r: Dictionary in GearInfo.rows(out):
			if bool(r["passive"]): words.append("%s +%s" % [Loc.t(str(r["label"])), GearInfo.fmt(str(r["kind"]), float(r["value"]))])
		_preview.add_child(_wrapped("%s  %s" % [GearInfo.rank(out), GearInfo.item_name(out)], 32, GearInfo.RANK_COL.get(GearInfo.rank(out), UiKit.CREAM) as Color))
		_preview.add_child(_wrapped("   ".join(words), 26, UiKit.CREAM))
	_preview.add_child(_wrapped("A worn item is used here: it comes off when you merge." if any_worn else "Tap one of the three to keep its kind.", 24, UiKit.CYAN if any_worn else UiTokens.TEXT_MUTED))
	var ready_: bool = picked.size() == 3
	merge_btn = _button("MERGE" if ready_ else "PICK 3 ITEMS", "play", 108, "star")
	merge_btn.name = "MergeBtn"
	merge_btn.disabled = not ready_
	merge_btn.pressed.connect(_on_merge)
	_preview.add_child(merge_btn)


func _on_merge() -> void:
	if bool((get_tree().root.get_node("InventoryManager").call("merge_items", picked, keep_id) as Dictionary).get("merged", false)):
		_refresh()
