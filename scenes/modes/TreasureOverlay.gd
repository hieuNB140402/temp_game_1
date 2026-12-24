class_name TreasureOverlay
extends RefCounted
## Treasure Hunt in the battle scene, on ExpeditionOverlay's shell (its strip, bag, modal and loot fly): the map between nodes
## (TreasureMap), battle nodes, the trap gauntlet (the enemy and its card hidden: dodge each trap), the chest, merchant and altar
## (TreasureEvents), the boss's chest and the summary, a fall (`fallKeepPct` of the bag kept). The map's state lives in TreasureRun.

const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")
const Builder = preload("res://scenes/battle/ExpeditionModalBuilder.gd")
const GOLD := Color(1.0, 0.84, 0.32)
const AMBER := Color("ffcf6b")


static func _on(ov: ExpeditionOverlay) -> bool:
	var em: Node = ov._em()
	return em != null and bool(em.get("active_run")) and str(em.get("mode")) == "TREASURE"


static func _tr(ov: ExpeditionOverlay) -> TreasureRun: return ov._em().get("treasure") as TreasureRun


## The battle scene opens on a map: the node left pending starts again (a battle cut short), else the map.
static func begin(ov: ExpeditionOverlay) -> bool:
	if not _on(ov): return false
	var tr: TreasureRun = _tr(ov)
	_bars(ov, false)   # no fight yet: the HUD's cards would show the scene's placeholders
	if ov._hud != null:   # the hero stands on the map from the start (a resumed map may open on a chest)
		var hid: String = str(ov.get_tree().root.get_node("SaveManager").get("data")["roster"].get("selectedHeroId", SaveMigration.DEFAULT_HERO))
		(ov._hud.get("hero_actor") as Node).call("setup_unit", hid, true, false)
	if not tr.pending().is_empty(): enter(ov, tr.pending())
	else: show_map(ov)
	return true


## A defence resolved (ExpeditionOverlay passes EventBus.defense_resolved on): the gauntlet counts its perfect dodges.
static func on_defense(ov: ExpeditionOverlay, result: String) -> void:
	if _on(ov) and result == "PERFECT_DODGE" and _tr(ov) != null: _tr(ov).perfects += 1


static func show_map(ov: ExpeditionOverlay) -> void:
	ov._backdrop.visible = false; ov._sheet.dismiss(); ov._clear_buttons()
	var m: TreasureMap = ov.get_node_or_null("TreasureMap") as TreasureMap
	if m == null:
		m = TreasureMap.new(); m.name = "TreasureMap"; m.avoid = ov._strip_panel; ov.add_child(m)
		m.chosen.connect(func(id: String) -> void: _tr(ov).goto(id); enter(ov, id))
		m.leave.connect(func() -> void: ov._hud.call("_on_home_pressed"))
	m.show_run(_tr(ov))
	ov.refresh_strip()


## The hero is on node `id`: its battle, trap gauntlet or event.
static func enter(ov: ExpeditionOverlay, id: String) -> void:
	var tr: TreasureRun = _tr(ov)
	var nd: Dictionary = tr.node(id)
	var t: String = str(nd.get("type", "BATTLE"))
	ov.refresh_strip()
	if t in ["CHEST", "MERCHANT", "ALTAR"]: _enemy_shown(ov, false); TreasureEvents.open(ov, tr, nd); return
	var node_cfg: Dictionary = tr.trap_cfg(nd) if t == "TRAP" else tr.battle_cfg(nd)
	ov._em().set("nodes", [node_cfg]); ov._em().set("node_index", 0)
	tr.traps = int(node_cfg.get("traps", 0)); tr.perfects = 0
	if tr.traps > 0: TrapFx.warm()
	_bars(ov, true)
	ov._launch_battle_node(node_cfg)
	_enemy_shown(ov, t != "TRAP")
	if t == "TRAP":
		AbyssOverlay.toast(ov, "TRAP GAUNTLET", Loc.t("%d traps ahead: dodge each one (a hit costs %d%% Max HP).\nDodge them all perfectly for bonus gold.") % [tr.traps, roundi(float((TreasureRun.cfg().get("traps", {}) as Dictionary).get("maxHpPct", 0.12)) * 100.0)], AMBER)
	elif t in ["ELITE", "BOSS"]:
		AbyssOverlay.toast(ov, "THE VAULT'S KEEPER" if t == "BOSS" else "ELITE GUARDIAN", "Its chest holds the richest loot." if t == "BOSS" else "Guards a heavier purse.", UiTokens.EMBER_LIGHT)


static func _bars(ov: ExpeditionOverlay, on: bool) -> void:
	var bars: CanvasItem = ov._hud.get_node_or_null("TopBars") as CanvasItem if ov._hud != null else null
	if bars != null and (on or not ov._entered): bars.visible = on
	if not on and ov._hud != null:   # an event: no technique to pick (the next fight's states show the panel again)
		(ov._hud.get("decision_box") as Control).visible = false; (ov._hud.get("action_hint_lbl") as Control).visible = false


## A trap gauntlet has no foe: the enemy and its card are hidden, the parry button greyed.
static func _enemy_shown(ov: ExpeditionOverlay, on: bool) -> void:
	if ov._hud == null: return
	for k: String in ["enemy_actor", "enemy_card"]:
		var n: CanvasItem = ov._hud.get(k) as CanvasItem
		if n != null: n.visible = on
	var pb: Button = ov._hud.get("parry_btn") as Button
	if pb != null: pb.disabled = not on; pb.self_modulate = Color.WHITE if on else Color(0.4, 0.4, 0.45, 0.55)


## A battle or the gauntlet is won (`before`: the bag before it): the loot flies in, then the map, or the boss's chest and the summary.
static func on_won(ov: ExpeditionOverlay, before: Dictionary) -> void:
	var lc: Dictionary = ov._em().get("last_clear") as Dictionary
	var t: String = str(lc.get("type", "BATTLE"))
	var loot: Dictionary = lc.get("loot", {}) as Dictionary
	var title: String = {"TRAP": "PERFECT ESCAPE!" if bool(lc.get("perfect", false)) else "TRAPS SURVIVED", "BOSS": "THE KEEPER FALLS", "ELITE": "GUARDIAN SLAIN"}.get(t, "VICTORY") as String
	if ov._hud != null: ThemeHelper.set_banner(ov._hud.get("state_banner_bg"), ov._hud.get("state_banner"), title, Color(1.0, 0.88, 0.5), Color(0.78, 0.58, 0.24), true)
	fly(ov, before, loot)
	VfxKit.later(ov, 1.5 if t == "BOSS" else 1.1, func() -> void:   # on the overlay: gone with the scene
		if t == "BOSS": summary(ov, true)
		else: show_map(ov))


## The loot into the bag; gear and Relics found are called out.
static func fly(ov: ExpeditionOverlay, before: Dictionary, loot: Dictionary) -> void:
	ov._fly_loot(before, _tr(ov).bag(), 0, [loot["relic"]] if loot.has("relic") else [])
	if loot.has("gear"):
		var g: Dictionary = ov.get_tree().root.get_node("DataManager").call("get_equipment", str(loot["gear"])) as Dictionary
		AbyssOverlay.toast(ov, "GEAR FOUND", Loc.t("%s is yours (in your inventory).") % Loc.t(str(g.get("name", loot["gear"]))), GOLD)


## A fall: Second Wind was the last chance; half the bag is kept.
static func on_fall(ov: ExpeditionOverlay) -> void:
	summary(ov, false)


static func summary(ov: ExpeditionOverlay, won: bool) -> void:
	var tr: TreasureRun = _tr(ov)
	var name: String = str(tr.tdef().get("name", "the vaults"))
	var res: Dictionary = tr.finish(won)
	ov._clear_buttons(); ov._backdrop.visible = true; ExpCard.show_on(ov._backdrop); ov._sheet.dismiss()
	ThemeHelper.fit_title(ov._title_lbl, "VAULT CLEARED" if won else "FALLEN", ExpeditionOverlay.TITLE_W)   # the vault's name is in the body: long names overflow the ribbon
	var found: Array[String] = []
	for id: Variant in res.get("found", []) as Array:
		var d: Dictionary = RelicVault.def(str(id)) if str(id).begins_with("rl_") else ov.get_tree().root.get_node("DataManager").call("get_equipment", str(id)) as Dictionary
		found.append(Loc.t(str(d.get("name", id))))
	ov._sub_lbl.text = "%s\n%s\n%s%s" % [Loc.up(name), Loc.t("The whole bag is yours:") if won else Loc.t("You escape with half the bag:"), loot_text(res.get("paid", {}) as Dictionary), "" if found.is_empty() else "\n" + Loc.t("Found: %s") % ", ".join(found)]
	Builder.add_choice_btn(ov._btn_box, "RETURN HOME", "secondary", 104.0, false, func() -> void: ov._hud.call("_on_home_pressed"))


static func loot_text(d: Dictionary) -> String:
	var parts: Array[String] = []
	for it: Array in [["gold", "GOLD"], ["upgradeStones", "STONES"], ["gems", "GEMS"], ["standardKeys", "KEYS"]]:
		if int(d.get(it[0], 0)) > 0: parts.append("+%d %s" % [int(d[it[0]]), Loc.t(str(it[1]))])
	return "  •  ".join(parts) if not parts.is_empty() else Loc.t("nothing")


## "TREASURE: ASHEN CRYPTS +20%" beside the big row number.
static func strip_text(em: Node) -> String:
	var tr: TreasureRun = em.get("treasure") as TreasureRun
	var pct: int = roundi(tr.reward_pct() * 100.0)
	return Loc.t("TREASURE: %s%s") % [Loc.up(str(tr.tdef().get("name", ""))), "" if pct == 0 else "  •  +%d%%" % pct]


static func floor_text(em: Node) -> String:
	var tr: TreasureRun = em.get("treasure") as TreasureRun
	return Loc.t("ROW %d/%d") % [tr.row_of(tr.pos()), tr.rows().size() - 1]
