extends "res://tools/rig/buttons_screens_base.gd"
## A gift of the ARCHIVE taken by a tap, then all by CLAIM ALL, as frames of a film: the page of a hero (f_####) and of an enemy (g_####).
##   BLADE_LANG=vi godot --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/gift_tap_shot.gd -- <out dir>

const ALDRIC: String = "hero_aldric_veyr"
var _n: int = 0
var _finger: Panel


func _tag() -> String: return "gifts"
func _groups() -> Array[String]: return ["gifts"]


func _roll(frames: int, tag: String) -> void:
	for i: int in range(frames):
		await process_frame
		await RenderingServer.frame_post_draw
		if i % 2 == 0:
			root.get_viewport().get_texture().get_image().save_png("%s/%s_%04d.png" % [out, tag, _n]); _n += 1


func _tap(c: Control, tag: String) -> void:
	var at: Vector2 = c.get_global_rect().get_center()
	_finger.position = at - Vector2(45.0, 45.0); _finger.visible = true
	for down: bool in [true, false]:
		var e := InputEventScreenTouch.new()
		e.pressed = down; e.position = root.get_final_transform() * at
		Input.parse_input_event(e); Input.flush_buffered_events()
		await _roll(6, tag)
	_finger.visible = false; _finger.mouse_filter = Control.MOUSE_FILTER_IGNORE


func g_gifts() -> void:
	rich_save({"all_cleared": true})
	var store: Dictionary = ArchiveBook._store()
	(store["wins"] as Dictionary)[ALDRIC] = 136
	ArchiveBook.note_met("enemy_malvok")
	(store["kills"] as Dictionary)["enemy_malvok"] = 415
	(store["claimed"] as Dictionary)[ALDRIC] = [0]
	HeroLevels._all()[ALDRIC] = {"xp": HeroLevels.xp_at(17) + 40, "spent": {}, "resets": 0, "gifts": [5]}
	var home: MainHome = await make_home("ARCHIVE")
	var top := CanvasLayer.new(); top.layer = 90; root.add_child(top)
	_finger = Panel.new(); _finger.size = Vector2(90.0, 90.0); _finger.visible = false; _finger.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var s := StyleBoxFlat.new(); s.bg_color = Color(1.0, 1.0, 1.0, 0.45); s.set_corner_radius_all(45); s.border_color = Color.WHITE; s.set_border_width_all(4)
	_finger.add_theme_stylebox_override("panel", s); top.add_child(_finger)
	await _film(home, "HEROES", ALDRIC, ["Gift_10", "Goal1"], "f")
	await _film(home, "MONSTERS", "enemy_malvok", ["Goal1"], "g")


func _film(home: MainHome, section: String, id: String, ones: Array, tag: String) -> void:
	home._open_archive(section)
	await _wait(24)
	var shelf: ArchiveShelf = home.popup_host.get_child(home.popup_host.get_child_count() - 1) as ArchiveShelf
	shelf.read(id)
	await _wait(24)
	var page: ArchiveEntry = shelf.get_child(shelf.get_child_count() - 1) as ArchiveEntry
	_n = 0
	await _roll(20, tag)
	for one: String in ones:
		await _tap(page.find_child(one, true, false) as Control, tag)
		await _roll(50, tag)
	await _tap(page.claim_btn, tag)
	await _roll(76, tag)
	shelf.close()
	await _wait(24)
