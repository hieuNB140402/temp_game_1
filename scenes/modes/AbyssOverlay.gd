class_name AbyssOverlay
extends RefCounted
## The Endless Abyss's screens on top of ExpeditionOverlay (its EventBoard, RewardSheet and loot fly are reused): a won floor
## (loot into the bag, first-clear rewards, then the next floor or a milestone), the milestone choice (Blessing, rest, Curse,
## retreat), the fall, the end of the run, and the call when a floor brings new rules. The rules live in AbyssRun.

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
		VfxKit.later(ov, 0.5 + delay, func() -> void: toast(ov, Loc.t("FIRST TIME: FLOOR %d") % int((fc as Dictionary).get("floor", 0)), _first_clear_text(fc as Dictionary), GOLD), false)   # on the overlay: gone with the scene
		delay += 1.6
	if bool(lc.get("milestone", false)): VfxKit.later(ov, 0.7 + delay, func() -> void: ov.once_fallen(milestone.bind(ov)), false)   # its thing stands where he fell
	else: VfxKit.later(ov, 1.0 + delay, func() -> void: ov._step_to_next_node(), false)


static func _first_clear_text(fc: Dictionary) -> String:
	var parts: Array[String] = []
	if int(fc.get("gems", 0)) > 0: parts.append(Loc.t("+%s GEMS") % UiKit.fmt_short(int(fc["gems"])))
	if int(fc.get("goldenKeys", 0)) > 0: parts.append(Loc.t("+%d SPECIAL KEY") % int(fc["goldenKeys"]))
	if fc.has("relicId"): parts.append(Loc.t("RELIC: %s") % Loc.up(str(RelicVault.def(str(fc["relicId"])).get("name", ""))))
	return "  •  ".join(parts)


## Every few floors: the stretch is banked (AbyssRun.on_clear), then one choice.
static func milestone(ov: ExpeditionOverlay) -> void:
	var em: Node = ov._em(); var ab: AbyssRun = _ab(ov)
	var max_hp: int = int(ov._current_hero_stats()["maxHp"])
	var b: Dictionary = ab.banked; var rar: String = ab.blessing_rarity(); var offers: Array[Dictionary] = ab.offer_curses()
	var tiles: Array[Dictionary] = [
		{"id": "blessing", "icon": "star", "big": "1 / 3", "sub": Loc.t("Blessing"), "col": Color("5fc4ff"), "text": "CHOOSE", "note": {"icon": "star", "text": Loc.t("Choose 1 of 3, %s or better") % Loc.t(rar)},
			"act": func() -> void: ov._open_blessing_picker("NORMAL", false, rar)},
		{"id": "rest", "icon": "heart", "big": "+%d%% HP" % roundi(ab.heal_pct() * 100.0), "sub": Loc.t("Rest"), "col": Color("6fd38a"), "text": "REST", "note": {"icon": "heart", "text": Loc.t("Heals you and shakes off your ailments")},
			"act": func() -> void: em.call("apply_abyss_rest", max_hp); ov._step_to_next_node()},
		{"id": "curse", "icon": "skull", "big": "1 / %d" % offers.size() if not offers.is_empty() else "0", "sub": Loc.t("Curse"), "col": Color("c79bff"), "text": "TAKE A CURSE", "role": "special", "off": offers.is_empty(),
			"note": {"icon": "skull", "text": Loc.t("Harder floors, more loot for the rest of the run")}, "act": func() -> void: _open_curses(ov, offers)}]
	ov.open_board({"title": Loc.t("FLOOR %d") % ab.cleared, "prop": "SHAFT", "pick": true, "tiles": tiles, "facts": func() -> Array: return _bank(b),
		"leave": {"text": "RETREAT", "act": func() -> void: finish(ov, true, false)}})


## What a fall can no longer take, as chips.
static func _bank(b: Dictionary) -> Array:
	var word: Label = ArchiveArt.text(Loc.t("Banked"), 32, UiTokens.GOLD_LIGHT, true)
	word.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var out: Array = [word]
	for k: String in ["gold", "upgradeStones", "gems"]:
		if int(b.get(k, 0)) > 0 or k == "gold": out.append(CostChip.new().setup(k, int(b.get(k, 0))))
	for rid: Variant in (b.get("relics", []) as Array).slice(0, 3): out.append(UiKit.icon_rect(str(RelicVault.def(str(rid)).get("icon", "star")), 60))
	return out


static func _open_curses(ov: ExpeditionOverlay, offers: Array[Dictionary]) -> void:
	var cards: Array[Dictionary] = []
	for c: Dictionary in offers: cards.append(ModeCatalog.card(c))
	ov._board.dismiss()
	ov._sheet.open("TAKE A CURSE", cards, false, ov._is_online(), true, "BACK", func() -> void: ov._sheet.dismiss(); milestone(ov))


## A Curse card was tapped (RewardSheet sends every pick through ExpeditionOverlay).
static func on_curse_picked(ov: ExpeditionOverlay, id: String) -> void:
	var c: Dictionary = _ab(ov).take_curse(id)
	ov.refresh_strip()
	toast(ov, Loc.t("CURSED: %s") % Loc.up(str(c.get("name", ""))), Loc.t("+%d%% loot for the rest of the run") % roundi(float(c.get("rewardPct", 0.0)) * 100.0), BLOOD)
	ov._step_to_next_node()


## The hero fell: what is banked is kept; the stretch since the last milestone is lost unless an ad keeps it.
static func on_fall(ov: ExpeditionOverlay) -> void:
	var ab: AbyssRun = _ab(ov)
	var buttons: Array = []
	if EndLoot.count(ab.stretch, ab.stretch.get("relics", []) as Array) > 0:
		buttons.append(EndScreen.btn("KeepBtn", "reward", "KEEP IT ALL", func() -> void: ov._request_ad("abyss_insurance"), {"icon": "ad", "off": not ov._is_online()}))
	ov.end_run({"won": false, "exp": false, "title": Loc.t("FALLEN ON FLOOR %d") % ab.floor_num, "loot": ab.banked, "items": RunEnd.relics(ab.banked.get("relics", []) as Array), "lost": ab.stretch,
		"buttons": buttons + [EndScreen.btn("LeaveBtn", "secondary", "LEAVE", func() -> void: finish(ov, false, true))]})


## The run ends (a retreat, a fall, or the insurance ad after one): pays and shows the summary.
static func finish(ov: ExpeditionOverlay, keep_stretch: bool, fell: bool) -> void:
	var em: Node = ov._em(); var ab: AbyssRun = _ab(ov)
	var reached: int = ab.floor_num if fell else ab.cleared
	var kept: Array = (ab.banked.get("relics", []) as Array) + (ab.stretch.get("relics", []) as Array if keep_stretch or not fell else [])
	var items: Array = RunEnd.relics(kept)   # before they are granted
	var paid: Dictionary = em.call("end_abyss", keep_stretch)
	var hud: BattleHUD = ov._hud as BattleHUD
	ov.end_run({"won": not fell, "title": Loc.t("FALLEN ON FLOOR %d" if fell else "RETREATED FROM FLOOR %d") % reached, "facts": [{"cap": "BEST FLOOR", "text": str(AbyssRun.best_floor())}],
		"loot": paid, "items": items.slice(0, (paid.get("relics", []) as Array).size()), "grow": fell and EndLoot.count(paid, items) == 0, "buttons": [EndScreen.btn("HomeBtn", "secondary", "RETURN HOME", hud._return_home_or_restart)]})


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
	var step: Control = ov.get_node_or_null("NodeStep") as Control   # the road to this node is on show: the call stands under it
	box.offset_top = maxf(ov.size.y * 0.30, step.position.y + step.size.y + 40.0 if step != null else 0.0)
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
