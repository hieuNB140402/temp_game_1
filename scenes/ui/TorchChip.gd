class_name TorchChip
extends CurrencyChip
## The Torches in the top bar, beside the other resources: a torch, how many of the five burn and, while one is out, the time until the next.
## The "+" (and the whole chip) opens their board (TorchBoard).

var clock: Label
var _pic: TextureRect
var _wait: float = 0.0


func _init() -> void:
	name = "TorchChip"
	_pic = TextureRect.new()
	_pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_pic.custom_minimum_size = UiKit.TORCH_BOX * (52.0 / UiKit.TORCH_BOX.y)
	_pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pic.texture_filter = UiKit.ICON_FILTER
	setup(_pic, Color("ffb45a"), true)
	value_label.size_flags_horizontal = Control.SIZE_FILL
	value_label.clip_text = false
	clock = Label.new()
	clock.name = "NextTorch"
	clock.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	clock.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	clock.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	UiTokens.style(clock, "number", UiKit.CREAM)
	clock.add_theme_font_size_override("font_size", 24)
	plus_badge.get_parent().add_child(clock)
	plus_badge.get_parent().move_child(clock, plus_badge.get_index())


func _process(delta: float) -> void:
	_wait -= delta
	if _wait <= 0.0 and is_visible_in_tree(): refresh()


func refresh() -> void:
	_wait = 0.25
	var n: int = Torches.left()
	var secs: int = Torches.next_in()
	var txt: String = "%d/%d" % [n, Torches.most()]
	var line: String = "" if secs <= 0 else Torches.clock_text(secs)
	if value_label.text != txt:
		value_label.text = txt
		_pic.texture = load("res://assets/sprites/ui/torch/%s_s.png" % ("lit" if n > 0 else "spent")) as Texture2D
		_pic.self_modulate = Color.WHITE if n > 0 else Color(1.9, 1.9, 2.0)   # cold iron would sink into the dark chip
	if clock.text != line: clock.text = line
