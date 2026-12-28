extends "res://tools/rig/buttons_screens_base.gd"
## The opening of a chest in the Shop, filmed: `-- <out dir>`, env WHAT=<one|ten|page>, RANK=<R..SSS>, BOX=<box id>, EVERY=<frames between two pictures, 2>, WIDE=1 keeps
## the size of the window. The ranks of the ten: RANK the best, the others a usual handful. The frames are <what>_<rank>_<nnn>.png.
func _groups() -> Array[String]: return ["chest"]

func g_chest() -> void:
	rich_save()
	var what: String = OS.get_environment("WHAT") if OS.has_environment("WHAT") else "one"
	var rank: String = OS.get_environment("RANK") if OS.has_environment("RANK") else "SSS"
	var box: String = OS.get_environment("BOX") if OS.has_environment("BOX") else "box_golden"
	var every: int = int(OS.get_environment("EVERY")) if OS.has_environment("EVERY") else 2
	var home: MainHome = await make_home("SHOP")
	var tab: ShopLootboxTab = home.shop_tab_host.get_child(0) as ShopLootboxTab
	tab.shrine.show_box(box); await _wait(20)
	var out: String = OS.get_cmdline_user_args()[0]
	if what == "page":
		root.get_texture().get_image().save_png("%s/page_%s.png" % [out, box])
		return
	var ranks: Array[String] = [rank]
	if what == "ten": ranks = ["R", "R", "SR", "SR", "SR", "SR", "S", "SR", "SS", rank]
	var im: Node = root.get_node("InventoryManager")
	var res: Array[Dictionary] = []
	seed(5)
	for r: String in ranks: res.append({"opened": true, "item": im.call("add_equipment_instance", im.call("_pick_template_for_rank", r), 1, false), "rank": r, "wasPity": false})
	tab.call("_present", res, Harvest.purse())
	var show: ChestShow = home.find_child("ChestShow", true, false) as ChestShow
	var n: int = 0
	while not show.is_done() and n < 400:
		await process_frame
		if n % every == 0: root.get_texture().get_image().save_png("%s/%s_%s_%03d.png" % [out, what, rank, n])
		n += 1
	await _wait(12)
	root.get_texture().get_image().save_png("%s/%s_%s_end.png" % [out, what, rank])
