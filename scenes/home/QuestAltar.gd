class_name QuestAltar
extends Control
## The upper part of the QUESTS screen: the day's chest on the candle plinth (the first that can be opened, else the next one), the day's points and
## when new tasks come, the three chests with their gifts at the side, and under the plinth CLAIM, or how many tasks are missing.

signal claim_pressed(chest: int)

const NAMES: Array[String] = ["FIRST CHEST", "SECOND CHEST", "LAST CHEST"]
const FOOT_H: float = 126.0
const WORDS_H: float = 124.0
const STEP: Vector2 = Vector2(244.0, 104.0)
const SHUT: Color = Color(0.5, 0.5, 0.56)

var at: int = 0   # the chest on the plinth
var claim_btn: SlateButton
var hint: Label

var _back: HomeDais
var _front: HomeDais
var _pic: TextureRect
var _name: Label
var _points: Label
var _steps: Array[Panel] = []
var _glow: Tween


func _init() -> void:
	name = "Altar"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_back = HomeDais.new(false)
	add_child(_back)
	_pic = UiKit.icon_rect("chest_gold", 320)
	_pic.name = "Chest"
	_pic.texture = UiKit.big_icon("chest_gold")
	add_child(_pic)
	_front = HomeDais.new(true)
	add_child(_front)
	_name = ArchiveArt.text("", 46, UiTokens.GOLD_LIGHT)
	UiTokens.style(_name, "title", UiTokens.GOLD_LIGHT)
	_name.add_theme_font_size_override("font_size", 46)
	add_child(_name)
	_points = ArchiveArt.text("", 26, UiKit.CREAM)
	add_child(_points)
	hint = ArchiveArt.text("", 30, UiKit.CREAM)
	hint.name = "Hint"
	add_child(hint)
	claim_btn = SlateButton.new().setup("CLAIM", "", "gold", 36)
	claim_btn.name = "ClaimChestBtn"
	claim_btn.pressed.connect(func() -> void: claim_pressed.emit(at))
	UiLive.shine(claim_btn)
	add_child(claim_btn)
	resized.connect(_place)


func _process(delta: float) -> void:
	_back.step(delta)
	_front.step(delta)


func refresh() -> void:
	var chests: Array = DailyTasks.chests()
	var states: Array[String] = []
	for i: int in range(chests.size()): states.append(DailyTasks.chest_state(i))
	at = states.find("ready")
	if at < 0: at = states.find("locked")
	var all: bool = at < 0
	if all: at = chests.size() - 1
	var pts: int = DailyTasks.points()
	var top: int = int((chests[-1] as Dictionary)["points"])
	var need: int = int((chests[at] as Dictionary)["points"])
	_name.text = "ALL CHESTS OPENED" if all else NAMES[mini(at, NAMES.size() - 1)]
	_points.text = "%s   •   %s" % [Loc.t("TODAY: %d / %d POINTS") % [mini(pts, top), top], Loc.t("NEW TASKS IN %s") % GameClock.span_text(GameClock.next_day_in(int(get_tree().root.get_node("SaveManager").call("get_now_unix"))))]
	_pic.self_modulate = Color.WHITE if states[at] == "ready" else SHUT if states[at] == "open" else Color(0.78, 0.78, 0.84)
	claim_btn.visible = states[at] == "ready"
	hint.visible = not claim_btn.visible
	hint.text = "COME BACK TOMORROW" if all else Loc.n("%d MORE TASK TO OPEN IT", "%d MORE TASKS TO OPEN IT", ceili(float(need - pts) / float(DailyTasks.points_each())))
	for s: Panel in _steps: remove_child(s); s.queue_free()
	_steps.clear()
	for i: int in range(chests.size()): _steps.append(_step(chests[i] as Dictionary, states[i]))
	_place()


## A chest was opened: a warm light over the plinth that dies away.
func flash() -> void:
	if _glow != null: _glow.kill()
	_pic.modulate = Color(2.0, 1.6, 1.2)
	_glow = create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_glow.tween_property(_pic, "modulate", Color.WHITE, 0.45)


func chest_rect() -> Rect2: return Harvest.rect_of(_pic)


func _step(c: Dictionary, state: String) -> Panel:
	var p := Panel.new()
	p.name = "Step"
	p.theme_type_variation = "Card"
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.self_modulate = QuestCard.LIT if state == "ready" else Color.WHITE
	add_child(p)
	var icon: TextureRect = UiKit.icon_rect("check" if state == "open" else "chest_gold", 60)
	icon.position = Vector2(16.0, 22.0); icon.size = Vector2(60.0, 60.0)
	if state == "locked": icon.modulate = SHUT
	p.add_child(icon)
	var chip: CostChip = CostChip.new().setup(str(c["currency"]), int(c["amount"]), 26, false, true)
	p.add_child(chip)
	chip.position = Vector2(86.0, (STEP.y - chip.get_combined_minimum_size().y) * 0.5)
	if state == "open": chip.modulate = Color(0.7, 0.7, 0.74)
	return p


func _place() -> void:
	if size.x < 300.0: return
	_name.position = Vector2(20.0, 0.0); _name.size = Vector2(size.x - 40.0, 64.0)
	_points.position = Vector2(20.0, 66.0); _points.size = Vector2(size.x - 40.0, 40.0)
	var foot: float = size.y - FOOT_H
	claim_btn.position = Vector2(size.x * 0.5 - 200.0, foot); claim_btn.size = Vector2(400.0, 108.0)
	hint.position = Vector2(20.0, foot); hint.size = Vector2(size.x - 40.0, 108.0)
	var room: float = foot - WORDS_H
	var gap: float = clampf((room - STEP.y * float(_steps.size())) / 4.0, 8.0, 24.0)
	var y: float = WORDS_H + (room - (STEP.y + gap) * float(_steps.size()) + gap) * 0.5
	for i: int in range(_steps.size()):
		_steps[i].position = Vector2(size.x - STEP.x - 8.0, y + float(i) * (STEP.y + gap)); _steps[i].size = STEP
	var k: float = clampf(room / 520.0, 0.7, 1.04)
	var feet := Vector2(size.x * 0.5 - 44.0 * minf(k, 1.0), foot - 112.0 * k)
	for d: HomeDais in [_back, _front]: d.place(feet, 1.08 * k)
	var side: float = clampf(feet.y - WORDS_H + 26.0 * k, 200.0, 340.0 * k)
	_pic.size = Vector2(side, side)
	_pic.position = Vector2(feet.x - side * 0.5, feet.y - side + 26.0 * k).round()
