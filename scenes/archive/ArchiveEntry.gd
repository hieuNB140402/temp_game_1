class_name ArchiveEntry
extends ArchivePage
## The page of one enemy or hero in the ARCHIVE, one paper on the wall: the figure in its window, the milestones on a line with what they pay, the story a part at
## a time (a wax seal for each part; a part opens with its milestone), then the attacks of an enemy with a mark for every hit, or the level of a hero and his
## gifts. A tap on a milestone or gift that waits takes that one; the foot has the arrows to the next open page and CLAIM ALL, which takes the rest.

const MOVES_GOAL: int = 1   # the attacks open with the second milestone
const EDGE: float = 48.0
const WIN_MIN: float = 380.0
const WIN_MAX: float = 760.0
const MOVE_H: float = 66.0
const STORY_H: float = 452.0   # the title, a passage and the seals
const ICONS: Dictionary = {"met": "scroll", "open": "helmet", "kills": "skull", "wins": "swords", "skills": "skills_up"}
const NUMERALS: Array[String] = ["I", "II", "III", "IV", "V", "VI"]

var section: String = "MONSTERS"
var id: String = ""
var claim_btn: SlateButton
var part: int = 0   # the part of the story that is open

var _sheet: Control
var _paper: NinePatchRect
var _stage: ArchiveStage
var _lines: Control   # all that is written under the window
var _drawn: Vector2 = Vector2.ZERO


func open_for(new_section: String, new_id: String) -> void:
	section = new_section
	_build_page(" ", ArchivePaper.WOOD, Color(0.95, 0.95, 0.95))
	_sheet = Control.new()
	_sheet.name = "Sheet"
	_sheet.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_sheet.mouse_filter = Control.MOUSE_FILTER_IGNORE
	body.add_child(_sheet)
	_paper = ArchivePaper.make()
	_sheet.add_child(_paper)
	_stage = ArchiveStage.new()
	_sheet.add_child(_stage)
	_lines = Control.new()
	_lines.name = "Lines"
	_lines.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_sheet.add_child(_lines)
	var foot := HBoxContainer.new()
	foot.add_theme_constant_override("separation", 14)
	body.add_child(foot)
	for a: Button in [HomeChrome.arrow(-1, "PrevBtn"), HomeChrome.arrow(1, "NextBtn")]:
		var dir: int = -1 if a.name == &"PrevBtn" else 1
		a.custom_minimum_size = Vector2(110.0, 110.0)
		a.disabled = _open_ids().size() < 2
		a.pressed.connect(_turn.bind(dir))
		foot.add_child(a)
	claim_btn = _button("CLAIM ALL", "play", 110.0, "gift")
	claim_btn.name = "ClaimBtn"
	claim_btn.label.add_theme_font_override("font", UiTokens.title_font())
	claim_btn.label.add_theme_font_size_override("font_size", 46)
	claim_btn.pressed.connect(func() -> void: _take({}, claim_btn))
	foot.add_child(claim_btn)
	foot.move_child(claim_btn, 1)
	show_page(new_id)
	_sheet.resized.connect(func() -> void: if _sheet.size != _drawn: refresh())


func show_page(new_id: String) -> void:
	id = new_id
	part = 0
	title_lbl.text = Loc.up(str(ArchiveBook.unit(section, id).get("name", "")))
	UiKit.fit_font(title_lbl, 600.0, UiTokens.FS_TITLE, 30)
	_stage.show_unit(section, id)
	refresh()


func refresh() -> void:
	claim_btn.disabled = not ArchiveBook.is_waiting(section, id)
	_drawn = _sheet.size
	ScenePage.clear(_lines)
	if _sheet.size.x < 300.0: return
	var w: float = _sheet.size.x
	var hero: bool = section == "HEROES"
	var moves: Array[Dictionary] = _attacks()
	var goals_h: float = 262.0 if hero else 208.0
	var told: bool = hero or ArchiveBook.is_reached(id, ArchiveBook.goals(section, id)[MOVES_GOAL] as Dictionary)
	var last_h: float = 240.0 if hero else (60.0 + ceilf(float(moves.size()) / 2.0) * MOVE_H if told else 164.0)
	var rest: float = _sheet.size.y - EDGE * 2.0 - goals_h - STORY_H - last_h - 20.0
	var win: float = clampf(rest, WIN_MIN, WIN_MAX)
	var spare: float = maxf(0.0, rest - win)   # a very long phone: room for larger writing
	ArchivePaper.fit(_paper, Rect2(0.0, 0.0, w, _sheet.size.y))
	_stage.position = Vector2(EDGE, EDGE); _stage.size = Vector2(w - EDGE * 2.0 - 4.0, win)
	var y: float = EDGE + win + 20.0
	_goals(Rect2(56.0, y, w - 116.0, goals_h)); y += goals_h
	_story(Rect2(64.0, y, w - 132.0, STORY_H + spare)); y += STORY_H + spare
	ArchivePaper.rule(_lines, Rect2(64.0, y - 6.0, w - 132.0, 4.0))
	if hero: _gifts(Rect2(56.0, y, w - 116.0, last_h))
	else: _moves(Rect2(64.0, y, w - 132.0, last_h), moves)


# --- the milestones ---------------------------------------------------------------

## On a line: green with a check once paid, gold with a gift while it waits, else what it counts; how far it is and what it pays under it.
func _goals(r: Rect2) -> void:
	var list: Array = ArchiveBook.goals(section, id)
	var step: float = r.size.x / float(list.size())
	var reached: int = 0
	for g: Variant in list: reached += 1 if ArchiveBook.is_reached(id, g as Dictionary) else 0
	var from: float = r.position.x + step * 0.5
	var cord := ColorRect.new(); cord.color = ArchivePaper.INK; cord.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ScenePage.put(_lines, cord, Rect2(from, r.position.y + 40.0, r.size.x - step, 8.0))
	var gone := ColorRect.new(); gone.color = Color("b3261e"); gone.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ScenePage.put(_lines, gone, Rect2(from, r.position.y + 40.0, step * float(maxi(0, reached - 1)), 8.0))
	for i: int in ArchiveBook.waiting(section, id): _light(Rect2(from + step * float(i) - 44.0, r.position.y, 88.0, 88.0))
	for i: int in range(list.size()):
		var g: Dictionary = list[i] as Dictionary
		var claimed: bool = ArchiveBook.is_claimed(id, i)
		var ready_now: bool = ArchiveBook.is_reached(id, g) and not claimed
		var x: float = from + step * float(i)
		var stud: Panel = _stud("Goal%d" % i, ready_now, claimed, Rect2(x - 44.0, r.position.y, 88.0, 88.0))
		ScenePage.pic(stud, "check" if claimed else ("gift" if ready_now else str(ICONS.get(str(g.get("type", "")), "skull"))), 60.0, Vector2(14.0, 14.0))
		ArchivePaper.ink(_lines, "%d / %d" % [ArchiveBook.progress(id, g), int(g.get("need", 1))], 30, Rect2(x - step * 0.5, r.position.y + 90.0, step, 42.0))
		_pay(g, claimed, Rect2(x - step * 0.5, r.position.y + 134.0, step, r.size.y - 146.0))
		if ready_now: _takes(stud, {"goal": i}, Rect2(x - step * 0.5, r.position.y - 14.0, step, r.size.y))


## The light behind what can be taken now.
func _light(r: Rect2) -> void: ScenePage.put(_lines, WarmLight.new(), r.grow(-6.0))


func _stud(node_name: String, ready_now: bool, claimed: bool, r: Rect2) -> Panel:
	var p := Panel.new()
	p.name = node_name
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var box: ChamferBox = RankStyle.frame(Color("ffd35c") if ready_now else (Color("5fae5a") if claimed else RankStyle.NONE))
	box.fill_top = Color("a8621a") if ready_now else (Color("16261a") if claimed else Color("1d1f26")); box.fill_bottom = Color("4a2208") if ready_now else Color("0c0d11")
	p.add_theme_stylebox_override("panel", box)
	ScenePage.put(_lines, p, r)
	if ready_now: RedDot.on(p, true)
	return p


## A finger's room over something that waits: a tap takes this one (`one` as in ArchiveBook.claim). The box under it darkens while it is held.
func _takes(box: Panel, one: Dictionary, r: Rect2) -> void:
	var b: Button = ScenePage.tap("Take_%s" % box.name, "takes this one reward", func() -> void: _take(one, box))
	UiPress.face(b, box)
	ScenePage.put(_lines, b, r)


## Gold and Gems: beside each other where there is room, else one over the other.
func _pay(g: Dictionary, paid: bool, r: Rect2) -> void:
	var row: BoxContainer = HBoxContainer.new() if r.size.x > 260.0 else VBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 6)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for c: String in ["gold", "gems"]:
		if int(g.get(c, 0)) <= 0: continue
		var chip: CostChip = CostChip.new().setup(c, int(g[c]), 24)
		chip.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		row.add_child(chip)
	if paid: row.modulate = Color(0.62, 0.6, 0.58)
	ScenePage.put(_lines, row, r)


# --- the story ----------------------------------------------------------------------

func _story(r: Rect2) -> void:
	var parts: Array = ArchiveBook.parts(section, id)
	var list: Array = ArchiveBook.goals(section, id)
	var goal: Dictionary = list[mini(part, list.size() - 1)] as Dictionary
	var room := Rect2(r.position + Vector2(0.0, 72.0), Vector2(r.size.x, r.size.y - 72.0 - 130.0))
	if ArchiveBook.is_reached(id, goal):
		var p: Dictionary = parts[part] as Dictionary
		ArchivePaper.ink(_lines, str(p.get("title", "")), 48, Rect2(r.position, Vector2(r.size.x, 68.0)), ArchivePaper.RED, true)
		ArchivePaper.passage(_lines, str(p.get("text", "")), clampi(34 + roundi((r.size.y - STORY_H) / 24.0), 34, 42), room).name = "Passage"
	else:
		ScenePage.pic(_lines, "lock", 120.0, Vector2(r.get_center().x - 60.0, room.get_center().y - 100.0))
		ArchivePaper.ink(_lines, ArchiveBook.goal_text(goal), 34, Rect2(r.position.x, room.get_center().y + 30.0, r.size.x, 50.0), ArchivePaper.RED)
	var step: float = 128.0
	for i: int in range(parts.size()):
		var known: bool = ArchiveBook.is_reached(id, list[mini(i, list.size() - 1)] as Dictionary)
		var b: Button = ScenePage.tap("Part%d" % (i + 1), "a seal: opens this part of the story", _read_part.bind(i))
		ScenePage.put(_lines, b, Rect2(r.get_center().x + (float(i) - float(parts.size()) * 0.5) * step + 12.0, r.end.y - 114.0, 104.0, 104.0))
		b.add_child(ArchivePaper.art("SEAL" if i == part else "SEAL_OFF"))
		if known:
			var n: Label = ArchiveArt.text(NUMERALS[i], 36, UiKit.CREAM if i == part else Color("e6cb9c"))
			ScenePage.put(b, n, Rect2(0.0, 0.0, 100.0, 98.0))
		else: ScenePage.pic(b, "lock", 44.0, Vector2(28.0, 26.0))


func _read_part(i: int) -> void:
	part = i
	refresh()


# --- the attacks, or the levels -----------------------------------------------------

func _attacks() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if section == "HEROES": return out
	var seen: Array[String] = []
	for v: Variant in ArchiveBook.unit(section, id).get("attacks", []) as Array:
		var n: String = str((v as Dictionary).get("name", ""))
		if seen.has(n): continue
		seen.append(n)
		out.append(v as Dictionary)
	return out


func _moves(r: Rect2, list: Array[Dictionary]) -> void:
	var goal: Dictionary = ArchiveBook.goals(section, id)[MOVES_GOAL] as Dictionary
	if not ArchiveBook.is_reached(id, goal):
		ScenePage.pic(_lines, "lock", 84.0, Vector2(r.get_center().x - 42.0, r.get_center().y - 74.0))
		ArchivePaper.ink(_lines, ArchiveBook.goal_text(goal), 32, Rect2(r.position.x, r.get_center().y + 14.0, r.size.x, 46.0), ArchivePaper.RED)
		return
	var parry: String = "act_parry"
	var dodge: String = "act_dodge"
	var legend: Array = [[{"canParry": true}, [parry, dodge]], [{"canParry": false}, [dodge]]]   # what a mark means: which answers it takes
	var key := HBoxContainer.new()
	key.name = "Key"
	key.alignment = BoxContainer.ALIGNMENT_CENTER
	key.add_theme_constant_override("separation", 6)
	key.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for l: Array in legend:
		key.add_child(HitMarks.new([l[0]]))
		for icon: String in l[1] as Array:
			var pic: TextureRect = UiKit.icon_rect(icon, 44)
			pic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			key.add_child(pic)
		var gap := Control.new(); gap.custom_minimum_size.x = 40.0; key.add_child(gap)
	ScenePage.put(_lines, key, Rect2(r.position.x, r.position.y + 4.0, r.size.x, 50.0))
	var half: float = r.size.x * 0.5
	for i: int in range(list.size()):
		var at := Vector2(r.position.x + half * float(i % 2), r.position.y + 58.0 + MOVE_H * floorf(float(i) / 2.0))
		var marks := HitMarks.new(list[i].get("hits", []) as Array)
		var wide: float = marks.custom_minimum_size.x
		ScenePage.put(_lines, marks, Rect2(at + Vector2(half - 20.0 - wide, 10.0), marks.custom_minimum_size))
		ArchivePaper.ink(_lines, str(list[i].get("name", "")), 32, Rect2(at, Vector2(half - 30.0 - wide, 62.0)), ArchivePaper.INK, false, false)


## The way to the next level and the gifts of the milestone levels.
func _gifts(r: Rect2) -> void:
	var bar: LevelBar = LevelBar.make(30, 26.0, true)
	ScenePage.put(_lines, bar, Rect2(r.position.x + 8.0, r.position.y + 6.0, r.size.x - 16.0, 48.0))
	bar.show_xp(HeroLevels.progress(id))
	for l: Label in [bar.level_lbl, bar.count_lbl]:
		l.add_theme_color_override("font_color", ArchivePaper.INK)
		l.add_theme_constant_override("outline_size", 0)
		l.add_theme_color_override("font_shadow_color", Color(1.0, 0.93, 0.75, 0.3))
	var list: Array = HeroLevels.gifts()
	var step: float = r.size.x / float(maxi(1, list.size()))
	var places: Array[Rect2] = []
	for i: int in range(list.size()):
		places.append(Rect2(r.position.x + step * float(i) + 7.0, r.position.y + 66.0, step - 14.0, 154.0))
		if HeroLevels.is_ready(id, list[i] as Dictionary): _light(places[i])
	for i: int in range(list.size()):
		var g: Dictionary = list[i] as Dictionary
		var paid: bool = HeroLevels.is_paid(id, g)
		var ready_now: bool = HeroLevels.is_ready(id, g)
		var wide: float = places[i].size.x
		var box: Panel = _stud("Gift_%d" % int(g["level"]), ready_now, paid, places[i])
		var lv: Label = ArchiveArt.text(str(int(g["level"])), 38 if ready_now else 34, Color("fff0c2") if ready_now else Color(0.62, 0.62, 0.68))
		ScenePage.put(box, lv, Rect2(0.0, 8.0, wide, 46.0))
		if paid: ScenePage.pic(box, "check", 60.0, Vector2(wide * 0.5 - 30.0, 70.0))   # what was taken needs no more words
		else: ScenePage.put(box, ArchiveArt.reward(g, not ready_now), Rect2(0.0, 60.0, wide, 88.0))
		if ready_now: _takes(box, {"level": int(g["level"])}, places[i].grow(7.0))


# --- the foot -----------------------------------------------------------------------

func _open_ids() -> Array[String]:
	return ArchiveBook.ids(section).filter(func(x: String) -> bool: return ArchiveBook.is_open(section, x))


func _turn(dir: int) -> void:
	var list: Array[String] = _open_ids()
	show_page(list[posmod(list.find(id) + dir, list.size())])


## Takes all that waits ({}) or `one`; it flies out of `from`.
func _take(one: Dictionary, from: Control) -> void:
	var was: Dictionary = Harvest.purse()
	var at: Rect2 = Harvest.rect_of(from)
	var paid: Dictionary = ArchiveBook.claim(section, id, one)
	if int(paid["gold"]) + int(paid["gems"]) <= 0: return
	refresh()
	Harvest.play(self, at, was)
