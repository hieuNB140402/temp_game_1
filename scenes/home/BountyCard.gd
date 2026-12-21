class_name BountyCard
extends PanelContainer
## The hold-to-inspect card of a bounty (BountySheet): the target and its tier, how strong it is, its trait and each condition in full,
## what breaking one does, and what the bounty pays (and the bonus for all three). Shown above the held poster (below it when there is
## no room), closed on release.

const MAX_W: float = 900.0

var _vb: VBoxContainer
var shown: int = -1   # the bounty on the card, -1 when closed (tests)


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	z_index = 40
	visible = false
	var frame: PixelBox = PixelBox.make("panel"); frame.trim = Color("6e2f34"); frame.corner_col = BountyOverlay.RED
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


func _entry(icon: String, name: String, desc: String, col: Color) -> void:
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 12)
	var ic: TextureRect = UiKit.icon_rect(icon, 52)
	ic.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	hb.add_child(ic)
	var tx := VBoxContainer.new()
	tx.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tx.add_child(_line(name.to_upper(), "body", col))
	tx.add_child(_line(desc, "small", UiTokens.TEXT_MUTED))
	hb.add_child(tx)
	_vb.add_child(hb)


func open(row: Control, b: Dictionary) -> void:
	for c: Node in _vb.get_children(): _vb.remove_child(c); c.queue_free()
	var i: int = int(b["index"])
	var tr: Dictionary = b["trait"] as Dictionary
	_vb.add_child(_line(Loc.t("WANTED: %s") % str(b["name"]).to_upper(), "heading", (b["color"] as Color).lightened(0.15)))
	var ts: float = float(b.get("tierScale", 1.0))
	var strength: String = "" if is_equal_approx(ts, 1.0) else " (%+d%%)" % roundi((ts - 1.0) * 100.0)
	_vb.add_child(_line(Loc.t("%s  •  %s, as strong as at stage %s%s") % [Loc.up(str(b["tierName"])), Loc.t(str(b["baseName"])), BountyRun.level_name(), strength], "small", UiTokens.TEXT_MUTED))
	_vb.add_child(HSeparator.new())
	_entry(str(tr.get("icon", "skull")), Loc.t("Trait: %s") % Loc.t(str(tr.get("name", ""))), str(tr.get("desc", "")), UiTokens.EMBER_LIGHT)
	for v: Variant in b["conditions"] as Array:
		var c: Dictionary = v as Dictionary
		_entry(str(c.get("icon", "star")), Loc.t("Condition: %s") % Loc.t(str(c.get("name", ""))), str(c.get("desc", "")) + ("" if c.has("rule") else "\n" + Loc.t("Break it and the hunt fails at once.")), UiTokens.TEXT)
	_vb.add_child(HSeparator.new())
	if BountyRun.is_claimed(i): _vb.add_child(_line("CLAIMED TODAY", "small", UiTokens.GOLD))
	else:
		_vb.add_child(_line("REWARD (ONCE TODAY)", "small", UiTokens.GOLD))
		_vb.add_child(_line(BountyRun.reward_text(b["reward"] as Dictionary), "body", UiTokens.GOLD_LIGHT))
	_vb.add_child(_line(Loc.t("All three today: %s") % BountyRun.reward_text(BountyRun.all_clear()), "small", UiTokens.TEXT_MUTED))
	var hint: Label = _line("Release to close", "caption", UiTokens.TEXT_DIM, false)
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_vb.add_child(hint)
	shown = i
	var vp: Vector2 = get_viewport().get_visible_rect().size
	var w: float = minf(vp.x - 48.0, MAX_W)
	custom_minimum_size = Vector2(w, 0.0)
	size = Vector2(w, 0.0)
	visible = true
	modulate.a = 0.0
	await get_tree().process_frame   # the wrapped text takes the card's width, then the card shrinks to fit it
	if not is_inside_tree() or shown != i: return
	reset_size()
	var rr: Rect2 = row.get_global_rect()
	var y: float = rr.position.y - size.y - 16.0
	if y < 24.0: y = minf(rr.end.y + 16.0, vp.y - size.y - 24.0)
	global_position = Vector2((vp.x - size.x) * 0.5, y)
	modulate.a = 1.0
	UiMotion.pop_in(self)


func close() -> void:
	if shown < 0: return
	shown = -1
	if visible: UiMotion.pop_out(self)
