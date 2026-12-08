extends Control
## Hero switching/unlocking/trial, 4-slot gear loadout, upgrade, and 3-to-1 merge screen.

const ITEM_SLOT_SCENE: PackedScene = preload("res://scenes/ui/ItemSlot.tscn")
const SLOTS: Array[String] = ["WEAPON", "ARMOR", "RING", "TALISMAN"]

@onready var hero_tabs: HBoxContainer = $VBox/HeroTabs
@onready var hero_info_lbl: Label = $VBox/HeroInfoLbl
@onready var hero_action_box: HBoxContainer = $VBox/HeroActionBox
@onready var select_hero_btn: Button = $VBox/HeroActionBox/SelectHeroBtn
@onready var trial_ad_btn: Button = $VBox/HeroActionBox/TrialAdBtn
@onready var equipped_grid: HBoxContainer = $VBox/EquippedRow
@onready var inv_grid: GridContainer = $VBox/InvScroll/InvGrid
@onready var item_detail_lbl: Label = $VBox/ActionBar/VBox/DetailLbl
@onready var equip_btn: Button = $VBox/ActionBar/VBox/Btns/EquipBtn
@onready var upgrade_btn: Button = $VBox/ActionBar/VBox/Btns/UpgradeBtn
@onready var merge_btn: Button = $VBox/ActionBar/VBox/Btns/MergeBtn

var _viewed_hero_id: String = "hero_ronin"
var _selected_iid: String = ""
var _pending_trial_hero: String = ""


func _ready() -> void:
	select_hero_btn.pressed.connect(_on_select_or_unlock_hero)
	trial_ad_btn.pressed.connect(_on_trial_ad_pressed)
	equip_btn.pressed.connect(_on_equip_pressed)
	upgrade_btn.pressed.connect(_on_upgrade_pressed)
	merge_btn.pressed.connect(_on_merge_pressed)

	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("ad_reward_granted", _on_ad_rewarded)
	bus.connect("currencies_updated", func(_c: Dictionary) -> void: refresh())
	bus.connect("iap_purchase_succeeded", func(_p: String) -> void: refresh())
	visibility_changed.connect(func() -> void:
		if visible:
			refresh()
	)
	inv_grid.resized.connect(_update_grid_columns)
	_viewed_hero_id = str(_root("SaveManager").get("data").get("roster", {}).get("selectedHeroId", "hero_ronin"))
	_update_grid_columns()
	refresh()


func _update_grid_columns() -> void:
	var w: float = inv_grid.size.x
	if w > 0.0:
		inv_grid.columns = clampi(int(w / 240.0), 4, 6)


func refresh() -> void:
	_rebuild_hero_tabs()
	_refresh_hero_panel()
	_refresh_equipped_slots()
	_refresh_inventory_grid()
	_refresh_selected_item_bar()


func _rebuild_hero_tabs() -> void:
	for c: Node in hero_tabs.get_children():
		c.queue_free()
	for h: Dictionary in _root("DataManager").call("get_all_heroes"):
		var hid: String = str(h["id"])
		var b := Button.new()
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.custom_minimum_size = Vector2(0, 74)
		b.add_theme_font_size_override("font_size", 22)
		b.text = str(h["name"])
		b.disabled = hid == _viewed_hero_id
		b.pressed.connect(func() -> void:
			_viewed_hero_id = hid
			refresh()
		)
		hero_tabs.add_child(b)


func _refresh_hero_panel() -> void:
	var dm: Node = _root("DataManager")
	var sm: Node = _root("SaveManager")
	var im: Node = _root("InventoryManager")
	var hero: Dictionary = dm.call("get_hero", _viewed_hero_id)
	var roster: Dictionary = sm.get("data").get("roster", {})
	var unlocked: Array = roster.get("unlockedHeroes", [])
	var is_unlocked: bool = unlocked.has(_viewed_hero_id)
	var is_selected: bool = str(roster.get("selectedHeroId", "")) == _viewed_hero_id

	var loaded: Dictionary = CombatFormula.load_hero_combat_stats(dm, im, _viewed_hero_id)
	var stats: Dictionary = loaded["stats"]
	hero_info_lbl.text = "%s — %s\nHP:%d  ATK:%d  DEF:%d  CRIT:%.0f%%  PARRY:%dms" % [
		str(hero.get("name", "")), str(hero.get("archetype", "")),
		int(stats["maxHp"]), int(stats["attack"]), int(stats["defense"]),
		float(stats["critRate"]) * 100.0, int(stats["parryWindowMs"])
	]
	if is_selected:
		select_hero_btn.text = "ACTIVE HERO"
		select_hero_btn.disabled = true
	elif is_unlocked:
		select_hero_btn.text = "SET ACTIVE"
		select_hero_btn.disabled = false
	elif str(hero.get("unlockType", "")) == "GEMS":
		select_hero_btn.text = "UNLOCK (%d GEMS)" % int(hero.get("unlockCost", 0))
		select_hero_btn.disabled = int(sm.call("get_currency", "gems")) < int(hero.get("unlockCost", 0))
	else:
		select_hero_btn.text = "UNLOCK (IAP)"
		select_hero_btn.disabled = false

	var mon: Node = _root("MonetizationManager")
	var online: bool = true if mon == null else bool(mon.call("is_online"))
	trial_ad_btn.visible = not is_unlocked
	trial_ad_btn.disabled = not online
	trial_ad_btn.text = "FREE TRIAL (AD)" if online else "TRIAL (OFFLINE)"


func _refresh_equipped_slots() -> void:
	for c: Node in equipped_grid.get_children():
		c.queue_free()
	var im: Node = _root("InventoryManager")
	var dm: Node = _root("DataManager")
	var map: Dictionary = im.call("get_equipped_map", _viewed_hero_id)
	for slot: String in SLOTS:
		var slot_node: ItemSlot = ITEM_SLOT_SCENE.instantiate() as ItemSlot
		slot_node.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		equipped_grid.add_child(slot_node)
		var iid: String = str(map.get(slot, ""))
		var item: Dictionary = im.call("get_item_instance", iid) if not iid.is_empty() else {}
		var tmpl: Dictionary = dm.call("get_equipment", str(item.get("templateId", ""))) if not item.is_empty() else {}
		slot_node.set_item(item, tmpl, not item.is_empty())
		if item.is_empty():
			slot_node.badge_lbl.text = slot
		slot_node.item_selected.connect(func(id: String) -> void:
			if not id.is_empty():
				im.call("unequip_slot", _viewed_hero_id, slot)
				refresh()
		)


func _refresh_inventory_grid() -> void:
	for c: Node in inv_grid.get_children():
		c.queue_free()
	var im: Node = _root("InventoryManager")
	var dm: Node = _root("DataManager")
	var eq_map: Dictionary = im.call("get_equipped_map", _viewed_hero_id)
	var eq_ids: Array = eq_map.values()
	for item: Dictionary in im.call("get_inventory"):
		var iid: String = str(item["instanceId"])
		var tmpl: Dictionary = dm.call("get_equipment", str(item["templateId"]))
		var slot_node: ItemSlot = ITEM_SLOT_SCENE.instantiate() as ItemSlot
		slot_node.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		inv_grid.add_child(slot_node)
		slot_node.set_item(item, tmpl, eq_ids.has(iid))
		slot_node.item_selected.connect(func(picked_id: String) -> void:
			_selected_iid = picked_id
			_refresh_selected_item_bar()
		)


func _refresh_selected_item_bar() -> void:
	var im: Node = _root("InventoryManager")
	var item: Dictionary = im.call("get_item_instance", _selected_iid)
	if item.is_empty():
		item_detail_lbl.text = "Select an item from Inventory to Equip, Upgrade, or Merge (3->1)."
		equip_btn.disabled = true; upgrade_btn.disabled = true; merge_btn.disabled = true
		return
	var tmpl: Dictionary = _root("DataManager").call("get_equipment", str(item["templateId"]))
	var cost: Dictionary = im.call("get_upgrade_cost", _selected_iid)
	var stats: Dictionary = im.call("compute_item_stats", item)
	item_detail_lbl.text = "%s [%s Lv.%d]  Stats:%s  Passives:%s" % [
		str(tmpl.get("name", "")), str(item["rarity"]), int(item["level"]), str(stats["stats"]), str(stats["passives"])
	]
	equip_btn.disabled = false
	upgrade_btn.disabled = bool(cost["maxed"])
	upgrade_btn.text = "MAXED" if bool(cost["maxed"]) else "UPGRADE (%dG / %dS)" % [int(cost["gold"]), int(cost["upgradeStones"])]
	merge_btn.disabled = _find_merge_trio(_selected_iid).is_empty()


func _find_merge_trio(seed_iid: String) -> Array[String]:
	var im: Node = _root("InventoryManager")
	var seed_item: Dictionary = im.call("get_item_instance", seed_iid)
	if seed_item.is_empty():
		return []
	var matches: Array[String] = [seed_iid]
	for item: Dictionary in im.call("get_inventory"):
		var iid: String = str(item["instanceId"])
		if iid != seed_iid and item["templateId"] == seed_item["templateId"] and item["rarity"] == seed_item["rarity"]:
			matches.append(iid)
			if matches.size() == 3:
				break
	var typed: Array[String] = matches
	return typed if bool(im.call("can_merge_items", typed)) else []


func _on_select_or_unlock_hero() -> void:
	var sm: Node = _root("SaveManager")
	var hero: Dictionary = _root("DataManager").call("get_hero", _viewed_hero_id)
	var roster: Dictionary = sm.get("data").get("roster", {})
	var unlocked: Array = roster.get("unlockedHeroes", [])
	if not unlocked.has(_viewed_hero_id):
		if str(hero.get("unlockType", "")) == "GEMS":
			if not bool(sm.call("spend_currency", "gems", int(hero.get("unlockCost", 0)))):
				return
			unlocked.append(_viewed_hero_id)
			roster["unlockedHeroes"] = unlocked
		else:
			var mon: Node = _root("MonetizationManager")
			if mon != null:
				mon.call("purchase_iap", str(hero.get("iapProductId", "")))
			return
	roster["selectedHeroId"] = _viewed_hero_id
	sm.get("data")["roster"] = roster
	sm.call("save_game")
	refresh()


func _on_trial_ad_pressed() -> void:
	_pending_trial_hero = _viewed_hero_id
	var mon: Node = _root("MonetizationManager")
	if mon != null:
		mon.call("show_rewarded_ad", "hero_trial")
	else:
		_activate_trial_hero(_pending_trial_hero)


func _on_ad_rewarded(placement_id: String) -> void:
	if placement_id == "hero_trial" and not _pending_trial_hero.is_empty():
		_activate_trial_hero(_pending_trial_hero)
		_pending_trial_hero = ""


func _activate_trial_hero(hero_id: String) -> void:
	var sm: Node = _root("SaveManager")
	var roster: Dictionary = sm.get("data").get("roster", {})
	roster["selectedHeroId"] = hero_id
	roster["heroTrial"] = {"heroId": hero_id, "expiresAt": int(sm.call("get_now_unix")) + 3600}
	sm.get("data")["roster"] = roster
	sm.call("save_game")
	refresh()


func _on_equip_pressed() -> void:
	if _root("InventoryManager").call("equip_item", _viewed_hero_id, _selected_iid):
		refresh()


func _on_upgrade_pressed() -> void:
	var res: Dictionary = _root("InventoryManager").call("upgrade_item", _selected_iid)
	if bool(res.get("upgraded", false)):
		refresh()


func _on_merge_pressed() -> void:
	var trio: Array[String] = _find_merge_trio(_selected_iid)
	if trio.is_empty():
		return
	var res: Dictionary = _root("InventoryManager").call("merge_items", trio)
	if bool(res.get("merged", false)):
		_selected_iid = str(res["item"]["instanceId"])
		refresh()


func _root(node_name: String) -> Node:
	return get_tree().root.get_node_or_null(node_name)
