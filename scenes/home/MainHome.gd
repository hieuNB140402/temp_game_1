class_name MainHome
extends Control
## Central Portrait Home Hub with Top Bar, 5-Tab Bottom Navigation, and Stage launcher.

const BATTLE_SCENE_PATH: String = "res://scenes/battle/BattleScene.tscn"
const Responsive = preload("res://scenes/ui/ResponsiveLayout.gd")

@onready var gold_lbl: Label = $TopBar/HBox/GoldLbl
@onready var gems_lbl: Label = $TopBar/HBox/GemsLbl
@onready var keys_lbl: Label = $TopBar/HBox/KeysLbl
@onready var daily_dot: ColorRect = $HomeView/LeftColumn/DailyBtn/RedDot
@onready var afk_sub_lbl: Label = $HomeView/RightColumn/AfkBtn/SubLabel
@onready var hero_preview: UnitActor = $HomeView/CenterStage/HeroPreviewAnchor/HeroPreview
@onready var hero_title_lbl: Label = $HomeView/CenterStage/HeroTitleLbl
@onready var stage_lbl: Label = $HomeView/CenterStage/StageSelectBox/StageLabel
@onready var bg_rect: TextureRect = $BgTexture

@onready var home_view: Control = $HomeView
@onready var shop_tab_host: Control = $TabContent/ShopHost
@onready var hero_tab_host: Control = $TabContent/HeroGearHost
@onready var modes_view: Control = $TabContent/ModesView
@onready var talents_view: Control = $TabContent/TalentsView
@onready var popup_host: Control = $PopupHost
@onready var settings_modal: PanelContainer = $SettingsModal
@onready var iap_modal: PanelContainer = $IAPModal
@onready var offline_chk: CheckButton = $SettingsModal/VBox/OfflineToggle

var _active_tab: String = "HOME"
var _popups: Dictionary = {}


func _ready() -> void:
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
	var sl: float = float(insets["left"])
	var sr: float = float(insets["right"])
	var top_bar: Control = $TopBar
	top_bar.offset_bottom = 110.0 + st
	$TopBar/HBox.offset_top = 18.0 + st
	$TopBar/HBox.offset_left = 24.0 + sl
	$TopBar/HBox.offset_right = -24.0 - sr
	var bot_nav: Control = $BottomNav
	bot_nav.offset_top = -170.0 - sb
	$BottomNav/HBox.offset_bottom = -18.0 - sb
	$BottomNav/HBox.offset_left = 16.0 + sl
	$BottomNav/HBox.offset_right = -16.0 - sr
	home_view.offset_top = 110.0 + st
	home_view.offset_bottom = -170.0 - sb
	$TabContent.offset_top = 110.0 + st
	$TabContent.offset_bottom = -170.0 - sb
	var cs: Control = $HomeView/CenterStage
	var cs_h: float = maxf(600.0, vp.y - (280.0 + st + sb))
	$HomeView/CenterStage/HeroPreviewAnchor.position = Vector2(cs.size.x * 0.5 if cs.size.x > 0.0 else 300.0, cs_h * 0.42)
	Responsive.center_modal(modes_view, vp, 0.88, 920.0, 0.45, 760.0)
	Responsive.center_modal(talents_view, vp, 0.88, 920.0, 0.40, 680.0)
	Responsive.center_modal(settings_modal, vp, 0.82, 840.0, 0.42, 740.0)
	Responsive.center_modal(iap_modal, vp, 0.85, 880.0, 0.55, 960.0)


func _load_home_background() -> void:
	var bg_path: String = "res://assets/sprites/backgrounds/bg_home.png"
	if ResourceLoader.exists(bg_path):
		bg_rect.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		bg_rect.texture = load(bg_path)
		bg_rect.visible = true


func _connect_ui() -> void:
	$TopBar/HBox/SettingsBtn.pressed.connect(func() -> void: settings_modal.visible = true)
	$SettingsModal/VBox/CloseBtn.pressed.connect(func() -> void: settings_modal.visible = false)
	$SettingsModal/VBox/RestoreBtn.pressed.connect(_on_restore_purchases)
	offline_chk.toggled.connect(_on_offline_toggled)

	$HomeView/LeftColumn/DailyBtn.pressed.connect(_open_popup.bind("daily", "res://scenes/home/DailyLoginPopup.tscn"))
	$HomeView/LeftColumn/QuestsBtn.pressed.connect(_open_popup.bind("quests", "res://scenes/home/QuestsPopup.tscn"))
	$HomeView/LeftColumn/FreeAdsBtn.pressed.connect(_open_popup.bind("ads", "res://scenes/home/AdRewardsPopup.tscn"))
	$HomeView/RightColumn/AfkBtn.pressed.connect(_open_popup.bind("afk", "res://scenes/home/AFKChestPopup.tscn"))
	$HomeView/RightColumn/IapBtn.pressed.connect(func() -> void: iap_modal.visible = true)
	$IAPModal/VBox/CloseBtn.pressed.connect(func() -> void: iap_modal.visible = false)

	for entry: Array in [
		[$IAPModal/VBox/StarterPackBtn, "starter_pack_v1"],
		[$IAPModal/VBox/NoAdsBtn, "no_ads"],
		[$IAPModal/VBox/VipSkipBtn, "vip_skip_ads"],
		[$IAPModal/VBox/ChapterPassBtn, "chapter_pass_ch1"],
	]:
		(entry[0] as Button).pressed.connect(_buy_iap.bind(str(entry[1])))

	$HomeView/CenterStage/HeroTapBtn.pressed.connect(_cycle_unlocked_hero)
	$HomeView/CenterStage/StageSelectBox/PrevStageBtn.pressed.connect(_shift_stage.bind(-1))
	$HomeView/CenterStage/StageSelectBox/NextStageBtn.pressed.connect(_shift_stage.bind(1))
	$HomeView/CenterStage/PlayBtn.pressed.connect(_on_play_pressed)

	$TabContent/ModesView/VBox/TowerBtn.pressed.connect(_launch_special_mode.bind(5))
	$TabContent/ModesView/VBox/DailyBossBtn.pressed.connect(_launch_special_mode.bind(10))
	$TabContent/TalentsView/VBox/TrainAtkBtn.pressed.connect(_train_talent_atk)

	$BottomNav/HBox/ShopBtn.pressed.connect(switch_tab.bind("SHOP"))
	$BottomNav/HBox/HeroBtn.pressed.connect(switch_tab.bind("HERO"))
	$BottomNav/HBox/HomeBtn.pressed.connect(switch_tab.bind("HOME"))
	$BottomNav/HBox/ModesBtn.pressed.connect(switch_tab.bind("MODES"))
	$BottomNav/HBox/TalentsBtn.pressed.connect(switch_tab.bind("TALENTS"))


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
	gold_lbl.text = "Gold: %d" % int(c.get("gold", 0))
	gems_lbl.text = "Gems: %d" % int(c.get("gems", 0))
	keys_lbl.text = "Keys: %d / %d" % [int(c.get("standardKeys", 0)), int(c.get("goldenKeys", 0))]


func _refresh_hero_and_stage() -> void:
	var sm_data: Dictionary = _root_node("SaveManager").get("data")
	var dm: Node = _root_node("DataManager")
	var roster: Dictionary = sm_data.get("roster", {})
	var hero_id: String = str(roster.get("selectedHeroId", "hero_ronin"))
	var hero: Dictionary = dm.call("get_hero", hero_id)
	hero_title_lbl.text = "%s (%s)" % [str(hero.get("name", "Hero")), str(hero.get("archetype", ""))]
	hero_preview.setup_unit(hero_id, true, false)

	var prog: Dictionary = sm_data.get("progression", {})
	var ch: int = int(prog.get("selectedChapter", 1))
	var st: int = int(prog.get("selectedStage", 1))
	var stage_info: Dictionary = dm.call("get_stage", ch, st)
	var boss_tag: String = " [BOSS]" if bool(stage_info.get("isBoss", false)) else ""
	stage_lbl.text = "Ch.%d-%d: %s%s" % [ch, st, str(stage_info.get("name", "")), boss_tag]


func _refresh_badges() -> void:
	var rs: Node = _root_node("RetentionSystem")
	var dl: Dictionary = rs.call("get_daily_login_status")
	daily_dot.visible = bool(dl.get("canClaim", false))
	var afk: Dictionary = rs.call("preview_afk_rewards")
	afk_sub_lbl.text = "+%d Gold" % int(afk.get("gold", 0))


func _cycle_unlocked_hero() -> void:
	var sm: Node = _root_node("SaveManager")
	var roster: Dictionary = sm.get("data").get("roster", {})
	var unlocked: Array = roster.get("unlockedHeroes", ["hero_ronin"])
	if unlocked.size() <= 1:
		return
	var cur: String = str(roster.get("selectedHeroId", "hero_ronin"))
	var idx: int = unlocked.find(cur)
	roster["selectedHeroId"] = str(unlocked[(idx + 1) % unlocked.size()])
	sm.get("data")["roster"] = roster
	sm.call("save_game")
	_refresh_hero_and_stage()


func _shift_stage(delta: int) -> void:
	var sm: Node = _root_node("SaveManager")
	var prog: Dictionary = sm.get("data").get("progression", {})
	var max_st: int = clampi(int(prog.get("highestStage", 1)), 1, 10)
	prog["selectedStage"] = clampi(int(prog.get("selectedStage", 1)) + delta, 1, max_st)
	sm.get("data")["progression"] = prog
	sm.call("save_game")
	_refresh_hero_and_stage()


func _on_play_pressed() -> void:
	get_tree().change_scene_to_file(BATTLE_SCENE_PATH)


func _launch_special_mode(stage_num: int) -> void:
	var sm: Node = _root_node("SaveManager")
	var prog: Dictionary = sm.get("data").get("progression", {})
	prog["selectedChapter"] = 1
	prog["selectedStage"] = stage_num
	sm.get("data")["progression"] = prog
	sm.call("save_game")
	get_tree().change_scene_to_file(BATTLE_SCENE_PATH)


func _train_talent_atk() -> void:
	var sm: Node = _root_node("SaveManager")
	if sm.call("spend_currency", "gold", 200):
		var gear_cnt: int = _root_node("InventoryManager").call("get_inventory").size()
		$TabContent/TalentsView/VBox/StatusLbl.text = "Sharpened Blade Mastery! (%d gear owned)" % gear_cnt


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
