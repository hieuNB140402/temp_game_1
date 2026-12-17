extends SceneTree
## Layout test: every screen at six aspect ratios, with and without a simulated notch, each in a SubViewport of that
## size. tests/layout/LayoutCheck.gd lists what it checks (safe area, touch size, overflow, clipped text, overlap).
##   godot --headless --path . -s tests/test_layout.gd            (exit 1 on any failure)

const LayoutCheck = preload("res://tests/layout/LayoutCheck.gd")
const ASPECTS: Dictionary = {"1:1": Vector2(1920, 1920), "4:3": Vector2(1440, 1920), "16:9": Vector2(1080, 1920),
		"19.5:9": Vector2(1080, 2340), "20:9": Vector2(1080, 2400), "21:9": Vector2(1080, 2520)}
const INSETS: Dictionary = {"no notch": [0.0, 0.0], "notch": [132.0, 66.0]}
const POPUPS: Dictionary = {"daily": "DailyLoginPopup", "quests": "QuestsPopup", "afk": "AFKChestPopup",
		"ads": "AdRewardsPopup"}

var fails: PackedStringArray = []
var checked: int = 0


func _initialize() -> void:
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.set("save_path", "user://test_layout_tmp.dat")
	sm.call("reset_save")
	(sm.get("data") as Dictionary)["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	await _self_check()
	var sa: Node = root.get_node("SafeArea")
	for ins: String in INSETS:
		var v: Array = INSETS[ins]
		sa.call("simulate", float(v[0]), float(v[1]), 0.0, 0.0)
		for asp: String in ASPECTS:
			var vp: Vector2 = ASPECTS[asp]
			var safe: Rect2 = sa.call("content_rect", vp) as Rect2
			await _home("%s %s" % [asp, ins], vp, safe)
			await _battle("%s %s" % [asp, ins], vp, safe, true)
			await _battle("%s %s" % [asp, ins], vp, safe, false)
	sa.call("clear_simulation")
	sm.set("save_path", "user://save.dat")
	var uniq: Dictionary = {}
	for f: String in fails:
		uniq[f] = true
	for f: String in uniq:
		print("FAIL ", f)
	print("layout: %d screen states checked, %d failures" % [checked, uniq.size()])
	quit(1 if not uniq.is_empty() else 0)


## The checks must catch what they are for: a button in the notch that is also too small.
func _self_check() -> void:
	var sv: SubViewport = _host(Vector2(1080, 1920))
	var b := Button.new()
	b.position = Vector2(100, 10)
	b.size = Vector2(200, 60)
	sv.add_child(b)
	await _wait(2)
	var got: String = "\n".join(LayoutCheck.run(b, Rect2(0, 132, 1080, 1722), "self-check"))
	if not got.contains("outside_safe") or not got.contains("small_target"):
		fails.append("self-check: LayoutCheck missed a button in the notch or a small one: " + got)
	sv.queue_free()


func _host(vp: Vector2) -> SubViewport:
	var sv := SubViewport.new()
	sv.size = Vector2i(vp)
	sv.disable_3d = true
	root.add_child(sv)
	return sv


func _wait(n: int) -> void:
	for i: int in range(n):
		await process_frame


func _check(scope: Node, safe: Rect2, where: String) -> void:
	checked += 1
	fails.append_array(LayoutCheck.run(scope, safe, where))


func _home(tag: String, vp: Vector2, safe: Rect2) -> void:
	var sv: SubViewport = _host(vp)
	var sc: Node = load("res://scenes/home/MainHome.tscn").instantiate()
	sv.add_child(sc)
	await _wait(30)
	for t: String in ["HOME", "SHOP", "HERO", "MODES", "TALENTS"]:
		sc.call("switch_tab", t)
		await _wait(12)
		_check(sc, safe, "%s home/%s" % [tag, t])
	sc.call("switch_tab", "HOME")
	await _wait(6)
	for m: String in ["SettingsModal", "IAPModal"]:
		var modal: Control = sc.get_node(m)
		HomeModals.open(modal)
		await _wait(15)
		_check(modal, safe, "%s %s" % [tag, m])
		HomeModals.close(modal)
		await _wait(15)
	for k: String in POPUPS:
		sc.call("_open_popup", k, "res://scenes/home/%s.tscn" % POPUPS[k])
		await _wait(15)
		var pop: Control = (sc.get("_popups") as Dictionary)[k]
		_check(pop, safe, "%s popup/%s" % [tag, k])
		pop.visible = false
	sc.call("_open_skill_tree")
	await _wait(15)
	var host: Node = sc.get("popup_host")
	_check(host.get_child(host.get_child_count() - 1), safe, "%s skill tree" % tag)
	sv.queue_free()
	await _wait(2)


func _battle(tag: String, vp: Vector2, safe: Rect2, expedition: bool) -> void:
	if expedition:
		root.get_node("ExpeditionManager").call("start_stage_expedition", 1, 1)
	else:
		root.get_node("ExpeditionManager").set("active_run", false)
	var sv: SubViewport = _host(vp)
	var bs: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	sv.add_child(bs)
	await _wait(40)
	var hud: CanvasLayer = null
	var fsm: BattleFSM = null
	for n: Node in bs.find_children("*", "", true, false):
		if n is CanvasLayer and n.get_script() == preload("res://scenes/battle/BattleHUD.gd"):
			hud = n as CanvasLayer
		if n is BattleFSM:
			fsm = n as BattleFSM
	var kind: String = "expedition" if expedition else "single"
	if expedition:
		_check(hud, safe, "%s battle/%s decision" % [tag, kind])
		var strip: Control = hud.find_child("ExpeditionStrip", true, false) as Control   # between the cards and the banner
		for p: String in ["TopBars/HeroCard", "TopBars/EnemyCard", "StateBannerBg"]:
			if strip == null or not strip.visible or strip.get_global_rect().intersects(hud.get_node(p).get_global_rect()):
				fails.append("%s expedition strip missing or over %s" % [tag, p])
		var dec: Control = hud.get_node("BottomPanel/PlayerDecisionBox")
		var dfn: Control = hud.get_node("BottomPanel/DefenseButtons")
		dec.visible = false
		dfn.visible = true
		await _wait(4)
		_check(hud, safe, "%s battle/%s defense" % [tag, kind])
		dfn.visible = false
		dec.visible = true
		var pause: PauseMenu = hud.find_child("PauseMenu", true, false) as PauseMenu
		pause.open()
		await _wait(15)
		_check(pause, safe, "%s battle/pause" % tag)
		pause.close()
		await _wait(10)
		hud.get("_exp_overlay").call("_open_blessing_picker", "NORMAL", false)
		await _wait(45)   # the cards slide up (about 0.4 s)
		_check(hud.get("_exp_overlay") as Node, safe, "%s battle/blessing" % tag)
	else:
		for st: int in [BattleFSM.State.BATTLE_VICTORY, BattleFSM.State.BATTLE_DEFEAT]:
			fsm.change_state(st)
			await _wait(40)
			_check(hud.get_node("ModalOverlay"), safe, "%s battle/%s" % [tag, BattleFSM.State.keys()[st]])
	sv.queue_free()
	await _wait(2)
