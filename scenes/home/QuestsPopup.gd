extends Control
## The quests dialog, two pages: TODAY (the daily tasks, DailyTaskPage) and MILESTONES (the one-time quests of data/quests.json).

@onready var quest_list: VBoxContainer = $Card/VBox/QuestList

var page: String = "TODAY"   # TODAY | MILESTONES


func _ready() -> void:
	UiKit.setup_popup($Card, $Card/VBox/Title as Label)
	$Card/VBox/CloseBtn.pressed.connect(func() -> void: visible = false)
	ButtonKit.assign($Card/VBox/CloseBtn as Button, "secondary")
	refresh()


func refresh() -> void:
	for child: Node in quest_list.get_children():
		quest_list.remove_child(child)
		child.queue_free()
	quest_list.add_child(_tabs())
	if page == "TODAY":
		quest_list.add_child(DailyTaskPage.new())
		return

	var sm: Node = get_tree().root.get_node("SaveManager")
	var data: Dictionary = sm.get("data")
	var claimed_map: Dictionary = data.get("claimedQuests", {})
	var quests: Array = NextGoalBar.quests()

	for q: Dictionary in quests:
		var qid: String = str(q.get("id", ""))
		var done: bool = NextGoalBar.done(q, data)
		var already: bool = bool(claimed_map.get(qid, false))
		var row := PanelContainer.new()
		row.theme_type_variation = "Card"
		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 16)
		row.add_child(hb)
		hb.add_child(UiKit.icon_rect("quests" if not already else "check", 48))
		var info := VBoxContainer.new()
		info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		info.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		hb.add_child(info)
		var lbl := Label.new()
		lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		UiKit.style_label(lbl, 24, UiKit.CREAM if not already else Color(0.6, 0.6, 0.66), 5)
		lbl.text = str(q.get("title", qid))
		info.add_child(lbl)
		var reward := HBoxContainer.new()
		reward.add_theme_constant_override("separation", 6)
		reward.add_child(UiKit.currency_icon(str(q.get("currency", "gold")), 48))
		var rl := Label.new()
		rl.text = "+%d" % int(q.get("amount", 0))
		rl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		UiKit.style_label(rl, 26, UiKit.GOLD, 5)
		reward.add_child(rl)
		info.add_child(reward)
		var btn := Button.new()
		btn.custom_minimum_size = Vector2(200, UiTokens.TOUCH)
		ButtonKit.assign(btn, "reward")   # CLAIM; CLAIMED and LOCKED are the same button, locked
		if done and not already:
			UiLive.shine(btn)
		btn.text = "CLAIMED" if already else ("CLAIM" if done else "LOCKED")
		btn.disabled = already or not done
		btn.pressed.connect(_claim_quest.bind(q))
		hb.add_child(btn)
		quest_list.add_child(row)


func open_page(id: String) -> void:
	page = id
	refresh()


func _tabs() -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	for id: String in ["TODAY", "MILESTONES"]:
		var b := Button.new()
		b.name = "Page" + id
		b.text = id
		b.custom_minimum_size = Vector2(0.0, UiTokens.TOUCH)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.focus_mode = Control.FOCUS_NONE
		ButtonKit.assign(b, "secondary", id == page)
		b.pressed.connect(open_page.bind(id))
		row.add_child(b)
	return row


func _claim_quest(q: Dictionary) -> void:
	var sm: Node = get_tree().root.get_node("SaveManager")
	var data: Dictionary = sm.get("data")
	var claimed_map: Dictionary = data.get("claimedQuests", {})
	var qid: String = str(q.get("id", ""))
	if bool(claimed_map.get(qid, false)):
		return
	claimed_map[qid] = true
	data["claimedQuests"] = claimed_map
	sm.call("add_currency", str(q.get("currency", "gold")), int(q.get("amount", 0)), true)
	refresh()
