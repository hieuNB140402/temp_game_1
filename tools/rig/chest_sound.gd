extends "res://tools/rig/chest_shot.gd"
## The openings with their sounds, for a movie:
##   godot --path <copy> --resolution 540x960 --fixed-fps 60 --write-movie <file>.avi -s tools/rig/chest_sound.gd -- <any dir>
## x1 of rank SR, x1 of rank SSS, then x10 with an SSS.
func g_chest() -> void:
	rich_save()
	root.get_node("AudioManager").call("set_music_volume", 0.0)
	var home: MainHome = await make_home("SHOP")
	var tab: ShopLootboxTab = home.shop_tab_host.get_child(0) as ShopLootboxTab
	var im: Node = root.get_node("InventoryManager")
	seed(5)
	for set_of: Array in [["box_standard", "SR"], ["box_golden", "SSS"], ["box_golden", "R", "R", "SR", "SR", "SR", "SR", "S", "SR", "SS", "SSS"]]:
		tab.shrine.show_box(str(set_of[0])); await _wait(40)
		var res: Array[Dictionary] = []
		for r: String in set_of.slice(1): res.append({"opened": true, "item": im.call("add_equipment_instance", im.call("_pick_template_for_rank", r), 1, false), "rank": r, "wasPity": false})
		tab.call("_present", res, Harvest.purse())
		var show: ChestShow = home.find_child("ChestShow", true, false) as ChestShow
		print("CUT ", set_of[0], " ", Engine.get_process_frames())
		while not show.is_done(): await process_frame
		await _wait(80)
		show.close()
		await _wait(100)
