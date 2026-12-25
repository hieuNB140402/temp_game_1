extends SceneTree
## The end of a run has room for all it shows: on every shape of screen, with one to ten rewards, the hero's experience and the ad's button, the buttons stand
## whole on the screen, the rewards over them, nothing outside the panel.
##   godot --headless --fixed-fps 60 --path . -s tests/test_end_room.gd       SHOTS=<dir> (a window is needed) saves the pictures

const SHAPES: Dictionary = {"1:1": Vector2i(1920, 1920), "4:3": Vector2i(1440, 1920), "16:9": Vector2i(1080, 1920), "19.5:9": Vector2i(1080, 2340), "21:9": Vector2i(1080, 2520)}
const ALL: Dictionary = {"gold": 12590, "upgradeStones": 14, "hellEmber": 11, "gems": 120, "standardKeys": 1}
const THINGS: Array = ["eq_katana_sr", {"id": "rl_cursed_crown", "ember": 0}, {"id": "rl_soul_mirror", "ember": 4}, "eq_plate_sr", {"id": "rl_headsman_seal", "ember": 0}]

var fails: int = 0
var checks: int = 0


func _initialize() -> void:
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.set("save_path", "user://test_end_room_%d.dat" % OS.get_process_id())
	sm.call("reset_save")
	Loc.apply_env()
	var em: Node = root.get_node("ExpeditionManager")
	var sa: Node = root.get_node("SafeArea")
	for shape: String in SHAPES:
		root.size = SHAPES[shape]
		em.call("start_stage_expedition", 1, 2)
		var sc: Node = (load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate()
		root.add_child(sc); current_scene = sc
		for i: int in range(40): await process_frame
		var hud: BattleHUD = sc.get_node("HUD") as BattleHUD
		hud.fsm.set_process(false)
		HeroLevels.win(em, "hero_aldric_veyr")   # the row of experience stays through every `open`
		for notch: bool in [false, true]:
			if notch: sa.call("simulate", 132.0, 66.0, 0.0, 0.0)
			for n: int in range(1, 11):
				for won: bool in [true, false]:
					if not won and n > 1: continue
					await _one("%s%s %d %s" % [shape, " notch" if notch else "", n, "won" if won else "lost"], hud, n, won)
				if n <= 6: await _one("%s%s %d mode" % [shape, " notch" if notch else "", n], hud, n, true, true)
		sa.call("clear_simulation")
		em.set("active_run", false)
		sc.queue_free(); current_scene = null
		for i: int in range(4): await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(str(sm.get("save_path"))))
	print("end room: %d checks, %d failures" % [checks, fails])
	quit(1 if fails > 0 else 0)


func _one(what: String, hud: BattleHUD, n: int, won: bool, mode: bool = false) -> void:   # `mode`: with a line of numbers, as the modes have, and no ad
	var pay: Dictionary = {}
	for k: String in ALL.keys().slice(0, mini(n, maxi(1, 10 - THINGS.size()))): pay[k] = ALL[k]
	var items: Array = THINGS.slice(0, n - pay.size())
	var none: Callable = func() -> void: pass
	var ad: Dictionary = EndScreen.btn("DoubleLootBtn", "reward", "+1", none, {"lead": "ad", "lead_text": "x2", "icon": "chest"})
	var main: Dictionary = EndScreen.btn("NextStageBtn", "primary", "NEXT STAGE", none)
	var home: Dictionary = EndScreen.btn("ContinueBtn", "secondary", "RETURN HOME", none)
	var facts: Array = [{"cap": "FLOOR", "text": "12"}, {"cap": "BEST", "text": "14", "gold": true}, {"cap": "TRIES", "text": "2"}] if mode else []
	hud.end_screen.open({"won": won, "title": "VICTORY" if won else "DEFEAT", "facts": facts, "loot": pay if won else {}, "items": items if won else [], "grow": not won, "buttons": [ad, main, home] if won and not mode else [main, home]})
	for i: int in range(24): await process_frame
	var e: EndScreen = hud.end_screen
	var vp: Vector2 = e.get_viewport_rect().size
	var low: float = vp.y - float(ResponsiveLayout.get_column_margins(e)["bottom"])
	var plate: Rect2 = e._plate.get_global_rect()
	_check(what + ": the experience is shown", e._exp_slot.get_child_count() > 0)
	var top: float = vp.y
	for b: Node in e.btn_box.find_children("*", "Button", true, false):
		var r: Rect2 = (b as Control).get_global_rect()
		top = minf(top, r.position.y)
		_check("%s: %s ends at %d of %d" % [what, b.name, r.end.y, low], r.end.y <= low + 0.5 and r.position.x >= plate.position.x and r.end.x <= plate.end.x)
	if e.loot != null:
		var r: Rect2 = e.loot.get_global_rect()
		_check("%s: the rewards %s stand between the experience and the buttons (%d)" % [what, r, top], r.end.y <= top + 0.5 and r.position.y >= e._exp_slot.get_global_rect().end.y - 0.5 and r.position.x >= plate.position.x and r.end.x <= plate.end.x)
		_check(what + ": every reward has its tile", e.loot.find_children("Loot_*", "", true, false).size() == n)
		for t: Node in e.loot.find_children("Loot_*", "", true, false):
			var side: float = (t as Control).size.x
			_check("%s: %s is %d wide" % [what, t.name, side], side >= 88.0)
	var dir: String = OS.get_environment("SHOTS")
	if not dir.is_empty() and not what.contains("notch"): root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, what.replace(":", "_").replace(" ", "_")])


func _check(what: String, ok: bool) -> void:
	checks += 1
	if not ok: fails += 1; print("FAIL ", what)
