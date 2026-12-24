class_name ModesTab
extends Control
## Modes screen: BACK level with the title, then a tile of one size for each mode, two in a row (its name and progress; its rules are behind "more"). A mode not open yet shows its lock and
## what opens it (ModeCatalog). The Trial Tower's card opens its sheet (TrialSheet) here; a floor picked there starts the battle.
## Treasure Hunt's card goes on with a map in progress, opens the tier picker (TreasureSheet), or offers one more map for an ad.
## Bounty Hunt's card opens today's board (BountySheet); a bounty picked there starts its duel. Boss Rush's card opens its board of
## variants (BossRushSheet); CHALLENGE there starts a run. Survival Arena's card starts a run at once (free, unlimited).

signal abyss_pressed
signal back_pressed

var abyss_card: InfoCard
var abyss_best: Label
var trial_card: InfoCard
var trial_info: Label   # "FLOOR 4/10  •  5 TRIES", "NEW TOWER IN 3D 4H"
var treasure_card: InfoCard
var treasure_info: Label   # "1 MAP LEFT TODAY" / "MAP IN PROGRESS  •  ROW 4/8"
var bounty_card: InfoCard
var bounty_info: Label   # "1/3 CLAIMED TODAY", "NEW BOUNTIES IN 5H 12M"
var rush_card: InfoCard
var rush_info: Label   # "1/4 CLAIMED THIS WEEK", "NEW WEEK IN 3D 4H"
var surv_card: InfoCard
var _list: GridContainer
var surv_info: Label   # "BEST: WAVE 12  •  2/4 MILESTONES THIS WEEK", "NEW WEEK IN 3D 4H"


func _ready() -> void:
	var page := VBoxContainer.new()
	page.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	page.offset_left = 28.0; page.offset_right = -28.0; page.offset_top = 24.0; page.offset_bottom = -8.0
	page.add_theme_constant_override("separation", 26)
	add_child(page)
	page.add_child(TabHeader.with_back("TRIAL MODES", back_pressed.emit))
	var scroll := ScrollContainer.new()   # the title stays; a short screen scrolls the cards
	scroll.name = "ModesScroll"
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	page.add_child(scroll)
	_list = GridContainer.new()
	_list.columns = 2
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("h_separation", 16)
	_list.add_theme_constant_override("v_separation", 16)
	scroll.add_child(_list)
	treasure_card = _card("TREASURE", InfoCard.new().setup("TREASURE", "chest", "TREASURE HUNT", "Pick your path across a vault map: battles, traps, chests, a merchant, an altar and a keeper guarding the richest chest. One map a day, one more for an ad.", "HUNT", TreasureOverlay.AMBER), _on_treasure)
	treasure_info = treasure_card.info
	abyss_card = _card("ABYSS", InfoCard.new().setup("ABYSS", "chest_gold", "ENDLESS ABYSS", "Descend floor after floor against ever harsher rules. Every 5 floors your loot is banked: take a Blessing, rest, take a Curse for more loot, or retreat with everything.", "DESCEND", UiTokens.GOLD_LIGHT), func() -> void: abyss_pressed.emit())
	abyss_best = abyss_card.info
	trial_card = _card("TRIAL", InfoCard.new().setup("TRIAL", "hourglass", "TRIAL TOWER", "Ten floors, a harsh rule on each, a new tower every Monday. A try is lost only when you fall; the first clear of each floor pays.", "CLIMB", TrialOverlay.STEEL), open_trial)
	trial_info = trial_card.info
	bounty_card = _card("BOUNTY", InfoCard.new().setup("BOUNTY", "skull", "BOUNTY HUNT", "Three wanted targets a day, each with a trait and a condition to meet. Break it and the hunt fails: try again as often as you like. Each pays once a day; all three add a Special Key.", "TRACK", BountyOverlay.RED.lightened(0.25)), open_bounty)
	bounty_info = bounty_card.info
	rush_card = _card("BOSS_RUSH", InfoCard.new().setup("BOSS_RUSH", "helmet", "BOSS RUSH", "The bosses back to back, your HP carried between them; after each, a Blessing, a rest or the spoils. Four variants, each pays once a week; the fewest hits is your record.", "CHALLENGE", BossRushOverlay.EMBER), open_bossrush)
	rush_info = rush_card.info
	surv_card = _card("SURVIVAL", InfoCard.new().setup("SURVIVAL", "shield", "SURVIVAL ARENA", "Wave after wave, one foe that grows stronger and gains affixes: it heals, guards, rages, hexes or quickens. Your HP carries on. Waves 5, 10, 15 and 20 pay each week.", "ENTER", SurvivalOverlay.SAND), open_survival)
	surv_info = surv_card.info
	var bus: Node = get_tree().root.get_node_or_null("EventBus")
	if bus != null: bus.connect("ad_reward_granted", _on_ad)
	refresh()


func _card(mode: String, card: InfoCard, start: Callable) -> InfoCard:
	card.button.pressed.connect(start)
	card.more_pressed.connect(func() -> void: _open_info(mode, card))
	_list.add_child(card)
	return card


## The rules of a mode, and what opens it while it is shut.
func _open_info(mode: String, card: InfoCard) -> void:
	var host: Node = get_tree().current_scene.get("popup_host") as Node if get_tree().current_scene != null else null
	var dialog := ModeInfoDialog.new()
	(host if host != null else self).add_child(dialog)
	dialog.open_for(card.icon, card.title_label.text, card.desc, "" if ModeCatalog.is_open(mode) else ModeCatalog.lock_label(mode))


## The cards' record lines and locks (called when the tab is shown).
func refresh() -> void:
	if abyss_card == null: return
	var best: int = AbyssRun.best_floor()
	_lock(abyss_card, "ABYSS", "DESCEND")
	abyss_card.set_info(Loc.t("BEST: FLOOR %d") % best if best > 0 else "", best > 0)
	var t_open: bool = _lock(trial_card, "TRIAL", "CLIMB")
	var nf: int = TrialRun.next_floor()
	trial_card.set_info(Loc.t("%s  •  %d TRIES\nNEW TOWER IN %s") % [Loc.t("CLEARED") if nf > TrialRun.floors() else Loc.t("FLOOR %d/%d") % [nf, TrialRun.floors()], maxi(0, TrialRun.tries_left()), TrialRun.reset_text()], t_open)
	var h_open: bool = _lock(treasure_card, "TREASURE", "CONTINUE" if TreasureRun.in_progress() else ("HUNT" if TreasureRun.maps_left() > 0 else ("+1 MAP [AD]" if TreasureRun.ad_available() else Loc.t("NEW MAP IN %s") % TreasureRun.new_day_text())))
	if h_open and not TreasureRun.in_progress() and TreasureRun.maps_left() == 0 and not TreasureRun.ad_available(): treasure_card.set_enabled(false)
	ButtonKit.assign(treasure_card.button, "reward" if h_open and not TreasureRun.in_progress() and TreasureRun.maps_left() == 0 and TreasureRun.ad_available() else "primary")   # +1 MAP [AD] is a watch-ad button
	var left: int = TreasureRun.maps_left()
	treasure_card.set_info((Loc.t("MAP IN PROGRESS  •  ROW %d/%d") % [TreasureRun.resume().row_of(TreasureRun.resume().pos()), TreasureRun.resume().rows().size() - 1]) if TreasureRun.in_progress() else (Loc.n("%d MAP LEFT TODAY", "%d MAPS LEFT TODAY", left) if left > 0 else Loc.t("NEW MAPS IN %s") % TreasureRun.new_day_text()), h_open)
	var b_open: bool = _lock(bounty_card, "BOUNTY", "TRACK")
	bounty_card.set_info(Loc.t("%d/%d CLAIMED TODAY\nNEW BOUNTIES IN %s") % [BountyRun.claimed_count(), BountyRun.count(), BountyRun.reset_text()] if b_open else "", b_open)
	var r_open: bool = _lock(rush_card, "BOSS_RUSH", "CHALLENGE")
	rush_card.set_info(Loc.t("%d/%d CLAIMED THIS WEEK\nNEW WEEK IN %s") % [BossRushRun.claimed_count(), BossRushRun.variants().size(), BossRushRun.reset_text()] if r_open else "", r_open)
	var s_open: bool = _lock(surv_card, "SURVIVAL", "ENTER")
	var n_ms: int = SurvivalRun.milestones().size()
	var got: int = SurvivalRun.milestones().filter(func(m: Dictionary) -> bool: return SurvivalRun.is_claimed(int(m.get("wave", 0)))).size()
	surv_card.set_info(((Loc.t("BEST: WAVE %d") % SurvivalRun.best_wave() + "  •  " if SurvivalRun.best_wave() > 0 else "") + Loc.t("%d/%d MILESTONES THIS WEEK\nNEW WEEK IN %s") % [got, n_ms, SurvivalRun.reset_text()]) if s_open else "", s_open)


## A card open or locked: its button reads `label` or what opens the mode (a lock icon). Returns whether it is open.
func _lock(card: InfoCard, mode: String, label: String) -> bool:
	var open: bool = ModeCatalog.is_open(mode)
	card.set_enabled(open)
	card.button_label.text = label if open else ModeCatalog.lock_label(mode)
	for ic: Node in card.button.find_children("*", "TextureRect", true, false):
		(ic as TextureRect).texture = UiKit.icon("sword" if open else "lock")
	card.fit_label()
	return open


## The Trial Tower's sheet; a floor picked there starts its battle.
func open_trial() -> void:
	if not ModeCatalog.is_open("TRIAL"): return
	var host: Node = get_tree().current_scene.get("popup_host") as Node if get_tree().current_scene != null else null
	var sheet := TrialSheet.new()
	(host if host != null else self).add_child(sheet)
	sheet.open()
	sheet.closed.connect(refresh)
	sheet.started.connect(func(f: int) -> void:
		if not TrialRun.can_start(f): return
		get_tree().root.get_node("ExpeditionManager").call("start_trial", f)
		get_tree().root.get_node("UiRouter").call("go", "res://scenes/battle/BattleScene.tscn"))


## Bounty Hunt's board; a bounty picked there starts its duel.
func open_bounty() -> void:
	if not ModeCatalog.is_open("BOUNTY"): return
	var host: Node = get_tree().current_scene.get("popup_host") as Node if get_tree().current_scene != null else null
	var sheet := BountySheet.new()
	(host if host != null else self).add_child(sheet)
	sheet.open()
	sheet.closed.connect(refresh)
	sheet.started.connect(func(i: int) -> void:
		if not BountyRun.can_start(i): return
		get_tree().root.get_node("ExpeditionManager").call("start_bounty", i)
		get_tree().root.get_node("UiRouter").call("go", "res://scenes/battle/BattleScene.tscn"))


## Boss Rush's board; CHALLENGE there starts a run of that variant.
func open_bossrush() -> void:
	if not ModeCatalog.is_open("BOSS_RUSH"): return
	var host: Node = get_tree().current_scene.get("popup_host") as Node if get_tree().current_scene != null else null
	var sheet := BossRushSheet.new()
	(host if host != null else self).add_child(sheet)
	sheet.open()
	sheet.closed.connect(refresh)
	sheet.started.connect(func(v: String) -> void:
		if not BossRushRun.can_start(v): return
		get_tree().root.get_node("ExpeditionManager").call("start_bossrush", v)
		get_tree().root.get_node("UiRouter").call("go", "res://scenes/battle/BattleScene.tscn"))


## Survival Arena: a run starts at wave 1.
func open_survival() -> void:
	if not SurvivalRun.can_start(): return
	get_tree().root.get_node("ExpeditionManager").call("start_survival")
	get_tree().root.get_node("UiRouter").call("go", "res://scenes/battle/BattleScene.tscn")


## Treasure Hunt: go on with the map in progress, pick a vault for a new one, or watch an ad for one more map today.
func _on_treasure() -> void:
	if not ModeCatalog.is_open("TREASURE"): return
	if TreasureRun.in_progress(): _go_treasure(0); return
	if TreasureRun.maps_left() > 0:
		var host: Node = get_tree().current_scene.get("popup_host") as Node if get_tree().current_scene != null else null
		var sheet := TreasureSheet.new()
		(host if host != null else self).add_child(sheet)
		sheet.open()
		sheet.closed.connect(refresh)
		sheet.started.connect(_go_treasure)
	elif TreasureRun.ad_available():
		var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
		if mon != null: mon.call("show_rewarded_ad", "treasure_map")
		else: _on_ad("treasure_map")


func _go_treasure(tier: int) -> void:
	if tier > 0 and not TreasureRun.can_start(tier): return
	get_tree().root.get_node("ExpeditionManager").call("start_treasure", tier)
	get_tree().root.get_node("UiRouter").call("go", "res://scenes/battle/BattleScene.tscn")


func _on_ad(placement_id: String) -> void:
	if placement_id != "treasure_map" or not is_inside_tree(): return
	TreasureRun.add_ad_map()
	refresh()
