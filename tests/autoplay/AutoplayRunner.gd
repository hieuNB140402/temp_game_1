extends Node
## Registered as an autoload, but it does nothing unless the build has the "autoplay" feature tag (export preset "Android Autoplay": its own package, so the real
## game and its save are never touched). The bot is loaded by its path: naming it here would read the whole battle code as the real game starts.


func _ready() -> void:
	if OS.has_feature("autoplay"): get_tree().root.add_child.call_deferred((load("res://tests/autoplay/AutoplayGame.gd") as GDScript).new() as Node)
	queue_free()
