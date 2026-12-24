extends "res://tools/rig/buttons_screens_base.gd"
## The torches of Home in motion: 80 frames at 30 fps. Run as buttons_screens_a.gd: -- <out dir>


func _groups() -> Array[String]: return ["torch"]


func g_torch() -> void:
	rich_save()
	await make_home("HOME")
	for i: int in 80:
		await process_frame
		if i % 2 == 0: root.get_texture().get_image().save_png("%s/torch_%03d.png" % [out, i / 2])
