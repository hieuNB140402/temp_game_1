class_name StoryDialog
extends GearBoard
## The story of the hero on show (heroes.json `story`: a title and its parts; PLAN Task 20.106): an old paper that rises from the foot of the HERO screen, one part
## at a time, and a wax seal for each part to turn to it. A part opens with its milestone of the ARCHIVE (ArchiveBook); a shut one shows what opens it.

const NUMERALS: Array[String] = ["I", "II", "III", "IV", "V", "VI"]
const TOP: float = 206.0      # the two titles
const FOOT: float = 184.0     # the seals
const TEXT_MIN: float = 380.0
const EDGE: float = 84.0
const SEAL: float = 104.0
const SEAL_STEP: float = 122.0
const TEXT_PX: int = 42

var part: int = 0

var _hero: Dictionary = {}
var _paper: NinePatchRect
var _card: Control
var _lines: Control


func open_for(hero: Dictionary) -> void:
	_hero = hero
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	tall = get_viewport_rect().size.y >= TALL
	_make_dim()
	dim.color.a = 0.6
	dim.gui_input.connect(func(ev: InputEvent) -> void:
		if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed: close())
	var frame := SafeFrame.new()
	frame.pad = Vector4(14.0, 24.0, 14.0, 14.0)
	add_child(frame)
	var low := VBoxContainer.new()   # keeps the paper at the foot
	low.mouse_filter = Control.MOUSE_FILTER_IGNORE
	low.alignment = BoxContainer.ALIGNMENT_END
	frame.add_child(low)
	_card = Control.new()
	_card.name = "Card"
	low.add_child(_card)
	_paper = ArchivePaper.make()
	_card.add_child(_paper)
	_lines = Control.new()
	_lines.name = "Lines"
	_lines.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card.add_child(_lines)
	_card.resized.connect(refresh)
	for i: int in range(((hero.get("story", {}) as Dictionary).get("parts", []) as Array).size()):
		if ArchiveBook.is_reached(str(hero.get("id", "")), _goal(str(hero.get("id", "")), i)):
			part = i   # the first part that is open
			break
	refresh()
	UiMotion.fade_in(self, 0.15)


func refresh() -> void:
	ScenePage.clear(_lines)
	var s: Vector2 = _card.size
	if s.x < 300.0: return
	var tallest: float = TOP + _longest(s.x - EDGE * 2.0) + FOOT
	if absf(s.y - tallest) > 1.0:   # the paper is as long as his longest part needs, so the seals keep their place
		_card.custom_minimum_size.y = tallest
		return
	ArchivePaper.fit(_paper, Rect2(Vector2.ZERO, s))
	var story: Dictionary = _hero.get("story", {}) as Dictionary
	var parts: Array = story.get("parts", []) as Array
	var id: String = str(_hero.get("id", ""))
	var w: float = s.x - EDGE * 2.0
	ArchivePaper.ink(_lines, str(story.get("title", "")), 30, Rect2(EDGE, 56.0, w, 44.0))
	var foot: float = s.y - 170.0
	var room := Rect2(EDGE, TOP, w, s.y - TOP - FOOT)
	var goal: Dictionary = _goal(id, part)
	if ArchiveBook.is_reached(id, goal):
		var p: Dictionary = parts[part] as Dictionary
		ArchivePaper.ink(_lines, str(p.get("title", "")), 60, Rect2(EDGE, 108.0, w, 82.0), ArchivePaper.RED, true).name = "PartTitle"
		ArchivePaper.passage(_lines, str(p.get("text", "")), TEXT_PX, room).name = "Passage"
	else:
		ScenePage.pic(_lines, "lock", 150.0, Vector2(s.x * 0.5 - 75.0, room.get_center().y - 150.0))
		ArchivePaper.ink(_lines, Loc.t("Opens at: %s") % ArchiveBook.goal_text(goal), 38, Rect2(EDGE, room.get_center().y + 24.0, w, 56.0), ArchivePaper.RED).name = "Goal"
	for i: int in range(parts.size()): _seal(i, ArchiveBook.is_reached(id, _goal(id, i)), Vector2(EDGE - 8.0 + float(i) * SEAL_STEP, foot + 8.0))
	var x: SlateButton = SlateButton.new().setup("X", "", "danger", 34)
	x.name = "CloseBtn"
	x.pressed.connect(close)
	ScenePage.put(_lines, x, Rect2(s.x - EDGE + 20.0 - FOOT_H, foot, FOOT_H, FOOT_H))


## The height of the longest part in ink, a line to spare.
func _longest(w: float) -> float:
	var h: float = TEXT_MIN
	var font: Font = _paper.get_theme_font("font", "Label")
	for p: Variant in ((_hero.get("story", {}) as Dictionary).get("parts", []) as Array):
		h = maxf(h, font.get_multiline_string_size(tr(str((p as Dictionary)["text"])), HORIZONTAL_ALIGNMENT_LEFT, w, TEXT_PX).y + 40.0)
	return ceilf(h / 4.0) * 4.0


func _goal(id: String, i: int) -> Dictionary:
	var goals: Array = ArchiveBook.goals("HEROES", id)
	return goals[mini(i, goals.size() - 1)] as Dictionary


func _seal(i: int, known: bool, at: Vector2) -> void:
	var b: Button = ScenePage.tap("Part%d" % (i + 1), "a seal: opens this part of the story", read_part.bind(i))
	ScenePage.put(_lines, b, Rect2(at, Vector2(SEAL, SEAL)))
	b.add_child(ArchivePaper.art("SEAL" if i == part else "SEAL_OFF"))
	if known: ScenePage.put(b, ArchiveArt.text(NUMERALS[i], 36, UiKit.CREAM if i == part else Color("e6cb9c")), Rect2(0.0, 0.0, 100.0, 98.0))
	else: ScenePage.pic(b, "lock", 44.0, Vector2(28.0, 26.0))


func read_part(i: int) -> void:
	part = i
	refresh()
