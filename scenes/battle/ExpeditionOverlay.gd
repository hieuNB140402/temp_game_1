class_name ExpeditionOverlay
extends Control
## Roguelite 5-7 Node Expedition & Endless Abyss UI coordinator (Blessings, Events, Blood Contracts, Ads; the Abyss's own screens: AbyssOverlay).
## A won node is one quick step: the loot flies into the bag on the strip (LootFly), the Blessing cards slide up (RewardSheet), a tap
## goes on to the next node, where the hero arrives with everything it carried (RunCarry). The run summary is the EndScreen.

const Builder = preload("res://scenes/battle/ExpeditionModalBuilder.gd")
const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")
const TITLE_W: float = 690.0   # the room a modal title has inside its plaque (the card is 880 wide)

var _hud: CanvasLayer
var _fsm: BattleFSM
var _hero_id: String = SaveMigration.DEFAULT_HERO
var _strip_panel: PanelContainer
var _strip_lbl: Label
var _floor_lbl: Label
var _chip: Control
var _rail: RunRail   # a stage run: the road and how far along it the hero is
var _bag: Dictionary = {}
var _sheet: RewardSheet
var _tally: BattleTally   # counts what the ARCHIVE's achievements and records need (not in practice)
var _entered: bool = false   # a node was fought this run: the next enemy walks in
var _board: EventBoard   # the events of a run: the merchant, the altar, the cursed chest, the Abyss's milestone

var _rules_btn := RulesButton.new()   # the scroll beside the Perfect bar's "?": the rules of this run, to read again at any time
var _blessing_choices: Array[Dictionary] = []
var _blessing_min_rarity: String = "COMMON"
var _reroll_used_this_popup: bool = false   # one pick a fight; the reroll ad once a popup
var _pending_ad: String = ""
var _next: int = 0   # counts what waits for the fallen enemy (once_fallen): only the last of them comes
var _fall_secs: float = 0.0   # how long the hero takes to fall, for the EndScreen

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var shell: Dictionary = Builder.build_shell(self)
	_strip_panel = shell["stripPanel"]; _strip_lbl = shell["stripLbl"]; _floor_lbl = shell["floorLbl"]; _bag = shell["bag"]; _rail = shell["rail"]; _chip = shell["chip"]
	_rules_btn.pressed.connect(func() -> void: _rules_btn.open(_hud as BattleHUD, _em()))
	_strip_panel.z_index = 10   # the bag stays bright above the sheet's dim
	_board = EventBoard.new(); _board.name = "EventBoard"; add_child(_board)
	_sheet = RewardSheet.new(); _sheet.name = "RewardSheet"; add_child(_sheet)
	_sheet.picked.connect(_on_pick_blessing); _sheet.ad_requested.connect(_request_ad)
	var bus: Node = get_tree().root.get_node_or_null("EventBus")
	if bus != null:
		bus.connect("ad_reward_granted", _on_ad_reward_granted)
		bus.connect("ad_failed_or_closed", _on_ad_failed_or_closed)
		bus.connect("expedition_node_changed", func(_i: int, _t: int, _tp: String) -> void: refresh_strip(); BattleBackdrop.dress(_hud.get_parent(), _em()))
		bus.connect("defense_resolved", _on_defense_resolved)   # a method: it goes with the scene

func _on_defense_resolved(result: String, _damage: int) -> void: TreasureOverlay.on_defense(self, result); BossRushOverlay.on_defense(self, result); SurvivalOverlay.on_defense(self, result)

func setup(hud: CanvasLayer, fsm: BattleFSM) -> void:
	(hud as BattleHUD).floating_layer.add_child(_rules_btn)   # CombatMechHud places it with the Perfect bar
	_hud = hud; _fsm = fsm; _sheet.field = hud.get_node_or_null("BottomPanel") as Control; _board.field = _sheet.field

func begin_or_resume_expedition(hero_id: String) -> void:
	_hero_id = hero_id; _entered = false; HeroLevels.begin_run(); refresh_strip()
	if str(_em().get("mode")) == "PRACTICE": _launch_battle_node(_em().call("get_current_node")); PracticeCoach.attach(_hud as BattleHUD); return
	if str(_em().get("mode")) == "TUTORIAL": _hero_id = str(TutorialCoach.cfg()["hero"]); get_tree().root.get_node("AudioManager").set("fighter", _hero_id); _launch_battle_node(_em().call("get_current_node")); TutorialCoach.attach(_hud as BattleHUD); return
	if _tally == null: _tally = BattleTally.attach(_hud as BattleHUD)
	if not TreasureOverlay.begin(self): _enter_current_node()   # a Treasure map opens on the map
	CursedOverlay.announce(self); TrialOverlay.announce(self); BountyOverlay.announce(self); BossRushOverlay.announce(self); SurvivalOverlay.announce(self)

func refresh_strip() -> void:
	var em: Node = _em()
	if em == null or not bool(em.get("active_run")) or str(em.get("mode")) in ["PRACTICE", "TUTORIAL"]: _strip_panel.visible = false; _rules_btn.visible = false; return
	_strip_panel.visible = true; _rules_btn.show_run(em); RulesGuide.attach(_hud as BattleHUD, _rules_btn)
	_strip_lbl.text = Builder.format_strip_text(em)
	var fl: String = Builder.format_floor(em)
	_strip_lbl.add_theme_font_size_override("font_size", 26 if not fl.is_empty() else 28)
	if not fl.is_empty() and fl != _floor_lbl.text and _floor_lbl.visible: AbyssOverlay.punch(_floor_lbl)   # a new floor: the number kicks
	var road: Dictionary = ModeRoad.of(em)
	_rail.visible = not (road["kinds"] as Array).is_empty(); _chip.visible = not str(road["chip"]).is_empty()
	_floor_lbl.visible = not fl.is_empty() and (not _rail.visible or str(road["chip"]) == "floor"); _floor_lbl.text = fl
	_strip_lbl.visible = not _rail.visible or str(road["chip"]) == "line"
	if _rail.visible: _rail.show_run(em)
	Builder.refresh_bag(_bag, em); HudLayout.fit_run_chip(_strip_panel)

func _enter_current_node() -> void:
	var em: Node = _em()
	if em == null or not bool(em.get("active_run")): return
	_rail.fresh(); refresh_strip()
	var node: Dictionary = em.call("get_current_node")
	var ntype: String = str(node.get("type", "BATTLE"))
	if ntype == "EVENT": _show_event_modal(false)
	elif ntype == "REST": _show_event_modal(true)
	else:
		var role: String = str(node.get("role", "NORMAL"))
		var nidx: int = int(em.get("node_index"))
		if str(em.get("mode")) == "STAGE" and role in ["ELITE", "BOSS"] and int(em.get("contract_prompted_for_node")) != nidx:
			em.set("contract_prompted_for_node", nidx); _show_contract_modal(role)
		else: _launch_battle_node(node)

## `then` once the last enemy's death has played to its end, at once when there is nothing left to see: his place is his until he is gone.
func once_fallen(then: Callable) -> void:
	_next += 1
	var mine: int = _next
	var left: float = HeroStateFx.dying_secs(_hud.get("enemy_actor") as UnitActor) if _hud != null else 0.0
	if left <= 0.0: then.call(); return
	VfxKit.later(self, left, func() -> void: if mine == _next: then.call(), false)   # the fight's clock: it stands still with his clip

func _launch_battle_node(node: Dictionary) -> void:
	_board.dismiss(); _sheet.dismiss()
	once_fallen(_begin_node.bind(node))

func _begin_node(node: Dictionary) -> void:
	ArchiveBook.note_met(str(node.get("enemyId", "")))
	var em: Node = _em()
	_fsm.start_expedition_node(_hero_id, em.get("stage_data"), node, em.call("run_effects"), em.call("carry_for_next_node"), bool(em.get("second_wind_used")))
	if _hud != null and _hud.has_method("sync_combat_actors"): _hud.call("sync_combat_actors")
	refresh_strip()
	if _entered: _enemy_walks_in()
	_entered = true

## The next enemy comes in from the right instead of popping up where the last one fell. One with an entrance of his own is left to it: he stays unseen until it begins.
func _enemy_walks_in() -> void:
	var ea: Node2D = _hud.get("enemy_actor") as Node2D if _hud != null else null
	if ea == null: return
	if UnitEntrance.of(ea as UnitActor) != null: ea.modulate.a = 1.0; return
	var vr: CanvasItem = ea.get("visual_root") as CanvasItem
	if vr != null: vr.modulate.a = 1.0   # the fallen enemy's fade is not the new one's
	var home: Vector2 = ea.position
	ea.position = home + Vector2(420.0, 0.0); ea.modulate.a = 0.0
	var tw: Tween = ea.create_tween().set_parallel()
	tw.tween_property(ea, "position", home, 0.42).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
	tw.tween_property(ea, "modulate:a", 1.0, 0.2)

func handle_battle_victory() -> bool:
	var em: Node = _em()
	if em == null or not bool(em.get("active_run")): return false
	if str(em.get("mode")) == "TUTORIAL": return true   # TutorialCoach goes on from here
	if _tally != null: _tally.finish(true, str((em.call("get_current_node") as Dictionary).get("role", "NORMAL")))
	FxWarm.ahead(em)
	HeroLevels.win(em, _hero_id)   # experience for the hero, in every mode; shown when the run ends (ExpCard)
	if str(em.get("mode")) == "BOUNTY": return BountyOverlay.on_victory(self)   # the kill may still break a condition
	var before: Dictionary = em.call("bag_totals"); var ember0: int = int((em.get("bonus_loot") as Dictionary).get("hellEmber", 0))
	var relic0: int = ((em.get("bonus_loot") as Dictionary).get("relics", []) as Array).size()
	var rec: Dictionary = em.call("record_battle_clear", _fsm.player_hp, _fsm.player_ap, RunCarry.capture(_fsm), _fsm.mech.execution_kills)
	var role: String = str((em.call("get_current_node") as Dictionary).get("role", "NORMAL"))
	var epic: bool = bool(rec.get("guaranteedEpic", false))
	refresh_strip()
	if _rail.visible: _rail.finish()
	if str(em.get("mode")) == "ABYSS": AbyssOverlay.on_floor_won(self, before); return true
	if str(em.get("mode")) == "TRIAL": TrialOverlay.on_won(self, before); return true
	if str(em.get("mode")) == "TREASURE": TreasureOverlay.on_won(self, before); return true
	if str(em.get("mode")) == "BOSSRUSH": BossRushOverlay.on_won(self, before); return true
	if str(em.get("mode")) == "SURVIVAL": SurvivalOverlay.on_won(self, before); return true
	if str(em.get("mode")) == "STAGE" and bool(em.call("is_final_node")): return false   # the EndScreen is the run summary
	var ember: int = int((em.get("bonus_loot") as Dictionary).get("hellEmber", 0)) - ember0
	if _hud != null: ThemeHelper.set_banner(_hud.get("state_banner_bg"), _hud.get("state_banner"), "NODE CLEARED", Color(1.0, 0.88, 0.5), Color(0.78, 0.58, 0.24), true)
	_fly_loot(before, em.call("bag_totals"), ember, ((em.get("bonus_loot") as Dictionary).get("relics", []) as Array).slice(relic0))
	get_tree().create_timer(0.35).timeout.connect(func() -> void: _open_blessing_picker(role, epic))   # the cards come up while the loot is still flying
	return true

func _fly_loot(before: Dictionary, after: Dictionary, ember: int, relics: Array = []) -> void:
	var items: Array[Dictionary] = []
	for rid: Variant in relics: items.append({"icon": str(RelicVault.def(str(rid)).get("icon", "star")), "label": Loc.up(str(RelicVault.def(str(rid)).get("name", ""))), "amount": 1})   # a Relic won here
	for it: Array in [["gold", "coin", "GOLD"], ["upgradeStones", "stone", "STONES"], ["gems", "gem", "GEMS"]]:
		items.append({"icon": it[1], "label": Loc.t(str(it[2])), "amount": int(after.get(it[0], 0)) - int(before.get(it[0], 0))})
	items.append({"icon": "", "label": Loc.t("HELL EMBER"), "amount": ember})
	for k: String in ["gold", "upgradeStones", "gems"]: (_bag[k] as Label).text = UiKit.fmt_short(int(before.get(k, 0)))
	var ea: Node2D = _hud.get("enemy_actor") as Node2D if _hud != null else null
	var inv: Transform2D = get_global_transform_with_canvas().affine_inverse()
	var from: Vector2 = inv * (ea.get_global_transform_with_canvas().origin + Vector2(0, -140)) if ea != null else size * 0.5
	var bag_icon: Control = _bag["bagIcon"] as Control
	var to: Vector2 = inv * (bag_icon.get_global_transform_with_canvas() * (bag_icon.size * 0.5))
	var landed: Array[int] = [0]
	var total: int = 0
	for it: Dictionary in items: total += 0 if str(it["icon"]).is_empty() or int(it["amount"]) <= 0 else clampi(ceili(float(it["amount"]) / 10.0), 2, LootFly.PER_ITEM_MAX)
	LootFly.play(self, from, to, items, func() -> void:
		landed[0] += 1; LootFly.jolt(bag_icon)
		var f: float = float(landed[0]) / float(maxi(1, total))
		for k: String in ["gold", "upgradeStones", "gems"]: (_bag[k] as Label).text = UiKit.fmt_short(roundi(lerpf(float(before.get(k, 0)), float(after.get(k, 0)), f))),
		func() -> void: refresh_strip())

func handle_battle_defeat() -> bool:
	var em: Node = _em()
	if _tally != null: _tally.finish(false, "")
	if em == null or not bool(em.get("active_run")) or not str(em.get("mode")) in ["ABYSS", "TRIAL", "TREASURE", "BOUNTY", "BOSSRUSH", "SURVIVAL"]: return false
	_fall_secs = HeroStateFx.death_secs(_hud.get("hero_actor") as UnitActor)
	if str(em.get("mode")) == "TREASURE": TreasureOverlay.on_fall(self)
	elif str(em.get("mode")) == "BOSSRUSH": BossRushOverlay.on_fall(self)
	elif str(em.get("mode")) == "SURVIVAL": SurvivalOverlay.on_fall(self)
	elif str(em.get("mode")) == "BOUNTY": BountyOverlay.on_fall(self)
	elif str(em.get("mode")) == "TRIAL": TrialOverlay.on_fall(self)
	else: AbyssOverlay.on_fall(self)
	return true

## The run is over, or a node that ends one: `spec` goes to the EndScreen; after a death worth seeing it waits for the hero's fall.
func end_run(spec: Dictionary) -> void:
	_board.dismiss(); _sheet.dismiss()
	(_hud as BattleHUD).end_screen.open(spec, _fall_secs); _fall_secs = 0.0

func _open_blessing_picker(role: String, force_epic: bool, min_rarity: String = "") -> void:
	_blessing_min_rarity = min_rarity if not min_rarity.is_empty() else ("EPIC" if force_epic else ("RARE" if role == "ELITE" else "COMMON"))
	_reroll_used_this_popup = false
	_blessing_choices = _em().call("roll_blessing_choices", 3, _blessing_min_rarity)
	_render_blessing_modal()

func _render_blessing_modal(fresh: bool = true) -> void:
	_board.dismiss()
	_sheet.open("CHOOSE A BLESSING", _blessing_choices, not _reroll_used_this_popup, _is_online(), fresh)

func _on_pick_blessing(blessing_id: String) -> void:
	if blessing_id.begins_with("cu_"): AbyssOverlay.on_curse_picked(self, blessing_id); return   # a Curse card at an Abyss milestone
	if blessing_id.begins_with("br_"): BossRushOverlay.on_pick(self, blessing_id); return   # Boss Rush: rest or spoils
	if blessing_id.begins_with("sv_"): SurvivalOverlay.on_pick(self, blessing_id); return   # Survival Arena: rest or spoils
	var em: Node = _em()
	em.call("add_blessing", blessing_id)   # a Max HP Blessing gives the bar more room, not HP: the carried HP stays as it is
	refresh_strip(); LootFly.jolt(_bag["starIcon"] as Control)
	for f: Variant in em.get("last_faded") as Array: BossRushOverlay._float(self, Loc.t("%s FADES") % Loc.up(str((f as Dictionary).get("name", ""))), Color(0.7, 0.66, 0.8))   # past the Abyss / Arena cap
	_step_to_next_node()

## The Ashen Crossroads or the pre-boss sanctuary: cards in the panel (PickBook.roads); the numbers are data/expedition.json `crossroads`.
func _show_event_modal(is_rest_only: bool) -> void:
	var st: Dictionary = _current_hero_stats()
	var max_hp: int = int(st["maxHp"]); var max_ap: int = int(st["maxAp"]); var em: Node = _em()
	var cur_ap: int = int(st["startAp"]) if int(em.get("persistent_ap")) < 0 else int(em.get("persistent_ap"))
	var gold: int = int(get_tree().root.get_node("SaveManager").call("get_currency", "gold"))
	var act: Dictionary = {
		"campfire": func() -> void: em.call("apply_campfire", max_hp, max_ap, false); _step_to_next_node(),
		"bonfire": func() -> void: _request_ad("campfire_overcharge"),
		"altar": func() -> void: em.call("apply_cursed_altar", max_hp); _step_to_next_node(),
		"merchant": func() -> void: if bool((em.call("apply_merchant", max_ap) as Dictionary).get("bought", false)): _step_to_next_node(),
		"whetstone": func() -> void:
			var r: Array[Dictionary] = em.call("roll_blessing_choices", 1, "RARE")
			if not r.is_empty(): em.call("add_blessing", str(r[0]["id"]))
			_step_to_next_node()}
	_sheet.deal("PRE-BOSS SANCTUARY" if is_rest_only else "ASHEN CROSSROADS", PickBook.roads(get_tree().root.get_node("DataManager").call("get_expedition_crossroads"), is_rest_only, _is_online(), gold, act),
		RewardSheet.purse(cur_ap, max_ap, gold), true)

func _show_contract_modal(role: String, fresh: bool = true) -> void:
	var fight: Callable = func() -> void: _launch_battle_node(_em().call("get_current_node"))
	var sign_it: Callable = func(cid: String) -> void:
		_em().call("set_active_contract", cid)
		var line: Dictionary = {}
		if cid.is_empty(): line = ContractTaunt.refused()
		else: ContractTaunt.signed()
		if line.is_empty(): fight.call()
		else: ContractTaunt.show_line(_hud, str(line["text"]), fight, _show_contract_modal.bind(role, false))
	_sheet.deal("BLOOD CONTRACT", PickBook.contracts(StagePay.contracts(get_tree().root.get_node("DataManager").call("get_expedition_contracts") as Array, bool(_em().call("pays_first"))), sign_it), [] as Array[Control], fresh)

func _step_to_next_node() -> void:
	if _pending_ad.begins_with("blessing_"): _pending_ad = ""   # a late reroll reward must not reopen the cards on the next node
	var from: int = _rail.at
	_board.dismiss(); _sheet.dismiss(); _rail.held = _rail.visible; _em().call("advance_to_next_node")
	if _rail.held: var road: Dictionary = ModeRoad.of(_em()); NodeStep.play(self, _rail, from, int(road["at"]), str(road["word"]))
	_enter_current_node()
	if str(_em().get("mode")) == "ABYSS": AbyssOverlay.announce(self)
	BossRushOverlay.announce(self); SurvivalOverlay.announce(self)

func _request_ad(placement: String) -> void:
	_pending_ad = placement
	if _sheet.is_open(): _sheet.hold(true)   # no pick while the ad plays (the mock ad on PC leaves the cards tappable)
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	if mon != null: mon.call("show_rewarded_ad", placement)
	else: _on_ad_reward_granted(placement)

func _on_ad_reward_granted(placement_id: String) -> void:
	if placement_id != _pending_ad: return
	_pending_ad = ""
	if placement_id == "blessing_reroll": _reroll_used_this_popup = true; _blessing_choices = _em().call("roll_blessing_choices", 3, _blessing_min_rarity); _render_blessing_modal(false)
	elif placement_id == "campfire_overcharge":
		var st: Dictionary = _current_hero_stats()
		_em().call("apply_campfire", int(st["maxHp"]), int(st["maxAp"]), true); _step_to_next_node()
	elif placement_id == "abyss_insurance": AbyssOverlay.finish(self, true, true)
	elif placement_id == "trial_retry": TrialRun.add_ad_retry(); TrialOverlay.on_fall(self)

func _on_ad_failed_or_closed(placement_id: String) -> void:
	if placement_id == _pending_ad: _pending_ad = ""; _sheet.hold(false)

func _current_hero_stats() -> Dictionary:
	var loaded: Dictionary = CombatFormula.load_hero_combat_stats(get_tree().root.get_node("DataManager"), get_tree().root.get_node("InventoryManager"), _hero_id)
	return CombatFormula.apply_blessing_modifiers(loaded["stats"], _em().call("compute_blessing_modifiers"))

## An event's board, in the panel; the last fight's bars of the foe go away under it.
func open_board(spec: Dictionary) -> void:
	if not _board.is_open(): AbyssOverlay.clear_toasts(self)
	_sheet.dismiss()
	_board.open(spec, _hud.get("enemy_actor") as Node2D if _hud != null else null, _hud.get("enemy_card") as CanvasItem if _hud != null else null)

func _is_online() -> bool:
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	return true if mon == null else bool(mon.call("is_online"))

func _em() -> Node:
	return get_tree().root.get_node_or_null("ExpeditionManager")
