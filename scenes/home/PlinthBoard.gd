class_name PlinthBoard
extends Control
## A small board over Home around one picture on the candle plinth (the AFK chest, the "+" of the wallet): the title on its ribbon, X in the corner,
## the picture, then what the board itself puts into `body`. X, a tap beside it and the phone's Back close it; it stays built for the next time.

const STAGE_H: float = 420.0
const MARGIN: float = 72.0      # from the frame to what lies in it
const OUT: float = MARGIN - 14.0   # the X stands out over that margin

var title: Label
var close_btn: Button
var body: VBoxContainer
var stage: PlinthPicture
var _back_quits: bool = true   # what Back did before the board came up


func _shell(width: float, stage_h: float = STAGE_H) -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var dim := ColorRect.new()
	dim.name = "Dim"
	dim.color = UiTokens.DIM
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var card := PanelContainer.new()
	card.name = "Card"
	var frame: StyleBox = UiKit.frame_box("panel").duplicate() as StyleBox
	frame.content_margin_left = MARGIN; frame.content_margin_right = MARGIN; frame.content_margin_top = 52.0; frame.content_margin_bottom = MARGIN
	card.add_theme_stylebox_override("panel", frame)
	card.set_anchors_preset(Control.PRESET_CENTER)
	card.offset_left = -width * 0.5; card.offset_right = width * 0.5
	card.grow_vertical = Control.GROW_DIRECTION_BOTH
	add_child(card)
	body = VBoxContainer.new()
	body.name = "VBox"
	body.add_theme_constant_override("separation", 18)
	card.add_child(body)
	var head := Control.new()
	head.name = "Head"
	head.custom_minimum_size = Vector2(0.0, 112.0)
	body.add_child(head)
	title = Label.new()
	head.add_child(title)
	UiKit.setup_popup(card, title)
	title.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	title.grow_horizontal = Control.GROW_DIRECTION_BOTH; title.grow_vertical = Control.GROW_DIRECTION_BOTH
	close_btn = Button.new()
	close_btn.name = "CloseBtn"
	close_btn.text = "X"
	close_btn.focus_mode = Control.FOCUS_NONE
	close_btn.add_theme_font_size_override("font_size", 34)
	ButtonKit.assign(close_btn, "danger")
	head.add_child(close_btn)
	close_btn.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	close_btn.offset_left = OUT - UiTokens.TOUCH; close_btn.offset_right = OUT; close_btn.offset_top = -38.0; close_btn.offset_bottom = UiTokens.TOUCH - 38.0
	close_btn.pressed.connect(func() -> void: visible = false)
	stage = PlinthPicture.new()
	stage.custom_minimum_size = Vector2(0.0, stage_h)
	body.add_child(stage)
	_back_quits = get_tree().quit_on_go_back
	visibility_changed.connect(_on_shown)
	_on_shown()


## The day's ads of an offer that are left, as gems under a WATCH AD button.
func _pips() -> AdPips:
	var p := AdPips.new()
	p.name = "AdsLeft"
	return p


func _on_shown() -> void:
	if not is_inside_tree(): return
	if visible:
		_back_quits = get_tree().quit_on_go_back
		get_tree().set_deferred("quit_on_go_back", false)
	else: get_tree().set_deferred("quit_on_go_back", _back_quits)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and is_visible_in_tree(): visible = false


static func is_online(from: Node) -> bool:
	var mon: Node = from.get_tree().root.get_node_or_null("MonetizationManager")
	return true if mon == null else bool(mon.call("is_online"))
