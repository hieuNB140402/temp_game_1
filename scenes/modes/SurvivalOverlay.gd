class_name SurvivalOverlay
extends RefCounted
## Survival Arena's screens on top of ExpeditionOverlay (its modal shell, RewardSheet and loot fly are reused): the call when a wave
## walks in (its number, a boss, its affixes, a rule joining), the hits counted, a cleared wave (20% of Max HP back,
## a milestone's weekly reward and first-ever extra flying in, the record), the pick every few waves (a RARE Blessing, a rest, the
## spoils) and the fall (the waves cleared, the record, what stays paid; again or Home). The waves and the payouts live in SurvivalRun.

const Builder = preload("res://scenes/battle/ExpeditionModalBuilder.gd")
const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")
const SAND := Color("e0b46a")
const GOLD := Color(1.0, 0.84, 0.32)
const REST := Color("6fd38a")


static func _on(ov: ExpeditionOverlay) -> bool:
	var em: Node = ov._em()
	return em != null and bool(em.get("active_run")) and str(em.get("mode")) == "SURVIVAL"


static func _run(ov: ExpeditionOverlay) -> SurvivalRun: return ov._em().get("survival") as SurvivalRun


## A wave walks in: its number (a boss by name), its affixes by name, any rule joining now.
static func announce(ov: ExpeditionOverlay) -> void:
	if not _on(ov): return
	var r: SurvivalRun = _run(ov)
	var n: Dictionary = ov._em().call("get_current_node") as Dictionary
	var main_name: String = str((ModeCatalog._dm().call("get_enemy", SurvivalRun.main_of(r.wave, r.seed_base)) as Dictionary).get("name", ""))
	var head: String = (Loc.t("WAVE %d: %s") % [r.wave, Loc.t(main_name)] if SurvivalRun.is_boss_wave(r.wave) else Loc.t("WAVE %d") % r.wave).to_upper()
	var lines: Array[String] = []
	var names: Array[String] = []
	for a: Variant in n.get("affixes", []) as Array: names.append(Loc.up(str((a as Dictionary).get("name", ""))))
	if not names.is_empty(): lines.append("  •  ".join(names))
	for rule: Dictionary in r.new_rules: lines.append("%s: %s" % [Loc.up(str(rule.get("name", ""))), Loc.t(str(rule.get("desc", "")))])
	if r.wave == 1: lines.append(Loc.t("Tap the icons under its HP bar to read its affixes."))
	AbyssOverlay.toast(ov, head, "\n".join(lines), SAND if not SurvivalRun.is_boss_wave(r.wave) else Color("ff8a5c"))
	ov.refresh_strip()


static func on_defense(ov: ExpeditionOverlay, result: String) -> void:
	if not _on(ov) or result != "HIT": return
	_run(ov).hits += 1


## A wave is down (`before`: the bag before it): HP comes back, a milestone's reward flies in, then the pick or the next wave.
static func on_won(ov: ExpeditionOverlay, before: Dictionary) -> void:
	var em: Node = ov._em(); var r: SurvivalRun = _run(ov)
	var lc: Dictionary = em.get("last_clear") as Dictionary
	var w: int = int(lc.get("wave", r.wave))
	if ov._hud != null: ThemeHelper.set_banner(ov._hud.get("state_banner_bg"), ov._hud.get("state_banner"), Loc.t("WAVE %d CLEARED") % w, Color(1.0, 0.88, 0.5), Color(0.78, 0.58, 0.24), true)
	var max_hp: int = int(ov._current_hero_stats()["maxHp"])
	var hp: int = mini(max_hp, int(em.get("persistent_hp")))
	var heal: int = mini(max_hp - hp, maxi(0, roundi(float(max_hp) * SurvivalRun.heal_pct())))
	em.set("persistent_hp", hp + heal)
	if heal > 0: BossRushOverlay._float(ov, "+%d HP" % heal, REST)
	var weekly: Dictionary = lc.get("weekly", {}) as Dictionary
	var first: Dictionary = lc.get("first", {}) as Dictionary
	if not weekly.is_empty() or not first.is_empty():
		ov._fly_loot(before, em.call("bag_totals"), 0)
		var lines: Array[String] = []
		if not weekly.is_empty(): lines.append(Loc.t("This week: %s") % SurvivalRun.reward_text(weekly))
		if not first.is_empty(): lines.append(Loc.t("First time ever: %s") % SurvivalRun.reward_text(first))
		VfxKit.later(ov, 0.5, func() -> void: AbyssOverlay.toast(ov, Loc.t("MILESTONE: WAVE %d") % w, "\n".join(lines), GOLD))
	elif bool(lc.get("record", false)) and w > 1:
		VfxKit.later(ov, 0.4, func() -> void: AbyssOverlay.toast(ov, Loc.t("NEW RECORD: WAVE %d") % w, "", GOLD))
	var delay: float = 1.6 if not weekly.is_empty() or not first.is_empty() else 1.0
	if bool(lc.get("pick", false)): VfxKit.later(ov, delay, func() -> void: pick(ov, w))
	else: VfxKit.later(ov, delay, func() -> void: ov._step_to_next_node())


## Every few waves: one of three cards (RewardSheet). The Blessing goes through ExpeditionOverlay's own pick; rest and spoils come back.
static func pick(ov: ExpeditionOverlay, w: int) -> void:
	var em: Node = ov._em(); var r: SurvivalRun = _run(ov)
	var p: Dictionary = SurvivalRun.pick_cfg()
	var cards: Array[Dictionary] = []
	var rar: String = str(p.get("blessingRarity", "RARE"))
	var bl: Array[Dictionary] = em.call("roll_blessing_choices", 12, rar)
	var of_rar: Array = bl.filter(func(x: Dictionary) -> bool: return str(x.get("rarity", "")) == rar)
	if not bl.is_empty(): cards.append((of_rar[0] as Dictionary) if not of_rar.is_empty() else bl[0])
	var max_hp: int = int(ov._current_hero_stats()["maxHp"])
	var hp: int = mini(max_hp, int(em.get("persistent_hp")))
	var heal: int = mini(max_hp - hp, maxi(1, roundi(float(max_hp) * float(p.get("healPct", 0.35)))))
	cards.append({"id": "sv_rest", "name": "Rest", "rarity": "REST", "icon": "heart", "big": "+%d%% HP" % roundi(float(p.get("healPct", 0.35)) * 100.0), "sub": "%d → %d" % [hp, hp + heal], "note": "Ailments cleared",
		"desc": Loc.t("Heal %d%% of Max HP (%d → %d) and shake off your ailments.") % [roundi(float(p.get("healPct", 0.35)) * 100.0), hp, hp + heal]})
	var sp: Dictionary = {"id": "sv_spoils", "name": "Spoils", "rarity": "SPOILS", "icon": "coin", "big": "+%s" % UiKit.fmt_int(r.spoils_ready), "sub": Loc.t("Gold"), "note": "Yours now", "desc": Loc.t("+%d Gold, yours now.") % r.spoils_ready}
	if r.spoils_ready <= 0: sp["locked"] = "This milestone was claimed this week: no spoils left to take."
	cards.append(sp)
	ov._sheet.open(Loc.t("WAVE %d CLEARED: CHOOSE ONE") % w, cards, false, ov._is_online(), true, "", Callable(), true)


static func on_pick(ov: ExpeditionOverlay, id: String) -> void:
	var em: Node = ov._em(); var r: SurvivalRun = _run(ov)
	ov._sheet.dismiss()
	if id == "sv_rest":
		var max_hp: int = int(ov._current_hero_stats()["maxHp"])
		var hp0: int = mini(max_hp, int(em.get("persistent_hp")))
		em.call("apply_abyss_rest", max_hp, float(SurvivalRun.pick_cfg().get("healPct", 0.35)))
		BossRushOverlay._float(ov, "+%d HP" % (int(em.get("persistent_hp")) - hp0), REST)
	elif id == "sv_spoils":
		var before: Dictionary = em.call("bag_totals")
		var g: int = r.take_spoils()
		ov._fly_loot(before, em.call("bag_totals"), 0)
		BossRushOverlay._float(ov, Loc.t("+%d GOLD") % g, GOLD)
	VfxKit.later(ov, 1.0, func() -> void: ov._step_to_next_node())


## The hero fell (the Second Wind used or declined): the run ends; what the milestones paid stays paid.
static func on_fall(ov: ExpeditionOverlay) -> void:
	var r: SurvivalRun = _run(ov)
	var res: Dictionary = r.finish()
	ov._clear_buttons(); ov._backdrop.visible = true; ExpCard.show_on(ov._backdrop); ov._sheet.dismiss()
	ThemeHelper.fit_title(ov._title_lbl, Loc.t("FALLEN AT WAVE %d") % r.wave, ExpeditionOverlay.TITLE_W)
	var lines: Array[String] = [Loc.t("Waves cleared: %d  •  Best: %d%s") % [r.cleared, int(res["best"]), "  •  " + Loc.t("NEW RECORD") if bool(res["record"]) and r.cleared > 0 else ""]]
	var paid: Dictionary = res.get("paid", {}) as Dictionary
	var any: bool = false
	for k: String in SurvivalRun.LOOT: any = any or int(paid.get(k, 0)) > 0
	lines.append(Loc.t("Paid this run: %s") % SurvivalRun.reward_text(paid) if any else Loc.t("No milestone paid this run."))
	var nm: int = SurvivalRun.next_milestone(r.cleared)
	if nm > 0: lines.append(Loc.t("Next milestone: wave %d.") % nm)
	ov._sub_lbl.text = "\n".join(lines)
	Builder.add_choice_btn(ov._btn_box, "AGAIN: SURVIVAL ARENA", "primary", 104.0, false, func() -> void: start(ov))
	Builder.add_choice_btn(ov._btn_box, "RETURN HOME", "secondary", 96.0, false, func() -> void: ov._hud.call("_on_home_pressed"))


## A new run starts in place (full HP, wave 1 walks in).
static func start(ov: ExpeditionOverlay) -> void:
	if not SurvivalRun.can_start(): return
	ov._fsm.auto_process = true
	ov._em().call("start_survival")
	ov._enter_current_node()
	announce(ov)


## Beside the big "WAVE 7": "MILESTONE AT 10  •  BEST 12".
static func strip_text(em: Node) -> String:
	var r: SurvivalRun = em.get("survival") as SurvivalRun
	if r == null: return ""
	var nm: int = SurvivalRun.next_milestone(r.wave - 1)
	var ms: String = (Loc.tc("survival", "MILESTONE HERE") if nm == r.wave else Loc.tc("survival", "MILESTONE AT %d") % nm) if nm > 0 else Loc.t("PAST THE MILESTONES")   # the context keeps the strip short enough (S2's wording is longer)
	return Loc.t("%s  •  BEST %d") % [ms, SurvivalRun.best_wave()]


static func floor_text(em: Node) -> String:
	var r: SurvivalRun = em.get("survival") as SurvivalRun
	return Loc.t("WAVE %d") % r.wave if r != null else ""
