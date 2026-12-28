extends "res://tests/test_contract_taunt.gd"
## Films the skull's mockery: BLADE_LANG=<code> godot --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/taunt_shot.gd -- <out dir> [line id]
var _n: int = 0
func _film(n: int) -> void:
	for i: int in range(n):
		await process_frame
		if i % 2 == 0: root.get_viewport().get_texture().get_image().save_png("%s/t_%03d.png" % [OS.get_cmdline_user_args()[0], _n]); _n += 1
func _go() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(a[0])
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager"); sm.set("save_path", "user://taunt_shot.dat")
	var d: Dictionary = sm.call("create_default_save")
	d["tutorial"]["step"] = "DONE"; d["settings"]["language"] = OS.get_environment("BLADE_LANG")
	sm.set("data", d); Loc.set_language(OS.get_environment("BLADE_LANG"))
	if a.size() > 1: ContractTaunt.cfg()["lines"] = (ContractTaunt.cfg()["lines"] as Array).filter(func(l: Dictionary) -> bool: return l["id"] == a[1])
	em.call("start_stage_expedition", 1, 1)
	await _battle(0); await _ready_to_act()
	hud.decision_box.visible = false
	em.set("node_index", (em.get("nodes") as Array).size() - 1)
	hud._exp_overlay._enter_current_node(); await _frames(30); _say(2)
	await _film(16)
	_tap(_pick("decline")); await _film(80)
	_tap(_dlg().find_child("SignBtn", true, false) as Control); await _film(24)
	quit()
