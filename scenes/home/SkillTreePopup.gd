class_name SkillTreePopup
extends Control
## The skill screen of one hero (layout A of 2026-12-25): the wallet and the title, the skill on show as a poster, what can be done with
## it (open it, or take it along / out and level it up; the price is in the button), the whole tree as pictures, and the loadout below.
## Parts: SkillTreeHead (wallet, the name of the hero), PassiveBar (what the hero is by nature), SkillTreeDetail (the poster), SkillActions (the buttons), SkillCard (one picture),
## SkillSlot (one place of the loadout), SkillMarks (level stones, pennant), SkillTreeArt (rims, links).

signal closed

const SLOTS_H: float = 200.0
const SLOTS_MAX: float = 236.0
const CARD: Vector2 = Vector2(236.0, 214.0)   # a skill of the tree, the same everywhere
const LINK_H: float = 28.0
const LINK_MORE: float = 60.0         # how much longer a link gets when there is still room
const EDGE: float = 12.0              # room for the glow of a picked picture
const TOP: float = RedDot.OVER        # and above the first row for the red dots

var hero_id: String = ""
var _sel: String = ""
var _calling: bool = false            # an empty slot was tapped: the skills that can go in it are lit
var _node_btns: Dictionary = {}
var _head: SkillTreeHead
var _loadout_row: HBoxContainer
var _tree_scroll: StoneScroll
var _tree_area: Control
var _lines: Control
var _detail: SkillTreeDetail
var _nature: PassiveBar
var _column: VBoxContainer
var _actions: SkillActions


func open_for(new_hero_id: String) -> void:
	hero_id = new_hero_id
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var nodes: Array = _tree().get("nodes", []) as Array
	var waits: Array[String] = HeroWaits.skills(hero_id)
	if not nodes.is_empty(): _sel = str((nodes[0] as Dictionary)["id"]) if waits.is_empty() else waits[0]   # what the red dot outside called for is on show
	_build()
	_refresh()
	UiTap.view(self)
	for i: int in range(3): await get_tree().process_frame   # the tree has its size now
	if is_inside_tree(): _show_node(_sel)


func _stm() -> Node:
	return get_tree().root.get_node("SkillTreeManager")


func _dm() -> Node:
	return get_tree().root.get_node("DataManager")


func _sm() -> Node:
	return get_tree().root.get_node("SaveManager")


func _tree() -> Dictionary:
	return _stm().call("get_tree_def", hero_id) as Dictionary


func _build() -> void:
	var wall := TextureRect.new()
	wall.texture = load("res://assets/sprites/backgrounds/bg_home.png") as Texture2D
	wall.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	wall.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	wall.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	wall.modulate = Color(0.42, 0.4, 0.46)
	wall.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(wall)
	var frame := SafeFrame.new()   # clear of the notch and the bars, centred, at most 1080 wide
	frame.pad = Vector4(18.0, 14.0, 18.0, 18.0)
	add_child(frame)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 12)
	frame.add_child(vb)
	_column = vb
	vb.resized.connect(_share_height)
	var hero: Dictionary = _dm().call("get_hero", hero_id) as Dictionary
	_head = SkillTreeHead.new()
	_head.setup(str(hero.get("name", "")))
	_head.back_pressed.connect(_on_close)
	vb.add_child(_head)
	_nature = PassiveBar.make(hero)
	_nature.pressed.connect(func() -> void:
		var d := PassiveDialog.new()
		add_child(d); d.open_for(hero))
	vb.add_child(_nature)
	_detail = SkillTreeDetail.new()
	vb.add_child(_detail)
	_actions = SkillActions.new()
	_actions.unlock.connect(_on_unlock); _actions.equip.connect(_on_equip); _actions.level_up.connect(_on_level_up)
	vb.add_child(_actions)
	_tree_scroll = StoneScroll.make()
	_tree_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(_tree_scroll)
	_tree_area = Control.new()
	_tree_area.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tree_area.mouse_filter = Control.MOUSE_FILTER_PASS
	_tree_scroll.add_child(_tree_area)
	_lines = Control.new()
	_lines.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_lines.draw.connect(_draw_lines)
	_tree_area.add_child(_lines)
	_tree_scroll.resized.connect(_place_nodes)
	_loadout_row = HBoxContainer.new()
	_loadout_row.custom_minimum_size = Vector2(0.0, SLOTS_H)
	_loadout_row.add_theme_constant_override("separation", 10)
	vb.add_child(_loadout_row)


## What a longer screen has over is shared out in turn: the whole tree without scrolling, the passive's words, a larger picture, higher slots.
func _share_height() -> void:
	var gap: float = float(_column.get_theme_constant("separation"))
	var spare: float = _column.size.y - _head.get_combined_minimum_size().y - PassiveBar.H - SkillTreeDetail.H - SkillActions.H - SLOTS_H - gap * 5.0
	spare -= float(_rows()) * (CARD.y + LINK_H) - LINK_H + EDGE + TOP
	var words: bool = spare >= PassiveBar.MORE
	_nature.open_up(words)
	if words: spare -= PassiveBar.MORE
	var more: float = clampf(floorf(spare), 0.0, SkillTreeDetail.H_MAX - SkillTreeDetail.H)
	var slots: float = SLOTS_H + clampf(floorf(spare - more), 0.0, SLOTS_MAX - SLOTS_H)
	if _detail.tall == SkillTreeDetail.H + more and _loadout_row.custom_minimum_size.y == slots: return
	_detail.tall = SkillTreeDetail.H + more
	_detail.custom_minimum_size.y = _detail.tall
	_loadout_row.custom_minimum_size.y = slots
	_refresh()


func _rows() -> int:
	return (_tree().get("nodes", []) as Array).reduce(func(most: int, n: Dictionary) -> int: return maxi(most, int((n["pos"] as Array)[1]) + 1), 0)


func _refresh() -> void:
	_head.set_wallet(_sm().call("get_currencies") as Dictionary)
	var most: int = int(_stm().call("get_max_loadout", hero_id))
	var loadout: Array = _stm().call("get_loadout", hero_id)
	if loadout.size() >= most: _calling = false
	for c: Node in _loadout_row.get_children(): c.queue_free()
	for i: int in range(most): _loadout_row.add_child(_slot(str(loadout[i]) if i < loadout.size() else ""))
	_place_nodes()
	_show_picked()


## A place of the loadout: a tap on a skill shows it on the poster, a tap on an empty place lights the skills that can go in it.
func _slot(sid: String) -> Button:
	var sz := Vector2(0.0, _loadout_row.custom_minimum_size.y)
	if sid.is_empty():
		var free: SkillSlot = SkillSlot.make({}, _calling, sz)
		free.pressed.connect(func() -> void: _calling = not _calling; _refresh(); _show_lit())
		return free
	var n: Dictionary = _node_of(sid)
	var st: Dictionary = _card_state(n)
	st["ap"] = int((_dm().call("get_skill", sid) as Dictionary).get("apCost", 0))
	var b: SkillSlot = SkillSlot.make(st, false, sz)
	b.pressed.connect(func() -> void: _calling = false; _on_pick(str(n["id"])); _show_node(str(n["id"])))
	return b


func _node_of(sid: String) -> Dictionary:
	for n: Dictionary in _tree().get("nodes", []):
		if str(n["skillId"]) == sid: return n
	return {}


## Lays the skills out: one column a branch, every picture of one size on every phone and for every hero; more rows than fit scroll.
func _place_nodes() -> void:
	if _tree_scroll.size.x < 50.0: return
	for b: Variant in _node_btns.values(): (b as Node).queue_free()
	_node_btns.clear()
	var nodes: Array = _tree().get("nodes", []) as Array
	var cols: int = 0
	var rows: int = _rows()
	for n: Dictionary in nodes:
		cols = maxi(cols, int((n["pos"] as Array)[0]) + 1)
	var room: Vector2 = _tree_scroll.size
	var spare: float = room.y - (CARD.y + LINK_H) * float(rows) + LINK_H - EDGE - TOP
	var step := Vector2((room.x - EDGE * 2.0) / float(cols), CARD.y + LINK_H + clampf(spare / float(rows), 0.0, LINK_MORE))
	var tall: float = step.y * float(rows) - (step.y - CARD.y) + EDGE + TOP
	if spare < 0.0: step.x = (room.x - StoneScroll.BAR_W - EDGE * 2.0) / float(cols)   # the bar has its own strip
	_tree_area.custom_minimum_size = Vector2(0.0, floorf(tall))
	var top: float = maxf(0.0, (room.y - tall) * 0.5) + TOP
	for n: Dictionary in nodes:
		var nid: String = str(n["id"])
		var pos: Array = n["pos"]
		var c: SkillCard = SkillCard.make(_card_state(n), CARD)
		c.position = Vector2(EDGE + (float(pos[0]) + 0.5) * step.x - CARD.x * 0.5, top + float(pos[1]) * step.y).round()
		c.pressed.connect(_on_pick.bind(nid))
		_tree_area.add_child(c)
		_node_btns[nid] = c
	if _node_btns.has(_sel): (_node_btns[_sel] as Control).move_to_front()   # its glow lies over its neighbours
	_lines.size = Vector2(room.x, maxf(tall, room.y))
	_lines.queue_redraw()


## Brings the first lit skill (one that can go in the tapped slot) into view.
func _show_lit() -> void:
	for n: Dictionary in _tree().get("nodes", []):
		if bool(_card_state(n)["call"]):
			_tree_scroll.ensure_control_visible(_node_btns[str(n["id"])] as Control)
			return


func _show_node(node_id: String) -> void:
	if _node_btns.has(node_id): _tree_scroll.ensure_control_visible(_node_btns[node_id] as Control)


func _card_state(n: Dictionary) -> Dictionary:
	var sid: String = str(n["skillId"])
	var level: int = int(_stm().call("get_level", hero_id, sid))
	var on: bool = level > 0 and bool(_stm().call("is_equipped", hero_id, sid))
	return {"skill": sid, "name": str((_dm().call("get_skill", sid) as Dictionary).get("name", sid)), "level": level, "equipped": on, "picked": str(n["id"]) == _sel,
		"ready": level == 0 and bool((_stm().call("can_unlock", hero_id, str(n["id"])) as Dictionary)["ok"]), "waits": HeroWaits.skills(hero_id).has(str(n["id"])), "call": _calling and level > 0 and not on, "tint": SkillTreeArt.branch_color(_tree(), str(n["branch"]))}


func _draw_lines() -> void:
	var tb := TriBatch.new()
	for n: Dictionary in _tree().get("nodes", []):
		for req: Variant in n.get("requires", []):
			if not (_node_btns.has(str(req)) and _node_btns.has(str(n["id"]))): continue
			var a: Control = _node_btns[str(req)]
			var b: Control = _node_btns[str(n["id"])]
			var open: bool = bool(_stm().call("is_unlocked", hero_id, str(req)))
			SkillTreeArt.link(tb, a.position + Vector2(a.size.x * 0.5, a.size.y), b.position + Vector2(b.size.x * 0.5, 0.0), SkillTreeArt.branch_color(_tree(), str(n["branch"])) if open else Color("4a4450"))
	tb.flush(_lines.get_canvas_item())


## The poster and the buttons for the skill on show.
func _show_picked() -> void:
	var n: Dictionary = _stm().call("get_node_def", hero_id, _sel)
	var sid: String = str(n.get("skillId", ""))
	var sk: Dictionary = _dm().call("get_skill", sid)
	var level: int = int(_stm().call("get_level", hero_id, sid))
	var on: bool = level > 0 and bool(_stm().call("is_equipped", hero_id, sid))
	var blocked: String = ""
	for r: Variant in n.get("requires", []) as Array:
		if not bool(_stm().call("is_unlocked", hero_id, str(r))):
			blocked = str((_dm().call("get_skill", str((_stm().call("get_node_def", hero_id, str(r)) as Dictionary)["skillId"])) as Dictionary).get("name", ""))
	_detail.show_skill({"skill": sid, "sk": SkillLevels.at(sk, level), "next": SkillLevels.at(sk, level + 1) if level > 0 and level < int(_stm().call("max_level")) else {}, "name": str(sk.get("name", sid)), "desc": str(n.get("desc", "")), "level": level, "equipped": on, "blocked": blocked,
		"tint": SkillTreeArt.branch_color(_tree(), str(n.get("branch", ""))), "mechanic": (_dm().call("get_hero", hero_id) as Dictionary).get("mechanicConfig", {})})
	var full: bool = (_stm().call("get_loadout", hero_id) as Array).size() >= int(_stm().call("get_max_loadout", hero_id))
	_actions.show_for({"level": level, "on": on, "full": full, "cost": n.get("cost", {}), "ready": bool((_stm().call("can_unlock", hero_id, _sel) as Dictionary)["ok"]),
		"price": int(_stm().call("level_cost", hero_id, sid)), "have": _sm().call("get_currencies")})


func _on_pick(node_id: String) -> void:
	_sel = node_id
	var sid: String = str((_stm().call("get_node_def", hero_id, node_id) as Dictionary).get("skillId", ""))
	if _calling and int(_stm().call("get_level", hero_id, sid)) > 0 and not bool(_stm().call("is_equipped", hero_id, sid)):
		_calling = false
		_stm().call("toggle_equip", hero_id, sid)   # it goes into the slot that was tapped
	_refresh()


func _picked_skill() -> String:
	return str((_stm().call("get_node_def", hero_id, _sel) as Dictionary).get("skillId", ""))


func _on_unlock() -> void:
	if bool(_stm().call("unlock", hero_id, _sel)): _refresh()


func _on_equip() -> void:
	_stm().call("toggle_equip", hero_id, _picked_skill())
	_refresh()


func _on_level_up() -> void:
	if bool(_stm().call("level_up", hero_id, _picked_skill())): _refresh()


## The phone's Back: the passive's dialog first, then this screen; never the game (over Home the engine would quit).
func _notification(what: int) -> void:
	if what != NOTIFICATION_WM_GO_BACK_REQUEST or not is_inside_tree() or is_queued_for_deletion(): return
	var d: Node = get_node_or_null("PassiveDialog")
	if d != null: (d as PassiveDialog).close()
	else: _on_close()


func _on_close() -> void:
	closed.emit()
	queue_free()
