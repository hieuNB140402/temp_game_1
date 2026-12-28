class_name ModeRoad
extends RefCounted
## The road of a run for RunRail, in every mode that has one: a plate per node and where the run stands. A mode without an end (the Abyss, Survival) and
## the Trial Tower show the stretch up to their next milestone, 5 floors or waves; the Treasure Hunt the rows of its map (what was walked is known, the
## rest is dark, the keeper at its end). A bounty is one fight: no road, its chip keeps the conditions.

const STRETCH: int = 5


## {kinds: Array[String], at: int, chip: what still stands beside the road ("" none, "floor" the big number, "line" the short text), word: what NodeStep
## writes under the plate it reaches ("" where the mode's own call names it)}. No kinds: the mode has no road.
static func of(em: Node) -> Dictionary:
	var kinds: Array[String] = []
	var i: int = int(em.get("node_index"))
	match str(em.get("mode")):
		"STAGE":
			for n: Variant in em.get("nodes") as Array: kinds.append(RunRail.kind_of(n as Dictionary))
			return {"kinds": kinds, "at": i, "chip": "", "word": kinds[i] if i < kinds.size() else ""}
		"BOSSRUSH":
			for n: Variant in em.get("nodes") as Array: kinds.append("BOSS")
			return {"kinds": kinds, "at": i, "chip": "line", "word": ""}
		"ABYSS":
			var f: int = (em.get("abyss") as AbyssRun).floor_num
			return _stretch(f, maxi(1, int(AbyssRun.cfg().get("milestoneEvery", STRETCH))), AbyssRun.role_of, Loc.t("FLOOR %d") % f)
		"TRIAL": return _stretch(int(em.get("stage")), STRETCH, TrialRun.role_of, "")
		"SURVIVAL": return _stretch((em.get("survival") as SurvivalRun).wave, STRETCH, func(w: int) -> String: return "BOSS" if SurvivalRun.is_boss_wave(w) else "NORMAL", "")
		"TREASURE":
			var tr: TreasureRun = em.get("treasure") as TreasureRun
			for _r: Variant in tr.rows(): kinds.append("UNKNOWN")
			for id: Variant in (tr.run.get("visited", []) as Array) + [tr.pos()]: kinds[tr.row_of(str(id))] = _treasure(str(tr.node(str(id)).get("type", "BATTLE")))
			kinds[0] = "START"; kinds[-1] = "BOSS"
			return {"kinds": kinds, "at": tr.row_of(tr.pos()), "chip": "", "word": ""}
	return {"kinds": kinds, "at": 0, "chip": "line", "word": ""}


static func _stretch(n: int, every: int, role: Callable, word: String) -> Dictionary:
	var first: int = (maxi(1, n) - 1) / every * every + 1
	var kinds: Array[String] = []
	for k: int in range(first, first + every):
		var r: String = str(role.call(k))
		kinds.append(r if RunRail.ICONS.has(r) else "NORMAL")
	return {"kinds": kinds, "at": n - first, "chip": "floor", "word": word}


static func _treasure(type: String) -> String: return "NORMAL" if type == "BATTLE" else type
