extends "res://tools/rig/buttons_screens_d.gd"
## The press state (UiPress, PLAN Task 20.219) with real touches: one button of every kind held down, then let go without a press (a cancelled touch), 30 frames a second, each cut out
## round the button: <out>/<nn>_<label>_<frame>.png.   godot --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/press_shot.gd -- <out dir> [front rooms paper map fight]
## DARK=<0..1> tries another strength.
const HOLD: int = 9
const ALL: int = 19
var _n: int = 0


func _tag() -> String: return "press"
func _groups() -> Array[String]: return ["front", "rooms", "paper", "map", "fight"]


func _touch(at: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = 0; e.position = root.get_final_transform() * at; e.pressed = down; e.canceled = not down
	Input.parse_input_event(e); Input.flush_buffered_events()


func film(label: String, b: Control, part: Vector2 = Vector2(0.5, 0.5)) -> void:
	if OS.get_environment("DARK") != "" and ResourceLoader.exists("res://scenes/ui/UiPress.gd"): (load("res://scenes/ui/UiPress.gd") as GDScript).set("strength", float(OS.get_environment("DARK")))
	if b == null: print("MISSING ", label); return
	await _wait(12)
	_n += 1
	var r: Rect2 = b.get_global_rect()
	var at: Vector2 = r.position + r.size * part
	var t: Transform2D = root.get_final_transform()
	var cut := Rect2i(Rect2(t * r.position, r.size * t.get_scale()).grow(16.0)).intersection(Rect2i(Vector2i.ZERO, root.size))
	for f: int in range(ALL):
		if f == 3: _touch(at, true)
		if f == 3 + HOLD: _touch(at, false)
		await process_frame
		RenderingServer.force_draw()
		root.get_viewport().get_texture().get_image().get_region(cut).save_png("%s/%02d_%s_%02d.png" % [out, _n, label, f])


func pick(from: Node, what: String) -> Control: return from.find_child(what, true, false) as Control


func g_front() -> void:
	rich_save({"all_cleared": true})
	var h: MainHome = await make_home()
	await film("play", pick(h, "PlayBtn")); await film("poster", h.home_view.tabs["HERO"] as Control); await film("icon", pick(h, "SettingsBtn"))
	await film("chip", pick(h, "GoldPlusBtn")); await film("road", h.home_view.road, Vector2(0.24, 0.35))
	HomeModals.open(h.settings_modal); await _wait(20)
	await film("x", pick(h.settings_modal, "CloseBtn"))


func g_rooms() -> void:
	_n = 20
	rich_save()
	var h: MainHome = await make_home("HERO")
	var tab: HeroGearTab = hero_tab(h)
	await film("gear", tab.find_children("*", "GearCell", true, false).filter(func(c: Node) -> bool: return (c as Control).is_visible_in_tree() and not (c as BaseButton).disabled)[0] as Control)
	await film("second", pick(h, "StatsBtn"))
	tab.call("_open_picker"); await _wait(20)
	await film("hero", h.find_children("Tap", "Button", true, false)[0] as Control); tab.go_back()
	h.switch_tab("SHOP"); await _wait(20)
	await film("reward", pick(h, "OpenOneBtn"))


func _not_dead(c: Node) -> bool: return (c as Control).is_visible_in_tree() and not (c as BaseButton).disabled


func g_paper() -> void:
	_n = 30
	rich_save({"all_cleared": true})
	(sm.data["archive"] as Dictionary)["met"] = ["enemy_malvok"]; (sm.data["archive"] as Dictionary)["kills"] = {"enemy_malvok": 12}
	var h: MainHome = await make_home("ARCHIVE")
	h._open_archive("HEROES"); await _wait(20)
	await film("paper", h.popup_host.find_children("Cell_*", "Button", true, false).filter(_not_dead)[0] as Control)
	(h.popup_host.get_child(h.popup_host.get_child_count() - 1) as GearSheet).close()
	h._open_archive("PRACTICE"); await _wait(20)
	(h.popup_host.get_child(h.popup_host.get_child_count() - 1) as ArchiveShelf).read("enemy_malvok"); await _wait(20)
	await film("line", pick(h.popup_host, "Attack2"))


func g_map() -> void:
	_n = 50
	rich_save(); em.call("start_treasure", 2, 7)
	var sc: Node = await make_battle(48, false)
	await _wait(40)
	await film("map", sc.find_children("MapNode_*", "Button", true, false).filter(_not_dead)[0] as Control)


func g_fight() -> void:
	_n = 40
	var sc: Node = await _stage_battle()
	var hud: BattleHUD = battle_hud(sc)
	for g: int in range(300):
		if hud.skill_buttons_box.is_visible_in_tree() and not hud._turn_plate._plate.visible: break
		await process_frame
	battle_fsm(sc).player_ap = 9; hud._refresh_skill_buttons(9); await _wait(10)
	var bs: Array = (hud.get("_skill_btn_map") as Dictionary).values()
	await film("skill", (bs[1] as Dictionary)["btn"] as Control); await film("basic", (bs[0] as Dictionary)["btn"] as Control)
