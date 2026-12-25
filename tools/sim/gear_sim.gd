extends "res://tools/sim/combat_sim.gd"
## Power of each of the 16 gear kinds (tools/sim/gear_kinds.json): a set of four sound pieces (sword, plate, ruby ring, seal) in which one slot wears the kind on test, against
## one normal and one elite node. Power = 1 / the share of Max HP lost in a fight (it counts both the damage dealt and the damage taken), with the enemy the same for every kind.
##   godot --headless --path . -s tools/sim/gear_sim.gd -- <kind,kind,...|base> <rank> <level> <fights> <hero>
## The bot answers half of the fights with Dodge only, half with Parry (Dodge for what cannot be parried).

const SOUND: Dictionary = {"WEAPON": "sword", "ARMOR": "plate", "RING": "ruby_ring", "TALISMAN": "seal"}
const LOAD: Dictionary = {"R": [1.0, 1.0], "SR": [1.0, 1.0], "S": [1.0, 1.0], "SS": [1.0, 1.0], "SSS": [1.0, 1.0]}

var spec: Dictionary = {}
var procs: int = 0   # how often a passive said it acted


func _template(kind: String, rank: String) -> Dictionary:
	var k: Dictionary = (spec["kinds"] as Dictionary)[kind] as Dictionary
	var sl: Dictionary = (spec["slots"] as Dictionary)[k["slot"]] as Dictionary
	var m: float = float((spec["mult"] as Dictionary)[rank])
	var t: Dictionary = {"id": "eqt_" + kind, "slot": k["slot"], "rank": rank, "baseStats": {}, "statGrowthPerLevel": {}, "passives": {}}
	for s: String in sl["base"] as Dictionary:
		var w: float = float((k["stat"] as Dictionary).get(s, 1.0)) * m
		(t["baseStats"] as Dictionary)[s] = float(sl["base"][s]) * w
		(t["statGrowthPerLevel"] as Dictionary)[s] = float(sl["grow"][s]) * w
	var sg: Dictionary = k.get("signature", {}) as Dictionary   # env SIG=0: without the passives of S and up; SIG=<kind>: only that one
	if OS.get_environment("SIG") in ["", kind] and not sg.is_empty() and (sg["byRank"] as Dictionary).has(rank):
		t["signature"] = {"id": sg["id"], "name": sg["name"], "desc": sg["desc"], "value": sg["byRank"][rank]}
		(t["signature"] as Dictionary).merge(sg["fixed"] as Dictionary)
	t["kind"] = kind
	t["passives"] = ((k["byRank"] as Dictionary)[rank] as Dictionary).duplicate()
	return t


func _wear(ids: Array, level: int) -> void:
	sm.data["inventory"] = []
	sm.data["roster"]["worn"] = {}
	for tid: Variant in ids:
		im.call("equip_item", str((im.call("add_equipment_instance", str(tid), level, false) as Dictionary)["instanceId"]))


func _initialize() -> void:
	await process_frame
	await process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var rank: String = args[1]
	var level: int = int(args[2])
	var fights: int = int(args[3])
	hero_id = str(HEROES[args[4]])
	dm = root.get_node("DataManager"); im = root.get_node("InventoryManager"); sm = root.get_node("SaveManager")
	spec = JSON.parse_string(FileAccess.get_file_as_string("res://tools/sim/gear_kinds.json")) as Dictionary
	root.get_node("EventBus").connect("gear_triggered", func(_i: String, _k: String, _w: String) -> void: procs += 1)
	root.get_node("EventBus").connect("enemy_staggered", func(on: bool) -> void: if on: staggers += 1)
	sm.save_path = "user://gear_%d.dat" % OS.get_process_id()
	sm.reset_save()
	var table: Dictionary = dm.get("_equipment")
	var stage: Dictionary = {}
	for st: Dictionary in dm.get_all_stages():
		if int(st["chapter"]) == int(OS.get_environment("CH")) and int(st["stage"]) == int(OS.get_environment("ST")): stage = st
	var nodes: Array = []
	for n: Variant in stage["nodes"] as Array:
		var nd: Dictionary = n as Dictionary
		if str(nd.get("type", "")) != "BATTLE": continue
		var pool: Array = nd.get("enemyPool", [nd["enemyId"]]) as Array
		var rk: String = str(dm.get_enemy(str(pool[0])).get("rank", ""))
		if rk != "S" and not nodes.any(func(o: Dictionary) -> bool: return o["rk"] == rk): nodes.append({"rk": rk, "node": nd, "pool": pool})
	var hk: float = float(OS.get_environment("HPK")) if OS.get_environment("HPK") != "" else 1.0
	var ak: float = float(OS.get_environment("ATKK")) if OS.get_environment("ATKK") != "" else 1.0
	for kind: String in args[0].split(","):
		procs = 0
		seed(int(OS.get_environment("SIMSEED")) if OS.get_environment("SIMSEED") != "" else 7)
		var ids: Array = []
		if kind.contains("+"):   # a whole set, e.g. "katana+plate+pendant+seal"
			for use: String in kind.split("+"):
				table["eqt_" + use] = _template(use, rank)
				ids.append("eqt_" + use)
		else:
			for slot: String in SOUND:
				var use: String = str(SOUND[slot])
				if kind != "base" and str((spec["kinds"] as Dictionary)[kind]["slot"]) == slot: use = kind
				table["eqt_" + use] = _template(use, rank)
				ids.append("eqt_" + use)
		_wear(ids, level)
		var t: Dictionary = {"loss": 0.0, "act": 0.0, "win": 0.0, "stag": 0.0, "n": 0}
		for o: Dictionary in nodes:
			for i: int in range(fights):
				var nd: Dictionary = (o["node"] as Dictionary).duplicate(true)
				nd["enemyId"] = str((o["pool"] as Array)[(i >> 1) % (o["pool"] as Array).size()])
				nd["hpScale"] = float(nd["hpScale"]) * hk
				nd["atkScale"] = float(nd["atkScale"]) * ak
				dodge_only = i % 2 == 1
				var r: Dictionary = _fight(stage, nd, 90.0)
				await process_frame
				t["loss"] += 1.0 - float(r["hp"]); t["act"] += float(r["actions"]); t["win"] += 1.0 if bool(r["won"]) else 0.0; t["stag"] += float(r["staggers"]); t["n"] += 1
		var c: float = float(t["n"])
		print("G %s %s %s loss %.4f act %.2f win %.3f stag %.2f proc %.2f" % [args[4], rank, kind, t["loss"] / c, t["act"] / c, t["win"] / c, t["stag"] / c, float(procs) / c])
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	quit()
