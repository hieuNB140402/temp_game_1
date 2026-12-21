class_name MergeScreen
extends GearSheet
## The merge screen (the bag's MERGE button): every group of three or more copies of one item, and for the group on show the three
## copies that would be spent (not worn first, then the lowest level), an arrow and the result: the item's fixed next one in its chain
## (R > SR > S > SS > SSS), at level 1. MERGE does it (InventoryManager.merge_items).

var hero_id: String = ""
var group_key: String = ""
var merge_btn: SlateButton

var _list: VBoxContainer
var _preview: VBoxContainer


func open_for(new_hero_id: String) -> void:
	hero_id = new_hero_id
	_build_screen("MERGE GEAR  3 > 1")
	body.add_child(_label("Three identical items become the next item of their chain, at level 1. Upgrade after merging, not before.", 26, UiTokens.TEXT_MUTED))
	(body.get_child(body.get_child_count() - 1) as Label).autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_preview = VBoxContainer.new()
	_preview.add_theme_constant_override("separation", 12)
	body.add_child(_preview)
	body.add_child(_label("CHOOSE WHAT TO MERGE", 28, UiKit.GOLD))
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	body.add_child(scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 10)
	scroll.add_child(_list)
	_refresh()


func _refresh() -> void:
	var groups: Array[Dictionary] = GearInfo.merge_groups()
	var found: bool = false
	for g: Dictionary in groups:
		found = found or str(g["key"]) == group_key
	if not found:
		group_key = str(groups[0]["key"]) if not groups.is_empty() else ""
	for box: VBoxContainer in [_list, _preview]:
		for c: Node in box.get_children():
			box.remove_child(c)
			c.queue_free()
	merge_btn = null
	if groups.is_empty():
		var none: Label = _label("Nothing to merge yet.\nCollect three copies of the same item.", 30, UiTokens.TEXT_MUTED)
		none.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		none.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		none.custom_minimum_size = Vector2(0.0, 200.0)
		_list.add_child(none)
		return
	var worn: Dictionary = GearInfo.worn_by()
	for g: Dictionary in groups:
		_list.add_child(_group_row(g, worn))
	var group: Dictionary = {}
	for g: Dictionary in groups:
		if str(g["key"]) == group_key:
			group = g
	_build_preview(group, worn)


func _group_row(g: Dictionary, worn: Dictionary) -> Button:
	var key: String = str(g["key"])
	var items: Array = g["items"]
	var nxt_tmpl: Dictionary = get_tree().root.get_node("DataManager").call("get_equipment", str(g["next"]))
	var nxt: String = str(nxt_tmpl.get("rank", ""))
	var b := Button.new()
	b.name = "Group_%s" % key.replace("|", "_")
	b.custom_minimum_size = Vector2(0.0, 112.0)
	b.focus_mode = Control.FOCUS_NONE
	HomeChrome.states(b, "nav_active" if key == group_key else "slate")
	b.pressed.connect(func() -> void:
		group_key = key
		_refresh())
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.offset_left = 14.0; hb.offset_right = -14.0; hb.offset_top = 8.0; hb.offset_bottom = -8.0
	hb.add_theme_constant_override("separation", 16)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(hb)
	var pic := GearCell.new()
	pic.custom_minimum_size = Vector2(96.0, 96.0)
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pic.set_item(items[0] as Dictionary, "", "")
	hb.add_child(pic)
	var name_lbl: Label = _label(GearInfo.item_name(items[0] as Dictionary), 30, UiKit.CREAM)
	name_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	name_lbl.clip_text = true
	name_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(name_lbl)
	var info: Label = _label("%s  >  %s   x%d" % [str(g["rank"]), nxt, items.size()], 26, GearInfo.RANK_COL.get(nxt, UiKit.CREAM) as Color)
	info.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(info)
	return b


func _build_preview(group: Dictionary, worn: Dictionary) -> void:
	var items: Array = group["items"]
	var trio: Array[Dictionary] = []
	var any_worn: bool = false
	for i: int in range(3):
		var it: Dictionary = items[i] as Dictionary
		trio.append(it)
		any_worn = any_worn or worn.has(str(it["instanceId"]))
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 14)
	_preview.add_child(row)
	for it: Dictionary in trio:
		var c := GearCell.new()
		c.custom_minimum_size = Vector2(150.0, 150.0)
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.set_item(it, str(worn.get(str(it["instanceId"]), "")), hero_id)
		row.add_child(c)
	var arrow: Label = _label(">", 64, UiKit.GOLD)
	row.add_child(arrow)
	var result := GearCell.new()
	result.name = "ResultCell"
	result.custom_minimum_size = Vector2(150.0, 150.0)
	result.mouse_filter = Control.MOUSE_FILTER_IGNORE
	result.set_item({"instanceId": "", "templateId": str(group["next"]), "level": 1}, "", "")
	row.add_child(result)
	var note: Label = _label("A worn item is used here: it comes off when you merge." if any_worn else "The three with the lowest levels are used, so little upgrade work is lost.", 24, UiKit.CYAN if any_worn else UiTokens.TEXT_MUTED)
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_preview.add_child(note)
	merge_btn = _button("MERGE", "play", 108, "star")
	merge_btn.name = "MergeBtn"
	merge_btn.pressed.connect(_on_merge.bind(trio))
	_preview.add_child(merge_btn)


func _on_merge(trio: Array[Dictionary]) -> void:
	var ids: Array[String] = []
	for it: Dictionary in trio:
		ids.append(str(it["instanceId"]))
	var res: Dictionary = get_tree().root.get_node("InventoryManager").call("merge_items", ids)
	if bool(res.get("merged", false)):
		_refresh()
