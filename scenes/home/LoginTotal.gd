class_name LoginTotal
extends RefCounted
## The band over the Daily Login calendar: the days claimed ever, and CLAIM once they reached the next gift for them.


static func make(info: Dictionary, on_claim: Callable) -> Control:
	var m: Dictionary = info["milestone"]
	var card := PanelContainer.new()
	card.name = "Total"
	card.visible = not m.is_empty()
	var box: ChamferBox = HomeChrome.make("plate")
	box.content_margin_left = 26.0; box.content_margin_right = 26.0; box.content_margin_top = 12.0; box.content_margin_bottom = 12.0
	card.add_theme_stylebox_override("panel", box)
	if m.is_empty(): return card
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 20)
	card.add_child(hb)
	var mid := VBoxContainer.new()
	mid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mid.alignment = BoxContainer.ALIGNMENT_CENTER
	mid.add_theme_constant_override("separation", 10)
	hb.add_child(mid)
	mid.add_child(ArchiveArt.text(Loc.t("TOTAL DAYS: %d / %d") % [mini(int(info["total"]), int(m["days"])), int(m["days"])], 28, UiKit.CREAM, false))
	var bar := ProgressBar.new()
	bar.show_percentage = false
	bar.custom_minimum_size = Vector2(0.0, 20.0)
	bar.max_value = float(m["days"])
	bar.value = float(info["total"])
	StoneBar.dress(bar, UiTokens.EMBER_LIGHT, UiTokens.EMBER, 2.0)
	mid.add_child(bar)
	hb.add_child(CostChip.new().setup(str(m["currency"]), int(m["amount"]), 32, false, true))
	if m.has("gear"):
		var g: Label = ArchiveArt.text(Loc.t("+ %s GEAR") % str(m["gear"]), 26, RankStyle.gear_color(str(m["gear"])))
		g.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		hb.add_child(g)
	if bool(info["milestoneReady"]):
		var b: SlateButton = SlateButton.new().setup("CLAIM", "", "reward", 30)
		b.name = "MilestoneBtn"
		b.custom_minimum_size = Vector2(210.0, UiTokens.TOUCH)
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		UiLive.shine(b)
		b.pressed.connect(on_claim)
		hb.add_child(b)
	return card
