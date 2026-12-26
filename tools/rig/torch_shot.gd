extends "res://tools/rig/buttons_screens_base.gd"
## The Torches: Home with some out, their board (empty, some left, no ads left). --resolution WxH ... -- <out dir>

func _groups() -> Array[String]: return ["film"] if OS.has_environment("FILM") else ["torch"]

func _set_left(n: int, ads: int = 0, part: int = 420) -> void:
	Torches.store()
	var t: Dictionary = sm.data["torches"] as Dictionary
	t["left"] = n; t["part"] = part; t["ads"] = ads; t["day"] = str(sm.call("get_day_key", int(sm.call("get_now_unix"))))

func g_torch() -> void:
	rich_save()
	_set_left(3)
	var home: MainHome = await make_home()
	snap(1, "home_3_left")
	sm.data["currencies"].merge({"gold": 1234567, "gems": 28880, "hellEmber": 2388}, true)
	_set_left(5)
	(sm.data["progression"] as Dictionary)["selectedChapter"] = 2; (sm.data["progression"] as Dictionary)["selectedStage"] = 2
	home.call("_refresh_all")
	await _wait(20)
	snap(2, "home_full")
	home.switch_tab("SHOP")
	await _wait(20)
	snap(7, "shop")
	home.switch_tab("HOME")
	_set_left(0)
	home.call("_on_play_pressed")
	await _wait(30)
	snap(3, "board_empty")
	_set_left(3)
	TorchBoard.open_on(home.popup_host)
	await _wait(20)
	snap(8, "board_some")
	_set_left(2, 2)
	await _wait(30)
	snap(4, "board_no_ads")
	(sm.data["torches"] as Dictionary)["left"] = 5
	(home.popup_host.get_node("TorchBoard") as Control).visible = false
	home.call("_open_quests", "TODAY")
	await _wait(30)
	snap(5, "quests")
	home.free()
	var hh: Control = Control.new(); hh.set_anchors_preset(Control.PRESET_FULL_RECT); root.add_child(hh)
	var bs := BountySheet.new(); hh.add_child(bs); bs.call("open")
	await _wait(30)
	snap(6, "bounty")


## FILM=1: PLAY with none left, the board, the ad, the torches catching fire (15 fps).
func g_film() -> void:
	rich_save()
	_set_left(0, 0, 1790)
	(sm.data["progression"] as Dictionary)["selectedChapter"] = 2; (sm.data["progression"] as Dictionary)["selectedStage"] = 2
	root.get_node("MonetizationManager").set("mock_ad_delay_sec", 0.5)
	var home: MainHome = await make_home()
	_set_left(0, 0, 1400)
	for f: int in 180:
		if f == 14: home.call("_on_play_pressed")
		if f == 74: (home.popup_host.get_node("TorchBoard").get("watch") as Button).pressed.emit()
		await process_frame
		if f % 2 == 0: root.get_viewport().get_texture().get_image().save_png("%s/f_%03d.png" % [out, f / 2])
	home.free()
