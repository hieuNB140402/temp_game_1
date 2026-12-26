extends "res://tools/rig/buttons_screens_base.gd"
## The unlock of a hero (HeroUnlockShow), from the tap on UNLOCK in the list of heroes to the plate.
##   HERO=<id> EVERY=<n> FRAMES=<n> godot --path <copy> --resolution 540x960 --fixed-fps 60 -s tools/rig/unlock_shot.gd -- <out dir> [picker shop]


func _tag() -> String: return "unlock"
func _groups() -> Array[String]: return ["picker", "shop"]
func _env(key: String, other: String) -> String: return OS.get_environment(key) if OS.has_environment(key) else other


func _shut(id: String) -> void:
	rich_save()
	(sm.data["roster"]["unlockedHeroes"] as Array).erase(id)
	sm.data["roster"]["selectedHeroId"] = "hero_aldric_veyr"
	sm.call("add_currency", "gems", 9000)


func _film(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute("%s/%s" % [out, dir])
	var every: int = int(_env("EVERY", "3"))
	for i: int in range(int(_env("FRAMES", "400"))):
		if i % every == 0: root.get_texture().get_image().save_png("%s/%s/f_%04d.png" % [out, dir, i])
		await process_frame


func g_picker() -> void:
	var id: String = _env("HERO", "hero_hellfire_samurai")
	_shut(id)
	var home: MainHome = await make_home("HERO")
	var tab: HeroGearTab = home.hero_tab_host.get_child(0) as HeroGearTab
	tab.call("_open_picker")
	await _wait(20)
	((tab.get("_picker") as HeroPicker).find_child("Hero_%s" % id, true, false).find_child("UnlockBtn", true, false) as BaseButton).pressed.emit()
	await _film("picker")


func g_shop() -> void:
	var id: String = _env("HERO", "hero_hellfire_samurai")
	_shut(id)
	var home: MainHome = await make_home("SHOP")
	var tab: Control = home.shop_tab_host.get_child(0) as Control
	tab.call("open_page", "HEROES")
	await _wait(20)
	(tab.find_child("BuyBtn_%s" % id, true, false) as BaseButton).pressed.emit()
	await _film("shop")
