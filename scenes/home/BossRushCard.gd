class_name BossRushCard
extends PanelContainer
## The hold-to-inspect card of a Boss Rush variant (BossRushSheet): its rules in full, the bosses in order with their strength, this
## week's reward, the first clear's extra and the record. Shown above the held row (below it when there is no room), closed on release.

const MAX_W: float = 900.0

var _vb: VBoxContainer
var shown: String = ""   # the variant on the card, "" when closed (tests)


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	z_index = 40
	visible = false
	var frame: PixelBox = PixelBox.make("panel"); frame.trim = Color("6e3a2a"); frame.corner_col = BossRushOverlay.EMBER
	add_theme_stylebox_override("panel", frame)
	_vb = VBoxContainer.new()
	_vb.add_theme_constant_override("separation", 10)
	_vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_vb)


func _line(text: String, role: String, col: Color, wrap: bool = true) -> Label:
	var l := Label.new()
	l.text = text
	if wrap: l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiTokens.style(l, role, col)
	return l


func open(row: Control, id: String) -> void:
	for c: Node in _vb.get_children(): _vb.remove_child(c); c.queue_free()
	var v: Dictionary = BossRushRun.variant_def(id)
	var col: Color = Color(str(v.get("color", "#ffffff")))
	_vb.add_child(_line(BossRushOverlay.title_of(id), "heading", col.lightened(0.15)))
	_vb.add_child(_line(str(v.get("desc", "")), "body", UiTokens.TEXT))
	if int(v.get("curses", 0)) > 0: _vb.add_child(_line(Loc.t("%d Curses out of %d, drawn when the run starts.") % [int(v["curses"]), ModeCatalog.curses().size()], "small", UiTokens.TEXT_MUTED))
	_vb.add_child(HSeparator.new())
	var dm: Node = get_tree().root.get_node("DataManager")
	var nodes: Array[Dictionary] = BossRushRun.boss_nodes(id, BountyRun.level())
	for i: int in nodes.size():
		var n: Dictionary = nodes[i]
		var nm: String = Loc.t(str(n.get("name", (dm.call("get_enemy", str(n["enemyId"])) as Dictionary).get("name", ""))))
		var tag: String = Loc.t("FINALE: %s, %s") % [nm, Loc.t(str(n.get("title", "")))] if bool(n.get("finale", false)) else "%d. %s" % [i + 1, nm]
		_vb.add_child(_line(Loc.t("%s  •  strength x%.2f  •  %d shields") % [tag, float(n["statScale"]), int(n["shieldLayers"])], "small", UiTokens.TEXT))
	_vb.add_child(_line("After each boss but the last: a RARE Blessing, a rest or the spoils.", "small", UiTokens.TEXT_MUTED))
	_vb.add_child(HSeparator.new())
	_vb.add_child(_line("CLAIMED THIS WEEK" if BossRushRun.is_claimed(id) else "THIS WEEK, ON A CLEAR", "small", UiTokens.GOLD))
	_vb.add_child(_line(BossRushRun.reward_text(BossRushRun.reward(id)), "body", UiTokens.GOLD_LIGHT))
	if not BossRushRun.first_done(id): _vb.add_child(_line(Loc.t("First clear ever: %s") % BossRushSheet._first_text(id), "small", UiTokens.GOLD_LIGHT))
	var best: int = BossRushRun.best_hits(id)
	_vb.add_child(_line(Loc.t("Record: %s") % (Loc.t("not cleared yet") if best < 0 else (Loc.t("FLAWLESS (no hit taken)") if best == 0 else Loc.n("%d hit taken", "%d hits taken", best))), "small", UiTokens.TEXT_MUTED))
	_vb.add_child(_line("A fall pays nothing (one Second Wind a run).", "small", UiTokens.TEXT_MUTED))
	var hint: Label = _line("Release to close", "caption", UiTokens.TEXT_DIM, false)
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_vb.add_child(hint)
	shown = id
	var vp: Vector2 = get_viewport().get_visible_rect().size
	var w: float = minf(vp.x - 48.0, MAX_W)
	custom_minimum_size = Vector2(w, 0.0)
	size = Vector2(w, 0.0)
	visible = true
	modulate.a = 0.0
	await get_tree().process_frame   # the wrapped text takes the card's width, then the card shrinks to fit it
	if not is_inside_tree() or shown != id: return
	reset_size()
	var rr: Rect2 = row.get_global_rect()
	var y: float = rr.position.y - size.y - 16.0
	if y < 24.0: y = minf(rr.end.y + 16.0, vp.y - size.y - 24.0)
	global_position = Vector2((vp.x - size.x) * 0.5, y)
	modulate.a = 1.0
	UiMotion.pop_in(self)


func close() -> void:
	if shown.is_empty(): return
	shown = ""
	if visible: UiMotion.pop_out(self)
