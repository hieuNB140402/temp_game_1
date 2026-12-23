class_name BountySheet
extends Control
## Bounty Hunt's board (BountyRun), opened from its Modes card: today's three wanted posters, Easy to Hard, all the same height. Each
## shows the tier, the target (its figure in its trait's tint), its name, the trait, the conditions and the reward, and FIGHT (or
## CLAIMED once paid today). Holding a poster (not its button) shows its card (BountyCard: everything in full). The header shows when
## new bounties come and the bonus for claiming all three today.

signal started(index: int)
signal closed

const ROW_H: float = 300.0   # every poster at least (they share a tall screen's height)
const FIG: float = 236.0   # the portrait's square
const PAPER := Color("2a2018")   # the poster's ground
const INK := Color("e8d3a8")

var _list: VBoxContainer
var _scroll: ScrollContainer
var _info: Label
var _bonus: Label
var _pips: HBoxContainer
var _card: BountyCard
var _held: int = -1   # the poster held


func open() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_build_shell()
	_refresh()
	UiMotion.fade_in(self)


func _build_shell() -> void:
	var dim := ColorRect.new()
	dim.color = Color(0.04, 0.02, 0.02, 0.86)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var column := SafeFrame.new()
	column.pad = Vector4(24.0, 24.0, 24.0, 24.0)
	add_child(column)
	var panel := PanelContainer.new()
	var frame: PixelBox = PixelBox.make("panel"); PixelKinds.margins(frame, 0, 0); frame.trim = Color("6e2f34"); frame.corner_col = BountyOverlay.RED
	panel.add_theme_stylebox_override("panel", frame)
	column.add_child(panel)
	var margin := MarginContainer.new()
	for side: String in ["left", "right", "top", "bottom"]: margin.add_theme_constant_override("margin_" + side, 56)
	panel.add_child(margin)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 12)
	margin.add_child(vb)
	var head := HBoxContainer.new()
	vb.add_child(head)
	var title := Label.new()
	title.text = "BOUNTY HUNT"
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UiTokens.style(title, "heading", BountyOverlay.RED.lightened(0.25))
	head.add_child(title)
	var close_btn := Button.new()
	close_btn.text = "X"; close_btn.custom_minimum_size = Vector2(96, 96)
	close_btn.add_theme_font_size_override("font_size", 28); ButtonKit.assign(close_btn, "danger"); close_btn.focus_mode = Control.FOCUS_NONE
	close_btn.pressed.connect(_on_close)
	head.add_child(close_btn)
	_info = Label.new()
	_info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiTokens.style(_info, "small", UiTokens.TEXT)
	vb.add_child(_info)
	var bonus_row := HBoxContainer.new()
	bonus_row.add_theme_constant_override("separation", 12)
	vb.add_child(bonus_row)
	_pips = HBoxContainer.new()
	_pips.add_theme_constant_override("separation", 6)
	bonus_row.add_child(_pips)
	_bonus = Label.new()
	_bonus.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_bonus.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_bonus.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	UiTokens.style(_bonus, "small", UiTokens.GOLD_LIGHT)
	bonus_row.add_child(_bonus)
	_scroll = ScrollContainer.new()
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	vb.add_child(_scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 12)
	_scroll.add_child(_list)
	_scroll.get_v_scroll_bar().value_changed.connect(func(_v: float) -> void: if _held >= 0: _release())   # a scroll is not a hold
	_scroll.resized.connect(func() -> void: _list.custom_minimum_size.y = _scroll.size.y)   # the posters share the height; a short screen scrolls
	var foot := Label.new()
	foot.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	foot.text = Loc.t("Targets are as strong as at stage %s, your furthest. Hold a poster for details.") % BountyRun.level_name()
	UiTokens.style(foot, "caption", UiTokens.TEXT_MUTED)
	vb.add_child(foot)
	_card = BountyCard.new()
	add_child(_card)


func _refresh() -> void:
	var s: Dictionary = BountyRun.store()
	_info.text = Loc.t("New bounties in %s  •  claimed today: %d/%d\nBreak a condition and the hunt fails at once. Tries are free.") % [BountyRun.reset_text(), BountyRun.claimed_count(), BountyRun.count()]
	for c: Node in _pips.get_children(): _pips.remove_child(c); c.queue_free()
	for i: int in BountyRun.count():
		var ic: TextureRect = UiKit.icon_rect("check" if BountyRun.is_claimed(i) else "skull", 40)
		ic.modulate = Color.WHITE if BountyRun.is_claimed(i) else Color(1, 1, 1, 0.35)
		_pips.add_child(ic)
	var ac: String = BountyRun.reward_text(BountyRun.all_clear())
	_bonus.text = Loc.t("ALL THREE CLAIMED: %s" if bool(s.get("bonus", false)) else "ALL THREE TODAY: %s") % ac
	for c: Node in _list.get_children(): _list.remove_child(c); c.queue_free()   # out at once, so the new rows keep their names
	for b: Dictionary in BountyRun.today(): _list.add_child(_row(b))


## A poster, the same height for every tier: the tier and the target's figure, its name, trait, conditions and reward, and FIGHT or
## CLAIMED. Holding the poster (not its button) for HOLD_SEC opens its card.
func _row(b: Dictionary) -> Control:
	var i: int = int(b["index"])
	var claimed: bool = BountyRun.is_claimed(i)
	var col: Color = b["color"] as Color
	var tr: Dictionary = b["trait"] as Dictionary
	var p := Button.new()
	p.name = "Bounty_%d" % i
	ButtonKit.card(p, "a bounty poster (its FIGHT is the role button)")
	p.custom_minimum_size = Vector2(0, ROW_H)
	p.size_flags_vertical = Control.SIZE_EXPAND_FILL
	p.focus_mode = Control.FOCUS_NONE
	p.mouse_filter = Control.MOUSE_FILTER_PASS   # a drag on a poster still scrolls the list
	var box: StyleBox = PixelKinds.tinted(PAPER if not claimed else UiTokens.STONE_900, col if not claimed else UiTokens.IRON, 3 if not claimed else 2)
	for st: String in ["normal", "hover", "pressed", "disabled", "focus", "hover_pressed"]: p.add_theme_stylebox_override(st, box)
	if claimed: p.modulate = Color(1, 1, 1, 0.7)
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.offset_left = 24.0; hb.offset_right = -22.0; hb.offset_top = 10.0; hb.offset_bottom = -10.0
	hb.add_theme_constant_override("separation", 12)
	p.add_child(hb)
	var left := VBoxContainer.new()
	left.custom_minimum_size = Vector2(FIG, 0)
	left.alignment = BoxContainer.ALIGNMENT_CENTER
	left.add_theme_constant_override("separation", 6)
	hb.add_child(left)
	left.add_child(_label(Loc.up(str(b["tierName"])), "heading", col, HORIZONTAL_ALIGNMENT_CENTER))
	var frame := PanelContainer.new()   # the target's portrait in a frame of the tier's colour
	frame.custom_minimum_size = Vector2(FIG, FIG)
	frame.add_theme_stylebox_override("panel", PixelKinds.tinted(Color(0.05, 0.03, 0.03), col.darkened(0.2), 2))
	left.add_child(frame)
	var fig := TextureRect.new()
	fig.texture = figure(str(b["enemyId"]))
	fig.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	fig.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	fig.flip_h = true   # facing the poster's text
	fig.modulate = Color(str(tr.get("tint", "#ffffff")))   # in its trait's tint, as in the fight
	frame.add_child(fig)
	var body := VBoxContainer.new()
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL; body.alignment = BoxContainer.ALIGNMENT_CENTER
	body.add_theme_constant_override("separation", 4)
	hb.add_child(body)
	var nm: Label = _label(str(b["name"]).to_upper(), "body", INK)
	var nlen: int = str(b["name"]).length()
	nm.add_theme_font_size_override("font_size", UiTokens.FS_BODY + 4 if nlen <= 20 else (UiTokens.FS_BODY if nlen <= 26 else UiTokens.FS_SMALL + 1))   # a long name still fits
	body.add_child(nm)
	body.add_child(_line(str(tr.get("icon", "skull")), str(tr.get("name", "")), UiTokens.EMBER_LIGHT))
	for v: Variant in b["conditions"] as Array:
		var c: Dictionary = v as Dictionary
		body.add_child(_line(str(c.get("icon", "star")), str(c.get("name", "")) if c.has("rule") else str(c.get("short", c.get("desc", ""))), UiTokens.TEXT))
	body.add_child(_label("CLAIMED TODAY" if claimed else _reward_short(b["reward"] as Dictionary), "small", UiTokens.GOLD if claimed else UiTokens.GOLD_LIGHT))
	var side := VBoxContainer.new()
	side.custom_minimum_size = Vector2(140, 0); side.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_child(side)
	_ignore(hb)
	if claimed:
		var ck: TextureRect = UiKit.icon_rect("check", 72)
		ck.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		ck.mouse_filter = Control.MOUSE_FILTER_IGNORE
		side.add_child(ck)
	else:
		var f := Button.new()
		f.name = "BountyFight_%d" % i
		f.text = "FIGHT"
		f.custom_minimum_size = Vector2(140, 96); f.focus_mode = Control.FOCUS_NONE
		ButtonKit.assign(f, "primary")
		f.add_theme_font_size_override("font_size", 30)
		f.disabled = not BountyRun.can_start(i)
		f.pressed.connect(func() -> void: started.emit(i))
		side.add_child(f)
	p.button_down.connect(func() -> void:
		_held = i
		SkillDeck._hold_strip(p, true)
		VfxKit.later(p, SkillDeck.HOLD_SEC, func() -> void: if _held == i: _card.open(p, b)))
	p.button_up.connect(func() -> void: _release(p))
	return p


## The target's head and shoulders, as the HUD's portrait frames it (HudLive.head_crop): a rig's own portrait, or cut from the idle still.
static func figure(eid: String) -> Texture2D:
	var pp: String = "res://assets/sprites/units/%s/rig/portrait.png" % eid
	if ResourceLoader.exists(pp): return load(pp) as Texture2D
	var ip: String = "res://assets/sprites/units/%s/idle.png" % eid
	if not ResourceLoader.exists(ip): return UiKit.icon("skull")
	var tex: Texture2D = load(ip) as Texture2D
	var img: Image = tex.get_image()
	if img == null or img.is_empty(): return tex
	if img.is_compressed(): img.decompress()
	var ur: Rect2i = img.get_used_rect()
	if ur.size.x <= 0 or ur.size.y <= 0: return tex
	var side: float = minf(ur.size.x, ur.size.y) * 0.62
	var at := AtlasTexture.new()
	at.atlas = tex
	at.region = Rect2(ur.position.x + ur.size.x * 0.5 - side * 0.5, ur.position.y - side * 0.04, side, side)
	return at


static func _reward_short(rew: Dictionary) -> String:
	var parts: Array[String] = [Loc.t("%d GOLD") % int(rew.get("gold", 0)), Loc.t("%d STONES") % int(rew.get("upgradeStones", 0))]
	if int(rew.get("gems", 0)) > 0: parts.append(Loc.t("%d GEMS") % int(rew["gems"]))
	return "  •  ".join(parts)


## An icon and a one-line text.
func _line(icon: String, text: String, col: Color) -> Control:
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 8)
	var ic: TextureRect = UiKit.icon_rect(icon, 34)
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	line.add_child(ic)
	var l: Label = _label(text, "small", col)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	line.add_child(l)
	return line


func _label(text: String, role: String, col: Color, align: HorizontalAlignment = HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := Label.new()
	l.text = text; l.horizontal_alignment = align
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS   # one line: every poster keeps its height
	l.clip_text = true
	UiTokens.style(l, role, col)
	ModeCatalog.fit_line(l)
	return l


func _ignore(n: Node) -> void:
	if n is Control: (n as Control).mouse_filter = Control.MOUSE_FILTER_IGNORE
	for c: Node in n.get_children(): _ignore(c)


## The hold ends (released, or the list scrolled): the card closes.
func _release(p: Control = null) -> void:
	_held = -1
	if p != null and is_instance_valid(p): SkillDeck._hold_strip(p as Button, false)
	_card.close()


func _on_close() -> void:
	closed.emit()
	queue_free()
