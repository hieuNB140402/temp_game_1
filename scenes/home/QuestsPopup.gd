extends Control
## Progression & Daily Quests modal reading progress from SaveManager.

const DEFAULT_QUESTS: Array[Dictionary] = [
	{"id": "q_clear_1", "title": "First Blood (Clear Ch.1-1)", "type": "CLEAR_STAGE", "target": "1:1", "currency": "gold", "amount": 300},
	{"id": "q_clear_5", "title": "Choir Slayer (Clear Ch.1-5)", "type": "CLEAR_STAGE", "target": "1:5", "currency": "gems", "amount": 80},
	{"id": "q_gear_3", "title": "Armory Collector (Own 3+ Gear)", "type": "OWN_GEAR", "target": 3, "currency": "upgradeStones", "amount": 15},
	{"id": "q_ads_3", "title": "Patron's Boon (Watch 3 Weekly Ads)", "type": "WATCH_ADS", "target": 3, "currency": "standardKeys", "amount": 2},
]

@onready var quest_list: VBoxContainer = $Card/VBox/QuestList


func _ready() -> void:
	UiKit.setup_popup($Card, $Card/VBox/Title as Label)
	$Card/VBox/CloseBtn.pressed.connect(func() -> void: visible = false)
	refresh()


func refresh() -> void:
	for child: Node in quest_list.get_children():
		child.queue_free()

	var sm: Node = get_tree().root.get_node("SaveManager")
	var data: Dictionary = sm.get("data")
	var claimed_map: Dictionary = data.get("claimedQuests", {})
	var quests: Array = _load_quests_or_default()

	for q: Dictionary in quests:
		var qid: String = str(q.get("id", ""))
		var done: bool = _is_quest_completed(q, data)
		var already: bool = bool(claimed_map.get(qid, false))
		var row := PanelContainer.new()
		row.theme_type_variation = "Card"
		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 16)
		row.add_child(hb)
		hb.add_child(UiKit.icon_rect("scroll" if not already else "check", 48))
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
		btn.theme_type_variation = "BtnGold" if done and not already else ""
		if done and not already:
			UiLive.shine(btn)
		btn.text = "CLAIMED" if already else ("CLAIM" if done else "LOCKED")
		btn.disabled = already or not done
		btn.pressed.connect(_claim_quest.bind(q))
		hb.add_child(btn)
		quest_list.add_child(row)


func _load_quests_or_default() -> Array:
	if FileAccess.file_exists("res://data/quests.json"):
		var txt: String = FileAccess.get_file_as_string("res://data/quests.json")
		var j := JSON.new()
		if j.parse(txt) == OK and typeof(j.data) == TYPE_DICTIONARY:
			return j.data.get("quests", DEFAULT_QUESTS)
	return DEFAULT_QUESTS


func _is_quest_completed(q: Dictionary, data: Dictionary) -> bool:
	var qtype: String = str(q.get("type", ""))
	if qtype == "CLEAR_STAGE":
		return bool(data.get("progression", {}).get("clearedStages", {}).get(str(q.get("target", "")), false))
	if qtype == "OWN_GEAR":
		return (data.get("inventory", []) as Array).size() >= int(q.get("target", 1))
	if qtype == "WATCH_ADS":
		return int(data.get("adMilestones", {}).get("weeklyAdsWatched", 0)) >= int(q.get("target", 1))
	return false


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
