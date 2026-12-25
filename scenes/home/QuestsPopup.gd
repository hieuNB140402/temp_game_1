extends Control
## The QUESTS screen, over Home: the day's chests on the altar (QuestAltar), the five daily tasks as cards that turn gold when done (DailyTasks),
## and under them the milestones, the one-time quests of data/quests.json. Only what can be taken has a CLAIM button. BACK beside the title and the
## phone's Back lead Home. On a short screen the page scrolls.

const WALL: String = "res://assets/sprites/backgrounds/bg_home.png"
const EDGE: float = 8.0
const GAP: float = 12.0
const TITLE_H: float = 58.0
const COLUMNS: int = 3
const ALTAR_MIN: float = 600.0
const TASK_H: Vector2 = Vector2(384.0, 440.0)      # on a 16:9 screen, and the most on a long one
const MILE_H: Vector2 = Vector2(236.0, 276.0)

var altar: QuestAltar
var tasks: Array[QuestCard] = []
var miles: Array[QuestCard] = []

var _wallet: Dictionary = {}   # currency id -> its CostChip
var _frame: Control
var _head: Control
var _purse: Control
var _scroll: ScrollContainer
var _page: Control
var _title: Label


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	var wall := TextureRect.new()
	wall.texture = load(WALL) as Texture2D
	wall.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	wall.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	wall.modulate = Color(0.6, 0.6, 0.62)
	wall.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	wall.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(wall)
	var safe := SafeFrame.new()   # clear of the notch and the bars, centred, at most 1080 wide
	safe.pad = Vector4(8.0, 8.0, 8.0, 8.0)
	add_child(safe)
	_frame = Control.new()
	_frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	safe.add_child(_frame)
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_frame.add_child(_scroll)
	_page = Control.new()
	_page.name = "Page"
	_page.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.add_child(_page)
	altar = QuestAltar.new()
	altar.claim_pressed.connect(_claim_chest)
	_page.add_child(altar)
	_title = ArchiveArt.text("MILESTONES", 36, UiTokens.GOLD_LIGHT, false)
	UiTokens.style(_title, "title", UiTokens.GOLD_LIGHT)
	_title.add_theme_font_size_override("font_size", 36)
	_page.add_child(_title)
	_head = TabHeader.with_back("QUESTS", func() -> void: visible = false)
	_frame.add_child(_head)
	_purse = VBoxContainer.new()
	_frame.add_child(_purse)
	_wallet = CostChip.wallet(_purse, ["gold", "upgradeStones", "gems"])
	_frame.resized.connect(_place)
	visibility_changed.connect(func() -> void: get_tree().set_deferred("quit_on_go_back", not visible))   # Back leaves this screen, not the game
	refresh()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and is_visible_in_tree(): visible = false


func refresh() -> void:
	var sm: Node = get_tree().root.get_node("SaveManager")
	for cur: String in _wallet: (_wallet[cur] as CostChip).set_amount(Harvest.shown(cur, int(sm.call("get_currency", cur))))
	for c: QuestCard in tasks + miles: _page.remove_child(c); c.queue_free()
	tasks.clear()
	miles.clear()
	altar.refresh()
	for t: Dictionary in DailyTasks.list():
		tasks.append(QuestCard.new().show_task(t))
		_page.add_child(tasks[-1])
	var data: Dictionary = sm.get("data")
	for q: Dictionary in NextGoalBar.quests():
		var card: QuestCard = QuestCard.new().show_milestone(q, NextGoalBar.done(q, data), bool((data.get("claimedQuests", {}) as Dictionary).get(str(q["id"]), false)), _count(q, data))
		card.claim_pressed.connect(_claim_quest.bind(q))
		miles.append(card)
		_page.add_child(card)
	_place()


func _count(q: Dictionary, data: Dictionary) -> String:
	var have: int = -1
	match str(q.get("type", "")):
		"OWN_GEAR": have = (data.get("inventory", []) as Array).size()
		"WATCH_ADS": have = int((data.get("adMilestones", {}) as Dictionary).get("weeklyAdsWatched", 0))
	return "%d/%d" % [mini(have, int(q["target"])), int(q["target"])] if have >= 0 else ""


## TODAY shows the page from its top, MILESTONES brings them into sight.
func open_page(id: String) -> void:
	refresh()
	await get_tree().process_frame
	_scroll.scroll_vertical = int(_title.position.y) if id == "MILESTONES" else 0


func _place() -> void:
	var s: Vector2 = _frame.size
	if s.x < 300.0 or altar == null: return
	_head.position = Vector2(8.0, 14.0); _head.size = Vector2(s.x - 16.0, 130.0)
	_purse.position = Vector2(s.x * 0.5 - 340.0, 158.0); _purse.size = Vector2(680.0, 0.0)
	var top: float = 226.0
	_scroll.position = Vector2(0.0, top); _scroll.size = Vector2(s.x, s.y - top)
	var rows: int = ceili(float(miles.size()) / float(COLUMNS))
	var long: float = clampf((s.y - 1880.0) / 420.0, 0.0, 1.0)
	var task_h: float = lerpf(TASK_H.x, TASK_H.y, long)
	var mile_h: float = lerpf(MILE_H.x, MILE_H.y, long)
	var under: float = task_h + TITLE_H + float(rows) * (mile_h + GAP) + GAP
	var altar_h: float = maxf(ALTAR_MIN, _scroll.size.y - under)
	altar.position = Vector2.ZERO; altar.size = Vector2(s.x, altar_h)
	_row(tasks, tasks.size(), altar_h, task_h)
	_title.position = Vector2(EDGE + 14.0, altar_h + task_h + 6.0); _title.size = Vector2(s.x - 60.0, TITLE_H - 6.0)
	_row(miles, COLUMNS, altar_h + task_h + TITLE_H, mile_h)
	_page.custom_minimum_size = Vector2(0.0, altar_h + under - GAP)


func _row(cards: Array[QuestCard], columns: int, y: float, h: float) -> void:
	if cards.is_empty(): return
	var w: float = floorf((_frame.size.x - EDGE * 2.0 - GAP * float(columns - 1)) / float(columns))
	for i: int in range(cards.size()):
		cards[i].position = Vector2(EDGE + float(i % columns) * (w + GAP), y + floorf(float(i) / float(columns)) * (h + GAP))
		cards[i].size = Vector2(w, h)


func _claim_chest(i: int) -> void:
	var was: Dictionary = Harvest.purse()
	if not bool(DailyTasks.claim(i)["claimed"]): return
	refresh()
	altar.flash()
	Harvest.play(self, altar.chest_rect(), was, _wallet)


func _claim_quest(q: Dictionary) -> void:
	var sm: Node = get_tree().root.get_node("SaveManager")
	var data: Dictionary = sm.get("data")
	var claimed: Dictionary = data.get("claimedQuests", {})
	var qid: String = str(q.get("id", ""))
	if bool(claimed.get(qid, false)) or not NextGoalBar.done(q, data): return
	var was: Dictionary = Harvest.purse()
	var from: Rect2 = Harvest.rect_of(miles[NextGoalBar.quests().find(q)])
	claimed[qid] = true
	data["claimedQuests"] = claimed
	sm.call("add_currency", str(q.get("currency", "gold")), int(q.get("amount", 0)), true)
	refresh()
	Harvest.play(self, from, was, _wallet)
