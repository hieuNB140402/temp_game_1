class_name HeroGearTab
extends Control
## Hero switching/unlocking/trial, 4-slot gear loadout, upgrade, Quick Relief Pack Ad, and 3-to-1 merge screen.

const ITEM_SLOT_SCENE: PackedScene = preload("res://scenes/ui/ItemSlot.tscn")
const SLOTS: Array[String] = ["WEAPON", "ARMOR", "RING", "TALISMAN"]

@onready var hero_tabs: HBoxContainer = $VBox/HeroTabs
@onready var hero_info_lbl: Label = $VBox/HeroInfoLbl
@onready var select_hero_btn: Button = $VBox/HeroActionBox/SelectHeroBtn
@onready var trial_ad_btn: Button = $VBox/HeroActionBox/TrialAdBtn
@onready var equipped_grid: HBoxContainer = $VBox/EquippedRow
@onready var inv_grid: GridContainer = $VBox/InvScroll/InvGrid
@onready var item_detail_lbl: Label = $VBox/ActionBar/VBox/DetailLbl
@onready var equip_btn: Button = $VBox/ActionBar/VBox/Btns/EquipBtn
@onready var upgrade_btn: Button = $VBox/ActionBar/VBox/Btns/UpgradeBtn
@onready var merge_btn: Button = $VBox/ActionBar/VBox/Btns/MergeBtn

var _viewed_hero_id: String = "hero_hellfire_samurai"
var _selected_iid: String = ""
var _pending_trial_hero: String = ""
var _pending_relief_iid: String = ""
var _relief_ad_btn: Button
var _showcase: HeroShowcase
var _skill_tree_btn: Button
var _relic_row: RelicRow

func _ready() -> void:
	select_hero_btn.pressed.connect(_on_select_or_unlock_hero)
	trial_ad_btn.pressed.connect(_on_trial_ad_pressed)
	select_hero_btn.theme_type_variation = "BtnPrimary"
	equip_btn.theme_type_variation = "BtnPrimary"
	upgrade_btn.theme_type_variation = "BtnGold"
	equip_btn.pressed.connect(_on_equip_pressed)
	upgrade_btn.pressed.connect(_on_upgrade_pressed)
	merge_btn.pressed.connect(_on_merge_pressed)
	_build_showcase_and_headings()
	_skill_tree_btn = Button.new()
	_skill_tree_btn.custom_minimum_size = Vector2(0, 96); _skill_tree_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_skill_tree_btn.add_theme_font_size_override("font_size", 24); _skill_tree_btn.text = "SKILL TREE"
	_skill_tree_btn.pressed.connect(_on_skill_tree_pressed)
	$VBox/HeroActionBox.add_child(_skill_tree_btn)
	_relief_ad_btn = Button.new()
	_relief_ad_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_relief_ad_btn.custom_minimum_size = Vector2(0, 96)
	_relief_ad_btn.add_theme_font_size_override("font_size", 21)
	_relief_ad_btn.visible = false
	_relief_ad_btn.pressed.connect(_on_relief_ad_pressed)
	$VBox/ActionBar/VBox/Btns.add_child(_relief_ad_btn)
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("ad_reward_granted", _on_ad_rewarded)
	bus.connect("currencies_updated", func(_c: Dictionary) -> void: refresh())
	bus.connect("iap_purchase_succeeded", func(_p: String) -> void: refresh())
	visibility_changed.connect(func() -> void: if visible: refresh())
	inv_grid.resized.connect(_update_grid_columns)
	_viewed_hero_id = str(_root("SaveManager").get("data").get("roster", {}).get("selectedHeroId", "hero_hellfire_samurai"))
	_update_grid_columns(); refresh()

func _build_showcase_and_headings() -> void:
	var vbox: VBoxContainer = $VBox
	_showcase = HeroShowcase.new()
	vbox.add_child(_showcase)
	vbox.move_child(_showcase, hero_info_lbl.get_index())
	hero_info_lbl.visible = false
	vbox.add_child(_heading("EQUIPPED", "armor"))
	vbox.move_child(vbox.get_child(vbox.get_child_count() - 1), equipped_grid.get_index())
	_relic_row = RelicRow.new(); _relic_row.changed.connect(refresh)   # the 3 Relic slots under the gear
	for n: Control in [_heading("RELICS", "star"), _relic_row]: vbox.add_child(n); vbox.move_child(n, $VBox/InvScroll.get_index())
	vbox.add_child(_heading("INVENTORY", "bag"))
	vbox.move_child(vbox.get_child(vbox.get_child_count() - 1), $VBox/InvScroll.get_index())

func _heading(text: String, icon: String) -> HBoxContainer:
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 10)
	hb.add_child(UiKit.icon_rect(icon, 48))
	var l := Label.new()
	l.text = text
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	UiKit.style_label(l, 30, UiKit.GOLD, 6)
	hb.add_child(l)
	return hb

func _update_grid_columns() -> void:
	if inv_grid.size.x > 0.0: inv_grid.columns = clampi(int(inv_grid.size.x / 240.0), 4, 6)

func refresh() -> void:
	_rebuild_hero_tabs(); _refresh_hero_panel(); _refresh_equipped_slots(); _relic_row.refresh(_viewed_hero_id)
	_refresh_inventory_grid(); _refresh_selected_item_bar()

func _rebuild_hero_tabs() -> void:
	for c: Node in hero_tabs.get_children(): c.queue_free()
	hero_tabs.visible = (_root("DataManager").call("get_all_heroes") as Array).size() > 1   # one hero: no hero row
	for h: Dictionary in _root("DataManager").call("get_all_heroes"):
		var hid: String = str(h["id"])
		var roster_unlocked: Array = _root("SaveManager").get("data").get("roster", {}).get("unlockedHeroes", [])
		var open: bool = roster_unlocked.has(hid) or str(h.get("unlockType", "")) == "FREE"
		var b := HomeIconButton.new()
		b.icon_name = "helmet" if open else "lock"; b.caption = str(h["name"]); b.icon_px = 48; b.font_size = 17
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL; b.custom_minimum_size = Vector2(0, 116)
		b.set_selected(hid == _viewed_hero_id)
		b.pressed.connect(func() -> void: _viewed_hero_id = hid; refresh())
		hero_tabs.add_child(b)

func _refresh_hero_panel() -> void:
	var dm: Node = _root("DataManager"); var sm: Node = _root("SaveManager"); var im: Node = _root("InventoryManager")
	var hero: Dictionary = dm.call("get_hero", _viewed_hero_id)
	var roster: Dictionary = sm.get("data").get("roster", {})
	var unlocked: Array = roster.get("unlockedHeroes", [])
	var is_unlocked: bool = unlocked.has(_viewed_hero_id) or str(hero.get("unlockType", "")) == "FREE"
	var is_selected: bool = str(roster.get("selectedHeroId", "")) == _viewed_hero_id
	var relic_fx := RunEffects.new(); RelicEffects.attach(_viewed_hero_id, relic_fx)   # the stats with the Relics' bonuses (Cursed Crown)
	var stats: Dictionary = CombatFormula.apply_blessing_modifiers((CombatFormula.load_hero_combat_stats(dm, im, _viewed_hero_id))["stats"], relic_fx.mods())
	_showcase.set_hero(hero, stats, not is_unlocked)
	if is_selected: select_hero_btn.text = "ACTIVE HERO"; select_hero_btn.disabled = true
	elif is_unlocked: select_hero_btn.text = "SET ACTIVE"; select_hero_btn.disabled = false
	elif str(hero.get("unlockType", "")) == "GEMS":
		select_hero_btn.text = "UNLOCK (%d GEMS)" % int(hero.get("unlockCost", 0))
		select_hero_btn.disabled = int(sm.call("get_currency", "gems")) < int(hero.get("unlockCost", 0))
	else: select_hero_btn.text = "UNLOCK (IAP)"; select_hero_btn.disabled = false
	var mon: Node = _root("MonetizationManager")
	var online: bool = true if mon == null else bool(mon.call("is_online"))
	trial_ad_btn.visible = not is_unlocked; trial_ad_btn.disabled = not online
	_skill_tree_btn.visible = is_unlocked and bool(_root("SkillTreeManager").call("has_tree", _viewed_hero_id))
	trial_ad_btn.text = "FREE TRIAL (AD)" if online else "TRIAL (OFFLINE)"

func _refresh_equipped_slots() -> void:
	for c: Node in equipped_grid.get_children(): c.queue_free()
	var im: Node = _root("InventoryManager"); var dm: Node = _root("DataManager")
	var map: Dictionary = im.call("get_equipped_map", _viewed_hero_id)
	for slot: String in SLOTS:
		var slot_node: ItemSlot = ITEM_SLOT_SCENE.instantiate() as ItemSlot
		slot_node.size_flags_horizontal = Control.SIZE_EXPAND_FILL; equipped_grid.add_child(slot_node)
		var iid: String = str(map.get(slot, ""))
		var item: Dictionary = im.call("get_item_instance", iid) if not iid.is_empty() else {}
		var tmpl: Dictionary = dm.call("get_equipment", str(item.get("templateId", ""))) if not item.is_empty() else {}
		slot_node.set_item(item, tmpl, not item.is_empty(), slot)
		if item.is_empty(): slot_node.badge_lbl.text = slot
		slot_node.item_selected.connect(func(id: String) -> void: if not id.is_empty(): im.call("unequip_slot", _viewed_hero_id, slot); refresh())

func _refresh_inventory_grid() -> void:
	for c: Node in inv_grid.get_children(): c.queue_free()
	var im: Node = _root("InventoryManager"); var dm: Node = _root("DataManager")
	var eq_ids: Array = (im.call("get_equipped_map", _viewed_hero_id) as Dictionary).values()
	for item: Dictionary in im.call("get_inventory"):
		var iid: String = str(item["instanceId"])
		var tmpl: Dictionary = dm.call("get_equipment", str(item["templateId"]))
		var slot_node: ItemSlot = ITEM_SLOT_SCENE.instantiate() as ItemSlot
		slot_node.size_flags_horizontal = Control.SIZE_EXPAND_FILL; inv_grid.add_child(slot_node)
		slot_node.set_item(item, tmpl, eq_ids.has(iid))
		slot_node.item_selected.connect(func(picked_id: String) -> void: _selected_iid = picked_id; _refresh_selected_item_bar())

func _refresh_selected_item_bar() -> void:
	var im: Node = _root("InventoryManager")
	var item: Dictionary = im.call("get_item_instance", _selected_iid)
	if item.is_empty():
		item_detail_lbl.text = "Select an item from Inventory to Equip, Upgrade, or Merge (3->1)."
		equip_btn.disabled = true; upgrade_btn.disabled = true; merge_btn.disabled = true
		if _relief_ad_btn != null: _relief_ad_btn.visible = false
		return
	var tmpl: Dictionary = _root("DataManager").call("get_equipment", str(item["templateId"]))
	var cost: Dictionary = im.call("get_upgrade_cost", _selected_iid)
	var stats: Dictionary = im.call("compute_item_stats", item)
	item_detail_lbl.text = "%s  ·  %s  Lv.%d\n%s" % [str(tmpl.get("name", "")), str(item["rarity"]).capitalize(), int(item["level"]), _stat_line(stats)]
	equip_btn.disabled = false
	var relief: Dictionary = can_offer_relief_pack(_selected_iid)
	var maxed: bool = bool(cost["maxed"])
	upgrade_btn.disabled = maxed or int(relief["missingGold"]) > 0 or int(relief["missingStones"]) > 0
	upgrade_btn.text = "MAXED" if maxed else "UPGRADE  %d gold · %d stones" % [int(cost["gold"]), int(cost["upgradeStones"])]
	merge_btn.disabled = _find_merge_trio(_selected_iid).is_empty()
	if _relief_ad_btn != null:
		_relief_ad_btn.visible = bool(relief["eligible"])
		var mon: Node = _root("MonetizationManager")
		var online: bool = true if mon == null else bool(mon.call("is_online"))
		_relief_ad_btn.disabled = not online
		_relief_ad_btn.text = ("Watch ad: +%d gold, +%d stones" % [int(relief["missingGold"]), int(relief["missingStones"])]) if online else "Relief (offline)"

## "ATK +24  ·  HP +129  ·  CRIT +3%" plus the passive names, instead of raw dictionaries.
static func _stat_line(stats: Dictionary) -> String:
	var names: Dictionary = {"attack": "ATK", "maxHp": "HP", "defense": "DEF", "critRate": "CRIT", "critDamage": "CRIT DMG", "parryWindowMs": "PARRY", "dodgeWindowMs": "DODGE"}
	var parts: PackedStringArray = []
	for k: String in (stats.get("stats", {}) as Dictionary):
		var v: float = float((stats["stats"] as Dictionary)[k])
		parts.append("%s +%s" % [str(names.get(k, k.capitalize())), ("%d%%" % roundi(v * 100.0)) if absf(v) < 1.0 and v != 0.0 else str(roundi(v))])
	for p: String in (stats.get("passives", {}) as Dictionary):
		parts.append(p.capitalize())
	return "  ·  ".join(parts)

func can_offer_relief_pack(instance_id: String) -> Dictionary:
	return _root("RetentionSystem").call("evaluate_upgrade_relief", instance_id)

func _find_merge_trio(seed_iid: String) -> Array[String]:
	var im: Node = _root("InventoryManager")
	var seed_item: Dictionary = im.call("get_item_instance", seed_iid)
	if seed_item.is_empty(): return []
	var matches: Array[String] = [seed_iid]
	for item: Dictionary in im.call("get_inventory"):
		var iid: String = str(item["instanceId"])
		if iid != seed_iid and item["templateId"] == seed_item["templateId"] and item["rarity"] == seed_item["rarity"]:
			matches.append(iid)
			if matches.size() == 3: break
	return matches if bool(im.call("can_merge_items", matches)) else []

func _on_select_or_unlock_hero() -> void:
	var sm: Node = _root("SaveManager")
	var hero: Dictionary = _root("DataManager").call("get_hero", _viewed_hero_id)
	var roster: Dictionary = sm.get("data").get("roster", {})
	var unlocked: Array = roster.get("unlockedHeroes", [])
	if not unlocked.has(_viewed_hero_id):
		var unlock_type: String = str(hero.get("unlockType", ""))
		if unlock_type == "FREE": unlocked.append(_viewed_hero_id); roster["unlockedHeroes"] = unlocked
		elif unlock_type == "GEMS":
			if not bool(sm.call("spend_currency", "gems", int(hero.get("unlockCost", 0)))): return
			unlocked.append(_viewed_hero_id); roster["unlockedHeroes"] = unlocked
		else:
			var mon: Node = _root("MonetizationManager")
			if mon != null: mon.call("purchase_iap", str(hero.get("iapProductId", "")))
			return
	roster["selectedHeroId"] = _viewed_hero_id; sm.get("data")["roster"] = roster; sm.call("save_game"); refresh()

func _on_skill_tree_pressed() -> void:
	var popup := SkillTreePopup.new()
	get_tree().current_scene.add_child(popup)
	popup.open_for(_viewed_hero_id)
	popup.closed.connect(refresh)

func _on_trial_ad_pressed() -> void:
	_pending_trial_hero = _viewed_hero_id
	var mon: Node = _root("MonetizationManager")
	if mon != null: mon.call("show_rewarded_ad", "hero_trial")
	else: _activate_trial_hero(_pending_trial_hero)

func _on_relief_ad_pressed() -> void:
	if not bool(can_offer_relief_pack(_selected_iid).get("eligible", false)): return
	_pending_relief_iid = _selected_iid
	var mon: Node = _root("MonetizationManager")
	if mon != null: mon.call("show_rewarded_ad", "upgrade_relief_pack")
	else: _root("RetentionSystem").call("claim_upgrade_relief", _pending_relief_iid); _pending_relief_iid = ""; refresh()

func _on_ad_rewarded(placement_id: String) -> void:
	if placement_id == "hero_trial" and not _pending_trial_hero.is_empty():
		_activate_trial_hero(_pending_trial_hero); _pending_trial_hero = ""
	elif placement_id == "upgrade_relief_pack" and not _pending_relief_iid.is_empty():
		_root("RetentionSystem").call("claim_upgrade_relief", _pending_relief_iid); _pending_relief_iid = ""; refresh()

func _activate_trial_hero(hero_id: String) -> void:
	var sm: Node = _root("SaveManager"); var roster: Dictionary = sm.get("data").get("roster", {})
	roster["selectedHeroId"] = hero_id
	roster["heroTrial"] = {"heroId": hero_id, "expiresAt": int(sm.call("get_now_unix")) + 3600}
	sm.get("data")["roster"] = roster; sm.call("save_game"); refresh()

func _on_equip_pressed() -> void:
	if _root("InventoryManager").call("equip_item", _viewed_hero_id, _selected_iid): refresh()

func _on_upgrade_pressed() -> void:
	if bool((_root("InventoryManager").call("upgrade_item", _selected_iid) as Dictionary).get("upgraded", false)): refresh()

func _on_merge_pressed() -> void:
	var trio: Array[String] = _find_merge_trio(_selected_iid)
	if trio.is_empty(): return
	var res: Dictionary = _root("InventoryManager").call("merge_items", trio)
	if bool(res.get("merged", false)): _selected_iid = str(res["item"]["instanceId"]); refresh()

func open_relic_slot(i: int) -> void: _relic_row.open_slot(i)

func _root(node_name: String) -> Node:
	return get_tree().root.get_node_or_null(node_name)
