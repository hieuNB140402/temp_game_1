class_name HeroGearTab
extends Control
## The Hero tab, laid out like Home (owner's brief, 2026-12-21): the hero on the dais under the CHANGE HERO
## button (HeroPicker: the list of heroes, where a locked one is bought or tried), between his four gear slots with STATS and SKILLS on the name plate (HeroStage), the three Relic
## slots, and the bag as the main area (GearBag). A tap on a piece of gear opens its dialog (ItemDialog); UPGRADE and MERGE are two
## screens of their own (UpgradeScreen, MergeScreen).
## Everything is placed by `_relayout`; on a short screen the page scrolls instead of squeezing.

signal back_pressed

const RELIC_H: float = 120.0
const GAP: float = 10.0
const MARGIN: float = 18.0
const PAGE_MIN: float = 1190.0

var _viewed_hero_id: String = SaveMigration.DEFAULT_HERO
var _pending_trial_hero: String = ""
var _locked: bool = false   # a hero on trial: played, but his skills and level wait until he is bought
var _dirty: bool = false
var _column: VBoxContainer
var _scroll: ScrollContainer
var _page: Control
var _stage: HeroStage
var _picker: HeroPicker
var _relics: RelicRow
var _bag: GearBag


func _ready() -> void:
	_column = VBoxContainer.new()   # the head stays, the page under it scrolls on a short screen
	_column.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_column.offset_top = 24.0
	_column.add_theme_constant_override("separation", 16)
	add_child(_column)
	var head := MarginContainer.new()
	head.add_theme_constant_override("margin_left", 28)
	head.add_theme_constant_override("margin_right", 28)
	head.add_child(TabHeader.with_back("HEROES", back_pressed.emit))
	_column.add_child(head)
	_scroll = ScrollContainer.new()
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_column.add_child(_scroll)
	_page = Control.new()
	_page.name = "Page"
	_page.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_page.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_page.custom_minimum_size = Vector2(0.0, PAGE_MIN)
	_scroll.add_child(_page)
	_stage = HeroStage.new()
	_stage.stats_pressed.connect(_on_stats_pressed)
	_stage.story_pressed.connect(_on_story_pressed)
	_stage.skills_pressed.connect(_on_skill_tree_pressed)
	_stage.slot_pressed.connect(_on_slot_pressed)
	_stage.change_pressed.connect(_open_picker)
	_page.add_child(_stage)
	_relics = RelicRow.new()
	_relics.changed.connect(refresh)
	_page.add_child(_relics)
	_bag = GearBag.new()
	_bag.item_pressed.connect(_open_item)
	_bag.upgrade_pressed.connect(_open_upgrade.bind(""))
	_bag.merge_pressed.connect(_open_merge)
	_page.add_child(_bag)
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("ad_reward_granted", _on_ad_rewarded)
	bus.connect("currencies_updated", func(_c: Dictionary) -> void: _queue_refresh())
	visibility_changed.connect(func() -> void: if is_visible_in_tree() and _column.visible: refresh())
	_page.resized.connect(_relayout)
	_viewed_hero_id = str(_root("SaveManager").get("data").get("roster", {}).get("selectedHeroId", SaveMigration.DEFAULT_HERO))
	refresh()


## The wallet changed (one purchase sends it once per currency): refresh once, after all of it. Under a screen (UPGRADE, MERGE) nothing
## shows; closing it refreshes.
func _queue_refresh() -> void:
	if _dirty or not _scroll.is_visible_in_tree():
		return
	_dirty = true
	refresh.call_deferred()


## A full screen over the tab: the tab stops drawing until the screen closes.
func _cover(screen: GearSheet) -> void:
	_column.visible = false
	screen.closed.connect(func() -> void:
		_column.visible = true
		refresh())


func refresh() -> void:
	_dirty = false
	var dm: Node = _root("DataManager")
	_root("SaveManager").call("expire_hero_trial")   # a trial whose time is up ends: the selected hero goes back to the default hero
	var roster: Dictionary = _root("SaveManager").get("data").get("roster", {})
	var heroes: Array = dm.call("get_all_heroes")
	_viewed_hero_id = str(roster.get("selectedHeroId", _viewed_hero_id))
	_stage.change_btn.visible = heroes.size() > 1
	var hero: Dictionary = dm.call("get_hero", _viewed_hero_id)
	_locked = not HeroUnlock.is_open(hero)
	_stage.set_hero(hero, _locked)
	_stage.skills_btn.disabled = _locked or not bool(_root("SkillTreeManager").call("has_tree", _viewed_hero_id))
	var im: Node = _root("InventoryManager")
	var map: Dictionary = im.call("get_equipped_map")
	var in_slots: Dictionary = {}
	for slot: String in GearInfo.SLOTS:
		var iid: String = str(map.get(slot, ""))
		in_slots[slot] = im.call("get_item_instance", iid) if not iid.is_empty() else {}
	_stage.set_gear(in_slots)
	_relics.refresh()
	_bag.set_items(im.call("get_inventory"), GearInfo.worn())
	_bag.merge_btn.set_dot(not GearInfo.merge_groups().is_empty())
	_relayout()


## Everything placed by hand: stage, relics, then the bag takes what is left.
func _relayout() -> void:
	if _bag == null or _page.size.x < 300.0:
		return
	var w: float = _page.size.x
	var h: float = _page.size.y
	var inner: float = w - MARGIN * 2.0
	var y: float = 8.0
	var stage_h: float = clampf(h * 0.34 + 100.0, 564.0, 740.0)
	_stage.position = Vector2(0.0, y)
	_stage.size = Vector2(w, stage_h)
	y += stage_h + GAP
	_relics.position = Vector2(MARGIN, y)
	_relics.size = Vector2(inner, RELIC_H)
	y += RELIC_H + GAP
	_bag.position = Vector2(MARGIN, y)
	_bag.size = Vector2(inner, maxf(0.0, h - y - 8.0))


## The list of heroes: a pick replaces the hero on show, UNLOCK buys one with Gems (the Shop's BUY: HeroUnlock), FREE TRIAL plays an ad.
func _open_picker() -> void:
	var dm: Node = _root("DataManager")
	_picker = HeroPicker.new()
	GearInfo.popup_host(self).add_child(_picker)
	_picker.open_for(dm.call("get_all_heroes"), _viewed_hero_id, dm.call("get_coming_soon_heroes"))
	_picker.picked.connect(_on_hero_picked)
	_picker.unlock_pressed.connect(_on_unlock_pressed)
	_picker.trial_pressed.connect(_on_trial_ad_pressed)


func _close_picker() -> void:
	if is_instance_valid(_picker) and not _picker.is_queued_for_deletion():
		_picker.close()


func _on_hero_picked(hero_id: String) -> void:
	var hero: Dictionary = _root("DataManager").call("get_hero", hero_id)
	if HeroUnlock.is_open(hero) or HeroUnlock.on_trial(hero):
		HeroUnlock.select(hero_id)
	refresh()


func _on_unlock_pressed(hero_id: String) -> void:
	if HeroUnlock.unlock(hero_id):
		_close_picker()
	refresh()


func _on_trial_ad_pressed(hero_id: String) -> void:
	_pending_trial_hero = hero_id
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
	roster["heroTrial"] = {"heroId": hero_id, "expiresAt": int(sm.call("get_now_unix")) + Economy.hero_trial_seconds()}
	sm.get("data")["roster"] = roster
	sm.call("save_game")
	_close_picker()
	refresh()


func _on_stats_pressed() -> void:
	var hero: Dictionary = _root("DataManager").call("get_hero", _viewed_hero_id)
	var dlg := StatsDialog.new()
	GearInfo.popup_host(self).add_child(dlg)
	dlg.open_for(hero, _locked)
	dlg.changed.connect(refresh)
	dlg.closed.connect(refresh)


func _on_story_pressed() -> void:
	var dlg := StoryDialog.new()
	GearInfo.popup_host(self).add_child(dlg)
	dlg.open_for(_root("DataManager").call("get_hero", _viewed_hero_id))


func _on_skill_tree_pressed() -> void:
	var popup := SkillTreePopup.new()
	GearInfo.popup_host(self).add_child(popup)
	popup.open_for(_viewed_hero_id)
	popup.closed.connect(refresh)


## A worn slot opens that item's dialog; a free slot switches the bag to that kind of gear.
func _on_slot_pressed(slot: String) -> void:
	var map: Dictionary = _root("InventoryManager").call("get_equipped_map")
	var iid: String = str(map.get(slot, ""))
	if iid.is_empty():
		_bag.set_filter(slot)
	else:
		_open_item(iid)


func _open_item(instance_id: String) -> void:
	var dlg := ItemDialog.new()
	GearInfo.popup_host(self).add_child(dlg)
	dlg.open_for(instance_id)
	dlg.changed.connect(refresh)
	dlg.upgrade_requested.connect(_open_upgrade)


func _open_upgrade(instance_id: String = "") -> void:
	var screen := UpgradeScreen.new()
	GearInfo.popup_host(self).add_child(screen)
	screen.open_for(instance_id)
	_cover(screen)


func _open_merge() -> void:
	var screen := MergeScreen.new()
	GearInfo.popup_host(self).add_child(screen)
	screen.open()
	_cover(screen)


func open_relic_slot(i: int) -> void:
	_relics.open_slot(i)


func _root(node_name: String) -> Node:
	return get_tree().root.get_node_or_null(node_name)
