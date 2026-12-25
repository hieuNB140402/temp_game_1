class_name GearMerge
extends RefCounted
## QUICK MERGE: what comes out when every spare piece of the chosen ranks is merged, three by three, one slot at a time. A spare piece is not worn and
## still at level 1, so nothing the player has paid for is spent. What a rank yields is merged again when the next rank is chosen too. Nothing is
## random: the plan shown is the result.

const RANKS: Array[String] = ["R", "SR", "S", "SS"]


## The spare pieces of a rank.
static func spare(rank: String) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var worn: Dictionary = GearInfo.worn()
	for item: Dictionary in GearInfo._n("InventoryManager").call("get_inventory"):
		if int(item.get("level", 1)) == 1 and GearInfo.rank(item) == rank and not worn.has(str(item["instanceId"])): out.append(item)
	return out


## True when at least three spare pieces of one slot and rank lie in the bag.
static func any() -> bool:
	var n: Dictionary = {}
	var worn: Dictionary = GearInfo.worn()
	for item: Dictionary in GearInfo._n("InventoryManager").call("get_inventory"):
		if int(item.get("level", 1)) > 1 or worn.has(str(item["instanceId"])): continue
		var key: String = GearInfo.slot_of(item) + GearInfo.rank(item)
		n[key] = int(n.get(key, 0)) + 1
		if n[key] >= 3 and RANKS.has(GearInfo.rank(item)): return true
	return false


## {spent: the instance ids that go, made: the template ids that come, best first}.
static func plan(ranks: Array[String]) -> Dictionary:
	var spent: Array[String] = []
	var made: Array[String] = []
	for slot: String in GearInfo.SLOTS:
		var carried: Array[Dictionary] = []   # made one rank lower: {tid, iid ""}
		for rank: String in RANKS:
			var pool: Array[Dictionary] = carried
			carried = []
			if ranks.has(rank):
				for item: Dictionary in spare(rank):
					if GearInfo.slot_of(item) == slot: pool.append({"tid": str(item["templateId"]), "iid": str(item["instanceId"])})
				pool = _by_kind(pool)
				while pool.size() >= 3:
					var three: Array[Dictionary] = [pool.pop_front(), pool.pop_front(), pool.pop_front()]
					for p: Dictionary in three:
						if not str(p["iid"]).is_empty(): spent.append(str(p["iid"]))
					carried.append({"tid": GearInfo.merges_into(_most(three)), "iid": ""})
			for p: Dictionary in pool:
				if str(p["iid"]).is_empty(): made.append(str(p["tid"]))
		for p: Dictionary in carried: made.append(str(p["tid"]))
	made.sort_custom(func(a: String, b: String) -> bool:
		var ra: int = RankStyle.gear_index(GearInfo.rank({"templateId": a}))
		var rb: int = RankStyle.gear_index(GearInfo.rank({"templateId": b}))
		return a < b if ra == rb else ra > rb)
	return {"spent": spent, "made": made}


## The kind there is most of comes first, so that three of a kind meet.
static func _by_kind(pool: Array[Dictionary]) -> Array[Dictionary]:
	var n: Dictionary = {}
	for p: Dictionary in pool: n[p["tid"]] = int(n.get(p["tid"], 0)) + 1
	pool.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		if n[a["tid"]] != n[b["tid"]]: return int(n[a["tid"]]) > int(n[b["tid"]])
		return str(a["iid"]) < str(b["iid"]) if a["tid"] == b["tid"] else str(a["tid"]) < str(b["tid"]))
	return pool


## The kind two or three of them share, else the first one's.
static func _most(three: Array[Dictionary]) -> String: return str(three[1]["tid"]) if three[1]["tid"] == three[2]["tid"] else str(three[0]["tid"])


## Does it, with one save. Returns the new pieces.
static func run(ranks: Array[String]) -> Array[Dictionary]:
	var p: Dictionary = plan(ranks)
	var out: Array[Dictionary] = []
	if (p["made"] as Array).is_empty(): return out
	var sm: Node = GearInfo._n("SaveManager")
	var data: Dictionary = sm.get("data")
	data["inventory"] = (data["inventory"] as Array).filter(func(it: Variant) -> bool: return not (p["spent"] as Array).has(str((it as Dictionary).get("instanceId", ""))))
	for tid: String in p["made"]: out.append(GearInfo._n("InventoryManager").call("add_equipment_instance", tid, 1, false) as Dictionary)
	sm.call("save_game")
	return out
