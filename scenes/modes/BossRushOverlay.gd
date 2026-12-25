class_name BossRushOverlay
extends RefCounted
## Boss Rush's screens on top of ExpeditionOverlay (its modal shell, RewardSheet and loot fly are reused): the call when a boss walks in
## (its place in the rush, the variant's rules; the finale's tint, if its data has one), the hits counted on the strip, a beaten boss (its share flies
## into the pot, then three cards: a RARE Blessing, a rest, the spoils), the clear (what is paid, the record, FLAWLESS) and a fall
## (nothing is paid; try again or Home). The bosses, the pot, the claims and the records live in BossRushRun.

const Builder = preload("res://scenes/battle/ExpeditionModalBuilder.gd")
const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")
const EMBER := Color("ff9c6a")
const GOLD := Color(1.0, 0.84, 0.32)
const REST := Color("6fd38a")


static func _on(ov: ExpeditionOverlay) -> bool:
	var em: Node = ov._em()
	return em != null and bool(em.get("active_run")) and str(em.get("mode")) == "BOSSRUSH"


static func _run(ov: ExpeditionOverlay) -> BossRushRun: return ov._em().get("rush") as BossRushRun
static func _i(ov: ExpeditionOverlay) -> int: return int(ov._em().get("node_index"))


## "BRUTAL RUSH", "BOSS RUSH"
static func title_of(variant: String) -> String:
	return Loc.t("BOSS RUSH") if variant == "NORMAL" else Loc.t("%s RUSH") % Loc.up(str(BossRushRun.variant_def(variant).get("name", variant)))


## A boss walks in: its place in the rush and the variant's rules; the finale takes its tint.
static func announce(ov: ExpeditionOverlay) -> void:
	if not _on(ov): return
	var r: BossRushRun = _run(ov)
	var i: int = _i(ov)
	var n: Dictionary = r.node(i)
	var foe: String = Loc.t(str(n.get("name", (ov._em().get_tree().root.get_node("DataManager").call("get_enemy", str(n["enemyId"])) as Dictionary).get("name", ""))))
	var head: String = (Loc.t("FINALE: %s, %s") % [foe, Loc.t(str(n.get("title", "")))] if bool(n.get("finale", false)) else Loc.t("BOSS %d/%d: %s") % [i + 1, r.count(), foe]).to_upper()
	var lines: Array[String] = []
	var v: Dictionary = BossRushRun.variant_def(r.variant)
	if not r.curses.is_empty():   # their names only: the icons under the hero's HP bar tell what each one does (StatusBook)
		var names: Array[String] = []
		for c: Dictionary in r.curses: names.append(Loc.up(str(c.get("name", ""))))
		lines.append("  •  ".join(names))
	elif r.variant != "NORMAL": lines.append("%s: %s" % [Loc.up(str(v.get("name", ""))), Loc.t(str(v.get("desc", "")))])
	if i == 0: lines.append(Loc.t("Your HP carries from boss to boss."))
	elif bool(n.get("finale", false)) and (n.get("enemy", {}) as Dictionary).has("frenzy"): lines.append(Loc.t("It enters its Frenzy sooner and strikes faster."))   # only a finale dressed with one
	AbyssOverlay.toast(ov, head, "\n".join(lines), EMBER if not bool(n.get("finale", false)) else Color("ff6a5c"))
	if n.has("tint"): BountyOverlay._tint(ov, Color(str(n["tint"])))
	ov.refresh_strip()


## A hit taken (a plain parry or dodge under Perfect is one too): the record's count.
static func on_defense(ov: ExpeditionOverlay, result: String) -> void:
	if not _on(ov) or result != "HIT": return
	_run(ov).hits += 1
	ov.refresh_strip()
	AbyssOverlay.punch(ov._strip_lbl)


## A boss is down (`before`: the pot before it): its share flies in, then the three cards, or the clear after the last.
static func on_won(ov: ExpeditionOverlay, before: Dictionary) -> void:
	var em: Node = ov._em()
	var lc: Dictionary = em.get("last_clear") as Dictionary
	var r: BossRushRun = _run(ov)
	var i: int = int(lc.get("boss", _i(ov)))
	if ov._hud != null: ThemeHelper.set_banner(ov._hud.get("state_banner_bg"), ov._hud.get("state_banner"), "RUSH CLEARED!" if bool(lc.get("last", false)) else Loc.t("BOSS %d/%d DOWN") % [i + 1, r.count()], Color(1.0, 0.88, 0.5), Color(0.78, 0.58, 0.24), true)
	ov._fly_loot(before, em.call("bag_totals"), 0)
	if bool(lc.get("last", false)): VfxKit.later(ov, 1.3, func() -> void: _cleared(ov, lc))
	else: VfxKit.later(ov, 0.6, func() -> void: pick(ov, i))


## After boss `i`: one of three cards (RewardSheet). The Blessing goes through ExpeditionOverlay's own pick; rest and spoils come back here.
static func pick(ov: ExpeditionOverlay, i: int) -> void:
	var em: Node = ov._em(); var r: BossRushRun = _run(ov)
	var p: Dictionary = BossRushRun.cfg().get("pick", {}) as Dictionary
	var cards: Array[Dictionary] = []
	var rar: String = str(p.get("blessingRarity", "RARE"))
	var bl: Array[Dictionary] = em.call("roll_blessing_choices", 12, rar)
	var of_rar: Array = bl.filter(func(x: Dictionary) -> bool: return str(x.get("rarity", "")) == rar)   # that rarity, not better
	if not bl.is_empty(): cards.append((of_rar[0] as Dictionary) if not of_rar.is_empty() else bl[0])
	var st: Dictionary = ov._current_hero_stats(); var max_hp: int = int(st["maxHp"])
	var hp: int = max_hp if int(em.get("persistent_hp")) < 0 else mini(max_hp, int(em.get("persistent_hp")))
	var heal: int = mini(max_hp - hp, maxi(1, roundi(float(max_hp) * float(p.get("healPct", 0.35)))))
	cards.append({"id": "br_rest", "name": "Rest", "rarity": "REST", "icon": "heart", "big": "+%d%% HP" % roundi(float(p.get("healPct", 0.35)) * 100.0), "sub": "%d → %d" % [hp, hp + heal], "note": "Ailments cleared",
		"desc": Loc.t("Heal %d%% of Max HP (%d → %d) and shake off your ailments.") % [roundi(float(p.get("healPct", 0.35)) * 100.0), hp, hp + heal]})
	var sp: Dictionary = {"id": "br_spoils", "name": "Spoils", "rarity": "SPOILS", "icon": "coin", "big": "+%s" % UiKit.fmt_int(r.spoils_gold(i)), "sub": Loc.t("Gold"), "note": "Paid when you clear the rush",
		"desc": Loc.t("+%d Gold into the pot, paid when you clear the rush.") % r.spoils_gold(i)}
	if not r.claimable: sp["locked"] = "Weekly reward already claimed: no spoils left to take."
	cards.append(sp)
	ov._sheet.open(Loc.t("BOSS %d DOWN: CHOOSE ONE") % (i + 1), cards, false, ov._is_online(), true, "", Callable(), true)


## Rest or spoils was picked (a Blessing goes the usual way, then on to the next boss): it shows on the fallen boss's ground, then the
## next boss walks in.
static func on_pick(ov: ExpeditionOverlay, id: String) -> void:
	var em: Node = ov._em(); var r: BossRushRun = _run(ov)
	var i: int = _i(ov)
	ov._sheet.dismiss()
	if id == "br_rest":
		var max_hp: int = int(ov._current_hero_stats()["maxHp"])
		var p: Dictionary = BossRushRun.cfg().get("pick", {}) as Dictionary
		var hp0: int = max_hp if int(em.get("persistent_hp")) < 0 else int(em.get("persistent_hp"))
		em.call("apply_abyss_rest", max_hp, float(p.get("healPct", 0.35)))
		_float(ov, "+%d HP" % (int(em.get("persistent_hp")) - hp0), REST)
	elif id == "br_spoils":
		var before: Dictionary = em.call("bag_totals")
		var g: int = r.take_spoils(i)
		ov._fly_loot(before, em.call("bag_totals"), 0)   # from the fallen boss, still there
		_float(ov, Loc.t("+%d GOLD") % g, GOLD)
	VfxKit.later(ov, 1.0, func() -> void: ov._step_to_next_node())


static func _float(ov: ExpeditionOverlay, text: String, col: Color) -> void:
	var ha: Node2D = ov._hud.get("hero_actor") as Node2D if ov._hud != null else null
	if ha != null: ov._hud.call("_spawn_floating_text", text, ha.position + Vector2(0, -300), col, 40)


## The last boss is down: what was paid, the record, FLAWLESS; again or Home.
static func _cleared(ov: ExpeditionOverlay, lc: Dictionary) -> void:
	var r: BossRushRun = _run(ov)
	ov._clear_buttons(); ov._backdrop.visible = true; ExpCard.show_on(ov._backdrop); ov._sheet.dismiss()
	var flawless: bool = bool(lc.get("flawless", false))
	ThemeHelper.fit_title(ov._title_lbl, Loc.t("%s CLEARED%s") % [title_of(r.variant), "  •  " + Loc.t("FLAWLESS") if flawless else ""], ExpeditionOverlay.TITLE_W)
	var paid: Dictionary = lc.get("paid", {}) as Dictionary
	var lines: Array[String] = [Loc.t("All %d bosses down  •  Hits taken: %d%s") % [r.count(), r.hits, "  •  " + Loc.t("NEW RECORD") if bool(lc.get("record", false)) else ""]]
	var week: Dictionary = paid.duplicate(); week.erase("goldenKeys")   # a first clear's key is on its own line
	lines.append(Loc.t("Weekly reward: %s") % BossRushRun.reward_text(week) if int(paid.get("gems", 0)) > 0 else Loc.t("Weekly reward already claimed: this run is for the record."))
	if bool(lc.get("first", false)): lines.append(Loc.t("FIRST CLEAR: %s") % BossRushRun.reward_text(lc.get("firstReward", {}) as Dictionary))
	ov._sub_lbl.text = "\n".join(lines)
	if flawless and ov._hud != null: ThemeHelper.set_banner(ov._hud.get("state_banner_bg"), ov._hud.get("state_banner"), "FLAWLESS!", Color(0.55, 1.0, 0.95), Color(0.2, 0.6, 0.7), true)
	Builder.add_choice_btn(ov._btn_box, Loc.t("AGAIN: %s") % title_of(r.variant), "primary", 104.0, false, func() -> void: _start(ov, r.variant))
	Builder.add_choice_btn(ov._btn_box, "RETURN HOME", "secondary", 96.0, false, func() -> void: ov._hud.call("_on_home_pressed"))


## The hero fell (the Second Wind used or declined): the run ends, nothing is paid.
static func on_fall(ov: ExpeditionOverlay) -> void:
	var r: BossRushRun = _run(ov)
	var res: Dictionary = r.finish(false)
	ov._clear_buttons(); ov._backdrop.visible = true; ExpCard.show_on(ov._backdrop); ov._sheet.dismiss()
	ThemeHelper.fit_title(ov._title_lbl, Loc.t("FALLEN AT BOSS %d/%d") % [_i(ov) + 1, r.count()], ExpeditionOverlay.TITLE_W)
	ov._sub_lbl.text = Loc.t("Bosses defeated: %d/%d  •  Hits taken: %d\nA fall pays nothing: the pot is lost.") % [r.beaten, r.count(), int(res.get("hits", r.hits))]
	Builder.add_choice_btn(ov._btn_box, Loc.t("TRY AGAIN: %s") % title_of(r.variant), "primary", 104.0, false, func() -> void: _start(ov, r.variant))
	Builder.add_choice_btn(ov._btn_box, "RETURN HOME", "secondary", 96.0, false, func() -> void: ov._hud.call("_on_home_pressed"))


## A new run of `variant` starts in place (full HP, the first boss walks in).
static func _start(ov: ExpeditionOverlay, variant: String) -> void:
	if not BossRushRun.can_start(variant): return
	ov._fsm.auto_process = true
	ov._em().call("start_bossrush", variant)
	ov._enter_current_node()
	announce(ov)


## Beside the big "BOSS 2/3": "BRUTAL  •  4 HITS" (the hits are the record).
static func strip_text(em: Node) -> String:
	var r: BossRushRun = em.get("rush") as BossRushRun
	if r == null: return ""
	var cur: String = Loc.t("CURSED x%d") % r.curses.size() if not r.curses.is_empty() else Loc.up(str(BossRushRun.variant_def(r.variant).get("name", "")))
	return "%s  •  %s" % [cur, Loc.n("%d HIT", "%d HITS", r.hits)]


static func floor_text(em: Node) -> String:
	var r: BossRushRun = em.get("rush") as BossRushRun
	return Loc.t("BOSS %d/%d") % [int(em.get("node_index")) + 1, r.count()] if r != null else ""
