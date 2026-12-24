class_name DailyTaskPage
extends VBoxContainer
## The TODAY page of the quests dialog: the day's points with their three chests, then the day's tasks (DailyTasks).


func _ready() -> void:
	add_theme_constant_override("separation", 16)
	refresh()


func refresh() -> void:
	for c: Node in get_children(): remove_child(c); c.queue_free()
	var chests: Array = DailyTasks.chests()
	var top: int = int((chests[-1] as Dictionary)["points"])
	var pts: int = DailyTasks.points()
	var bar: ProgressBar = _bar(float(pts), float(top), 26.0)
	var head := Label.new()
	head.text = Loc.t("TODAY: %d / %d POINTS") % [mini(pts, top), top]
	head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiKit.style_label(head, 28, UiKit.CREAM, 5)
	add_child(head)
	add_child(bar)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	add_child(row)
	for i: int in range(chests.size()): row.add_child(_chest(i, chests[i] as Dictionary))
	for t: Dictionary in DailyTasks.list(): add_child(_task(t))
	var sm: Node = get_tree().root.get_node("SaveManager")
	var left := Label.new()
	left.text = Loc.t("NEW TASKS IN %s") % GameClock.span_text(GameClock.next_day_in(int(sm.call("get_now_unix"))))
	left.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiKit.style_label(left, 24, UiTokens.TEXT_MUTED, 4)
	add_child(left)


func _bar(value: float, most: float, h: float) -> ProgressBar:
	var bar := ProgressBar.new()
	bar.show_percentage = false
	bar.custom_minimum_size = Vector2(0.0, h)
	bar.max_value = most
	bar.value = value
	StoneBar.dress(bar, UiTokens.EMBER_LIGHT, UiTokens.EMBER, 2.0)
	return bar


func _chest(i: int, c: Dictionary) -> Control:
	var state: String = DailyTasks.chest_state(i)
	var card := PanelContainer.new()
	card.theme_type_variation = "Card"
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 8)
	card.add_child(vb)
	var lbl := Label.new()
	lbl.text = Loc.t("%d POINTS") % int(c["points"])
	lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiKit.style_label(lbl, 24, UiKit.GOLD, 5)
	vb.add_child(lbl)
	var gift := CenterContainer.new()
	gift.add_child(CostChip.new().setup(str(c["currency"]), int(c["amount"]), 28, false, true))
	vb.add_child(gift)
	var b := Button.new()
	b.name = "Chest%d" % i
	b.text = {"open": "CLAIMED", "ready": "CLAIM", "locked": "LOCKED"}[state]
	b.custom_minimum_size = Vector2(0.0, UiTokens.TOUCH)
	b.add_theme_font_size_override("font_size", 24)
	ButtonKit.assign(b, "reward")
	b.disabled = state != "ready"
	if state == "ready": UiLive.shine(b)
	b.pressed.connect(func() -> void: DailyTasks.claim(i); refresh())
	vb.add_child(b)
	return card


func _task(t: Dictionary) -> Control:
	var done: bool = bool(t["done"])
	var card := PanelContainer.new()
	card.theme_type_variation = "Card"
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 18)
	card.add_child(hb)
	hb.add_child(UiKit.icon_rect("check" if done else str(t["icon"]), 52))
	var mid := VBoxContainer.new()
	mid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mid.alignment = BoxContainer.ALIGNMENT_CENTER
	mid.add_theme_constant_override("separation", 8)
	hb.add_child(mid)
	var lbl := Label.new()
	lbl.text = str(t["title"])
	lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiKit.style_label(lbl, 26, UiTokens.TEXT_MUTED if done else UiKit.CREAM, 5)
	mid.add_child(lbl)
	mid.add_child(_bar(float(t["have"]), float(t["need"]), 14.0))
	var n := Label.new()
	n.text = "%d/%d" % [int(t["have"]), int(t["need"])]
	n.custom_minimum_size = Vector2(84.0, 0.0)
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	UiKit.style_label(n, 26, UiKit.GOLD, 5)
	hb.add_child(n)
	return card
