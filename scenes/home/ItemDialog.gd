class_name ItemDialog
extends GearSheet
## The dialog of one piece of gear (a tap on a bag cell or on a worn slot): its picture, name, rank, slot and level, its stats and
## passives compared with what the hero wears in that slot, and EQUIP / UNEQUIP (an item the other hero wears says so, and the
## button takes it from him). UPGRADE jumps to the upgrade screen on this item.

signal changed
signal upgrade_requested(instance_id: String)

var instance_id: String = ""
var hero_id: String = ""
var equip_btn: SlateButton
var upgrade_btn: SlateButton


func open_for(new_instance_id: String, new_hero_id: String) -> void:
	instance_id = new_instance_id
	hero_id = new_hero_id
	var im: Node = get_tree().root.get_node("InventoryManager")
	var item: Dictionary = im.call("get_item_instance", instance_id)
	if item.is_empty():
		queue_free()
		return
	_build_dialog(GearInfo.item_name(item))
	var slot: String = GearInfo.slot_of(item)
	var rank: String = GearInfo.rank(item)
	var wearer: String = str(GearInfo.worn_by().get(instance_id, ""))
	var worn_here: bool = wearer == hero_id
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 22)
	body.add_child(head)
	var pic := GearCell.new()
	pic.name = "ItemPic"
	pic.custom_minimum_size = Vector2(170.0, 170.0)
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pic.set_item(item, wearer, hero_id)
	head.add_child(pic)
	var info := VBoxContainer.new()
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.alignment = BoxContainer.ALIGNMENT_CENTER
	info.add_theme_constant_override("separation", 4)
	head.add_child(info)
	info.add_child(_label("%s  ·  %s" % [rank, Loc.t(slot)], 32, GearInfo.RANK_COL.get(rank, UiKit.CREAM) as Color))
	info.add_child(_label(Loc.t("Level %d of %d") % [int(item["level"]), GearInfo.max_level(item)], 28, UiKit.CREAM))
	var up_to: String = GearInfo.merges_into(str(item["templateId"]))
	if not up_to.is_empty():
		info.add_child(_label(Loc.t("3 of these merge into %s") % Loc.t(str((get_tree().root.get_node("DataManager").call("get_equipment", up_to) as Dictionary).get("name", ""))), 22, UiTokens.TEXT_MUTED))
	if not wearer.is_empty():
		info.add_child(_label(Loc.t("Worn by %s") % GearInfo.hero_name(wearer) if not worn_here else "Worn now", 26, UiKit.CYAN if not worn_here else UiKit.GOLD))
	var other: Dictionary = {}   # what the hero on show wears in this slot, if it is another item
	var map: Dictionary = im.call("get_equipped_map", hero_id)
	var other_id: String = str(map.get(slot, ""))
	if not other_id.is_empty() and other_id != instance_id:
		other = im.call("get_item_instance", other_id)
	_rows(item, other)
	equip_btn = _button("UNEQUIP" if worn_here else (Loc.t("TAKE FROM %s") % GearInfo.hero_name(wearer).to_upper() if not wearer.is_empty() else "EQUIP"), "slate" if worn_here else "play", 104)
	equip_btn.name = "EquipBtn"
	equip_btn.pressed.connect(_on_equip.bind(slot, worn_here))
	body.add_child(equip_btn)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	body.add_child(row)
	upgrade_btn = _button("UPGRADE", "gold", 96, "bolt")
	upgrade_btn.name = "UpgradeBtn"
	upgrade_btn.pressed.connect(func() -> void:
		upgrade_requested.emit(instance_id)
		close())
	row.add_child(upgrade_btn)
	var close_btn: SlateButton = _button("CLOSE", "slate", 96)
	close_btn.name = "CloseBtn"
	close_btn.pressed.connect(close)
	row.add_child(close_btn)


## The stat rows, then the passives; when `other` is given, each row also shows the difference from it (green better, red worse),
## and a stat only the other item has shows as "-" with what the hero would lose.
func _rows(item: Dictionary, other: Dictionary) -> void:
	var compare: bool = not other.is_empty()
	var mine: Array[Dictionary] = GearInfo.rows(item)
	var theirs: Dictionary = {}
	if compare:
		for r: Dictionary in GearInfo.rows(other):
			theirs[str(r["id"])] = r
	var entries: Array[Dictionary] = []   # {row, delta, lost}
	var have: Dictionary = {}
	for r: Dictionary in mine:
		have[str(r["id"])] = true
		var before: float = float((theirs.get(str(r["id"]), {}) as Dictionary).get("value", 0.0))
		entries.append({"row": r, "delta": float(r["value"]) - before if compare else 0.0, "lost": false})
	for id: String in theirs:
		if not have.has(id):
			entries.append({"row": theirs[id], "delta": -float((theirs[id] as Dictionary)["value"]), "lost": true})
	var stats := VBoxContainer.new()
	stats.add_theme_constant_override("separation", 2)
	body.add_child(stats)
	for passive: bool in [false, true]:
		var group: Array[Dictionary] = entries.filter(func(e: Dictionary) -> bool: return bool((e["row"] as Dictionary)["passive"]) == passive)
		if passive and not group.is_empty():
			stats.add_child(_label("PASSIVES", 24, UiTokens.TEXT_MUTED))
		for e: Dictionary in group:
			stats.add_child(_row(e["row"] as Dictionary, float(e["delta"]), compare, bool(e["lost"])))
	if compare:
		stats.add_child(_label(Loc.t("Compared with %s, worn now") % GearInfo.item_name(other), 24, UiTokens.TEXT_MUTED))


func _row(r: Dictionary, delta: float, compare: bool, lost: bool) -> HBoxContainer:
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 12)
	var name_lbl: Label = _label(str(r["label"]), 30, UiKit.CREAM)
	name_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hb.add_child(name_lbl)
	var kind: String = str(r["kind"])
	var shown: String = "-" if lost else ("+" if bool(r["passive"]) else "") + GearInfo.fmt(kind, float(r["value"]))
	var val: Label = _label(shown, 30, UiTokens.TEXT_DIM if lost else UiKit.GOLD)
	val.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	val.custom_minimum_size = Vector2(140.0, 0.0)
	hb.add_child(val)
	var dl: Label = _label(GearInfo.delta_text(kind, delta) if compare else "", 26, UiTokens.JADE_LIGHT if delta > 0.0 else UiTokens.BLOOD_LIGHT)
	dl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	dl.custom_minimum_size = Vector2(130.0, 0.0)
	hb.add_child(dl)
	return hb


func _on_equip(slot: String, worn_here: bool) -> void:
	var im: Node = get_tree().root.get_node("InventoryManager")
	if worn_here:
		im.call("unequip_slot", hero_id, slot)
	else:
		im.call("equip_item", hero_id, instance_id)
	changed.emit()
	close()
