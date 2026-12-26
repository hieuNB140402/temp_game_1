extends "res://tools/rig/buttons_screens_base.gd"
## Every place with a red dot (RedDot), at the window's true size, and for each dot a line: is it on its parent's corner, on the screen and uncut?
##   BLADE_LANG=vi godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/red_dots_shot.gd -- <out dir>
## GIF=1 saves 72 frames of Home instead.


func _tag() -> String: return "red"
func _groups() -> Array[String]: return ["red"]


func _shot(what: String) -> void:
	await _wait(14)
	var bad: int = 0
	var n: int = 0
	for d: Node in root.find_children("*", "TextureRect", true, false):
		if not d is RedDot or not (d as Control).is_visible_in_tree(): continue
		n += 1
		var r: Rect2 = (d as Control).get_global_rect()
		var corner: Vector2 = (d.get_parent() as Control).get_global_rect().position + Vector2((d.get_parent() as Control).get_global_rect().size.x, 0.0)
		var why: String = "" if r.has_point(corner) else " off its corner"
		if r.end.x > root.get_visible_rect().size.x or r.position.y < 0.0: why += " off the screen"
		var p: Node = d.get_parent()
		if not what in ["home", "hero", "shop", "modes", "archive"] and not (d as Node).get_path().get_concatenated_names().contains("PopupHost"): continue
		if r.position.y > root.get_visible_rect().size.y - 60.0: continue   # further down the page
		while p is Control:
			if ((p as Control).clip_contents or p is ScrollContainer) and not (p as Control).get_global_rect().encloses(r): why += " cut by %s" % p.name
			p = p.get_parent()
		if not why.is_empty(): bad += 1; print("DOT %s: %s %s%s" % [what, d.get_parent().name, r, why])
	print("DOTS %s: %d, faults %d" % [what, n, bad])
	root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, what])


func g_red() -> void:
	rich_save({"all_cleared": true})
	var d: Dictionary = sm.data as Dictionary
	var store: Dictionary = ArchiveBook._store()
	for id: String in ArchiveBook.ids("HEROES"): (store["wins"] as Dictionary)[id] = 136
	for id: String in ArchiveBook.ids("MONSTERS"):
		ArchiveBook.note_met(id)
		(store["kills"] as Dictionary)[id] = 415
	HeroLevels._all()["hero_aldric_veyr"] = {"xp": HeroLevels.xp_at(17) + 40, "spent": {}, "resets": 0, "gifts": [5]}
	d["abyss"] = {"bestFloor": 40}
	d["relics"] = {"owned": {str((RelicVault._dm().call("get_all_relics")[0] as Dictionary)["id"]): 2}, "worn": []}
	for s: String in GearInfo.SLOTS: im.call("unequip_slot", s)
	TreasureRun.begin(1, 72)
	var home: MainHome = await make_home("HOME")
	for id: String in home.home_view.tabs: home.home_view.set_dot(id, true)
	home.home_view.quests_btn.dot.visible = true
	if OS.get_environment("GIF") == "1":
		await _wait(10)
		for i: int in range(72):
			await process_frame
			root.get_viewport().get_texture().get_image().save_png("%s/g_%02d.png" % [out, i])
		return
	await _shot("home")
	home.switch_tab("HERO"); await _shot("hero")
	home.switch_tab("SHOP"); await _shot("shop")
	home.switch_tab("MODES"); await _shot("modes")
	home.switch_tab("ARCHIVE"); await _shot("archive")
	for sec: String in ["HEROES", "MONSTERS"]:
		home._open_archive(sec)
		var shelf: ArchiveShelf = home.popup_host.get_child(home.popup_host.get_child_count() - 1) as ArchiveShelf
		await _shot("list_%s" % sec.to_lower())
		shelf.read("hero_aldric_veyr" if sec == "HEROES" else "enemy_malvok")
		await _shot("page_%s" % sec.to_lower())
		shelf.free()
	home._open_archive("FEATS")
	await _shot("feats")
