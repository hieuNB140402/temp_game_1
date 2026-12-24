class_name AbyssOverlay
extends RefCounted
## The Endless Abyss's screens on top of ExpeditionOverlay (its modal shell, RewardSheet and loot fly are reused): a won floor
## (loot into the bag, first-clear rewards, then the next floor or a milestone), the milestone choice (Blessing, rest, Curse,
## retreat), the fall, the end of the run, and the call when a floor brings new rules. The rules live in AbyssRun.

const Builder = preload("res://scenes/battle/ExpeditionModalBuilder.gd")
const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")
const GOLD := Color(1.0, 0.84, 0.32)
const BLOOD := Color(0.88, 0.28, 0.30)


static func _ab(ov: ExpeditionOverlay) -> AbyssRun: return ov._em().get("abyss") as AbyssRun


## A floor is won (`before`: the bag before it). The loot flies in, first-clear rewards are called out, then the next floor comes
## (or the milestone choice every few floors).
static func on_floor_won(ov: ExpeditionOverlay, before: Dictionary) -> void:
	var em: Node = ov._em()
	var after: Dictionary = em.call("bag_totals")
	var lc: Dictionary = em.get("last_clear") as Dictionary
	var relics: Array = (after.get("relics", []) as Array).slice((before.get("relics", []) as Array).size())
	if ov._hud != null: ThemeHelper.set_banner(ov._hud.get("state_banner_bg"), ov._hud.get("state_banner"), Loc.t("FLOOR %d CLEARED") % _ab(ov).cleared, Color(1.0, 0.88, 0.5), Color(0.78, 0.58, 0.24), true)
	ov._fly_loot(before, after, int(after.get("hellEmber", 0)) - int(before.get("hellEmber", 0)), relics)
	var delay: float = 0.0
	for fc: Variant in lc.get("firstClear", []) as Array:
		ov.get_tree().create_timer(0.5 + delay).timeout.connect(func() -> void: toast(ov, Loc.t("FIRST TIME: FLOOR %d") % int((fc as Dictionary).get("floor", 0)), _first_clear_text(fc as Dictionary), GOLD))
		delay += 1.6
	if bool(lc.get("milestone", false)): ov.get_tree().create_timer(0.7 + delay).timeout.connect(func() -> void: milestone(ov))
	else: ov.get_tree().create_timer(1.0 + delay).timeout.connect(func() -> void: ov._step_to_next_node())


static func _first_clear_text(fc: Dictionary) -> String:
	var parts: Array[String] = []
	if int(fc.get("gems", 0)) > 0: parts.append(Loc.t("+%d GEMS") % int(fc["gems"]))
	if int(fc.get("goldenKeys", 0)) > 0: parts.append(Loc.t("+%d SPECIAL KEY") % int(fc["goldenKeys"]))
	if fc.has("relicId"): parts.append(Loc.t("RELIC: %s") % Loc.up(str(RelicVault.def(str(fc["relicId"])).get("name", ""))))
	return "  •  ".join(parts)


## Every few floors: the stretch is banked (AbyssRun.on_clear), then one choice.
static func milestone(ov: ExpeditionOverlay) -> void:
	var em: Node = ov._em(); var ab: AbyssRun = _ab(ov)
	ov._clear_buttons(); ov._backdrop.visible = true
	var st: Dictionary = ov._current_hero_stats(); var max_hp: int = int(st["maxHp"])
	var hp: int = max_hp if int(em.get("persistent_hp")) < 0 else mini(max_hp, int(em.get("persistent_hp")))
	var b: Dictionary = ab.banked
	ThemeHelper.fit_title(ov._title_lbl, Loc.t("FLOOR %d  •  MILESTONE") % ab.cleared, ExpeditionOverlay.TITLE_W)
	ov._sub_lbl.text = Loc.t("Banked, safe even if you fall: %d Gold  •  %d Stones  •  %d Gems%s\nHP %d / %d  •  Curses %d (+%d%% loot)") % [int(b.get("gold", 0)), int(b.get("upgradeStones", 0)),
		int(b.get("gems", 0)), "" if (b.get("relics", []) as Array).is_empty() else Loc.t("  •  %d Relic") % (b["relics"] as Array).size(), hp, max_hp, ab.curses.size(), roundi(ab.reward_pct() * 100.0)]
	var rar: String = ab.blessing_rarity()
	Builder.add_choice_btn(ov._btn_box, Loc.t("BLESSING — Choose 1 of 3 (%s or better)") % Loc.t(rar), "primary", 100.0, false, func() -> void: ov._open_blessing_picker("NORMAL", false, rar))
	Builder.add_choice_btn(ov._btn_box, Loc.t("REST — Heal %d%% Max HP and shake off your ailments") % roundi(ab.heal_pct() * 100.0), "secondary", 100.0, false, func() -> void:
		em.call("apply_abyss_rest", max_hp); ov._step_to_next_node())
	var offers: Array[Dictionary] = ab.offer_curses()
	Builder.add_choice_btn(ov._btn_box, "TAKE A CURSE — Harder floors, more loot for the rest of the run" if not offers.is_empty() else "NO CURSE LEFT TO TAKE", "special", 100.0, offers.is_empty(), func() -> void: _open_curses(ov, offers))
	Builder.add_choice_btn(ov._btn_box, "RETREAT — Leave the Abyss with everything banked", "secondary", 100.0, false, func() -> void: finish(ov, true, false))


static func _open_curses(ov: ExpeditionOverlay, offers: Array[Dictionary]) -> void:
	ov._backdrop.visible = false
	var cards: Array[Dictionary] = []
	for c: Dictionary in offers: cards.append(ModeCatalog.card(c))
	ov._sheet.open("TAKE A CURSE", cards, [] as Array[String], false, ov._is_online(), true, "BACK", func() -> void: ov._sheet.dismiss(); milestone(ov))


## A Curse card was tapped (RewardSheet sends every pick through ExpeditionOverlay).
static func on_curse_picked(ov: ExpeditionOverlay, id: String) -> void:
	var c: Dictionary = _ab(ov).take_curse(id)
	ov.refresh_strip()
	toast(ov, Loc.t("CURSED: %s") % Loc.up(str(c.get("name", ""))), Loc.t("+%d%% loot for the rest of the run") % roundi(float(c.get("rewardPct", 0.0)) * 100.0), BLOOD)
	ov._step_to_next_node()


## The hero fell: what is banked is kept; the stretch since the last milestone is lost unless an ad keeps it.
static func on_fall(ov: ExpeditionOverlay) -> void:
	var ab: AbyssRun = _ab(ov); var online: bool = ov._is_online()
	ov._clear_buttons(); ov._backdrop.visible = true
	var s: Dictionary = ab.stretch; var b: Dictionary = ab.banked
	ThemeHelper.fit_title(ov._title_lbl, Loc.t("FALLEN ON FLOOR %d") % ab.floor_num, ExpeditionOverlay.TITLE_W)
	ov._sub_lbl.text = Loc.t("Kept (banked): %d Gold  •  %d Stones  •  %d Gems\nLost since the last milestone: %d Gold  •  %d Stones  •  %d Gems") % [int(b.get("gold", 0)), int(b.get("upgradeStones", 0)), int(b.get("gems", 0)),
		int(s.get("gold", 0)), int(s.get("upgradeStones", 0)), int(s.get("gems", 0))]
	var has_stretch: bool = int(s.get("gold", 0)) + int(s.get("upgradeStones", 0)) + int(s.get("gems", 0)) > 0 or not (s.get("relics", []) as Array).is_empty()
	if has_stretch: Builder.add_choice_btn(ov._btn_box, "KEEP IT ALL [WATCH AD]" if online else "KEEP IT ALL (OFFLINE)", "reward", 104.0, not online, func() -> void: ov._request_ad("abyss_insurance"))
	Builder.add_choice_btn(ov._btn_box, "LEAVE — Take the banked loot", "secondary", 98.0, false, func() -> void: finish(ov, false, true))


## The run ends (a retreat, a fall, or the insurance ad after one): pays and shows the summary.
static func finish(ov: ExpeditionOverlay, keep_stretch: bool, fell: bool) -> void:
	var em: Node = ov._em(); var ab: AbyssRun = _ab(ov)
	var reached: int = ab.floor_num if fell else ab.cleared
	var paid: Dictionary = em.call("end_abyss", keep_stretch)
	ov._clear_buttons(); ov._backdrop.visible = true; ExpCard.show_on(ov._backdrop); ov._sheet.dismiss()
	ThemeHelper.fit_title(ov._title_lbl, Loc.t("FALLEN ON FLOOR %d" if fell else "RETREATED FROM FLOOR %d") % reached, ExpeditionOverlay.TITLE_W)
	var relic_txt: String = "" if (paid.get("relics", []) as Array).is_empty() else "\n" + Loc.t("Relics: %d") % (paid["relics"] as Array).size()
	ov._sub_lbl.text = Loc.t("Your best: floor %d cleared\nYou take home: %d Gold  •  %d Stones  •  %d Gems  •  %d Hell Ember%s") % [AbyssRun.best_floor(), int(paid.get("gold", 0)), int(paid.get("upgradeStones", 0)),
		int(paid.get("gems", 0)), int(paid.get("hellEmber", 0)), relic_txt]
	Builder.add_choice_btn(ov._btn_box, "RETURN HOME", "secondary", 100.0, false, func() -> void: ov._hud.call("_return_home_or_restart"))


## A new floor: its number and role, and any rule that joins here.
static func announce(ov: ExpeditionOverlay) -> void:
	var ab: AbyssRun = _ab(ov)
	if ab == null: return
	if ab.new_rules.is_empty(): return
	var names: Array[String] = []; var descs: Array[String] = []
	for r: Dictionary in ab.new_rules: names.append(Loc.up(str(r.get("name", "")))); descs.append(Loc.t(str(r.get("desc", ""))))
	toast(ov, Loc.t("THE ABYSS DEEPENS: %s") % "  •  ".join(names), "\n".join(descs), BLOOD)


## A number that changed kicks: it swells and settles.
static func punch(c: Control) -> void:
	c.pivot_offset = c.size * 0.5
	var tw: Tween = c.create_tween()
	tw.tween_property(c, "scale", Vector2(1.35, 1.35), 0.08).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(c, "scale", Vector2.ONE, 0.32).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## The calls still on the screen go: a dialog opens over them, or a newer call takes their place.
static func clear_toasts(ov: ExpeditionOverlay) -> void:
	for c: Node in ov.get_children():
		if not c.has_meta(&"toast"): continue
		c.remove_meta(&"toast")
		var tw: Tween = (c as Control).create_tween()
		tw.tween_property(c, "modulate:a", 0.0, 0.1); tw.tween_callback(c.queue_free)


## A short call in the middle of the screen that fades by itself; one at a time.
static func toast(ov: ExpeditionOverlay, title: String, body: String, col: Color) -> void:
	clear_toasts(ov)
	var box := VBoxContainer.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)   # across the overlay, whatever its width: the lines centre themselves
	box.offset_left = 60.0; box.offset_right = -60.0
	box.offset_top = ov.size.y * 0.30
	box.z_index = 20
	box.set_meta(&"toast", true)
	for t: Array in [[title, "heading", col], [body, "small", Color("efe6d2")]]:
		if str(t[0]).is_empty(): continue
		var l := Label.new()
		l.text = str(t[0]); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		UiTokens.style(l, str(t[1]), t[2] as Color)
		l.add_theme_constant_override("outline_size", 10); l.add_theme_color_override("font_outline_color", Color(0.05, 0.03, 0.04))
		box.add_child(l)
	ov.add_child(box)
	box.modulate.a = 0.0
	var tw: Tween = box.create_tween()
	tw.tween_property(box, "modulate:a", 1.0, 0.18)
	tw.tween_property(box, "position:y", box.position.y - 30.0, 1.9)
	tw.tween_property(box, "modulate:a", 0.0, 0.35)
	tw.tween_callback(box.queue_free)
