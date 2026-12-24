class_name ExpCard
extends PanelContainer
## The end of a run, won or lost: over the result card, the hero's portrait and level, and one bar that takes in all the experience of the run. For every
## level gained it fills to the end, its fire flows into the portrait (ExpCardFx) and "LEVEL UP!" lights up; then it goes on from nothing. It sits on the
## dim behind the result card, so it waits for that to show, and goes with it. Never takes a tap.

const SIZE := Vector2(940.0, 250.0)
const GAP: float = 26.0            # to the result card under it
const TOP_ROOM: float = 104.0      # the band with the bag stays free
const FILL_SECS: float = 0.9       # a whole bar; a part of one takes its share, never under FILL_LEAST
const FILL_LEAST: float = 0.45
const REST_SECS: float = 0.55      # a full bar rests while its fire flows
const ALL_SECS: float = 5.0        # a run of many levels plays faster, within this

var _run: Dictionary = {}
var _bar: LevelBar
var _gain: Label
var _note: Label
var _up: Label
var _fx: ExpCardFx
var _face: Panel
var _shown: bool = false


## The run is over: `dim` is the backdrop its result card stands on. Nothing earned, nothing shown.
static func show_on(dim: Control) -> void:
	var run: Dictionary = HeroLevels.take_run()
	if dim == null or int(run.get("gain", 0)) <= 0: return
	var c := ExpCard.new()
	c.name = "ExpCard"
	c._run = run
	dim.add_child(c)


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	z_index = 2
	modulate.a = 0.0
	add_theme_stylebox_override("panel", HomeChrome.make("plate"))
	custom_minimum_size = SIZE
	var hb := HBoxContainer.new()
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_theme_constant_override("separation", 30)
	add_child(hb)
	var hid: String = str(_run["hero"])
	_face = ArchiveArt.portrait("HEROES", hid, str(ArchiveBook.unit("HEROES", hid).get("rank", "B")), true)
	_face.custom_minimum_size = Vector2(176.0, 176.0)
	_face.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(_face)
	var vb := VBoxContainer.new()
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 12)
	hb.add_child(vb)
	_gain = ArchiveArt.text("", 52, UiKit.GOLD)
	_gain.name = "GainLbl"
	_gain.add_theme_font_override("font", UiTokens.bold_font())
	vb.add_child(_gain)
	_bar = LevelBar.make(34, 40.0, true)
	vb.add_child(_bar)
	_note = ArchiveArt.text("", 28, UiKit.CYAN)
	_note.name = "NoteLbl"
	_note.custom_minimum_size.y = 38.0
	vb.add_child(_note)
	_fx = ExpCardFx.new()
	add_child(_fx)
	_up = Label.new()
	_up.name = "LevelUpLbl"
	_up.text = "LEVEL UP!"
	_up.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_up.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiTokens.style(_up, "title", UiTokens.GOLD_LIGHT)
	_up.add_theme_font_size_override("font_size", 92)
	_up.add_theme_constant_override("outline_size", 18)
	_up.modulate.a = 0.0
	_fx.add_child(_up)
	_step(float(_run["from"]))
	visibility_changed.connect(_on_seen)
	_on_seen.call_deferred()   # a hero who dies slowly hides the dim again in this same frame


func _on_seen() -> void:
	if is_visible_in_tree() and not _shown:
		_shown = true
		_play.call_deferred()
	elif _shown and not is_visible_in_tree(): queue_free()   # the next run, or home


## Over the result card, under the top band.
func _place() -> void:
	reset_size()
	var sa: Node = get_tree().root.get_node_or_null("SafeArea")
	var vp: Rect2 = get_viewport_rect()
	var room: Rect2 = sa.call("content_rect", vp.size) if sa != null else vp
	var under: float = room.get_center().y
	for c: Node in get_parent().get_children():
		if c is PanelContainer and c != self and (c as Control).visible: under = minf(under, (c as Control).position.y)
	position = Vector2(room.get_center().x - size.x * 0.5, maxf(room.position.y + TOP_ROOM, under - GAP - size.y))


func _play() -> void:
	await get_tree().process_frame   # the result card has its size now
	if not is_inside_tree(): return
	_place()
	var from: int = int(_run["from"])
	var to: int = int(_run["to"])
	var first: int = HeroLevels.level_of(from)
	var last: int = HeroLevels.level_of(to)
	var parts: Array[Vector2] = []   # the experience where each bar begins and ends
	for l: int in range(first, last + 1): parts.append(Vector2(maxi(from, HeroLevels.xp_at(l)), mini(to, HeroLevels.xp_at(l + 1) - 1) if l < last else to))
	var pace: float = maxf(1.0, (FILL_SECS + REST_SECS) * float(parts.size()) / ALL_SECS)
	var home: float = position.y
	position.y = home + 28.0
	var tw: Tween = create_tween()
	tw.tween_property(self, "modulate:a", 1.0, 0.35).set_trans(Tween.TRANS_SINE)
	tw.parallel().tween_property(self, "position:y", home, 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_callback(_fx.feed.bind(true))
	for i: int in range(parts.size()):
		var share: float = (parts[i].y - parts[i].x) / float(maxi(1, HeroLevels.need(first + i)))
		tw.tween_method(_step, parts[i].x, parts[i].y, maxf(FILL_LEAST, FILL_SECS * share) / pace).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		if first + i < last:
			tw.tween_callback(_level_up)
			tw.tween_interval(REST_SECS / pace)
	tw.tween_callback(func() -> void:
		_fx.feed(false)
		_tell(last - first))


func _step(xp: float) -> void:
	_bar.show_xp(HeroLevels.progress_at(int(xp)))
	_gain.text = Loc.t("+%s EXP") % UiKit.fmt_int(int(xp) - int(_run["from"]))
	var b: Rect2 = _bar.bar.get_global_rect()
	_fx.head = _fx.get_global_transform().affine_inverse() * Vector2(b.position.x + b.size.x * float(_bar.bar.value / _bar.bar.max_value), b.get_center().y)


## The bar is full: it glows, its fire goes to the portrait, and the words light up from ember to gold.
func _level_up() -> void:
	_fx.flow(Rect2(_face.global_position - _fx.global_position, _face.size))
	var warm: Tween = _bar.bar.create_tween()
	warm.tween_property(_bar.bar, "modulate", Color(1.55, 1.4, 1.15), 0.2).set_trans(Tween.TRANS_SINE)
	warm.tween_property(_bar.bar, "modulate", Color.WHITE, 0.45).set_trans(Tween.TRANS_SINE)
	var face: Tween = _face.create_tween()
	face.tween_interval(ExpCardFx.FLOW_SECS * 0.7)
	face.tween_property(_face, "modulate", Color(1.35, 1.2, 1.0), 0.35).set_trans(Tween.TRANS_SINE)
	face.tween_property(_face, "modulate", Color.WHITE, 0.9).set_trans(Tween.TRANS_SINE)
	var tw: Tween = _up.create_tween()
	tw.tween_interval(ExpCardFx.FLOW_SECS * 0.6)
	if _up.modulate.a < 0.5:   # the first level of the run brings the words in
		_up.size = Vector2(size.x, 120.0)
		_up.position = Vector2(0.0, -88.0)
		_up.modulate = Color(1.0, 0.42, 0.16, 0.0)
		tw.tween_property(_up, "modulate:a", 1.0, 0.45).set_trans(Tween.TRANS_SINE)
		tw.parallel().tween_property(_up, "position:y", -104.0, 0.7).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		tw.parallel().tween_property(_up, "modulate:g", 1.0, 0.75).set_trans(Tween.TRANS_SINE)
		tw.parallel().tween_property(_up, "modulate:b", 1.0, 0.75).set_trans(Tween.TRANS_SINE)
	else:
		tw.tween_property(_up, "modulate", Color(1.3, 1.08, 1.0), 0.3).set_trans(Tween.TRANS_SINE)
		tw.tween_property(_up, "modulate", Color.WHITE, 0.6).set_trans(Tween.TRANS_SINE)
	var am: Node = get_tree().root.get_node_or_null("AudioManager")
	if am != null: am.call("play_sfx", "sfx_qte_perfect")


## What the new levels brought; the red dots at home show the way.
func _tell(levels: int) -> void:
	if levels <= 0: return
	var n: int = HeroLevels.free_points(str(_run["hero"]))
	_note.text = Loc.t("%d POINTS TO SPEND") % n if n > 1 else Loc.t("1 POINT TO SPEND")
	if HeroLevels.gift_waits(str(_run["hero"])): _note.text += "  •  " + Loc.t("A GIFT IN THE ARCHIVE")
	UiKit.fit_font(_note, _note.size.x, 28, 22)
	_note.modulate.a = 0.0
	_note.create_tween().tween_property(_note, "modulate:a", 1.0, 0.25)
