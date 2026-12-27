class_name DayCell
extends Control
## One day of the Daily Login calendar: its number, its gift (or two), a tick once it was taken. Today's glows; the gift that closes a week is larger.

enum { PAST, TODAY, NEXT, AHEAD }   # NEXT: tomorrow's, once today's was taken

const RIM: float = 7.0
const HOT := Color(1.0, 0.55, 0.15, 0.62)
const RARE := Color(0.58, 0.32, 0.85, 0.5)

static var _halo: GradientTexture2D

var day: int = 0
var state: int = AHEAD


func setup(entry: Dictionary, new_state: int) -> DayCell:
	day = int(entry["day"])
	state = new_state
	name = "Day%d" % day
	var big: bool = bool(entry.get("big", false))
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fill(_flat(Color("101014") if state == PAST else Color("18181d")), RIM)
	if state == TODAY or (big and state != PAST):
		var g := TextureRect.new()
		g.texture = _light()
		g.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		g.modulate = HOT if state == TODAY else RARE
		_fill(g, RIM)
		if state == TODAY: UiLive.breathe(g)
	var gifts := HBoxContainer.new()
	gifts.alignment = BoxContainer.ALIGNMENT_CENTER
	gifts.add_theme_constant_override("separation", 22 if big else 8)
	_fill(gifts, RIM)
	gifts.offset_top = 16.0
	var two: bool = entry.has("extra")
	if bool(entry.get("pick", false)):
		gifts.add_child(_gift(UiKit.icon_rect("gift", 150), Loc.t("CHOOSE 1 OF 3"), 25))
	else:
		var px: int = (104 if two else 150) if big else (64 if two else 80)
		gifts.add_child(_gift(UiKit.currency_icon(str(entry["currency"]), px), UiKit.fmt_short(int(entry["amount"])), 36 if big else 28))
		if two:
			var x: Dictionary = entry["extra"]
			gifts.add_child(_gift(UiKit.currency_icon(str(x["currency"]), px), UiKit.fmt_short(int(x["amount"])), 36 if big else 28))
	if state == PAST: gifts.modulate = Color(0.5, 0.5, 0.55)
	var num: Label = ArchiveArt.text(str(day), 26, UiTokens.GOLD_LIGHT if state in [TODAY, NEXT] or (big and state != PAST) else UiTokens.TEXT_MUTED, false)
	var framed: bool = state in [TODAY, NEXT] or (big and state != PAST)   # a gold line runs inside the stone
	num.position = Vector2(28.0, 18.0) if framed else Vector2(20.0, 10.0)
	add_child(num)
	if state == PAST:
		var tick: TextureRect = UiKit.icon_rect("check", 44)
		tick.name = "Tick"
		add_child(tick)
		tick.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
		tick.offset_left = -56.0; tick.offset_right = -12.0; tick.offset_top = 10.0; tick.offset_bottom = 54.0
	var rim := Panel.new()
	rim.add_theme_stylebox_override("panel", StoneFrame.make("card_pick_open" if state == TODAY else ("card_on_open" if framed else "card_open")))
	_fill(rim, 0.0)
	return self


func _fill(c: Control, inset: float) -> void:
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(c)
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, int(inset))


static func _flat(col: Color) -> ColorRect:
	var r := ColorRect.new()
	r.color = col
	return r


static func _gift(icon: Control, words: String, px: int) -> Control:
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override("separation", -2)
	icon.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if icon is TextureRect: UiKit.crisp(icon as TextureRect)
	v.add_child(icon)
	v.add_child(ArchiveArt.text(words, px, UiKit.CREAM))
	return v


static func _light() -> GradientTexture2D:
	if _halo == null:
		var g := Gradient.new()
		g.set_color(0, Color.WHITE); g.set_color(1, Color(1.0, 1.0, 1.0, 0.0))
		_halo = GradientTexture2D.new()
		_halo.gradient = g; _halo.width = 64; _halo.height = 64
		_halo.fill = GradientTexture2D.FILL_RADIAL
		_halo.fill_from = Vector2(0.5, 0.5); _halo.fill_to = Vector2(1.05, 0.5)
	return _halo
