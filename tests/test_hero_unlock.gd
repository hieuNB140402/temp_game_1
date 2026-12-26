extends SceneTree
## A hero bought with Gems comes in (HeroUnlockShow over EntranceStage), from the list of heroes and from the Shop: paid and saved before it starts, once only, the hero ends on
## his ground, a tap or Back ends it early and leaves nothing behind, CONTINUE and SKILLS lead on.
##   godot --headless --fixed-fps 60 --path . -s tests/test_hero_unlock.gd   (HERO=<id> for one; prints UNLOCKTEST pass=N fail=M)

const FOR_SALE: Array[String] = ["hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]
var checks: int = 0
var fails: int = 0
var sm: Node
var home: MainHome


func _initialize() -> void: _go.call_deferred()


func ok(good: bool, what: String) -> void:
	checks += 1
	if not good: fails += 1; print("FAIL ", what)


func _go() -> void:
	await process_frame
	sm = root.get_node("SaveManager")
	sm.set("save_path", "user://unlock_test.dat")
	for id: String in FOR_SALE:
		if OS.has_environment("HERO") and OS.get_environment("HERO") != id: continue
		await _whole(id)
		await _early(id, false)
		await _early(id, true)
	print("UNLOCKTEST pass=%d fail=%d" % [checks - fails, fails])
	quit(1 if fails > 0 else 0)


func _wait(n: int) -> void: for i: int in range(n): await process_frame


func _open_home(tab: String) -> Control:
	if home != null: home.queue_free(); await _wait(2)
	sm.call("reset_save")
	sm.call("add_currency", "gems", 20000)
	home = (load("res://scenes/home/MainHome.tscn") as PackedScene).instantiate() as MainHome
	root.add_child(home); current_scene = home
	home.switch_tab(tab)
	await _wait(6)
	return (home.hero_tab_host if tab == "HERO" else home.shop_tab_host).get_child(0) as Control


func _show() -> HeroUnlockShow:
	for c: Node in home.popup_host.get_children(): if c is HeroUnlockShow and not c.is_queued_for_deletion(): return c as HeroUnlockShow
	return null


func _shows() -> int: return home.popup_host.get_children().filter(func(c: Node) -> bool: return c is HeroUnlockShow).size()


func _tap(at: Vector2) -> void:
	for down: bool in [true, false]:
		var ev := InputEventMouseButton.new()
		ev.button_index = MOUSE_BUTTON_LEFT; ev.pressed = down; ev.position = at; ev.global_position = at
		root.push_input(ev, true)


func _whole(id: String) -> void:
	var tab: Control = await _open_home("HERO")
	tab.call("_open_picker")
	await _wait(10)
	var gems: int = int(sm.call("get_currency", "gems"))
	var price: int = HeroUnlock.cost(root.get_node("DataManager").call("get_hero", id) as Dictionary)
	var btn: BaseButton = (tab.get("_picker") as HeroPicker).find_child("Hero_%s" % id, true, false).find_child("UnlockBtn", true, false) as BaseButton
	btn.pressed.emit(); btn.pressed.emit()
	ok(_shows() == 1 and int(sm.call("get_currency", "gems")) == gems - price, "%s: a double tap pays and shows once" % id)
	var disk: Dictionary = sm.get("data") as Dictionary
	ok((disk["roster"]["unlockedHeroes"] as Array).has(id) and str(disk["roster"]["selectedHeroId"]) == id, "%s: his before the scene starts" % id)
	var s: HeroUnlockShow = _show()
	var n: int = 0
	var came: bool = false
	while s.plate == null and n < 700:
		if s.stage != null and s.stage.busy(): came = true
		await process_frame; n += 1
	ok(came, "%s: he comes in with the entrance of a fight" % id)
	ok(n < 440, "%s: %.1f s are not too long" % [id, n / 60.0])
	ok(s.stage.hero.current_pose == "idle" and s.stage.hero.visual_root.modulate.a == 1.0 and s.stage.hero.position.distance_to(s.stage.hero._home_pos) < 1.0, "%s: stands on his ground" % id)
	await _wait(40)
	ok(s.stage.hero.global_position.y * EntranceStage.ZOOM < s.plate.position.y, "%s: his feet are over the plate" % id)
	_tap(s.continue_btn.get_global_rect().get_center())
	await _wait(3)
	ok(_show() == null and AssetLoad.run.is_empty() and FxFlip._cache.is_empty(), "%s: CONTINUE ends it, his sheets are let go of" % id)
	ok(str((tab.get("_viewed_hero_id"))) == id and tab.get("_column").visible, "%s: the HERO screen shows him" % id)


## A tap (or Back) in the middle, from the Shop; then SKILLS.
func _early(id: String, by_back: bool) -> void:
	var tab: Control = await _open_home("SHOP")
	tab.call("open_page", "HEROES")
	await _wait(8)
	(tab.find_child("BuyBtn_%s" % id, true, false) as BaseButton).pressed.emit()
	await _wait(3)
	var s: HeroUnlockShow = _show()
	ok(s != null, "%s: the Shop shows it too" % id)
	if not by_back: await _wait(130)
	var arena: Node = null if s.stage == null else s.stage.hero.get_parent()
	if by_back: root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	else: _tap(root.get_visible_rect().get_center())
	var n: int = 0
	while s.plate == null and n < 60: await process_frame; n += 1
	ok(n < 45, "%s: a tap ends it (%d frames)" % [id, n])
	ok(is_instance_valid(s) and not s.stage.busy() and s.stage.hero.current_pose == "idle", "%s: he stands there after a tap" % id)
	await _wait(3)
	if arena != null: ok(arena.get_children().filter(func(c: Node) -> bool: return c is AnimatedSprite2D or (c is Polygon2D)).is_empty() and arena.get_node("BattleJuiceController").get_children().filter(func(c: Node) -> bool: return c is AnimatedSprite2D).is_empty(), "%s: a tap takes effects and dark along" % id)
	_tap(s.continue_btn.get_global_rect().get_center())
	await _wait(2)
	ok(_show() != null, "%s: a quick second tap presses nothing" % id)
	await _wait(40)
	if by_back:
		root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
		await _wait(3)
		ok(_show() == null and home.get("_active_tab") == "SHOP", "%s: Back closes it, not the Shop" % id)
	else:
		_tap(s.skills_btn.get_global_rect().get_center())
		await _wait(3)
		var tree: Array = home.popup_host.get_children().filter(func(c: Node) -> bool: return c is SkillTreePopup)
		ok(_show() == null and tree.size() == 1 and str((tree[0] as SkillTreePopup).hero_id) == id, "%s: SKILLS opens his tree" % id)
