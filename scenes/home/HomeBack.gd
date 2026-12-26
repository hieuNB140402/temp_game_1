class_name HomeBack
extends Node
## The phone's Back over Home, in one place: it may close the game only from the bare Home screen. Every page and board closes itself on Back; the engine
## reads `quit_on_go_back` right after telling them, so the flag must already say no while one of them is open (it is set every frame, from what is on show).
## The settings have no script of their own: they are closed here.

var _home: MainHome


static func attach(home: MainHome) -> void:
	var b := HomeBack.new()
	b.name = "HomeBack"
	b._home = home
	home.add_child(b)


func _process(_delta: float) -> void: get_tree().quit_on_go_back = may_leave()
func _exit_tree() -> void: get_tree().quit_on_go_back = true


func may_leave() -> bool:
	if _home._active_tab != "HOME" or _home.settings_modal.visible or bool(get_tree().root.get_node("UiRouter").get("_busy")): return false
	return _home.popup_host.get_children().all(func(p: Node) -> bool: return not (p is CanvasItem) or not (p as CanvasItem).visible)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and _home.settings_modal.visible: HomeModals.close(_home.settings_modal)
