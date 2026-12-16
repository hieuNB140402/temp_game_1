class_name MainHome
extends Control
## Central Portrait Home Hub with Top Bar, 5-Tab Bottom Navigation, and Stage launcher.

const BATTLE_SCENE_PATH: String = "res://scenes/battle/BattleScene.tscn"
const Responsive = preload("res://scenes/ui/ResponsiveLayout.gd")

@onready var top_bar: HomeTopBar = $TopBar
@onready var bottom_nav: HomeBottomNav = $BottomNav
@onready var home_view: HomeStageView = $HomeView
@onready var bg_rect: TextureRect = $BgTexture
@onready var shop_tab_host: Control = $TabContent/ShopHost
@onready var hero_tab_host: Control = $TabContent/HeroGearHost
@onready var modes_view: ModesTab = $TabContent/ModesView
@onready var talents_view: TalentsTab = $TabContent/TalentsView
@onready var popup_host: Control = $PopupHost
@onready var settings_modal: PanelContainer = $SettingsModal
@onready var iap_modal: PanelContainer = $IAPModal
@onready var offline_chk: CheckButton = $SettingsModal/VBox/OfflineToggle

var _active_tab: String = "HOME"
var _popups: Dictionary = {}


func _ready() -> void:
	theme = UiKit.build_theme()
	_style_modals()
	_load_home_background()
	_apply_responsive_layout()
	if get_viewport() != null:
		get_viewport().size_changed.connect(_apply_responsive_layout)
	_connect_ui()
	_mount_optional_tabs()
	_refresh_all()
	var bus: Node = _root_node("EventBus")
	bus.connect("currencies_updated", func(_c: Dictionary) -> void: _refresh_currencies())
	bus.connect("iap_purchase_succeeded", func(_pid: String) -> void: _refresh_all())


func _apply_responsive_layout() -> void:
	var vp: Vector2 = Responsive.get_viewport_size(self)
	var insets: Dictionary = Responsive.get_safe_insets(self)
	var st: float = float(insets["top"])
	var sb: float = float(insets["bottom"])
	top_bar.apply_insets(st, float(insets["left"]), float(insets["right"]))
	bottom_nav.apply_insets(sb, float(insets["left"]), float(insets["right"]))
	home_view.offset_top = UiKit.TOP_H + st
	home_view.offset_bottom = -UiKit.NAV_H - sb
	$TabContent.offset_top = UiKit.TOP_H + st
	$TabContent.offset_bottom = -UiKit.NAV_H - sb
	Responsive.center_modal(settings_modal, vp, 0.82, 840.0, 0.42, 740.0)
	Responsive.center_modal(iap_modal, vp, 0.85, 880.0, 0.55, 960.0)
	for m: Control in [settings_modal, iap_modal]:
		m.offset_top = -1.0
		m.offset_bottom = 1.0


func _style_modals() -> void:
	UiKit.style_label($SettingsModal/VBox/Title as Label, 46, UiKit.GOLD, 8)
	UiKit.style_label($IAPModal/VBox/Title as Label, 46, UiKit.GOLD, 8)
	($SettingsModal/VBox/Title as Label).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	($IAPModal/VBox/Title as Label).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER


func _load_home_background() -> void:
	var bg_path: String = "res://assets/sprites/backgrounds/bg_home.png"
	if ResourceLoader.exists(bg_path):
		bg_rect.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		bg_rect.texture = load(bg_path)
		bg_rect.visible = true


func _connect_ui() -> void:
	top_bar.settings_pressed.connect(func() -> void: settings_modal.visible = true)
	$SettingsModal/VBox/CloseBtn.pressed.connect(func() -> void: settings_modal.visible = false)
	$SettingsModal/VBox/RestoreBtn.pressed.connect(_on_restore_purchases)
	offline_chk.toggled.connect(_on_offline_toggled)

	home_view.daily_pressed.connect(_open_popup.bind("daily", "res://scenes/home/DailyLoginPopup.tscn"))
	home_view.quests_pressed.connect(_open_popup.bind("quests", "res://scenes/home/QuestsPopup.tscn"))
	home_view.ads_pressed.connect(_open_popup.bind("ads", "res://scenes/home/AdRewardsPopup.tscn"))
	home_view.afk_pressed.connect(_open_popup.bind("afk", "res://scenes/home/AFKChestPopup.tscn"))
	home_view.packs_pressed.connect(func() -> void: iap_modal.visible = true)
	$IAPModal/VBox/CloseBtn.pressed.connect(func() -> void: iap_modal.visible = false)

	for entry: Array in [
		[$IAPModal/VBox/StarterPackBtn, "starter_pack_v1"],
		[$IAPModal/VBox/NoAdsBtn, "no_ads"],
		[$IAPModal/VBox/VipSkipBtn, "vip_skip_ads"],
		[$IAPModal/VBox/ChapterPassBtn, "chapter_pass_ch1"],
	]:
		(entry[0] as Button).pressed.connect(_buy_iap.bind(str(entry[1])))

	home_view.hero_step.connect(_cycle_unlocked_hero)
	home_view.skills_pressed.connect(_open_skill_tree)
	home_view.stage_step.connect(_shift_stage)
	home_view.play_pressed.connect(_on_play_pressed)

	modes_view.greed_pressed.connect(_launch_greed_dungeon)
	modes_view.daily_boss_pressed.connect(_launch_special_mode.bind(10))
	talents_view.train_pressed.connect(_train_talent_atk)
	talents_view.skill_tree_pressed.connect(_open_skill_tree)

	bottom_nav.tab_pressed.connect(switch_tab)


func _mount_optional_tabs() -> void:
	_mount_child_scene("res://scenes/home/ShopLootboxTab.tscn", shop_tab_host)
	_mount_child_scene("res://scenes/home/HeroGearTab.tscn", hero_tab_host)


func _mount_child_scene(scene_path: String, host: Control) -> void:
	if host.get_child_count() > 0 or not ResourceLoader.exists(scene_path):
		return
	var packed: PackedScene = load(scene_path)
	if packed != null:
		host.add_child(packed.instantiate() as Control)


func switch_tab(tab_name: String) -> void:
	_active_tab = tab_name
	bottom_nav.set_active(tab_name)
	home_view.visible = tab_name == "HOME"
	shop_tab_host.visible = tab_name == "SHOP"
	hero_tab_host.visible = tab_name == "HERO"
	modes_view.visible = tab_name == "MODES"
	talents_view.visible = tab_name == "TALENTS"
	_mount_optional_tabs()
	_refresh_all()


func _open_popup(key: String, scene_path: String) -> void:
	if not ResourceLoader.exists(scene_path):
		return
	if not _popups.has(key):
		var packed: PackedScene = load(scene_path)
		if packed == null:
			return
		var inst: Control = packed.instantiate() as Control
		popup_host.add_child(inst)
		_popups[key] = inst
	var pop: Control = _popups[key]
	pop.visible = true
	if pop.has_method("refresh"):
		pop.call("refresh")


func _refresh_all() -> void:
	_refresh_currencies()
	_refresh_hero_and_stage()
	_refresh_badges()


func _refresh_currencies() -> void:
	var c: Dictionary = _root_node("SaveManager").call("get_currencies")
	top_bar.set_currencies(c)


func _refresh_hero_and_stage() -> void:
	var sm_data: Dictionary = _root_node("SaveManager").get("data")
	var dm: Node = _root_node("DataManager")
	var roster: Dictionary = sm_data.get("roster", {})
	var hero_id: String = str(roster.get("selectedHeroId", "hero_ronin"))
	var hero: Dictionary = dm.call("get_hero", hero_id)
	home_view.hero_name_lbl.text = str(hero.get("name", "Hero")).to_upper()
	home_view.hero_role_lbl.text = str(hero.get("archetype", ""))
	home_view.hero_preview.setup_unit(hero_id, true, false)

	var prog: Dictionary = sm_data.get("progression", {})
	var ch: int = int(prog.get("selectedChapter", 1))
	var st: int = int(prog.get("selectedStage", 1))
	var stage_info: Dictionary = dm.call("get_stage", ch, st)
	var n_cnt: int = (stage_info.get("nodes", []) as Array).size()
	var n_tag: String = (" (%d nodes)" % n_cnt) if n_cnt > 0 else ""
	home_view.set_stage("%d-%d  %s%s" % [ch, st, str(stage_info.get("name", "")), n_tag], bool(stage_info.get("isBoss", false)), str(stage_info.get("mutator", "NONE")))


func _refresh_badges() -> void:
	var rs: Node = _root_node("RetentionSystem")
	var dl: Dictionary = rs.call("get_daily_login_status")
	home_view.daily_btn.dot.visible = bool(dl.get("canClaim", false))
	var afk: Dictionary = rs.call("preview_afk_rewards")
	home_view.afk_btn.set_sub_text("+%d" % int(afk.get("gold", 0)))


func _open_skill_tree() -> void:
	var hero_id: String = str(_root_node("SaveManager").get("data").get("roster", {}).get("selectedHeroId", "hero_ronin"))
	if not bool(_root_node("SkillTreeManager").call("has_tree", hero_id)):
		return
	var popup := SkillTreePopup.new()
	popup_host.add_child(popup)
	popup.open_for(hero_id)


func _cycle_unlocked_hero(dir: int = 1) -> void:
	var sm: Node = _root_node("SaveManager")
	var roster: Dictionary = sm.get("data").get("roster", {})
	var unlocked: Array = roster.get("unlockedHeroes", ["hero_ronin"])
	if unlocked.size() <= 1:
		return
	var cur: String = str(roster.get("selectedHeroId", "hero_ronin"))
	var idx: int = unlocked.find(cur)
	roster["selectedHeroId"] = str(unlocked[posmod(idx + dir, unlocked.size())])
	sm.get("data")["roster"] = roster
	sm.call("save_game")
	_refresh_hero_and_stage()


func _shift_stage(delta: int) -> void:
	var sm: Node = _root_node("SaveManager"); var dm: Node = _root_node("DataManager")
	var prog: Dictionary = sm.get("data").get("progression", {})
	var hi_ch: int = int(prog.get("highestChapter", 1)); var hi_st: int = int(prog.get("highestStage", 1))
	var unlocked: Array[Dictionary] = []
	var cur_idx: int = 0
	for s: Dictionary in dm.call("get_all_stages"):
		var sch: int = int(s.get("chapter", 1)); var sst: int = int(s.get("stage", 1))
		if sch < hi_ch or (sch == hi_ch and sst <= hi_st):
			if sch == int(prog.get("selectedChapter", 1)) and sst == int(prog.get("selectedStage", 1)):
				cur_idx = unlocked.size()
			unlocked.append({"ch": sch, "st": sst})
	if unlocked.is_empty(): return
	var pick: Dictionary = unlocked[clampi(cur_idx + delta, 0, unlocked.size() - 1)]
	prog["selectedChapter"] = int(pick["ch"]); prog["selectedStage"] = int(pick["st"])
	sm.get("data")["progression"] = prog
	sm.call("save_game")
	_refresh_hero_and_stage()


func _on_play_pressed() -> void:
	var prog: Dictionary = _root_node("SaveManager").get("data").get("progression", {})
	var em: Node = _root_node("ExpeditionManager")
	if em != null:
		em.call("start_stage_expedition", int(prog.get("selectedChapter", 1)), int(prog.get("selectedStage", 1)))
	get_tree().change_scene_to_file(BATTLE_SCENE_PATH)


func _launch_greed_dungeon() -> void:
	var em: Node = _root_node("ExpeditionManager")
	if em != null:
		em.call("start_greed_dungeon")
	get_tree().change_scene_to_file(BATTLE_SCENE_PATH)


func _launch_special_mode(stage_num: int) -> void:
	var sm: Node = _root_node("SaveManager")
	var prog: Dictionary = sm.get("data").get("progression", {})
	prog["selectedChapter"] = 1; prog["selectedStage"] = stage_num
	sm.get("data")["progression"] = prog
	sm.call("save_game")
	var em: Node = _root_node("ExpeditionManager")
	if em != null:
		em.call("start_stage_expedition", 1, stage_num)
	get_tree().change_scene_to_file(BATTLE_SCENE_PATH)


func _train_talent_atk() -> void:
	var sm: Node = _root_node("SaveManager")
	if sm.call("spend_currency", "gold", 200):
		var gear_cnt: int = _root_node("InventoryManager").call("get_inventory").size()
		talents_view.set_status("Sharpened Blade Mastery! (%d gear owned)" % gear_cnt)
		talents_view.refresh()


func _buy_iap(product_id: String) -> void:
	var mon: Node = _root_node("MonetizationManager")
	if mon != null:
		mon.call("purchase_iap", product_id)
	else:
		_root_node("EventBus").emit_signal("iap_purchase_succeeded", product_id)


func _on_restore_purchases() -> void:
	var mon: Node = _root_node("MonetizationManager")
	if mon != null:
		mon.call("restore_purchases")


func _on_offline_toggled(toggled: bool) -> void:
	var mon: Node = _root_node("MonetizationManager")
	if mon != null:
		mon.set("simulate_offline", toggled)


func _root_node(node_name: String) -> Node:
	return get_tree().root.get_node_or_null(node_name)
