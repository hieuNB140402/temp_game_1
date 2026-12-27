class_name Story
extends Control
## The parts of the tutorial that are not on Home (TutorialFlow): the choice of the language, the cutscenes, the way into the teaching fight.

const BATTLE: String = "res://scenes/battle/BattleScene.tscn"

var scene: Cutscene
var board: StoryBoard


func _ready() -> void:
	var back := ColorRect.new()
	back.color = Color("050408")
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(back)
	_next.call_deferred()


func _exit_tree() -> void: FxFlip.release()
func _process(_delta: float) -> void: get_tree().quit_on_go_back = board != null   # Back asks to skip a cutscene; only the first question of all may be left


func _scene_id() -> String: return scene._id if scene != null else ""


func _root(n: String) -> Node: return get_tree().root.get_node(n)


func _next() -> void:
	match TutorialFlow.step():
		"LANG": _language()
		"NIGHT": _show("night", "FIGHT")
		"FIGHT":
			_root("ExpeditionManager").call("start_tutorial", TutorialCoach.node())
			_go(BATTLE)
		"LEGION": _show("legion", "GEAR" if TutorialFlow.again.is_empty() else "GATE")
		"GATE": _show("gate", "DONE")
		_: _go(TutorialFlow.HOME)


## The router drops a call while its curtain is still up, as it is when this scene has only just opened.
func _go(path: String) -> void:
	while bool(_root("UiRouter").get("_busy")): await get_tree().process_frame
	_root("UiRouter").call("go", path)


func _language() -> void:
	board = StoryBoard.new()
	add_child(board)
	board.languages("vi" if OS.get_locale_language() == "vi" else "en")
	board.picked.connect(func(i: int) -> void:
		Loc.choose(_root("SaveManager"), Loc.LANGS[i])
		_root("AudioManager").call("load_volumes")
		board.queue_free(); board = null
		TutorialFlow.to("NIGHT")
		_next())


func _show(id: String, then: String) -> void:
	scene = Cutscene.new().open(id)
	add_child(scene)
	scene.skip_pressed.connect(_ask.bind(id))
	scene.finished.connect(func(_skipped: bool) -> void:
		var replayed: bool = not TutorialFlow.again.is_empty()
		scene.queue_free(); scene = null
		if then == "GEAR": TutorialFlow.give()
		TutorialFlow.to(then)
		if id == "gate" and not replayed:
			_root("ExpeditionManager").call("start_stage_expedition", 1, 1)
			_go(BATTLE)
		else: _next())


## SKIP asks once: this scene, or all of the tutorial (the last scene is its end).
func _ask(id: String) -> void:
	if board != null or scene == null: return
	scene.hold(true)
	board = StoryBoard.new()
	add_child(board)
	board.skip(id != "gate")
	board.picked.connect(func(i: int) -> void:
		board.queue_free(); board = null
		if i == 0: scene.hold(false)
		elif i == 1: scene.end(true)
		else:
			TutorialFlow.skip()
			_go(TutorialFlow.HOME))


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and scene != null: _ask.call_deferred(_scene_id())   # not now: the tree takes no new child while a notification goes round
