extends "res://tools/rig/buttons_screens_base.gd"
## The dialog of a piece of gear at any window size: 1 against the worn one (SSS), 2 the piece that is worn, 3 a free slot, 4 most rows (accessory or
## talisman with START AP), 5 a low rank whose passive is still shut; then the STATS board: 11 points set aside,
## 12 nothing left, level 30 and a paid reset, 13 a hero on trial; then the
## story: 21 to 24 the longest part of each hero, 25 a shut part. ONLY=item|stats|story takes one group.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/item_shot.gd -- <out dir>


func _groups() -> Array[String]: return Array([OS.get_environment("ONLY")] if OS.has_environment("ONLY") else ["item", "stats", "story"], TYPE_STRING, "", null)
func _tag() -> String: return "item"


func snap(num: int, shot_name: String) -> void:   # at the window's own size
	_cut_audit(shot_name)
	_scale_audit(shot_name)
	if DisplayServer.get_name() == "headless": return
	root.get_viewport().get_texture().get_image().save_png("%s/%02d_%s.png" % [out, num, shot_name])
	if Loc.is_vi():
		for miss: String in LocAudit.scan(root): print("LOCMISS ", shot_name, " | ", miss)


func g_item() -> void:
	rich_save()
	var tab: HeroGearTab = hero_tab(await make_home("HERO"))
	var stone: Dictionary = im.call("add_equipment_instance", "eq_soulstone_sss", 14, false) as Dictionary
	for shot: Array in [[1, "against", ids["reaver"]], [2, "worn", ids["plate"]], [3, "free_slot", str(stone["instanceId"])], [5, "low_rank", ids["haori_b"]]]:
		await _open(tab, int(shot[0]), str(shot[1]), str(shot[2]))
	im.call("equip_item", str((im.call("add_equipment_instance", "eq_taiji_sss", 9, false) as Dictionary)["instanceId"]))
	await _open(tab, 4, "most_rows", str(stone["instanceId"]))


func _open(tab: HeroGearTab, num: int, shot_name: String, iid: String) -> void:
	tab.call("_open_item", iid)
	await _wait(14)
	snap(num, "item_" + shot_name)
	(last_of(root, "ItemDialog") as ItemDialog).close()
	await _wait(4)


func g_stats() -> void:
	const ALD: String = "hero_aldric_veyr"
	rich_save()
	HeroLevels.grant(ALD, HeroLevels.xp_at(12) + 280)
	HeroLevels.spend(ALD, {"attack": 5, "maxHp": 3})
	var tab: HeroGearTab = hero_tab(await make_home("HERO"))
	var d: StatsDialog = await _stats(tab)
	d.call("_move", "attack", 1); d.call("_move", "critRate", 1)
	await _wait(6)
	snap(11, "stats_points")
	d.close()
	HeroLevels.reset(ALD)
	HeroLevels.grant(ALD, 999999)
	HeroLevels.spend(ALD, {"attack": 14, "maxHp": 8, "defense": 4, "critRate": 3})
	d = await _stats(tab)
	snap(12, "stats_max")
	d.close()
	tab.call("_activate_trial_hero", "hero_hellfire_samurai")
	await _wait(10)
	d = await _stats(tab)
	snap(13, "stats_trial")
	d.close()


func _stats(tab: HeroGearTab) -> StatsDialog:
	tab.call("_on_stats_pressed")
	await _wait(20)
	return last_of(root, "StatsDialog") as StatsDialog


func g_story() -> void:
	rich_save()
	(sm.data["roster"]["unlockedHeroes"] as Array).assign((dm.call("get_all_heroes") as Array).map(func(h: Dictionary) -> String: return str(h["id"])))
	for n: int in range(100):
		for h: Dictionary in dm.call("get_all_heroes") as Array: ArchiveBook.note_win("enemy_malvok", str(h["id"]))
	var tab: HeroGearTab = hero_tab(await make_home("HERO"))
	var num: int = 21
	for h: Dictionary in dm.call("get_all_heroes") as Array:
		if not h.has("story"): continue
		var best: int = 0
		var parts: Array = (h["story"] as Dictionary)["parts"] as Array
		for i: int in range(parts.size()):
			if ArchiveBook.is_reached(str(h["id"]), ArchiveBook.goals("HEROES", str(h["id"]))[i] as Dictionary) and str((parts[i] as Dictionary)["text"]).length() > str((parts[best] as Dictionary)["text"]).length(): best = i
		var d := StoryDialog.new()
		GearInfo.popup_host(tab).add_child(d)
		d.open_for(h)
		d.read_part(best)
		await _wait(14)
		snap(num, "story_" + str(h["id"]))
		if num == 24:
			d.read_part(4)
			await _wait(6)
			snap(25, "story_shut")
		d.close()
		await _wait(4)
		num += 1
