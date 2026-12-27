class_name DailyPickDialog
extends Control
## The gift that closes a calendar: three cards (PickCard), one to take. A Relic not owned yet (shut once all are owned), gear of a rank, or the row's
## currency. A tap lights a card, TAKE gives it: it comes once a month, so one tap is not enough.

signal picked(kind: String)   # RELIC | GEAR | CURRENCY

const CARD_H: float = 540.0
const FOOT_H: float = 140.0
const GAP: float = 14.0

var take_btn: SlateButton
var choice: String = ""

var _entry: Dictionary
var _open: Array
var _page: Control
var _title: Control
var _row: HBoxContainer
var _foot: HBoxContainer
var _rims: Dictionary = {}   # kind -> the light round its card


static func make(entry: Dictionary, open_kinds: Array) -> DailyPickDialog:
	var d := DailyPickDialog.new()
	d._entry = entry; d._open = open_kinds
	return d


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var dim := ColorRect.new()
	dim.color = Color(0.02, 0.02, 0.04, 0.88)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var frame := SafeFrame.new()
	frame.pad = Vector4(18.0, 18.0, 18.0, 18.0)
	add_child(frame)
	_page = Control.new()
	_page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(_page)
	_title = TabHeader.make("", "CHOOSE A GIFT")
	_page.add_child(_title)
	_row = HBoxContainer.new()
	_row.add_theme_constant_override("separation", int(GAP))
	_page.add_child(_row)
	var rank: String = Economy.daily_pick_gear()
	var relic: Dictionary = {"icon": "nav_talents", "col": Color("c58cf0"), "big": "1", "sub": Loc.t("Relic"), "name": Loc.t("Not owned yet")}
	if not _open.has("RELIC"): relic["off"] = true; relic["name"] = Loc.t("You own every Relic.")
	_card("RELIC", relic)
	_card("GEAR", {"icon": "sword", "col": RankStyle.gear_color(rank), "big": rank, "sub": Loc.t("Gear"), "name": Loc.t("Random")})
	var cur: String = str(_entry["currency"])
	_card("CURRENCY", {"icon": str(UiKit.CURRENCY_ICONS.get(cur, "gem")), "col": Color("5fc4ff"), "big": UiKit.fmt_short(int(_entry["amount"])), "sub": Loc.t({"gold": "Gold", "gems": "Gems", "upgradeStones": "Stones"}.get(cur, "Gems") as String), "name": Loc.t("Yours to spend")})
	_foot = HBoxContainer.new()
	_foot.add_theme_constant_override("separation", int(GAP))
	_page.add_child(_foot)
	var back: SlateButton = SlateButton.new().setup("BACK", "", "secondary", 34)
	back.pressed.connect(queue_free)
	take_btn = SlateButton.new().setup("TAKE", "", "primary", 42)
	take_btn.name = "TakeBtn"
	take_btn.disabled = true
	take_btn.pressed.connect(func() -> void: picked.emit(choice); queue_free())
	for b: SlateButton in [back, take_btn]:
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_foot.add_child(b)
	take_btn.size_flags_stretch_ratio = 1.9
	_page.resized.connect(_place)
	_place()
	UiMotion.fade_in(self, 0.15)


func _card(kind: String, d: Dictionary) -> void:
	d["id"] = kind
	var c: PickCard = PickCard.new().setup(d, false)
	c.name = kind
	c.clip_contents = false   # the light lies round it
	c.pressed.connect(_light.bind(kind))
	_row.add_child(c)
	var rim := Panel.new()
	rim.add_theme_stylebox_override("panel", StoneFrame.make("card_pick_open"))
	rim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rim.visible = false
	c.add_child(rim)
	rim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_rims[kind] = rim


func _light(kind: String) -> void:
	choice = kind
	for k: String in _rims:
		(_rims[k] as Panel).visible = k == kind
		var c: PickCard = _row.get_node(k) as PickCard
		if not c.disabled: c.modulate = Color.WHITE if k == kind else Color(0.62, 0.62, 0.68)
	take_btn.disabled = false


func _place() -> void:
	var s: Vector2 = _page.size
	if s.x < 300.0: return
	var h: float = minf(CARD_H, s.y - FOOT_H - GAP - 170.0)
	var y: float = maxf(0.0, (s.y - 170.0 - h - GAP - FOOT_H) * 0.5)
	_title.position = Vector2(0.0, y); _title.size = Vector2(s.x, 130.0)
	_row.position = Vector2(0.0, y + 170.0); _row.size = Vector2(s.x, h)
	_foot.position = Vector2(0.0, y + 170.0 + h + GAP); _foot.size = Vector2(s.x, FOOT_H)
