class_name ArchiveDrill
extends GearSheet
## PRACTICE with one enemy: which attack it uses, or all of them; a tap starts the fight (PracticeCoach).


func open_for(enemy_id: String) -> void:
	var enemy: Dictionary = ArchiveBook.unit("MONSTERS", enemy_id)
	_build_dialog(Loc.up(str(enemy.get("name", ""))), 920.0)
	body.add_child(ArchiveArt.text("Pick what it does. It never stops, and you cannot die.", 28, UiKit.CREAM, true, true))
	var all: SlateButton = _button("ALL ATTACKS", "play", 104.0, "swords")
	all.name = "AllBtn"
	all.pressed.connect(start.bind(enemy_id, ""))
	body.add_child(all)
	var seen: Array[String] = []
	for a: Dictionary in PracticeCoach.trainable(enemy):
		var n: String = str(a.get("name", ""))
		if seen.has(n): continue
		seen.append(n)
		var b: SlateButton = _button(n, "slate", 96.0)
		b.name = "Attack%d" % seen.size()
		b.pressed.connect(start.bind(enemy_id, n))
		body.add_child(b)
	var close_btn: SlateButton = _button("CLOSE", "slate", 96.0)
	close_btn.name = "CloseBtn"
	close_btn.pressed.connect(close)
	body.add_child(_rule())
	body.add_child(close_btn)


func _rule() -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(0.0, 10.0)
	return c


func start(enemy_id: String, attack: String) -> void:
	get_tree().root.get_node("ExpeditionManager").call("start_practice", PracticeCoach.node(enemy_id, attack))
	get_tree().root.get_node("UiRouter").call("go", "res://scenes/battle/BattleScene.tscn")
