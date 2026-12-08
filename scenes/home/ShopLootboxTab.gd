extends Control
## Shop & Lootbox Gacha screen displaying Golden Chest pity counter (X / 10).

@onready var box_list: VBoxContainer = $VBox/BoxList
@onready var result_lbl: Label = $VBox/ResultLbl

var _pending_ad_box: String = ""


func _ready() -> void:
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("ad_reward_granted", _on_ad_rewarded)
	bus.connect("currencies_updated", func(_c: Dictionary) -> void: refresh())
	visibility_changed.connect(func() -> void:
		if visible:
			refresh()
	)
	refresh()


func refresh() -> void:
	for c: Node in box_list.get_children():
		c.queue_free()

	var dm: Node = _root("DataManager")
	var im: Node = _root("InventoryManager")
	var sm: Node = _root("SaveManager")
	var mon: Node = _root("MonetizationManager")
	var online: bool = true if mon == null else bool(mon.call("is_online"))

	for box: Dictionary in dm.call("get_all_lootboxes"):
		var bid: String = str(box["id"])
		var pity: int = int(im.call("get_pity_count", bid))
		var pity_cfg: Dictionary = box.get("pityConfig", {})
		var max_pity: int = int(pity_cfg.get("maxPulls", 10))
		var g_rarity: String = str(pity_cfg.get("guaranteedRarity", "EPIC"))

		var card := PanelContainer.new()
		var vb := VBoxContainer.new()
		vb.add_theme_constant_override("separation", 12)
		card.add_child(vb)

		var title := Label.new()
		title.add_theme_font_size_override("font_size", 30)
		title.add_theme_color_override("font_color", Color(1.0, 0.91, 0.54) if bid == "box_golden" else Color(0.85, 0.88, 0.94))
		title.text = "%s  (Pity: %d / %d -> %s)" % [str(box.get("name", bid)), pity, max_pity, g_rarity]
		vb.add_child(title)

		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 12)
		var cost: Dictionary = box.get("cost", {})
		var fb: Dictionary = box.get("fallbackCost", {})

		var key_btn := Button.new()
		key_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		key_btn.custom_minimum_size = Vector2(0, 88)
		key_btn.add_theme_font_size_override("font_size", 22)
		key_btn.text = "OPEN (%d %s)" % [int(cost["amount"]), str(cost["currency"])]
		key_btn.disabled = int(sm.call("get_currency", str(cost["currency"]))) < int(cost["amount"])
		key_btn.pressed.connect(_open_box.bind(bid, "PRIMARY"))

		var fb_btn := Button.new()
		fb_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		fb_btn.custom_minimum_size = Vector2(0, 88)
		fb_btn.add_theme_font_size_override("font_size", 22)
		fb_btn.text = "OPEN (%d %s)" % [int(fb["amount"]), str(fb["currency"])]
		fb_btn.disabled = int(sm.call("get_currency", str(fb["currency"]))) < int(fb["amount"])
		fb_btn.pressed.connect(_open_box.bind(bid, "FALLBACK"))

		row.add_child(key_btn)
		row.add_child(fb_btn)

		if int(box.get("dailyAdFreeLimit", 0)) > 0:
			var ad_btn := Button.new()
			ad_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			ad_btn.custom_minimum_size = Vector2(0, 88)
			ad_btn.add_theme_font_size_override("font_size", 22)
			ad_btn.text = "FREE AD" if online else "OFFLINE"
			ad_btn.disabled = not online
			ad_btn.pressed.connect(_request_ad_box.bind(bid))
			row.add_child(ad_btn)

		vb.add_child(row)
		box_list.add_child(card)


func _open_box(box_id: String, mode: String) -> void:
	var res: Dictionary = _root("InventoryManager").call("open_lootbox", box_id, mode)
	if not bool(res.get("opened", false)):
		result_lbl.text = "Cannot open chest (%s)." % str(res.get("reason", "ERR"))
		return
	var item: Dictionary = res["item"]
	var tmpl: Dictionary = _root("DataManager").call("get_equipment", str(item["templateId"]))
	var pity_tag: String = " [PITY!]" if bool(res.get("wasPity", false)) else ""
	result_lbl.text = "Pulled: [%s] %s%s" % [str(res["rarity"]), str(tmpl.get("name", "")), pity_tag]
	refresh()


func _request_ad_box(box_id: String) -> void:
	_pending_ad_box = box_id
	var mon: Node = _root("MonetizationManager")
	if mon != null:
		mon.call("show_rewarded_ad", "lootbox_ad")
	else:
		_open_box(box_id, "AD")
		_pending_ad_box = ""


func _on_ad_rewarded(placement_id: String) -> void:
	if placement_id == "lootbox_ad" and not _pending_ad_box.is_empty():
		var bid: String = _pending_ad_box
		_pending_ad_box = ""
		_open_box(bid, "AD")


func _root(node_name: String) -> Node:
	return get_tree().root.get_node_or_null(node_name)
