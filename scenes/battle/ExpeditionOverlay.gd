class_name ExpeditionOverlay
extends Control
## Roguelite 5-7 Node Expedition & Endless Abyss UI coordinator (Blessings, Events, Blood Contracts, Ads; the Abyss's own screens: AbyssOverlay).
## A won node is one quick step: the loot flies into the bag on the strip (LootFly), the Blessing cards slide up (RewardSheet), a tap
## goes on to the next node, where the hero arrives with everything it carried (RunCarry). The run summary is the HUD's victory card.

const Builder = preload("res://scenes/battle/ExpeditionModalBuilder.gd")
const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")

var _hud: CanvasLayer
var _fsm: BattleFSM
var _hero_id: String = "hero_hellfire_samurai"
var _strip_panel: PanelContainer
var _strip_lbl: Label
var _floor_lbl: Label
var _bag: Dictionary = {}
var _sheet: RewardSheet
var _entered: bool = false   # a node was fought this run: the next enemy walks in
var _backdrop: ColorRect
var _title_lbl: Label
var _sub_lbl: Label
var _btn_box: VBoxContainer

var _blessing_choices: Array[Dictionary] = []
var _blessing_min_rarity: String = "COMMON"
var _blessing_role: String = "NORMAL"
var _reroll_used_this_popup: bool = false
var _picks_remaining: int = 1
var _picked_ids: Array[String] = []
var _pending_ad: String = ""

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var shell: Dictionary = Builder.build_shell(self)
	_strip_panel = shell["stripPanel"]; _strip_lbl = shell["stripLbl"]; _floor_lbl = shell["floorLbl"]; _bag = shell["bag"]; _backdrop = shell["backdrop"]
	_title_lbl = shell["title"]; _sub_lbl = shell["sub"]; _btn_box = shell["btnBox"]
	_strip_panel.z_index = 10   # the bag stays bright above the sheet's dim
	_sheet = RewardSheet.new(); _sheet.name = "RewardSheet"; add_child(_sheet)
	_sheet.picked.connect(_on_pick_blessing); _sheet.ad_requested.connect(_request_ad)
	var bus: Node = get_tree().root.get_node_or_null("EventBus")
	if bus != null:
		bus.connect("ad_reward_granted", _on_ad_reward_granted)
		bus.connect("ad_failed_or_closed", _on_ad_failed_or_closed)
		bus.connect("expedition_node_changed", func(_i: int, _t: int, _tp: String) -> void: refresh_strip())
		bus.connect("defense_resolved", _on_defense_resolved)   # a method: it goes with the scene

func _on_defense_resolved(result: String, _damage: int) -> void: TreasureOverlay.on_defense(self, result); BossRushOverlay.on_defense(self, result); SurvivalOverlay.on_defense(self, result)

func setup(hud: CanvasLayer, fsm: BattleFSM) -> void:
	_hud = hud; _fsm = fsm

func begin_or_resume_expedition(hero_id: String) -> void:
	_hero_id = hero_id; _entered = false; refresh_strip()
	if not TreasureOverlay.begin(self): _enter_current_node()   # a Treasure map opens on the map
	CursedOverlay.announce(self); TrialOverlay.announce(self); BountyOverlay.announce(self); BossRushOverlay.announce(self); SurvivalOverlay.announce(self)

func refresh_strip() -> void:
	var em: Node = _em()
	if em == null or not bool(em.get("active_run")): _strip_panel.visible = false; return
	_strip_panel.visible = true
	_strip_lbl.text = Builder.format_strip_text(em)
	var fl: String = Builder.format_floor(em)
	_strip_lbl.add_theme_font_size_override("font_size", 21 if not fl.is_empty() else 19)
	if not fl.is_empty() and fl != _floor_lbl.text and _floor_lbl.visible: AbyssOverlay.punch(_floor_lbl)   # a new floor: the number kicks
	_floor_lbl.visible = not fl.is_empty(); _floor_lbl.text = fl
	Builder.refresh_bag(_bag, em)

func _enter_current_node() -> void:
	var em: Node = _em()
	if em == null or not bool(em.get("active_run")): return
	refresh_strip()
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

func _launch_battle_node(node: Dictionary) -> void:
	_backdrop.visible = false; _sheet.dismiss()
	var em: Node = _em()
	_fsm.start_expedition_node(_hero_id, em.get("stage_data"), node, em.call("run_effects"), em.call("carry_for_next_node"), bool(em.get("second_wind_used")))
	if _hud != null and _hud.has_method("sync_combat_actors"): _hud.call("sync_combat_actors")
	refresh_strip()
	if _entered: _enemy_walks_in()
	_entered = true

## The next enemy comes in from the right instead of popping up where the last one fell.
func _enemy_walks_in() -> void:
	var ea: Node2D = _hud.get("enemy_actor") as Node2D if _hud != null else null
	if ea == null: return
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
	if str(em.get("mode")) == "BOUNTY": return BountyOverlay.on_victory(self)   # the kill may still break a condition
	var before: Dictionary = em.call("bag_totals"); var ember0: int = int((em.get("bonus_loot") as Dictionary).get("hellEmber", 0))
	var relic0: int = ((em.get("bonus_loot") as Dictionary).get("relics", []) as Array).size()
	var rec: Dictionary = em.call("record_battle_clear", _fsm.player_hp, _fsm.player_ap, RunCarry.capture(_fsm), _fsm.mech.execution_kills)
	var role: String = str((em.call("get_current_node") as Dictionary).get("role", "NORMAL"))
	var epic: bool = bool(rec.get("guaranteedEpic", false))
	refresh_strip()
	if str(em.get("mode")) == "ABYSS": AbyssOverlay.on_floor_won(self, before); return true
	if str(em.get("mode")) == "TRIAL": TrialOverlay.on_won(self, before); return true
	if str(em.get("mode")) == "TREASURE": TreasureOverlay.on_won(self, before); return true
	if str(em.get("mode")) == "BOSSRUSH": BossRushOverlay.on_won(self, before); return true
	if str(em.get("mode")) == "SURVIVAL": SurvivalOverlay.on_won(self, before); return true
	if str(em.get("mode")) == "STAGE" and bool(em.call("is_final_node")): return false   # the HUD's victory card is the run summary
	var ember: int = int((em.get("bonus_loot") as Dictionary).get("hellEmber", 0)) - ember0
	if _hud != null: ThemeHelper.set_banner(_hud.get("state_banner_bg"), _hud.get("state_banner"), "NODE CLEARED", Color(1.0, 0.88, 0.5), Color(0.78, 0.58, 0.24), true)
	_fly_loot(before, em.call("bag_totals"), ember, ((em.get("bonus_loot") as Dictionary).get("relics", []) as Array).slice(relic0))
	get_tree().create_timer(0.35).timeout.connect(func() -> void: _open_blessing_picker(role, epic))   # the cards come up while the loot is still flying
	return true

func _fly_loot(before: Dictionary, after: Dictionary, ember: int, relics: Array = []) -> void:
	var items: Array[Dictionary] = []
	for rid: Variant in relics: items.append({"icon": str(RelicVault.def(str(rid)).get("icon", "star")), "label": str(RelicVault.def(str(rid)).get("name", "")).to_upper(), "amount": 1})   # a Relic won here
	for it: Array in [["gold", "coin", "GOLD"], ["upgradeStones", "stone", "STONES"], ["gems", "gem", "GEMS"]]:
		items.append({"icon": it[1], "label": it[2], "amount": int(after.get(it[0], 0)) - int(before.get(it[0], 0))})
	items.append({"icon": "", "label": "HELL EMBER", "amount": ember})
	for k: String in ["gold", "upgradeStones", "gems"]: (_bag[k] as Label).text = str(int(before.get(k, 0)))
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
		for k: String in ["gold", "upgradeStones", "gems"]: (_bag[k] as Label).text = str(roundi(lerpf(float(before.get(k, 0)), float(after.get(k, 0)), f))),
		func() -> void: refresh_strip())

func handle_battle_defeat() -> bool:
	var em: Node = _em()
	if em == null or not bool(em.get("active_run")) or not str(em.get("mode")) in ["ABYSS", "TRIAL", "TREASURE", "BOUNTY", "BOSSRUSH", "SURVIVAL"]: return false
	if str(em.get("mode")) == "TREASURE": TreasureOverlay.on_fall(self)
	elif str(em.get("mode")) == "BOSSRUSH": BossRushOverlay.on_fall(self)
	elif str(em.get("mode")) == "SURVIVAL": SurvivalOverlay.on_fall(self)
	elif str(em.get("mode")) == "BOUNTY": BountyOverlay.on_fall(self)
	elif str(em.get("mode")) == "TRIAL": TrialOverlay.on_fall(self)
	else: AbyssOverlay.on_fall(self)
	return true

func _open_blessing_picker(role: String, force_epic: bool, min_rarity: String = "") -> void:
	_blessing_role = role
	_blessing_min_rarity = min_rarity if not min_rarity.is_empty() else ("EPIC" if force_epic else ("RARE" if role == "ELITE" else "COMMON"))
	_reroll_used_this_popup = false; _picks_remaining = 1; _picked_ids.clear()
	_blessing_choices = _em().call("roll_blessing_choices", 3, _blessing_min_rarity)
	_render_blessing_modal()

func _render_blessing_modal(fresh: bool = true) -> void:
	_backdrop.visible = false
	var can_take2: bool = _blessing_role == "ELITE" and not bool(_em().get("elite_take_two_used")) and _picks_remaining == 1 and _picked_ids.is_empty()
	var title: String = "CHOOSE A BLESSING" if _picks_remaining <= 1 and _picked_ids.is_empty() else (("CHOOSE %d BLESSINGS" if _picked_ids.is_empty() else "CHOOSE %d MORE") % _picks_remaining)
	_sheet.open(title, _blessing_choices, _picked_ids, not _reroll_used_this_popup, can_take2, _is_online(), fresh)

func _on_pick_blessing(blessing_id: String) -> void:
	if blessing_id.begins_with("cu_"): AbyssOverlay.on_curse_picked(self, blessing_id); return   # a Curse card at an Abyss milestone
	if blessing_id.begins_with("br_"): BossRushOverlay.on_pick(self, blessing_id); return   # Boss Rush: rest or spoils
	if blessing_id.begins_with("sv_"): SurvivalOverlay.on_pick(self, blessing_id); return   # Survival Arena: rest or spoils
	var em: Node = _em()
	var added: Dictionary = em.call("add_blessing", blessing_id)
	var hp_pct: float = float(added.get("bonuses", {}).get("maxHpPct", 0.0))
	if hp_pct > 0.0 and int(em.get("persistent_hp")) > 0:
		em.set("persistent_hp", int(em.get("persistent_hp")) + maxi(1, roundi(float(int(em.get("persistent_hp"))) * hp_pct)))
	_picked_ids.append(blessing_id); _picks_remaining -= 1
	refresh_strip(); LootFly.jolt(_bag["starIcon"] as Control)
	for f: Variant in em.get("last_faded") as Array: BossRushOverlay._float(self, "%s FADES" % str((f as Dictionary).get("name", "")).to_upper(), Color(0.7, 0.66, 0.8))   # past the Abyss / Arena cap
	if _picks_remaining > 0: _render_blessing_modal(false); return
	_step_to_next_node()

func _show_event_modal(is_rest_only: bool) -> void:
	_clear_buttons(); _backdrop.visible = true
	var st: Dictionary = _current_hero_stats()
	var max_hp: int = int(st["maxHp"]); var max_ap: int = int(st["maxAp"]); var em: Node = _em()
	var cur_hp: int = max_hp if int(em.get("persistent_hp")) < 0 else mini(max_hp, int(em.get("persistent_hp")))
	var cur_ap: int = int(st["startAp"]) if int(em.get("persistent_ap")) < 0 else int(em.get("persistent_ap"))
	var gold: int = int(get_tree().root.get_node("SaveManager").call("get_currency", "gold"))
	var online: bool = _is_online()
	_title_lbl.text = "PRE-BOSS SANCTUARY" if is_rest_only else "ASHEN CROSSROADS"
	_sub_lbl.text = "HP: %d / %d   •   AP: %d / %d   •   Gold: %d" % [cur_hp, max_hp, cur_ap, max_ap, gold]
	Builder.add_choice_btn(_btn_box, "CAMPFIRE REST (FREE) — Recover +40% Max HP", Color(0.36, 0.90, 0.56), 100.0, false, func() -> void: em.call("apply_campfire", max_hp, max_ap, false); _step_to_next_node())
	Builder.add_choice_btn(_btn_box, "SACRED BONFIRE [WATCH AD] — 100% Full HP + +5 AP!" if online else "SACRED BONFIRE (OFFLINE)", Color(1.0, 0.84, 0.32), 104.0, not online, func() -> void: _request_ad("campfire_overcharge"))
	if is_rest_only:
		Builder.add_choice_btn(_btn_box, "WHETSTONE MEDITATION — Gain 1 Random RARE Blessing", Color(0.42, 0.80, 1.0), 98.0, false, func() -> void:
			var r: Array[Dictionary] = em.call("roll_blessing_choices", 1, "RARE")
			if not r.is_empty(): em.call("add_blessing", str(r[0]["id"]))
			_step_to_next_node()
		)
	else:
		Builder.add_choice_btn(_btn_box, "CURSED ALTAR — Sacrifice 30% Current HP for 1 EPIC Blessing", Color(0.96, 0.32, 0.42), 100.0, false, func() -> void: em.call("apply_cursed_altar", max_hp); _step_to_next_node())
		Builder.add_choice_btn(_btn_box, "WANDERING MERCHANT (80 Gold) — Buy 1 RARE Blessing + +2 AP", Color(0.45, 0.82, 1.0), 100.0, gold < 80, func() -> void:
			if bool((em.call("apply_merchant", max_ap) as Dictionary).get("bought", false)): _step_to_next_node()
		)

func _show_contract_modal(role: String) -> void:
	_clear_buttons(); _backdrop.visible = true
	_title_lbl.text = "BLOOD CONTRACT (%s AHEAD)" % role
	_sub_lbl.text = "Optional Push-Your-Luck Pact: boost enemy power for bonus treasure?"
	for c: Variant in get_tree().root.get_node("DataManager").call("get_expedition_contracts"):
		if typeof(c) != TYPE_DICTIONARY: continue
		var cd: Dictionary = c as Dictionary; var cid: String = str(cd.get("id", ""))
		Builder.add_choice_btn(_btn_box, "%s\n%s" % [str(cd.get("name", "")), str(cd.get("desc", ""))], Color(0.98, 0.36, 0.36), 112.0, false, func() -> void: _em().call("set_active_contract", cid); _launch_battle_node(_em().call("get_current_node")))
	Builder.add_choice_btn(_btn_box, "DECLINE CONTRACT — Fight Normally", Color(0.62, 0.64, 0.70), 96.0, false, func() -> void: _em().call("set_active_contract", ""); _launch_battle_node(_em().call("get_current_node")))

func _step_to_next_node() -> void:
	if _pending_ad.begins_with("blessing_"): _pending_ad = ""   # a late reroll / take-two reward must not reopen the cards on the next node
	_backdrop.visible = false; _sheet.dismiss(); _em().call("advance_to_next_node"); _enter_current_node()
	if str(_em().get("mode")) == "ABYSS": AbyssOverlay.announce(self)
	BossRushOverlay.announce(self); SurvivalOverlay.announce(self)

func _request_ad(placement: String) -> void:
	_pending_ad = placement
	if placement.begins_with("blessing_"): _sheet.hold(true)   # no pick while the ad plays (the mock ad on PC leaves the cards tappable)
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	if mon != null: mon.call("show_rewarded_ad", placement)
	else: _on_ad_reward_granted(placement)

func _on_ad_reward_granted(placement_id: String) -> void:
	if placement_id != _pending_ad: return
	_pending_ad = ""
	if placement_id == "blessing_reroll": _reroll_used_this_popup = true; _blessing_choices = _em().call("roll_blessing_choices", 3, _blessing_min_rarity); _render_blessing_modal(false)
	elif placement_id == "blessing_take_two": _em().set("elite_take_two_used", true); _picks_remaining = 2; _render_blessing_modal(false)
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

func _clear_buttons() -> void:
	for c: Node in _btn_box.get_children(): c.queue_free()

func _is_online() -> bool:
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	return true if mon == null else bool(mon.call("is_online"))

## The run part of the victory card (the one summary of an expedition): nodes cleared and Blessings gathered.
static func run_line(em: Node) -> String:
	if em == null or not bool(em.get("active_run")) or str(em.get("mode")) != "STAGE": return ""
	return "\n\nRun: %d nodes  •  %d Blessings" % [(em.get("nodes") as Array).size(), (em.get("active_blessings") as Array).size()]

func _em() -> Node:
	return get_tree().root.get_node_or_null("ExpeditionManager")
