extends "res://tools/rig/harvest_shot.gd"
## The harvest with its sounds, for a movie (MUSIC=1 keeps the theme under it):
##   godot --path <copy> --resolution 540x960 --fixed-fps 60 --write-movie <file>.avi -s tools/rig/harvest_sound.gd -- <any dir> [the groups of harvest_shot.gd]
## CUT = the movie frames of a group.


func _film(dir: String, n: int = 66) -> void:
	if not OS.has_environment("MUSIC"): root.get_node("AudioManager").call("set_music_volume", 0.0)
	var a: int = Engine.get_process_frames()
	var heard: HarvestSound = Harvest._live.sound if is_instance_valid(Harvest._live) else null
	for i: int in range(n * 2 + 30):
		await process_frame
		if is_instance_valid(heard) and i == n: print("PLAYED ", dir, " ", heard.played)
	print("CUT %s %d %d" % [dir, a, Engine.get_process_frames()])
