class_name HeroCard
extends Control
## One hero in the list of heroes (HeroPicker): his painting (art_src/hero_pictures/make.py, CARDS) on a card, his rank in the corner, his name, his
## archetype and two lines that say what can be done with him. An open hero, or the one on trial, is picked by a tap on the card
## (`tap`, all of it over the buttons) or by CHOOSE; a locked one has no `tap`, only UNLOCK and FREE TRIAL. The hero in use has the gold frame.

signal picked
signal unlock_pressed
signal trial_pressed

const PAINTING: String = "res://assets/sprites/ui/heroes/%s.png"
const FADE: float = 150.0    # over the foot the painting sinks into the dark
const DARK: Color = Color("0a090d")
const ORDER: Array[String] = ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]
const FOOT: float = 322.0    # the name and the two lines
const LINE_H: float = 100.0
const RIM: float = 8.0
const PAD: float = 24.0
const IN_USE: Color = Color(1.9, 1.35, 0.6)

var tap: Button = null
var _art: TextureRect
var _id: String
var _shade: TextureRect
var _window: Control   # the inside of the frame, where the picture shows
var _frame: Panel
var _foot: Array[Control] = []   # name, archetype, line 1, line 2


func setup(hero: Dictionary, active: bool, soon: bool = false) -> HeroCard:
	var hid: String = str(hero["id"])
	var trial: bool = HeroUnlock.on_trial(hero) and not HeroUnlock.is_open(hero)
	var playable: bool = HeroUnlock.is_open(hero) or trial
	name = "Hero_%s" % hid
	mouse_filter = Control.MOUSE_FILTER_PASS
	_frame = Panel.new()
	_frame.theme_type_variation = "Card"
	_frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_frame.self_modulate = IN_USE if active else Color.WHITE
	add_child(_frame)
	_id = hid
	_picture(playable)
	if playable:
		tap = Button.new()
		tap.name = "Tap"
		tap.set_meta(&"btn_card", "hero")
		tap.focus_mode = Control.FOCUS_NONE
		for state: String in ["normal", "hover", "pressed", "disabled", "hover_pressed", "focus"]:
			tap.add_theme_stylebox_override(state, StyleBoxEmpty.new())
		UiPress.face(tap, self)
		tap.pressed.connect(picked.emit)
		add_child(tap)
	var rank: String = str(hero.get("rank", ""))
	if not rank.is_empty():
		var badge: PanelContainer = RankStyle.badge(rank, false, 54.0)
		badge.position = Vector2(22.0, 22.0)
		add_child(badge)
	var title: Label = ArchiveArt.text(Loc.up(str(hero.get("name", ""))), 38, UiTokens.GOLD_LIGHT)
	UiTokens.style(title, "title", UiTokens.GOLD_LIGHT)
	UiKit.fit_font(title, 440.0, 38, 28)
	_line(title)
	_line(ArchiveArt.text(str(hero.get("archetype", "")), 26, UiKit.CYAN))
	if playable:
		if active or not trial:
			var level: Label = ArchiveArt.text("ON TRIAL" if trial else Loc.t("LEVEL %d") % HeroLevels.level(hid), 30, UiKit.GOLD if trial else UiKit.CREAM)
			level.name = "StateLbl"
			_line(level)
		if trial:   # he can be bought while he is being tried
			_line(_buy(hero))
			if not active: _line(_choose())
		else:
			_line(ArchiveArt.text("ACTIVE", 34, UiKit.GOLD) if active else _choose())
	elif soon:
		_line(Control.new()); _line(Control.new())
	else:
		_line(_buy(hero)); _line(_try())
	resized.connect(_place)
	return self


## The part of a hero's painting that fills a frame of this shape, his head always in it.
static func painting(id: String, shape: Vector2) -> AtlasTexture:
	var path: String = PAINTING % id
	if not ResourceLoader.exists(path): return null
	var part := AtlasTexture.new()
	part.atlas = load(path) as Texture2D
	var whole: Vector2 = part.atlas.get_size()
	var side: Vector2 = shape * minf(whole.x / shape.x, whole.y / shape.y)
	part.region = Rect2(Vector2((whole.x - side.x) * 0.5, 0.0), side)
	return part


func _picture(playable: bool) -> void:
	_window = Control.new()
	_window.clip_contents = true
	_window.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_window)
	_art = TextureRect.new()
	_art.name = "Picture"
	_art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_art.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_art.modulate = Color.WHITE if playable else Color(0.86, 0.86, 0.9)
	_window.add_child(_art)
	_shade = TextureRect.new()
	_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	var fall := GradientTexture2D.new()
	fall.width = 4; fall.height = 128
	fall.fill_to = Vector2(0.0, 1.0)
	fall.gradient = Gradient.new()
	_shade.texture = fall
	_window.add_child(_shade)


func _line(c: Control) -> void:
	_foot.append(c)
	add_child(c)


func _button(text_: String, family: String, icon: String = "") -> SlateButton:
	return SlateButton.new().setup(text_, icon, family, 28)


## UNLOCK with the price in Gems, shut when they fall short.
func _buy(hero: Dictionary) -> SlateButton:
	var b: SlateButton = _button("UNLOCK", "slate")
	b.name = "UnlockBtn"
	b.disabled = not HeroUnlock.can_buy(hero)
	b.pressed.connect(unlock_pressed.emit)
	b.label.get_parent().add_child(CostChip.new().setup("gems", HeroUnlock.cost(hero), 26, b.disabled).as_price())
	ButtonKit.sync_lock_dim(b)
	return b


func _try() -> SlateButton:
	var mon: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("MonetizationManager")
	var online: bool = true if mon == null else bool(mon.call("is_online"))
	var b: SlateButton = _button("FREE TRIAL (AD)" if online else "TRIAL (OFFLINE)", "gold", "ad")
	b.name = "TrialBtn"
	UiKit.fit_font(b.label, 300.0, 28, 20)
	b.disabled = not online
	b.pressed.connect(trial_pressed.emit)
	return b


func _choose() -> SlateButton:
	var b: SlateButton = _button("CHOOSE", "slate")
	b.name = "ChooseBtn"
	b.pressed.connect(picked.emit)
	return b


## The foot keeps its height; a taller card shows more of the painting.
func _place() -> void:
	_window.position = Vector2(RIM, RIM)
	_window.size = size - Vector2(RIM, RIM) * 2.0
	var foot: float = FOOT - RIM
	_art.size = Vector2(_window.size.x, _window.size.y - foot + FADE * 0.5)
	_art.texture = painting(_id, _art.size)
	_shade.size = Vector2(_window.size.x, foot + FADE)
	_shade.position = Vector2(0.0, _window.size.y - _shade.size.y)
	var g: Gradient = (_shade.texture as GradientTexture2D).gradient
	g.offsets = PackedFloat32Array([0.0, FADE * 1.2 / _shade.size.y])
	g.colors = PackedColorArray([Color(DARK, 0.0), DARK])
	_frame.size = size
	var top: float = size.y - FOOT
	var w: float = size.x - PAD * 2.0
	for i: int in range(4):
		var y: float = [6.0, 60.0, 104.0, 104.0 + LINE_H + 4.0][i]
		_foot[i].position = Vector2(PAD, top + y)
		_foot[i].size = Vector2(w, [56.0, 38.0, LINE_H, LINE_H][i])
	if tap != null:   # down to the first button
		var last: Array[Control] = _foot.filter(func(c: Control) -> bool: return c is SlateButton)
		tap.size = Vector2(size.x, size.y if last.is_empty() else last[0].position.y - 2.0)
