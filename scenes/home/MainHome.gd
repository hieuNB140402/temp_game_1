class_name MainHome
extends Control
## The Home hub: the top bar, the Home view (stage launcher and the buttons to every screen) and the four screens it opens (SHOP, HERO, MODES,
## ARCHIVE). There is no bottom navigation (owner, 2026-12-24): BACK beside the title of a screen, or Back on the phone, leads HOME.

const BATTLE_SCENE_PATH: String = "res://scenes/battle/BattleScene.tscn"
const SCREEN_FOOT: float = 18.0   # what the screens leave free at the bottom edge
const Responsive = preload("res://scenes/ui/ResponsiveLayout.gd")

@onready var top_bar: HomeTopBar = $TopBar
@onready var home_view: HomeStageView = $HomeView
@onready var bg_rect: TextureRect = $BgTexture
@onready var shop_tab_host: Control = $TabContent/ShopHost
@onready var hero_tab_host: Control = $TabContent/HeroGearHost
@onready var modes_view: ModesTab = $TabContent/ModesView
@onready var archive_view: ArchiveTab = $TabContent/ArchiveView
@onready var popup_host: Control = $PopupHost
@onready var settings_modal: PanelContainer = $SettingsModal
@onready var offline_chk: CheckButton = $SettingsModal/VBox/OfflineToggle

static var open_first: String = ""   # GEAR, SKILLS or STATS: a fall sent the player here (EndGrow)

var _active_tab: String = "HOME"
var _popups: Dictionary = {}


func _ready() -> void:
	FxFlip.release(); RigForm.release(); FxWarm.release()   # the battle's effect sheets
	UiTokens.forget_letters()   # and its letters
	HomeModals.setup(self, settings_modal); HomeBack.attach(self)
	_load_home_background(); AssetLoad.run.clear()   # the last run's fighters
	_apply_responsive_layout()
	if get_viewport() != null:
		get_viewport().size_changed.connect(_apply_responsive_layout)
	Responsive.on_safe_area_changed(self, _apply_responsive_layout)
	_connect_ui()
	_mount_optional_tabs()
	_refresh_all(); var bus: Node = _root_node("EventBus")
	bus.connect("currencies_updated", func(_c: Dictionary) -> void: _refresh_currencies())
	bus.emit_signal("home_entered"); RigFile.trim(); MenuPics.back()
	if not open_first.is_empty():
		var to: String = open_first
		open_first = ""
		if to != "SKILLS": switch_tab("HERO")
		if to == "SKILLS": _open_skill_tree()
		elif to == "STATS": (hero_tab_host.get_child(0) as HeroGearTab)._on_stats_pressed()
	if PracticeCoach.came_back(): switch_tab("ARCHIVE"); _open_archive("PRACTICE")
	HomeGuide.attach(self)


func _apply_responsive_layout() -> void:
	var vp: Vector2 = Responsive.get_viewport_size(self)
	var cm: Dictionary = Responsive.get_column_margins(self)   # safe insets, and the centred column (at most 1080 wide)
	var st: float = float(cm["top"])
	var sb: float = float(cm["bottom"])
	top_bar.apply_insets(st, float(cm["left"]), float(cm["right"]))
	for c: Control in [home_view, $TabContent as Control]:
		c.offset_top = UiKit.TOP_H + st
		c.offset_bottom = -(0.0 if c == home_view else SCREEN_FOOT) - sb
		c.offset_left = float(cm["left"])
		c.offset_right = -float(cm["right"])
	Responsive.center_modal(settings_modal, vp, 0.82, 840.0, 0.42, 740.0)
	settings_modal.offset_top = -1.0
	settings_modal.offset_bottom = 1.0


func _load_home_background() -> void:
	bg_rect.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	bg_rect.texture = load(HomeScenery.WALL)
	bg_rect.visible = true; home_view.bg = bg_rect   # it lays the picture so that the moon stays in view


func _connect_ui() -> void:
	top_bar.settings_pressed.connect(HomeModals.open.bind(settings_modal))
	top_bar.plus_pressed.connect(_open_boost)
	offline_chk.toggled.connect(_on_offline_toggled)

	home_view.daily_pressed.connect(_open_popup.bind("daily", "res://scenes/home/DailyLoginPopup.tscn"))
	home_view.quests_pressed.connect(_open_quests.bind("TODAY"))
	home_view.afk_pressed.connect(_open_popup.bind("afk", "res://scenes/home/AFKChestPopup.tscn"))
	home_view.tab_pressed.connect(switch_tab)
	home_view.skills_pressed.connect(_open_skill_tree)
	home_view.stage_step.connect(_shift_stage)
	home_view.road.picked.connect(_choose_stage)
	home_view.play_pressed.connect(_on_play_pressed)
	home_view.cursed_pressed.connect(_open_cursed_picker)
	home_view.next_goal.picked.connect(_on_goal); home_view.trial.changed.connect(_refresh_all)

	modes_view.abyss_pressed.connect(_launch_abyss)
	for v: Control in [modes_view, archive_view]: v.connect("back_pressed", switch_tab.bind("HOME"))
	archive_view.section_pressed.connect(_open_archive)


func _mount_optional_tabs() -> void:
	_mount_child_scene("res://scenes/home/ShopLootboxTab.tscn", shop_tab_host)
	_mount_child_scene("res://scenes/home/HeroGearTab.tscn", hero_tab_host)


func _mount_child_scene(scene_path: String, host: Control) -> void:
	if host.get_child_count() > 0 or not ResourceLoader.exists(scene_path):
		return
	var packed: PackedScene = load(scene_path)
	if packed != null:
		var tab: Control = packed.instantiate() as Control
		host.add_child(tab)
		tab.connect("back_pressed", switch_tab.bind("HOME"))


func switch_tab(tab_name: String) -> void:
	_active_tab = tab_name; UiTap.turn()
	top_bar.settings_btn.visible = tab_name == "HOME"
	home_view.visible = tab_name == "HOME"
	shop_tab_host.visible = tab_name == "SHOP"
	hero_tab_host.visible = tab_name == "HERO"
	modes_view.visible = tab_name == "MODES"
	if tab_name == "MODES": modes_view.refresh()   # the Abyss record and lock
	archive_view.visible = tab_name == "ARCHIVE"
	_mount_optional_tabs()
	_refresh_all()
	for v: Control in [home_view, shop_tab_host, hero_tab_host, modes_view, archive_view]:
		if v.visible:
			UiMotion.fade_in(v, 0.18)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and _active_tab != "HOME" and popup_host.get_children().all(func(p: Node) -> bool: return not (p as Control).visible):
		if _active_tab == "HERO" and (hero_tab_host.get_child(0) as HeroGearTab).go_back(): return
		if _active_tab == "SHOP" and (shop_tab_host.get_child(0) as ShopLootboxTab).step_back(): return
		switch_tab("HOME")


func _open_popup(key: String, scene_path: String) -> void:
	if not _popups.has(key):
		var inst: Control = (load(scene_path) as PackedScene).instantiate() as Control
		popup_host.add_child(inst)
		_popups[key] = inst
		inst.visibility_changed.connect(func() -> void: if not inst.visible: _refresh_badges())   # something was claimed there
	var pop: Control = _popups[key]
	pop.visible = true; UiTap.view(pop)
	HomeModals.animate_popup(pop)
	if pop.has_method("refresh"): pop.call("refresh")


func _open_quests(page: String) -> void:
	_open_popup("quests", "res://scenes/home/QuestsPopup.tscn")
	(_popups["quests"] as Control).call("open_page", page)


func _refresh_all() -> void:
	_refresh_currencies()
	_refresh_hero_and_stage()
	_refresh_badges()


func _refresh_currencies() -> void:
	var c: Dictionary = _root_node("SaveManager").call("get_currencies")
	top_bar.set_currencies(c)


func _refresh_hero_and_stage() -> void:
	_root_node("SaveManager").call("expire_hero_trial")   # his hour may have ended in a fight
	var sm_data: Dictionary = _root_node("SaveManager").get("data")
	var dm: Node = _root_node("DataManager")
	var roster: Dictionary = sm_data.get("roster", {})
	var hero_id: String = str(roster.get("selectedHeroId", SaveMigration.DEFAULT_HERO))
	var hero: Dictionary = dm.call("get_hero", hero_id)
	var stm: Node = _root_node("SkillTreeManager")
	home_view.set_hero(Loc.up(str(hero.get("name", "Hero"))), str(hero.get("archetype", "")), (stm.call("get_loadout", hero_id) as Array).size(), int(stm.call("get_max_loadout", hero_id)))
	home_view.lock_skills(not HeroWaits.has_skills(hero_id)); home_view.art.show_hero(hero_id)
	if home_view.hero_preview.unit_id != hero_id: home_view.hero_preview.setup_unit(hero_id, true, false)   # a tab change keeps the hero that stands there

	var prog: Dictionary = sm_data.get("progression", {})
	var ch: int = int(prog.get("selectedChapter", 1))
	var st: int = int(prog.get("selectedStage", 1))
	var stage_info: Dictionary = dm.call("get_stage", ch, st)
	home_view.road.show_stage(ch, st, prog, dm.call("get_all_stages") as Array)
	home_view.set_stage("%d-%d  %s" % [ch, st, Loc.t(str(stage_info.get("name", "")))], bool(stage_info.get("isBoss", false)), str(stage_info.get("mutator", "NONE")),
		CursedRun.mark(ch, st), CursedRun.available(ch, st))
	var at: Dictionary = _stage_pos()   # the arrows lock at the first and at the last open stage
	(home_view.find_child("PrevStageBtn", true, false) as Button).disabled = int(at["idx"]) <= 0
	(home_view.find_child("NextStageBtn", true, false) as Button).disabled = int(at["idx"]) >= (at["list"] as Array).size() - 1


func _refresh_badges() -> void:
	var rs: Node = _root_node("RetentionSystem")
	var dl: Dictionary = rs.call("get_daily_login_status")
	home_view.quests_btn.dot.visible = DailyTasks.has_waiting()
	home_view.set_afk(int((rs.call("preview_afk_rewards") as Dictionary).get("gold", 0)))
	home_view.set_left(DayModes.all_left())
	home_view.next_goal.refresh(); home_view.trial.refresh()
	home_view.set_calls(bool(dl.get("canClaim", false)) or bool(dl.get("milestoneReady", false)), bool(rs.call("afk_calls")))
	(home_view.tabs["MODES"] as HomeTile).set_lock(DayModes.first_lock())
	home_view.set_dot("ARCHIVE", ArchiveBook.has_waiting())
	var hero: String = str((_root_node("SaveManager").get("data").get("roster", {}) as Dictionary).get("selectedHeroId", ""))
	home_view.set_dot("HERO", HeroWaits.any(hero))
	home_view.set_dot("SKILLS", HeroWaits.skill(hero))


func _on_goal(goal: Dictionary) -> void:
	match str(goal.get("kind", "")):
		"QUEST":
			var was: Dictionary = Harvest.purse()
			if not NextGoalBar.take(goal["quest"] as Dictionary): return
			Harvest.play(self, Harvest.rect_of(home_view.next_goal), was, HomeTopBar.purse(self))
			_refresh_badges()
		"LEVEL": switch_tab("HERO")
		"STAGE":
			_shift_stage(99)   # the last open stage is the way there: it stands over PLAY
			UiMotion.pulse(home_view.find_child("PlayBtn", true, false) as Control)


## A "+" on the top bar: the watch-an-ad dialog of that currency (one dialog, kept for the next time).
func _open_boost(currency: String) -> void:
	if currency == "torches": TorchBoard.open_on(popup_host); return
	if not _popups.has("boost"):
		_popups["boost"] = AdBoostPopup.new()
		popup_host.add_child(_popups["boost"] as Control)
	(_popups["boost"] as AdBoostPopup).open_for(currency)


func _open_skill_tree() -> void:
	var hero_id: String = str(_root_node("SaveManager").get("data").get("roster", {}).get("selectedHeroId", SaveMigration.DEFAULT_HERO))
	if not HeroWaits.has_skills(hero_id): return   # only on trial: nothing is spent on him
	var popup := SkillTreePopup.new()
	popup.closed.connect(_refresh_all)   # SKILLS counts the filled slots, and its dot goes out with the last skill that could be opened
	popup_host.add_child(popup)
	popup.open_for(hero_id)


func _stage_pos() -> Dictionary:
	return StageRoad.places(_root_node("SaveManager").get("data").get("progression", {}) as Dictionary, _root_node("DataManager").call("get_all_stages") as Array)


func _shift_stage(delta: int) -> void:
	var at: Dictionary = _stage_pos()
	var unlocked: Array = at["list"] as Array
	if unlocked.is_empty(): return
	var pick: Dictionary = unlocked[clampi(int(at["idx"]) + delta, 0, unlocked.size() - 1)] as Dictionary
	_choose_stage(int(pick["ch"]), int(pick["st"]))


func _choose_stage(ch: int, st: int) -> void:
	var sm: Node = _root_node("SaveManager")
	var prog: Dictionary = sm.get("data")["progression"]
	prog["selectedChapter"] = ch; prog["selectedStage"] = st
	sm.call("save_game")
	_refresh_hero_and_stage()


func _on_play_pressed() -> void:
	if TutorialFlow.opens_gate(): return
	var prog: Dictionary = _root_node("SaveManager").get("data").get("progression", {})
	var ch: int = int(prog.get("selectedChapter", 1)); var st: int = int(prog.get("selectedStage", 1))
	if not TorchBoard.enter(popup_host, ch, st): return
	_root_node("ExpeditionManager").call("start_stage_expedition", ch, st)
	_root_node("UiRouter").call("go", BATTLE_SCENE_PATH)


## Cursed Expedition: the Curse sheet for the selected (cleared) stage; START plays it under the picked Curses.
func _open_cursed_picker() -> void:
	var prog: Dictionary = _root_node("SaveManager").get("data").get("progression", {})
	var ch: int = int(prog.get("selectedChapter", 1)); var st: int = int(prog.get("selectedStage", 1))
	if not CursedRun.available(ch, st): return
	var pick := CursedPicker.new()
	popup_host.add_child(pick)
	pick.open_for(ch, st)
	pick.started.connect(func(ids: Array) -> void:
		CursedRun.remember(ids); _root_node("SaveManager").call("save_game")
		if not TorchBoard.enter(popup_host, ch, st): return
		_root_node("ExpeditionManager").call("start_stage_expedition", ch, st, ids)
		_root_node("UiRouter").call("go", BATTLE_SCENE_PATH))


func _launch_abyss() -> void:
	if not ModeCatalog.is_open("ABYSS"): return
	var em: Node = _root_node("ExpeditionManager")
	if em != null: em.call("start_abyss")
	_root_node("UiRouter").call("go", BATTLE_SCENE_PATH)


func _open_archive(section: String) -> void:
	var screen: GearSheet = {"FEATS": ArchiveFeats, "RECORDS": ArchiveRecords, "LEXICON": ArchiveLexicon, "CHRONICLE": ArchiveChronicle, "RELICS": ArchiveRelics}.get(section, ArchiveShelf).new()
	popup_host.add_child(screen)
	screen.closed.connect(func() -> void:
		archive_view.refresh()
		_refresh_badges())
	screen.call("open_for", section)


func _on_offline_toggled(toggled: bool) -> void:
	var mon: Node = _root_node("MonetizationManager")
	if mon != null:
		mon.set("simulate_offline", toggled)


func _root_node(node_name: String) -> Node:
	return get_tree().root.get_node_or_null(node_name)
