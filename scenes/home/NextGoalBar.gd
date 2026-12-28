class_name NextGoalBar
extends Button
## Home, between DAILY and QUESTS: the one thing most worth doing next, with how far it is and what it pays. In this order: a finished quest
## whose reward waits (a tap pays it: MainHome); the next stage that opens a mode or finishes a quest; the hero's next level. Hidden when nothing is left.

signal picked(goal: Dictionary)

const MODE_NAMES: Dictionary = {"TREASURE": "TREASURE HUNT", "BOUNTY": "BOUNTY HUNT", "ABYSS": "ENDLESS ABYSS", "TRIAL": "TRIAL TOWER", "BOSS_RUSH": "BOSS RUSH", "SURVIVAL": "SURVIVAL ARENA"}

var goal: Dictionary = {}
var _title: Label
var _row: HBoxContainer
var _bar: ProgressBar
var _count: Label
var _gain: HBoxContainer
var _claim: SlateButton   # the word on the bar; the whole bar takes the tap
static var _quests: Array = []


func _ready() -> void:
	name = "NextGoalBtn"
	focus_mode = Control.FOCUS_NONE
	HomeChrome.states(self, "slate")
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.offset_left = 40.0; hb.offset_right = -36.0; hb.offset_top = 14.0; hb.offset_bottom = -14.0
	hb.add_theme_constant_override("separation", 18)
	add_child(hb)
	var mid := VBoxContainer.new()
	mid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mid.alignment = BoxContainer.ALIGNMENT_CENTER
	mid.add_theme_constant_override("separation", 4)
	hb.add_child(mid)
	_title = Label.new()
	_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART   # two lines at most (UiKit.fit_font keeps a longer one in)
	_title.max_lines_visible = 2
	_title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(_title, 25, UiKit.CREAM, 5)
	mid.add_child(_title)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 18)
	mid.add_child(row)
	_row = row
	_bar = ProgressBar.new()
	_bar.show_percentage = false
	_bar.custom_minimum_size = Vector2(0.0, 16.0)
	_bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	StoneBar.dress(_bar, UiTokens.EMBER_LIGHT, UiTokens.EMBER, 2.0)
	row.add_child(_bar)
	_count = Label.new()
	_count.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(_count, 22, UiKit.GOLD, 5)
	row.add_child(_count)
	_gain = HBoxContainer.new()
	_gain.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(_gain)
	_claim = SlateButton.new().setup("CLAIM", "", "gold", 28)
	_claim.custom_minimum_size = Vector2(168.0, 84.0)
	_claim.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(_claim)
	_claim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for c: Control in [hb, mid, row, _gain]: c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pressed.connect(func() -> void: picked.emit(goal))


func refresh() -> void:
	var g: Dictionary = pick()
	visible = not g.is_empty()
	if g.is_empty() or g == goal: return
	goal = g
	_title.text = str(g["title"])
	_bar.max_value = maxf(1.0, float(g["need"]))
	_bar.value = float(g["have"])
	_count.text = "%d/%d" % [int(g["have"]), int(g["need"])]
	_row.visible = str(g["kind"]) != "QUEST"   # done: only the reward counts
	_claim.visible = not _row.visible
	UiKit.fit_font(_claim.label, 116.0, 28, 18)
	ButtonKit.set_faces(self, "gold" if str(g["kind"]) == "QUEST" else "slate")
	for c: Node in _gain.get_children(): c.free()
	if g.has("currency"): _gain.add_child(CostChip.new().setup(str(g["currency"]), int(g["amount"]), 26, false, true))
	else: _gain.add_child(UiKit.icon_rect(str(g["icon"]), 58))


## {"kind": QUEST | STAGE | LEVEL, "title", "have", "need", and "currency" + "amount" or "icon"}; empty when there is nothing left.
static func pick() -> Dictionary:
	var data: Dictionary = ModeCatalog._sm().get("data") as Dictionary
	var claimed: Dictionary = data.get("claimedQuests", {}) as Dictionary
	var cleared: Dictionary = (data.get("progression", {}) as Dictionary).get("clearedStages", {}) as Dictionary
	var stage_quests: Dictionary = {}   # stage -> its unclaimed quest
	for q: Dictionary in quests():
		if bool(claimed.get(str(q["id"]), false)): continue
		if done(q, data):
			return {"kind": "QUEST", "quest": q, "title": Loc.t(str(q["title"])).get_slice(" (", 0), "have": 1, "need": 1, "currency": str(q["currency"]), "amount": int(q["amount"])}
		if str(q["type"]) == "CLEAR_STAGE": stage_quests[str(q["target"])] = q
	var at: int = 0
	var have: int = 0
	for s: Dictionary in ModeCatalog._dm().call("get_all_stages"):
		at += 1
		var key: String = "%d:%d" % [int(s["chapter"]), int(s["stage"])]
		if bool(cleared.get(key, false)):
			have += 1
			continue
		var opens: Array[String] = []
		for mode: String in MODE_NAMES:
			if DayModes.stage_of(mode) == key.replace(":", "-"): opens.append(Loc.t(str(MODE_NAMES[mode])))
		if opens.is_empty() and not stage_quests.has(key): continue
		var g: Dictionary = {"kind": "STAGE", "title": Loc.t("CLEAR %s") % key.replace(":", "-"), "have": have, "need": at, "icon": "nav_modes"}
		if not opens.is_empty(): g["title"] = Loc.t("CLEAR %s TO OPEN %s") % [key.replace(":", "-"), ", ".join(opens.slice(0, 2))]
		if stage_quests.has(key):
			g["currency"] = str((stage_quests[key] as Dictionary)["currency"]); g["amount"] = int((stage_quests[key] as Dictionary)["amount"])
		return g
	var p: Dictionary = HeroLevels.progress(str((data.get("roster", {}) as Dictionary).get("selectedHeroId", SaveMigration.DEFAULT_HERO)))
	if int(p["need"]) <= 0: return {}
	return {"kind": "LEVEL", "title": Loc.t("REACH LEVEL %d FOR A STAT POINT") % (int(p["level"]) + 1), "have": int(p["have"]), "need": int(p["need"]), "icon": "stats_up"}


## Pays a finished quest, once; false when there is nothing to pay.
static func take(q: Dictionary) -> bool:
	var sm: Node = ModeCatalog._sm()
	var data: Dictionary = sm.get("data") as Dictionary
	var claimed: Dictionary = data.get("claimedQuests", {}) as Dictionary
	var qid: String = str(q.get("id", ""))
	if bool(claimed.get(qid, false)) or not done(q, data): return false
	claimed[qid] = true
	data["claimedQuests"] = claimed
	sm.call("add_currency", str(q.get("currency", "gold")), int(q.get("amount", 0)), true)
	return true


static func quests() -> Array:
	if _quests.is_empty():
		var j: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/quests.json"))
		if j is Dictionary: _quests = (j as Dictionary).get("quests", []) as Array
	return _quests


## A quest's goal is met (its reward may still wait). QuestsPopup asks here too.
static func done(q: Dictionary, data: Dictionary) -> bool:
	match str(q.get("type", "")):
		"CLEAR_STAGE": return bool((data.get("progression", {}) as Dictionary).get("clearedStages", {}).get(str(q.get("target", "")), false))
		"OWN_GEAR": return (data.get("inventory", []) as Array).size() >= int(q.get("target", 1))
		"WATCH_ADS": return int((data.get("adMilestones", {}) as Dictionary).get("weeklyAdsWatched", 0)) >= int(q.get("target", 1))
	return false
