class_name HeroPicker
extends GearSheet
## The list of heroes (the HERO screen's CHANGE HERO button): a row each with his picture in the frame of his rank (B blue, A orange, S
## gold), his name, his archetype, and his level. A tap on an
## open hero (or the one on trial) makes him the active one. A locked hero cannot be picked: his row has UNLOCK with its price in Gems and
## FREE TRIAL for an ad instead. Gear and Relics belong to nobody, so whoever is picked wears them.
## The picture is `assets/sprites/ui/avatars/<hero id>.png`, else the helmet icon. Heroes still to come (heroes.json `comingSoon`) end the list.

signal picked(hero_id: String)
signal unlock_pressed(hero_id: String)
signal trial_pressed(hero_id: String)

const ROW_H: float = 176.0
const LOCKED_H: float = 276.0   # with its two buttons
const PIC: float = 124.0
const GAP: float = 14.0
const LIST_MAX: float = 1130.0
const ART_DIR: String = "res://assets/sprites/ui/avatars/%s.png"


## `active` is the hero the next run uses, `soon` the heroes to come.
func open_for(heroes: Array, active: String, soon: Array = []) -> void:
	_build_dialog("CHOOSE A HERO", 940.0)
	var note: Label = _label("Your gear and Relics stay on: any hero can wear them.", 26, UiTokens.TEXT_MUTED)
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body.add_child(note)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", int(GAP))
	var tall: float = -GAP
	for h: Dictionary in heroes + soon:
		var row: Control = _row(h, str(h["id"]) == active) if HeroUnlock.is_open(h) or HeroUnlock.on_trial(h) else _locked_row(h, soon.has(h))
		list.add_child(row)
		tall += row.custom_minimum_size.y + GAP
	var scroll: StoneScroll = StoneScroll.make(list)
	scroll.custom_minimum_size = Vector2(0.0, minf(tall, LIST_MAX))
	body.add_child(scroll)
	var close_btn: SlateButton = _button("CLOSE", "slate", 96)
	close_btn.name = "CloseBtn"
	close_btn.pressed.connect(close)
	body.add_child(close_btn)


func _row(hero: Dictionary, active: bool) -> Button:
	var hid: String = str(hero["id"])
	var b := Button.new()
	b.name = "Hero_%s" % hid
	var trial: bool = not HeroUnlock.is_open(hero)
	b.custom_minimum_size = Vector2(0.0, LOCKED_H if trial else ROW_H)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.focus_mode = Control.FOCUS_NONE
	HomeChrome.states(b, "nav_active" if active else "slate")
	b.pressed.connect(func() -> void:
		picked.emit(hid)
		close())
	var hb: HBoxContainer = _who(hero, true, active)
	var vb := VBoxContainer.new()
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 10)
	vb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vb.offset_left = 28.0; vb.offset_right = -34.0; vb.offset_top = 16.0; vb.offset_bottom = -16.0
	b.add_child(vb)
	vb.add_child(hb)
	if trial:   # he can be bought while he is being tried
		vb.add_child(_buy_button(hero))
	if active or trial:
		hb.add_child(_line("ON TRIAL" if trial else "ACTIVE", 28, UiKit.GOLD if trial else UiKit.CREAM))
	return b


## A hero not yet unlocked: no tap picks him; under his name, UNLOCK and FREE TRIAL (a hero to come has neither).
func _locked_row(hero: Dictionary, soon: bool) -> PanelContainer:
	var hid: String = str(hero["id"])
	var p := PanelContainer.new()
	p.name = "Hero_%s" % hid
	p.custom_minimum_size = Vector2(0.0, ROW_H if soon else LOCKED_H)
	p.mouse_filter = Control.MOUSE_FILTER_PASS
	var box: ChamferBox = HomeChrome.make("plate")
	box.content_margin_left = 28.0; box.content_margin_right = 28.0; box.content_margin_top = 18.0; box.content_margin_bottom = 18.0
	p.add_theme_stylebox_override("panel", box)
	var vb := VBoxContainer.new()
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_theme_constant_override("separation", 12)
	p.add_child(vb)
	vb.add_child(_who(hero, false, false))
	if soon:
		return p
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 14)
	vb.add_child(row)
	row.add_child(_buy_button(hero))
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	var online: bool = true if mon == null else bool(mon.call("is_online"))
	var trial: SlateButton = _button("FREE TRIAL (AD)" if online else "TRIAL (OFFLINE)", "gold", 100, "ad")
	trial.name = "TrialBtn"
	UiKit.fit_font(trial.label, 270.0, 28, 20)
	trial.disabled = not online
	trial.pressed.connect(trial_pressed.emit.bind(hid))
	row.add_child(trial)
	return p


## UNLOCK with the price in Gems, shut when they fall short.
func _buy_button(hero: Dictionary) -> SlateButton:
	var buy: SlateButton = _button("UNLOCK", "slate", 100)
	buy.name = "UnlockBtn"
	buy.disabled = not HeroUnlock.can_buy(hero)
	buy.pressed.connect(unlock_pressed.emit.bind(str(hero["id"])))
	buy.label.get_parent().add_child(CostChip.new().setup("gems", HeroUnlock.cost(hero), 26, buy.disabled))
	ButtonKit.sync_lock_dim(buy)
	return buy


## His picture, name, archetype and, when he can be played, his level.
func _who(hero: Dictionary, open: bool, active: bool) -> HBoxContainer:
	var hid: String = str(hero["id"])
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 24)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(_picture(hid, open, str(hero.get("rank", ""))))
	var vb := VBoxContainer.new()
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 2)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(vb)
	vb.add_child(_line(Loc.up(str(hero.get("name", ""))), 34, UiKit.GOLD if open else Color(0.74, 0.74, 0.80)))
	vb.add_child(_line(str(hero.get("archetype", "")), 26, UiKit.CREAM if active else UiKit.CYAN if open else Color(0.62, 0.66, 0.74)))
	if open:
		vb.add_child(_line("Lv.%d" % HeroLevels.level(hid), 26, UiKit.CREAM))
	return hb


func _line(text_: String, size_: int, col: Color) -> Label:
	var l: Label = _label(text_, size_, col)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return l


func _picture(hero_id: String, open: bool, rank: String) -> Control:
	var frame := Panel.new()
	frame.name = "Picture"
	frame.custom_minimum_size = Vector2(PIC, PIC)
	frame.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tone: Color = RankStyle.unit_color(rank)
	frame.add_theme_stylebox_override("panel", RankStyle.frame(tone if open else tone.darkened(0.35)))
	var art := TextureRect.new()
	art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 6)
	art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var path: String = ART_DIR % hero_id
	if ResourceLoader.exists(path):
		art.texture = load(path) as Texture2D
		UiKit.crisp(art)
	else:
		art.texture = UiKit.icon("helmet")
		art.texture_filter = UiKit.ICON_FILTER
	art.modulate = Color.WHITE if open else Color(0.55, 0.55, 0.62)
	frame.add_child(art)
	if not open:
		var lock: TextureRect = UiKit.icon_rect("lock", 48)
		lock.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		lock.offset_left = -24.0; lock.offset_right = 24.0; lock.offset_top = -24.0; lock.offset_bottom = 24.0
		frame.add_child(lock)
	if not rank.is_empty():
		var badge: PanelContainer = RankStyle.badge(rank, false, 38.0)
		badge.position = Vector2(-8.0, -8.0)
		frame.add_child(badge)
	return frame
