class_name ExpeditionModalBuilder
extends RefCounted
## Pure UI construction helper for the ExpeditionOverlay strip (the Abyss's big floor number included), the modal shell and its choice buttons.

const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")
const RARITY_COLORS: Dictionary = {
	"COMMON": Color(0.76, 0.80, 0.86),
	"RARE": Color(0.38, 0.78, 1.0),
	"EPIC": Color(1.0, 0.78, 0.28),
}


static func build_shell(host: Control) -> Dictionary:
	var strip_panel := PanelContainer.new()
	strip_panel.name = "ExpeditionStrip"   # HudLayout lays it along the top band, left of the pause button
	strip_panel.anchor_left = 0.0; strip_panel.anchor_right = 0.0
	strip_panel.offset_left = 24.0; strip_panel.offset_right = 900.0
	strip_panel.offset_top = 30.0; strip_panel.offset_bottom = 96.0
	strip_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	strip_panel.visible = false
	strip_panel.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	var row := HBoxContainer.new()
	row.name = "Row"
	row.add_theme_constant_override("separation", 12)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	strip_panel.add_child(row)
	var rules := Button.new()   # opens the rules of the run (RunSheet); hidden in a stage run with none
	rules.name = "RulesBtn"
	rules.focus_mode = Control.FOCUS_NONE
	rules.custom_minimum_size = Vector2(96.0, 96.0)   # the pause button's size, at the other end of the band
	HudChrome.states(rules, "btn"); rules.set_meta(&"chamfer", true)
	var ric := TextureRect.new()   # a mirrored picture, in the same place as the pause icon at the other end
	ric.texture = load(UiKit.RULES_PATH) as Texture2D
	ric.texture_filter = UiKit.ICON_FILTER
	ric.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; ric.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	ric.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ric.offset_left = 20.0; ric.offset_right = -20.0; ric.offset_top = 18.0; ric.offset_bottom = -22.0
	ric.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rules.add_child(ric)
	row.add_child(rules)
	var run_chip := PanelContainer.new()   # the run: its node and role, or the mode's floor (big) and line
	run_chip.name = "RunChip"
	run_chip.add_theme_stylebox_override("panel", HudChrome.make("topchip"))
	run_chip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(run_chip)
	var run_row := HBoxContainer.new()
	run_row.add_theme_constant_override("separation", 10)
	run_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	run_chip.add_child(run_row)
	var tower: TextureRect = UiKit.icon_rect("torii", 40)
	tower.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	run_row.add_child(tower)
	var floor_lbl := Label.new()   # the Abyss's floor, big at the head of the chip (hidden in a stage run)
	floor_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	UiTokens.style(floor_lbl, "number", UiTokens.GOLD_LIGHT)
	floor_lbl.add_theme_font_size_override("font_size", 44)
	floor_lbl.visible = false
	run_row.add_child(floor_lbl)
	var strip_lbl := Label.new()
	strip_lbl.name = "RunText"
	strip_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	strip_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	UiTokens.style(strip_lbl, "small", UiTokens.TEXT)
	strip_lbl.add_theme_font_override("font", UiTokens.bold_font())
	run_row.add_child(strip_lbl)
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	spacer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(spacer)
	var bag: Dictionary = {}   # the run's bag: blessings held, and the loot the kills sent flying into it (the gold chip takes it in)
	for part: Array in [["star", "blessings", Color(1.0, 0.86, 0.5)], ["coin", "gold", UiTokens.GOLD_LIGHT], ["stone", "upgradeStones", Color(0.72, 0.86, 1.0)], ["gem", "gems", Color(0.80, 0.62, 1.0)]]:
		var chip := PanelContainer.new()
		chip.add_theme_stylebox_override("panel", HudChrome.make("topchip"))
		chip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(chip)
		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 8)
		hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
		chip.add_child(hb)
		var ic: TextureRect = UiKit.icon_rect(str(part[0]), 40)
		ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		ic.pivot_offset = ic.custom_minimum_size * 0.5
		hb.add_child(ic)
		bag[str(part[0]) + "Icon"] = ic
		bag[str(part[0]) + "Chip"] = chip
		var n := Label.new()
		n.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		UiTokens.style(n, "number", part[2] as Color)
		n.add_theme_font_size_override("font_size", 38)
		n.custom_minimum_size = Vector2(0, 40)
		hb.add_child(n)
		bag[str(part[1])] = n
	bag["bagIcon"] = bag["coinIcon"]
	host.add_child(strip_panel)

	var backdrop := ColorRect.new()
	backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	backdrop.color = Color(0.02, 0.02, 0.04, 0.86)
	backdrop.visible = false
	host.add_child(backdrop)

	var card := PanelContainer.new()
	card.anchor_left = 0.5; card.anchor_right = 0.5; card.anchor_top = 0.5; card.anchor_bottom = 0.5
	card.offset_left = -480.0; card.offset_right = 480.0; card.offset_top = -510.0; card.offset_bottom = 510.0
	var frame: PixelBox = PixelBox.make("panel"); PixelKinds.margins(frame, 0, 0); card.add_theme_stylebox_override("panel", frame); UiLive.glints(card)
	backdrop.add_child(card)

	var margin := MarginContainer.new()
	for side: String in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
		margin.add_theme_constant_override(side, 58)
	card.add_child(margin)
	var root_vbox := VBoxContainer.new()
	root_vbox.add_theme_constant_override("separation", 16)
	margin.add_child(root_vbox)

	var title_lbl := Label.new()
	title_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiTokens.style(title_lbl, "title", UiTokens.GOLD_LIGHT)
	UiLive.plaque(title_lbl)
	root_vbox.add_child(title_lbl)

	var sub_lbl := Label.new()
	sub_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiTokens.style(sub_lbl, "small", UiTokens.TEXT_MUTED)
	root_vbox.add_child(sub_lbl)

	var btn_box := VBoxContainer.new()
	btn_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	btn_box.alignment = BoxContainer.ALIGNMENT_CENTER
	btn_box.add_theme_constant_override("separation", 14)
	root_vbox.add_child(btn_box)
	return {"stripPanel": strip_panel, "rules": rules, "stripLbl": strip_lbl, "floorLbl": floor_lbl, "bag": bag, "backdrop": backdrop, "title": title_lbl, "sub": sub_lbl, "btnBox": btn_box}


static func format_strip_text(em: Node) -> String:
	if str(em.get("mode")) == "ABYSS":
		var ab: AbyssRun = em.get("abyss") as AbyssRun
		var every: int = maxi(1, int(AbyssRun.cfg().get("milestoneEvery", 5)))
		var curse_txt: String = "" if ab.curses.is_empty() else "  •  +%d%%" % roundi(ab.reward_pct() * 100.0)   # the Curses' extra loot
		var next_ms: int = ceili(float(ab.floor_num) / float(every)) * every
		return "%s%s" % [Loc.t("MILESTONE HERE") if next_ms == ab.floor_num else Loc.t("MILESTONE AT %d") % next_ms, curse_txt]   # beside the big floor number (format_floor)
	if str(em.get("mode")) == "TRIAL": return TrialOverlay.strip_text(em)
	if str(em.get("mode")) == "TREASURE": return TreasureOverlay.strip_text(em)
	if str(em.get("mode")) == "BOUNTY": return BountyOverlay.strip_text(em)
	if str(em.get("mode")) == "BOSSRUSH": return BossRushOverlay.strip_text(em)
	if str(em.get("mode")) == "SURVIVAL": return SurvivalOverlay.strip_text(em)
	var cur: Dictionary = em.call("get_current_node")
	var tag: String = str(cur.get("role", cur.get("type", "NODE")))
	var mut: String = str(em.get("mutator"))
	var mut_txt: String = "" if mut == "NONE" else ("  •  [%s]" % _mutator_name(em, mut))
	var ct_txt: String = "" if (em.get("active_contract") as Dictionary).is_empty() else "  •  [%s]" % Loc.t("PACT")
	return "%s · %s%s%s%s" % [Loc.t("NODE %d/%d") % [int(em.get("node_index")) + 1, maxi(1, (em.get("nodes") as Array).size())], Loc.t(tag), mut_txt, ct_txt, CursedOverlay.strip_tag(em)]


## The mutator's name in upper case, translated (its data name; an unknown id shows as words).
static func _mutator_name(em: Node, mut: String) -> String:
	var dm: Node = em.get_tree().root.get_node_or_null("DataManager") if em.is_inside_tree() else null
	var def: Dictionary = dm.call("get_mutator", mut) if dm != null else {}
	return Loc.up(str(def.get("name", mut.replace("_", " "))))


## The Abyss's or the Trial Tower's floor, or the Treasure map's row, for the strip's big number; empty in a stage run.
static func format_floor(em: Node) -> String:
	if str(em.get("mode")) == "TRIAL": return Loc.t("FLOOR %d") % int(em.get("stage"))
	if str(em.get("mode")) == "TREASURE": return TreasureOverlay.floor_text(em)
	if str(em.get("mode")) == "BOUNTY": return BountyOverlay.floor_text(em)
	if str(em.get("mode")) == "BOSSRUSH": return BossRushOverlay.floor_text(em)
	if str(em.get("mode")) == "SURVIVAL": return SurvivalOverlay.floor_text(em)
	return Loc.t("FLOOR %d") % (em.get("abyss") as AbyssRun).floor_num if str(em.get("mode")) == "ABYSS" and em.get("abyss") != null else ""


## The bag's numbers: blessings held and ExpeditionManager.bag_totals (gems only in the Abyss).
static func refresh_bag(bag: Dictionary, em: Node) -> void:
	var t: Dictionary = em.call("bag_totals")
	(bag["blessings"] as Label).text = str((em.get("active_blessings") as Array).size())
	for k: String in ["gold", "upgradeStones", "gems"]:
		(bag[k] as Label).text = str(int(t.get(k, 0)))
	var abyss: bool = str(em.get("mode")) in ["ABYSS", "TRIAL", "TREASURE", "BOUNTY", "BOSSRUSH", "SURVIVAL"]
	(bag["gemChip"] as Control).visible = abyss
	(bag["stoneChip"] as Control).visible = not abyss or int(t.get("upgradeStones", 0)) > 0


## One choice of a modal: `role` is a ButtonKit role (primary: the main pick, only one per modal; reward: a [WATCH AD] pick; secondary: RETURN HOME,
## LEAVE, MOVE ON, a lesser pick; danger: abandon; special: a Curse).
static func add_choice_btn(box: VBoxContainer, txt: String, role: String, min_h: float, disabled: bool, cb: Callable) -> void:
	var b: Button = ThemeHelper.make_modal_button(txt, Color.WHITE, maxf(min_h, 132.0) if Loc.t(txt).length() > 96 else min_h, 23, role)
	b.disabled = disabled
	b.pressed.connect(cb)
	box.add_child(b)
