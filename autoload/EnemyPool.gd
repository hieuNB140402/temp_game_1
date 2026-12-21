class_name EnemyPool
extends RefCounted
## Battle nodes whose enemy is drawn at random from a pool: data/stages.json node "enemyPool": [enemy ids] (the same rank: the three B enemies for a normal node,
## Malvok or Vaelor for an elite node and for the final node of an ordinary stage; the three Veyrath finales have no pool). "enemyId" stays the node's default (what the data checks and the old saves read).
## The draw happens once, when the expedition starts (ExpeditionManager), so the whole run sees the same enemy at that node.

## The stage's nodes with every pool drawn (a deep copy: the stage data is never changed).
static func roll(nodes: Array) -> Array:
	var out: Array = nodes.duplicate(true)
	for v: Variant in out:
		if typeof(v) != TYPE_DICTIONARY: continue
		var n: Dictionary = v as Dictionary
		var pool: Array = n.get("enemyPool", []) as Array
		if not pool.is_empty(): n["enemyId"] = str(pool[randi_range(0, pool.size() - 1)])
	return out


## True when the node can field `eid` (its own enemy or one of its pool): BountyRun reads a target's strength from such nodes.
static func fields(node: Dictionary, eid: String) -> bool:
	return str(node.get("enemyId", "")) == eid or (node.get("enemyPool", []) as Array).has(eid)
