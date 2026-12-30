class_name RunFoes
extends RefCounted
## The enemies a run still has in store, the one at hand first: all of them are read behind the Loading screen, so that no fight waits for its enemy (FxWarm).
## The Endless Abyss has no last floor: a few floors ahead are known.

const FLOORS: int = 5


static func ahead(em: Node) -> Array[String]:
	var out: Array[String] = []
	var nodes: Array = em.get("nodes") as Array
	for i: int in range(maxi(0, int(em.get("node_index"))), nodes.size()): _add(out, str((nodes[i] as Dictionary).get("enemyId", "")) if nodes[i] is Dictionary else "")
	match str(em.get("mode")):
		"ABYSS": for id: String in (em.get("abyss") as AbyssRun).peek(FLOORS): _add(out, id)
		"SURVIVAL":
			var c: Dictionary = SurvivalRun.cfg()
			for id: Variant in (c.get("mains", []) as Array) + ModeCatalog.bosses("SURVIVAL", c.get("bosses", []) as Array): _add(out, str(id))
		"TREASURE": for id: String in (em.get("treasure") as TreasureRun).foes_ahead(): _add(out, id)
	return out


static func _add(out: Array[String], id: String) -> void:
	if not id.is_empty() and not id in out: out.append(id)
