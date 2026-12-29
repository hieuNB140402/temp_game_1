extends CanvasLayer
## Global UI behaviour: the project theme on the root window, press feedback for every button
## (a black layer, click sound, a short buzz on phones) and fade transitions between scenes.
## A button opts out of the feedback with the group "no_press_fx" (the time-critical DODGE / PARRY buttons).

const BATTLE: String = "res://scenes/battle/BattleScene.tscn"
const FADE_OUT_SEC: float = 0.18
const FADE_IN_SEC: float = 0.26
const SWIPE_SLOP: int = 12          # how far a finger moves before a press inside a list becomes a swipe (less is still a tap)

var _fade: ColorRect
var _theme: Theme
var _busy: bool = false


func _ready() -> void:
	layer = 120
	process_mode = Node.PROCESS_MODE_ALWAYS
	_theme = UiKit.build_theme()
	get_tree().root.theme = _theme
	_fade = ColorRect.new()
	_fade.color = UiTokens.INK
	_fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fade.modulate.a = 0.0
	add_child(_fade)
	get_tree().node_added.connect(_on_node_added)


func _process(delta: float) -> void:
	var real: float = delta / maxf(Engine.time_scale, 0.001)
	UiTap.clock += real
	UiPress.tick(real)


## Every touch passes UiTap before the interface sees it.
func _input(ev: InputEvent) -> void:
	if UiTap.refuses(ev, get_tree()): get_viewport().set_input_as_handled()


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_WINDOW_FOCUS_OUT]: UiTap.forget()


func _on_node_added(n: Node) -> void:
	# a theme does not cross a CanvasLayer / Node2D: give every Control tree that starts under one the project theme
	var c: Control = n as Control
	if c != null and c.theme == null and not (c.get_parent() is Control):
		c.theme = _theme
	if c != null: _let_swipes_through(c)
	var b: BaseButton = n as BaseButton
	if b == null or b.has_meta(&"press_fx"):   # a node re-entering the tree (re-parented) is hooked once only
		return
	b.set_meta(&"press_fx", true)
	b.button_down.connect(_on_down.bind(b))
	b.button_up.connect(_on_up.bind(b))
	b.pressed.connect(_on_pressed.bind(b))


## A list must follow a finger wherever it lands: a card, a button or a box that stops the press would leave the ScrollContainer without it, and the swipe
## would do nothing. Everything inside a list passes the press on (it still gets its own taps); the list cancels a press that turns into a swipe.
func _let_swipes_through(c: Control) -> void:
	if c is ScrollContainer:
		(c as ScrollContainer).scroll_deadzone = SWIPE_SLOP
		return
	if c.mouse_filter != Control.MOUSE_FILTER_STOP or c is ScrollBar: return
	var p: Node = c.get_parent()
	while p is Control:
		if p is ScrollContainer:
			c.mouse_filter = Control.MOUSE_FILTER_PASS
			return
		p = p.get_parent()


func _skip(b: BaseButton) -> bool:
	return b.is_in_group("no_press_fx") or b.disabled


func _on_down(b: BaseButton) -> void:
	_alone(b)
	if _skip(b):
		return
	UiTap.hold(b)
	UiPress.down(b)


## A button on another button (the dots of a poster) takes the touch alone: inside a list the press goes on to what lies under it (`_let_swipes_through`),
## so the buttons it lies on are deaf while this one event passes them by. The list still hears it and can swipe.
func _alone(b: BaseButton) -> void:
	var p: Node = b.get_parent()
	while p is Control:
		var under: BaseButton = p as BaseButton
		if under != null and under.mouse_filter != Control.MOUSE_FILTER_IGNORE:   # not its `button_mask`: a touch asks nothing of that
			under.set_deferred(&"mouse_filter", under.mouse_filter)
			under.mouse_filter = Control.MOUSE_FILTER_IGNORE
		p = p.get_parent()


func _on_up(b: BaseButton) -> void:
	UiTap.let_go(b)
	UiPress.up(b)


func _on_pressed(b: BaseButton) -> void:
	if b.is_in_group("no_press_fx"):
		return
	var am: Node = get_tree().root.get_node_or_null("AudioManager")
	if am != null:
		am.call("play_sfx", "sfx_ui_click", -4.0)
	if OS.has_feature("mobile"):
		Input.vibrate_handheld(12, 0.35)


## Fade to ink, change scene, fade back in. Input is blocked while the curtain is up.
func go(scene_path: String) -> void:
	if _busy:
		return
	_busy = true
	_fade.mouse_filter = Control.MOUSE_FILTER_STOP
	var early: bool = DisplayServer.get_name() != "headless" and ResourceLoader.load_threaded_request(scene_path) == OK   # read behind the curtain while it falls
	var tw: Tween = create_tween()
	tw.tween_property(_fade, "modulate:a", 1.0, FADE_OUT_SEC).set_ease(Tween.EASE_IN)
	await tw.finished
	get_tree().paused = false
	var cover: Control = null
	if scene_path == BATTLE:   # a fight: the Loading screen stands while everything the run needs is read
		if get_tree().current_scene is CanvasItem: (get_tree().current_scene as CanvasItem).hide()
		UiTokens.forget_letters()   # Home's
		MenuPics.away()
		cover = (load("res://scenes/boot/LoadingScreen.gd") as GDScript).new() as Control   # by its path: its code is the whole battle, too much to read before the splash
		add_child(cover)
		move_child(cover, 0)
		_fade.modulate.a = 0.0
		await cover.call("fill")
	while early and ResourceLoader.load_threaded_get_status(scene_path) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: await get_tree().process_frame
	var packed: PackedScene = ResourceLoader.load_threaded_get(scene_path) as PackedScene if early else null
	if packed != null: get_tree().change_scene_to_packed(packed)
	else: get_tree().change_scene_to_file(scene_path)
	await get_tree().process_frame
	await get_tree().process_frame
	if cover != null:
		await cover.call("leave")
		_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_busy = false
		return
	var tw2: Tween = create_tween()
	tw2.tween_property(_fade, "modulate:a", 0.0, FADE_IN_SEC).set_ease(Tween.EASE_OUT)
	await tw2.finished
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_busy = false
