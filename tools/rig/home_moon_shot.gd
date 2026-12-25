extends "res://tools/rig/buttons_screens_base.gd"
## Home at the size of the window, true size (the moon must lie under every view), one file: NOTCH="132,66" gives one, SHOT the file name.
##   godot --path <copy> --resolution 906x1088 --fixed-fps 30 -s tools/rig/home_moon_shot.gd -- <out dir>


func _tag() -> String: return "moon"
func _groups() -> Array[String]: return ["moon"]


func g_moon() -> void:
	rich_save()
	var notch: PackedStringArray = OS.get_environment("NOTCH").split(",")
	if notch.size() == 2: root.get_node("SafeArea").call("simulate", notch[0].to_float(), notch[1].to_float(), 0.0, 0.0)
	var home: MainHome = await make_home("HOME")
	await _wait(12)
	var view: HomeStageView = home.home_view
	var moon: Sprite2D = view._back._moon
	var r := Rect2(moon.global_position + Vector2.ZERO, moon.texture.get_size() * moon.scale)
	print("MOON %s view %s rect %s | bar foot %d | goal foot %d" % [OS.get_environment("SHOT"), home.get_viewport_rect().size, r, home.top_bar.get_global_rect().end.y, view.next_goal.get_global_rect().end.y])
	root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, OS.get_environment("SHOT")])
