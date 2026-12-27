extends SceneTree
## One rule for the whole game (spec 01, "What can be parried"): what comes AT the hero can be parried or dodged; a roar, a grab, a breath that keeps pouring, what rises
## under his feet, what fills the whole field, and the silver hand of the two last bosses can only be dodged. Every hit says its `kind`, and its colour follows from it.
##   godot --headless --path . -s tests/test_parry_rule.gd

const RED: Array[String] = ["roar", "grab", "breath", "below", "field", "silver"]
const SILVER: Array[String] = ["enemy_syzareth", "enemy_auremont"]
var bad: int = 0


func ok(what: String, good: bool) -> void:
	print(("  ok    " if good else "  FAIL  ") + what)
	if not good: bad += 1


func _initialize() -> void:
	var foes: Array = (JSON.parse_string(FileAccess.get_file_as_string("res://data/enemies.json")) as Dictionary)["enemies"]
	var wrong: Array[String] = []; var shut: Array[String] = []; var gone: Array[String] = []; var silver: Array[String] = []
	var kinds: Dictionary = {}; var n: int = 0
	var of: Dictionary = {}   # attack id -> its kinds in order
	for e: Dictionary in foes:
		var gold: int = 0
		for a: Dictionary in e["attacks"]:
			var line: Array[String] = []
			for i: int in range((a["hits"] as Array).size()):
				var h: Dictionary = a["hits"][i]; var k: String = str(h.get("kind", "")); var id: String = "%s %d" % [a["id"], i + 1]
				n += 1; kinds[k] = int(kinds.get(k, 0)) + 1; line.append(k)
				if k != "at" and k not in RED: gone.append(id)
				if bool(h["canParry"]) != (k == "at"): wrong.append(id)
				if not bool(h["canDodge"]): shut.append(id)
				if k == "silver" and str(e["id"]) not in SILVER: silver.append(id)
				if k == "at": gold += 1
			of[str(a["id"])] = line
		ok("%s can be parried in some of his blows (%d)" % [e["name"], gold], gold > 0)
	print("  ", n, " blows ", kinds)
	ok("every blow says what it is %s" % [gone], gone.is_empty())
	ok("only what comes at the hero can be parried, and all of it %s" % [wrong], wrong.is_empty())
	ok("every blow can be dodged %s" % [shut], shut.is_empty())
	ok("only the two last bosses have a silver hand %s" % [silver], silver.is_empty())
	# the pairs the owner found: two moves that look alike answer to the same button
	for p: Array in [["atk_cantor_verse", 0, "atk_cantor_fall", 0, "at"], ["atk_warlock_gate", 2, "atk_pyre_breath", 0, "breath"], ["atk_half_loose", 0, "atk_malvok_cleave", 0, "at"], ["atk_welltaster_rope", 0, "atk_malvok_tailwhip", 0, "at"]]:
		if not of.has(p[0]) or not of.has(p[2]): ok("%s and %s are still there" % [p[0], p[2]], false); continue
		ok("%s %d and %s %d are the same kind (%s)" % [p[0], p[1] + 1, p[2], p[3] + 1, p[4]], str(of[p[0]][p[1]]) == p[4] and str(of[p[2]][p[3]]) == p[4])
	print("test_parry_rule: ", "all passed" if bad == 0 else "%d FAILED" % bad)
	quit(1 if bad > 0 else 0)
