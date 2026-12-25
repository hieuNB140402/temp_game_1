class_name QuestCard
extends Panel
## A card of the QUESTS screen: a daily task (picture, what to do, how far; gold with a check once done), or a milestone (its name, what it asks, its
## gift; a CLAIM button with the gift once it can be taken, dark with a check after).

signal claim_pressed

const LIT: Color = Color(1.9, 1.35, 0.6)
const PAD: float = 14.0

var claim_btn: SlateButton = null
var _top: Array = []      # [control, height]: under each other from the top
var _text: Control        # the box between the top and the foot
var _foot: Array = []     # the same, up from the foot


func _init() -> void:
	theme_type_variation = "Card"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	resized.connect(_place)


func show_task(t: Dictionary) -> QuestCard:
	var done: bool = bool(t["done"])
	name = "Task_%s" % str(t["id"])
	self_modulate = LIT if done else Color.WHITE
	_top.append([_icon(str(t["icon"]), 128), 132.0])
	_say(str(t["title"]), 28, UiKit.CREAM)
	if done:
		_foot.append([_icon("check", 60), 64.0])
	else:
		_foot.append([_line("%d/%d" % [int(t["have"]), int(t["need"])], 30, UiKit.GOLD), 40.0])
		_foot.append([_bar(float(t["have"]), float(t["need"])), 16.0])
	return self


## `count` is "1/3" for a milestone that counts something, else empty.
func show_milestone(q: Dictionary, done: bool, taken: bool, count: String = "") -> QuestCard:
	name = "Quest_%s" % str(q["id"])
	self_modulate = LIT if done and not taken else Color.WHITE
	var full: String = Loc.t(str(q.get("title", "")))   # "Name (what to do)"
	var title: Label = _line(Loc.up(full.get_slice(" (", 0)), 26, UiTokens.TEXT_MUTED if taken else UiTokens.GOLD_LIGHT)
	UiTokens.style(title, "title", UiTokens.TEXT_MUTED if taken else UiTokens.GOLD_LIGHT)
	UiKit.fit_font(title, 306.0, 26, 18)
	_top.append([title, 40.0])
	_say(full.get_slice(" (", 1).trim_suffix(")"), 23, UiTokens.TEXT_MUTED if taken else UiKit.CREAM)
	if taken:
		_foot.append([_icon("check", 60), 84.0])
		return self
	var gift: CostChip = CostChip.new().setup(str(q.get("currency", "gold")), int(q.get("amount", 0)), 28, false, true)
	if not done:
		if not count.is_empty(): _foot.append([_line(count, 26, UiKit.GOLD), 32.0])
		_foot.append([_centred(gift), 52.0 if not count.is_empty() else 84.0])
		return self
	claim_btn = SlateButton.new().setup("CLAIM", "", "gold", 27)
	claim_btn.name = "ClaimBtn"
	claim_btn.label.get_parent().add_child(gift)
	claim_btn.pressed.connect(claim_pressed.emit)
	add_child(claim_btn)
	_foot.append([claim_btn, 100.0])
	return self


func _line(text_: String, px: int, tone: Color) -> Label:
	var l: Label = ArchiveArt.text(text_, px, tone)
	add_child(l)
	return l


func _say(text_: String, px: int, tone: Color) -> void:
	_text = Control.new()
	_text.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_text)
	var l: Label = ArchiveArt.text(text_, px, tone, true, true)
	_text.add_child(l)
	l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)   # anchored: it shrinks back once the text knows its width


func _icon(id: String, side: int) -> TextureRect:
	var r: TextureRect = UiKit.icon_rect(id, side)
	r.custom_minimum_size = Vector2.ZERO
	add_child(r)
	return r


func _centred(c: Control) -> CenterContainer:
	var box := CenterContainer.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(c)
	add_child(box)
	return box


func _bar(value: float, most: float) -> ProgressBar:
	var b := ProgressBar.new()
	b.show_percentage = false
	b.max_value = most
	b.value = value
	StoneBar.dress(b, UiTokens.EMBER_LIGHT, UiTokens.EMBER, 2.0)
	add_child(b)
	return b


func _place() -> void:
	var w: float = size.x - PAD * 2.0
	if w < 60.0: return
	var y: float = PAD
	for row: Array in _top:
		_set_row(row[0] as Control, y, w, float(row[1]))
		y += float(row[1]) + 4.0
	var foot: float = size.y - PAD
	for row: Array in _foot:
		foot -= float(row[1])
		_set_row(row[0] as Control, foot, w, float(row[1]))
		foot -= 6.0
	_text.position = Vector2(PAD + 6.0, y)
	_text.size = Vector2(w - 12.0, foot - y)


func _set_row(c: Control, y: float, w: float, h: float) -> void:
	var inset: float = 12.0 if c is ProgressBar else 0.0
	c.position = Vector2(PAD + inset, y)
	c.size = Vector2(w - inset * 2.0, h)
