class_name TrialFloorCard
extends PanelContainer
## The hold-to-inspect card of a Trial Tower floor (TrialSheet): its number, role and enemy, each rule in full, and what its first
## clear (or a replay) pays. Shown above the held row (below it when there is no room), closed on release.

const MAX_W: float = 900.0

var _vb: VBoxContainer
var shown_floor: int = 0   # the floor on the card, 0 when closed (tests)


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	z_index = 40
	visible = false
	var frame: PixelBox = PixelBox.make("panel"); frame.trim = Color("2f5d6e"); frame.corner_col = TrialOverlay.STEEL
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


func open(row: Control, f: int) -> void:
	for c: Node in _vb.get_children(): _vb.remove_child(c); c.queue_free()
	var d: Dictionary = TrialRun.floor_def(f)
	var role: String = str(d["role"])
	_vb.add_child(_line(Loc.t("FLOOR %d%s") % [f, "" if role == "NORMAL" else "  •  " + Loc.t(role)], "heading", TrialOverlay.STEEL.lightened(0.2)))
	var dm: Node = get_tree().root.get_node_or_null("DataManager")
	var foe: String = str((dm.call("get_enemy", str(d["enemyId"])) as Dictionary).get("name", "")) if dm != null else ""
	if not foe.is_empty(): _vb.add_child(_line(Loc.t("Enemy: %s") % Loc.t(foe), "small", UiTokens.TEXT_MUTED))
	_vb.add_child(HSeparator.new())
	for rv: Variant in d["rules"] as Array:
		var r: Dictionary = rv as Dictionary
		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 12)
		var ic: TextureRect = UiKit.icon_rect(str(r.get("icon", "skull")), 52)
		ic.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		hb.add_child(ic)
		var tx := VBoxContainer.new()
		tx.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tx.add_child(_line(Loc.up(str(r.get("name", ""))), "body", UiTokens.TEXT))
		tx.add_child(_line(str(r.get("desc", "")), "small", UiTokens.TEXT_MUTED))
		hb.add_child(tx)
		_vb.add_child(hb)
	_vb.add_child(HSeparator.new())
	if TrialRun.is_claimed(f):
		var rep: int = roundi(float(TrialRun.reward(f).get("gold", 0)) * float(TrialRun.cfg().get("replayGoldPct", 0.2)))
		_vb.add_child(_line("CLEARED THIS WEEK", "small", UiTokens.GOLD))
		_vb.add_child(_line(Loc.t("Replay: +%d GOLD (a loss still costs a try)") % rep, "body", UiTokens.GOLD_LIGHT))
	else:
		_vb.add_child(_line("FIRST CLEAR THIS WEEK", "small", UiTokens.GOLD))
		_vb.add_child(_line(TrialRun.reward_text(TrialRun.reward(f)), "body", UiTokens.GOLD_LIGHT))
	var hint: Label = _line("Release to close", "caption", UiTokens.TEXT_DIM, false)
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_vb.add_child(hint)
	shown_floor = f
	var vp: Vector2 = get_viewport().get_visible_rect().size
	var w: float = minf(vp.x - 48.0, MAX_W)
	custom_minimum_size = Vector2(w, 0.0)
	size = Vector2(w, 0.0)
	visible = true
	modulate.a = 0.0
	await get_tree().process_frame   # the wrapped text takes the card's width, then the card shrinks to fit it
	if not is_inside_tree() or shown_floor != f: return
	reset_size()
	var rr: Rect2 = row.get_global_rect()
	var y: float = rr.position.y - size.y - 16.0
	if y < 24.0: y = minf(rr.end.y + 16.0, vp.y - size.y - 24.0)
	global_position = Vector2((vp.x - size.x) * 0.5, y)
	modulate.a = 1.0
	UiMotion.pop_in(self)


func close() -> void:
	if shown_floor == 0: return
	shown_floor = 0
	if visible: UiMotion.pop_out(self)
