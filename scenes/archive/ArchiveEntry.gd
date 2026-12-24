class_name ArchiveEntry
extends GearSheet
## The page of one enemy or hero in the ARCHIVE: it stands on the dais, its milestones with their Gold and Gems under it, then its story part by part
## (a part opens with its milestone) and, for an enemy, its attacks with a mark for every hit (gold: parry or dodge, red: dodge only). The foot has the arrows
## to the next open page and CLAIM, which takes every waiting reward of the page.

const ACTOR_SCENE: PackedScene = preload("res://scenes/battle/UnitActor.tscn")
const STAGE_H: float = 470.0
const MOVES_GOAL: int = 1   # the attacks open with the second milestone

var section: String = "MONSTERS"
var id: String = ""
var claim_btn: SlateButton

var _stage: Control
var _actor: UnitActor
var _anchor: Node2D
var _back: HomeScenery
var _front: HomeScenery
var _goals: HBoxContainer
var _level_bar: LevelBar
var _gifts: HBoxContainer   # a hero: the gifts of the milestone levels
var _read: VBoxContainer
var _scroll: StoneScroll
var _badge: Control
var _who: Label


func open_for(new_section: String, new_id: String) -> void:
	section = new_section
	_build_screen("")
	_build_stage()
	_goals = HBoxContainer.new()
	_goals.add_theme_constant_override("separation", 10)
	body.add_child(_goals)
	if section == "HEROES":
		_level_bar = LevelBar.make(30, 26.0, true)
		body.add_child(_level_bar)
		_gifts = HBoxContainer.new()
		_gifts.name = "Gifts"
		_gifts.add_theme_constant_override("separation", 10)
		body.add_child(_gifts)
	_read = VBoxContainer.new()
	_read.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_read.mouse_filter = Control.MOUSE_FILTER_PASS
	_read.add_theme_constant_override("separation", 10)
	_scroll = StoneScroll.make(_read)
	body.add_child(_scroll)
	var foot := HBoxContainer.new()
	foot.add_theme_constant_override("separation", 14)
	body.add_child(foot)
	for a: Button in [HomeChrome.arrow(-1, "PrevBtn"), HomeChrome.arrow(1, "NextBtn")]:
		var dir: int = -1 if a.name == &"PrevBtn" else 1
		a.custom_minimum_size = Vector2(110.0, 104.0)
		a.disabled = _open_ids().size() < 2
		a.pressed.connect(_turn.bind(dir))
		foot.add_child(a)
	claim_btn = _button("CLAIM", "play", 104.0, "gift")
	claim_btn.name = "ClaimBtn"
	claim_btn.pressed.connect(_on_claim)
	foot.add_child(claim_btn)
	foot.move_child(claim_btn, 1)
	show_page(new_id)


func _build_stage() -> void:
	_stage = Control.new()
	_stage.name = "Stage"
	_stage.custom_minimum_size = Vector2(0.0, STAGE_H)
	_stage.clip_contents = true
	_stage.mouse_filter = Control.MOUSE_FILTER_IGNORE
	body.add_child(_stage)
	_back = HomeScenery.new()
	_stage.add_child(_back)
	_anchor = Node2D.new()
	_stage.add_child(_anchor)
	_actor = ACTOR_SCENE.instantiate() as UnitActor
	_anchor.add_child(_actor)
	_front = HomeScenery.new()
	_front.front = true
	_stage.add_child(_front)
	_who = ArchiveArt.text("", 26, UiKit.CYAN)
	_who.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	_who.offset_bottom = 40.0
	_stage.add_child(_who)
	_stage.resized.connect(_place)


func _place() -> void:
	var at := Vector2(_stage.size.x * 0.5, STAGE_H - 62.0)
	var none: Array[Vector2] = []
	var k: float = 1.0
	if section == "MONSTERS": k = float(ArchiveBook.monster(id).get("show", 1.0))
	_anchor.position = at - Vector2(0.0, 6.0)
	_anchor.scale = Vector2(k, k)
	_back.place(at, 1.1, none)
	_front.place(at, 1.1, none)


func show_page(new_id: String) -> void:
	id = new_id
	var unit: Dictionary = ArchiveBook.unit(section, id)
	var rank: String = str(unit.get("rank", "B"))
	title_lbl.text = Loc.up(str(unit.get("name", "")))
	UiKit.fit_font(title_lbl, 700.0, 40, 26)
	_who.text = str(unit.get("archetype", "")) if section == "HEROES" else str(unit.get("title", {"B": "NORMAL ENEMY", "A": "ELITE", "S": "BOSS"}.get(rank, "")))
	if _badge != null: _badge.queue_free()
	_badge = RankStyle.badge(rank, false, 56.0)
	_badge.position = Vector2(8.0, 8.0)
	_stage.add_child(_badge)
	_actor.setup_unit(id, section == "HEROES", false)
	_place()
	_scroll.scroll_vertical = 0
	refresh()


func refresh() -> void:
	for box: Node in [_goals, _read]:
		for c: Node in box.get_children():
			box.remove_child(c)
			c.queue_free()
	var list: Array = ArchiveBook.goals(section, id)
	for i: int in range(list.size()): _goals.add_child(_goal(i, list[i] as Dictionary))
	if section == "HEROES": _refresh_gifts()
	_story(list)
	if section == "MONSTERS": _moves(list)
	var ready: bool = ArchiveBook.is_waiting(section, id)
	claim_btn.disabled = not ready
	claim_btn.label.text = "CLAIM" if ready else "NO REWARD YET"


## A milestone: what it asks, how far it is, what it pays; gold while it waits to be claimed, a check once it is.
func _goal(i: int, goal: Dictionary) -> PanelContainer:
	var claimed: bool = ArchiveBook.is_claimed(id, i)
	var reached: bool = ArchiveBook.is_reached(id, goal)
	var ask: Label = ArchiveArt.text(ArchiveBook.goal_text(goal), 22, UiKit.GOLD if reached else UiKit.CREAM, true, true)
	ask.custom_minimum_size = Vector2(0.0, 60.0)
	return _cell("Goal%d" % i, reached and not claimed, claimed, [ask, ArchiveArt.reward(goal, claimed),
		ArchiveArt.text(Loc.t("CLAIMED") if claimed else "%d / %d" % [ArchiveBook.progress(id, goal), int(goal.get("need", 1))], 20, Color("9fe08a") if claimed else UiKit.CYAN)], 188.0)


func _refresh_gifts() -> void:
	_level_bar.show_xp(HeroLevels.progress(id))
	for c: Node in _gifts.get_children():
		_gifts.remove_child(c)
		c.queue_free()
	for v: Variant in HeroLevels.gifts():
		var g: Dictionary = v as Dictionary
		_gifts.add_child(_cell("Gift_%d" % int(g["level"]), HeroLevels.is_ready(id, g), HeroLevels.is_paid(id, g), [
			ArchiveArt.text(Loc.t("LEVEL %d") % int(g["level"]), 22, UiKit.GOLD if HeroLevels.level(id) >= int(g["level"]) else UiKit.CREAM), ArchiveArt.reward(g, HeroLevels.is_paid(id, g))], 134.0))


## A framed box of the page: gold while it waits to be claimed, green once it is.
func _cell(node_name: String, ready_now: bool, claimed: bool, lines: Array[Control], min_h: float) -> PanelContainer:
	var p := PanelContainer.new()
	p.name = node_name
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.custom_minimum_size = Vector2(0.0, min_h)
	var box: ChamferBox = RankStyle.frame(Color("f2c44a") if ready_now else (Color("5fae5a") if claimed else RankStyle.NONE))
	box.content_margin_left = 8.0; box.content_margin_right = 8.0; box.content_margin_top = 10.0; box.content_margin_bottom = 10.0
	p.add_theme_stylebox_override("panel", box)
	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 2)
	p.add_child(vb)
	for c: Control in lines: vb.add_child(c)
	return p


func _story(list: Array) -> void:
	_read.add_child(_heading("STORY"))
	var parts: Array = ArchiveBook.parts(section, id)
	for i: int in range(parts.size()):
		var part: Dictionary = parts[i] as Dictionary
		var goal: Dictionary = list[mini(i, list.size() - 1)] as Dictionary
		if ArchiveBook.is_reached(id, goal):
			_read.add_child(ArchiveArt.text(str(part.get("title", "")), 34, UiKit.GOLD, false, true))
			_read.add_child(ArchiveArt.text(str(part.get("text", "")), 30, UiKit.CREAM, false, true))
		else: _read.add_child(ArchiveArt.locked(goal))
		_read.add_child(_gap(10.0))


func _moves(list: Array) -> void:
	_read.add_child(_heading("ATTACKS"))
	var goal: Dictionary = list[MOVES_GOAL] as Dictionary
	if not ArchiveBook.is_reached(id, goal):
		_read.add_child(ArchiveArt.locked(goal))
		return
	_read.add_child(ArchiveArt.text("Gold mark: parry or dodge. Red mark: dodge only.", 26, UiKit.CYAN, false, true))
	if JSON.stringify(ArchiveBook.unit(section, id).get("attacks", [])).contains("\"canDodge\":false"): _read.add_child(ArchiveArt.text("Hollow gold mark: parry only.", 26, UiKit.CYAN, false, true))
	var seen: Array[String] = []
	for v: Variant in ArchiveBook.unit(section, id).get("attacks", []) as Array:
		var atk: Dictionary = v as Dictionary
		if seen.has(str(atk.get("name", ""))): continue
		seen.append(str(atk.get("name", "")))
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 14)
		row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(ArchiveArt.text(str(atk.get("name", "")), 30, UiKit.CREAM, false, true))
		row.add_child(HitMarks.new(atk.get("hits", []) as Array))
		_read.add_child(row)


func _heading(txt: String) -> Label:
	return ArchiveArt.text(txt, 38, UiKit.EMBER, false)


func _gap(h: float) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(0.0, h)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


func _open_ids() -> Array[String]:
	return ArchiveBook.ids(section).filter(func(x: String) -> bool: return ArchiveBook.is_open(section, x))


func _turn(dir: int) -> void:
	var list: Array[String] = _open_ids()
	show_page(list[posmod(list.find(id) + dir, list.size())])


func _on_claim() -> void:
	var paid: Dictionary = ArchiveBook.claim(section, id)
	if int(paid["gold"]) + int(paid["gems"]) <= 0: return
	refresh()
