class_name DailyTasks
extends RefCounted
## The daily tasks (data/economy.json dailyTasks): one set a day, drawn by the day, the same for everyone; each done task gives points and the points open three
## chests. Save: `dailyTasks` {day, ids, counts, claimed}. `note` only counts: the caller saves (a fight's end, an upgrade, a chest, the AFK chest).


static func cfg() -> Dictionary: return Economy.cfg().get("dailyTasks", {}) as Dictionary
static func _sm() -> Node: return (Engine.get_main_loop() as SceneTree).root.get_node("SaveManager")
static func points_each() -> int: return int(cfg().get("points", 20))
static func chests() -> Array: return cfg().get("chests", []) as Array


## Today's record; a new day draws new tasks and forgets the old ones.
static func _today() -> Dictionary:
	var sm: Node = _sm()
	var data: Dictionary = sm.get("data") as Dictionary
	var rec: Dictionary = data.get("dailyTasks", {}) as Dictionary
	var day: String = str(sm.call("get_day_key", int(sm.call("get_now_unix"))))
	if str(rec.get("day", "")) != day or (rec.get("ids", []) as Array).is_empty():
		rec = {"day": day, "ids": draw(day), "counts": {}, "claimed": []}
		data["dailyTasks"] = rec
	return rec


## The tasks of `day`: `draw` of each group. A mode task only once a mode is open.
static func draw(day: String) -> Array[String]:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash("tasks:" + day)
	var out: Array[String] = []
	var want: Dictionary = cfg().get("draw", {}) as Dictionary
	for group: String in want:
		var ids: Array[String] = []
		for t: Dictionary in cfg().get("pool", []):
			if str(t["group"]) == group and (str(t["id"]) != "mode_win" or ModeCatalog.is_open("BOUNTY")): ids.append(str(t["id"]))
		for i: int in range(mini(int(want[group]), ids.size())):
			out.append(ids.pop_at(rng.randi() % ids.size()))
	return out


## Today's tasks in order: {id, icon, title (ready to show), need, have, done}.
static func list() -> Array[Dictionary]:
	var rec: Dictionary = _today()
	var out: Array[Dictionary] = []
	for id: Variant in rec["ids"]:
		for t: Dictionary in cfg().get("pool", []):
			if str(t["id"]) != str(id): continue
			var need: int = int(t["need"])
			var have: int = mini(need, int((rec["counts"] as Dictionary).get(id, 0)))
			out.append({"id": str(id), "icon": str(t["icon"]), "title": Loc.t(str(t["title"])).replace("%d", str(need)), "need": need, "have": have, "done": have >= need})
	return out


static func points() -> int: return list().filter(func(t: Dictionary) -> bool: return bool(t["done"])).size() * points_each()


static func note(id: String, n: int = 1) -> void:
	var rec: Dictionary = _today()
	if n <= 0 or not (rec["ids"] as Array).has(id): return
	(rec["counts"] as Dictionary)[id] = int((rec["counts"] as Dictionary).get(id, 0)) + n


## A fight is over (BattleTally): what it adds. `adds` are the fight's counts; the run is still on its node.
static func note_fight(won: bool, role: String, adds: Dictionary) -> void:
	note("perfect", int(adds.get("perfectParry", 0)) + int(adds.get("perfectDodge", 0)))
	for id: String in ["parry", "dodge", "stagger", "execute"]: note(id, int(adds.get(id, 0)))
	if not won: return
	note("win_fights")
	if int(adds.get("hits", 0)) == 0: note("flawless")
	if role in ["ELITE", "BOSS"]: note("elite")
	var em: Node = _sm().get_tree().root.get_node_or_null("ExpeditionManager")
	if em == null or not bool(em.get("active_run")): return
	if str(em.get("mode")) != "STAGE": note("mode_win")
	elif bool(em.call("is_final_node")): note("clear_stage")


## "open" (its gift was taken), "ready" or "locked".
static func chest_state(i: int) -> String:
	if (_today()["claimed"] as Array).any(func(c: Variant) -> bool: return int(c) == i): return "open"
	return "ready" if points() >= int((chests()[i] as Dictionary)["points"]) else "locked"


static func claim(i: int) -> Dictionary:
	if i < 0 or i >= chests().size() or chest_state(i) != "ready": return {"claimed": false}
	var c: Dictionary = chests()[i] as Dictionary
	(_today()["claimed"] as Array).append(i)
	_sm().call("add_currency", str(c["currency"]), int(c["amount"]), true)
	return {"claimed": true, "currency": str(c["currency"]), "amount": int(c["amount"])}


static func has_waiting() -> bool:
	for i: int in range(chests().size()):
		if chest_state(i) == "ready": return true
	return false
