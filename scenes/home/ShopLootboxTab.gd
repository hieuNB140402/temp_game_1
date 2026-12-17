class_name ShopLootboxTab
extends Control
## Shop & Lootbox Gacha screen displaying Golden Chest pity counter (X / 10).

@onready var box_list: VBoxContainer = $VBox/BoxList
@onready var result_lbl: Label = $VBox/ResultLbl

const CHEST_ICONS: Dictionary = {"box_standard": "chest", "box_golden": "chest_gold"}
const CURRENCY_ICONS: Dictionary = {"standardKeys": "key", "goldenKeys": "key", "gold": "coin", "gems": "gem"}
const RARITY_COLORS: Dictionary = {"COMMON": Color(0.80, 0.82, 0.88), "RARE": Color(0.50, 0.75, 1.0), "EPIC": Color(0.86, 0.58, 1.0)}

var _pending_ad_box: String = ""
var _result_icon: TextureRect


func _ready() -> void:
	_build_chrome()
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("ad_reward_granted", _on_ad_rewarded)
	bus.connect("currencies_updated", func(_c: Dictionary) -> void: refresh())
	visibility_changed.connect(func() -> void:
		if visible:
			refresh()
	)
	refresh()


func _build_chrome() -> void:
	var vbox: VBoxContainer = $VBox
	$VBox/Title.visible = false
	vbox.add_child(TabHeader.make("shop", "RELIQUARY"))
	vbox.move_child(vbox.get_child(vbox.get_child_count() - 1), 0)
	vbox.remove_child(result_lbl)
	var panel := PanelContainer.new()
	panel.theme_type_variation = "Card"
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 16)
	_result_icon = TextureRect.new()
	_result_icon.custom_minimum_size = Vector2(96.0, 96.0)
	_result_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_result_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_result_icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_result_icon.texture = UiKit.icon("chest")
	hb.add_child(_result_icon)
	result_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	result_lbl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	result_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiKit.style_label(result_lbl, 28, UiKit.CYAN, 5)
	hb.add_child(result_lbl)
	panel.add_child(hb)
	vbox.add_child(panel)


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
		var golden: bool = bid == "box_golden"

		var card := PanelContainer.new()
		card.theme_type_variation = "Card"
		if golden:
			var gold_box: PixelBox = PixelBox.make("card")
			gold_box.band = UiTokens.GOLD; gold_box.band_light = UiTokens.GOLD_LIGHT; gold_box.band_dark = UiTokens.GOLD_DARK; gold_box.band_px = 2
			card.add_theme_stylebox_override("panel", gold_box)
			UiLive.twinkle(card)
		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 20)
		card.add_child(hb)
		var ic: TextureRect = UiKit.icon_rect(str(CHEST_ICONS.get(bid, "chest")), 120)
		ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		hb.add_child(ic)
		var vb := VBoxContainer.new()
		vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		vb.add_theme_constant_override("separation", 10)
		hb.add_child(vb)

		var title := Label.new()
		title.text = str(box.get("name", bid)).to_upper()
		UiKit.style_label(title, 34, UiKit.GOLD if golden else Color(0.85, 0.88, 0.94), 8)
		vb.add_child(title)

		var pity_row := HBoxContainer.new()
		pity_row.add_theme_constant_override("separation", 12)
		var bar := ProgressBar.new()
		bar.max_value = float(max_pity)
		bar.value = float(pity)
		bar.show_percentage = false
		bar.custom_minimum_size = Vector2(0.0, 30.0)
		bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		pity_row.add_child(bar)
		var pl := Label.new()
		pl.text = "PITY %d/%d > %s" % [pity, max_pity, g_rarity]
		UiKit.style_label(pl, 24, RARITY_COLORS.get(g_rarity, Color.WHITE), 5)
		pity_row.add_child(pl)
		vb.add_child(pity_row)

		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 12)
		var cost: Dictionary = box.get("cost", {})
		var fb: Dictionary = box.get("fallbackCost", {})
		row.add_child(_cost_button(str(cost["currency"]), int(cost["amount"]), int(sm.call("get_currency", str(cost["currency"]))) >= int(cost["amount"]), _open_box.bind(bid, "PRIMARY")))
		row.add_child(_cost_button(str(fb["currency"]), int(fb["amount"]), int(sm.call("get_currency", str(fb["currency"]))) >= int(fb["amount"]), _open_box.bind(bid, "FALLBACK")))
		if int(box.get("dailyAdFreeLimit", 0)) > 0:
			row.add_child(_ad_button(online, _request_ad_box.bind(bid)))
		vb.add_child(row)
		box_list.add_child(card)


func _cost_button(currency: String, amount: int, enabled: bool, handler: Callable) -> Button:
	var b := Button.new()
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.custom_minimum_size = Vector2(0.0, UiTokens.TOUCH)
	b.focus_mode = Control.FOCUS_NONE
	b.theme_type_variation = "BtnGold"
	b.disabled = not enabled
	b.pressed.connect(handler)
	var h := HBoxContainer.new()
	h.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 8)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(h)
	var ic: TextureRect = UiKit.icon_rect(str(CURRENCY_ICONS.get(currency, "coin")), 48)
	if currency == "goldenKeys":
		ic.modulate = Color(1.0, 0.82, 0.35)
	h.add_child(ic)
	var l := Label.new()
	l.text = "x%d" % amount if currency.ends_with("Keys") else str(amount)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(l, 32, UiKit.CREAM, 6)
	h.add_child(l)
	h.modulate = Color.WHITE if enabled else Color(1.0, 1.0, 1.0, 0.45)
	return b


func _ad_button(online: bool, handler: Callable) -> Button:
	var b := Button.new()
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.custom_minimum_size = Vector2(0.0, UiTokens.TOUCH)
	b.focus_mode = Control.FOCUS_NONE
	b.theme_type_variation = "BtnPrimary"
	b.disabled = not online
	if online:
		UiLive.shine(b, 0.8)
	b.pressed.connect(handler)
	var h := HBoxContainer.new()
	h.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 8)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(h)
	h.add_child(UiKit.icon_rect("ad", 48))
	var l := Label.new()
	l.text = "FREE" if online else "OFFLINE"
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(l, 30, UiKit.CREAM, 6)
	h.add_child(l)
	h.modulate = Color.WHITE if online else Color(1.0, 1.0, 1.0, 0.45)
	return b


func _open_box(box_id: String, mode: String) -> void:
	var res: Dictionary = _root("InventoryManager").call("open_lootbox", box_id, mode)
	if not bool(res.get("opened", false)):
		result_lbl.text = "Not enough keys or currency to open this chest." if str(res.get("reason", "")) == "PAYMENT_FAILED" else "The chest stays sealed. Try again."
		return
	var item: Dictionary = res["item"]
	var tmpl: Dictionary = _root("DataManager").call("get_equipment", str(item["templateId"]))
	var pity_tag: String = "  PITY!" if bool(res.get("wasPity", false)) else ""
	result_lbl.text = "%s  %s%s" % [str(res["rarity"]), str(tmpl.get("name", "")), pity_tag]
	result_lbl.add_theme_color_override("font_color", RARITY_COLORS.get(str(res["rarity"]), Color.WHITE))
	var icon_path: String = "res://assets/sprites/items/%s.png" % str(item["templateId"])
	if ResourceLoader.exists(icon_path):
		_result_icon.texture = load(icon_path) as Texture2D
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
