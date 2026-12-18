class_name TreasureMapGen
extends RefCounted
## Treasure Hunt's map (data/modes.json `treasure.rows`): rows from the entrance (row 0) up to the boss (the last row), 2-3 nodes a row
## spread across, each joined to the nearest nodes of the next row by trails that never cross, so every node has a way in and a way on.
## A node: {"id": "r:c", "row", "col", "x" (0..1 across), "type", "links": [ids in the next row]}. Types: START, BATTLE, ELITE, TRAP,
## CHEST, MERCHANT, ALTAR, BOSS. At most `max_same` of a type in a row (one MERCHANT).

const XS: Dictionary = {1: [0.5], 2: [0.3, 0.7], 3: [0.17, 0.5, 0.83]}


static func build(rows_cfg: Array, rng: RandomNumberGenerator, reach: float = 0.4, extra: float = 0.35, max_same: int = 2) -> Array:
	var rows: Array = []
	for r: int in range(rows_cfg.size()):
		var rc: Dictionary = rows_cfg[r] as Dictionary
		var fixed: String = str(rc.get("type", ""))
		var span: Array = rc.get("n", [2, 3]) as Array
		var n: int = 1 if not fixed.is_empty() else clampi(rng.randi_range(int(span[0]), int(span[1])), 1, 3)
		var types: Array[String] = [fixed]
		if fixed.is_empty(): types = _types(rc.get("weights", {}) as Dictionary, n, rng, max_same)
		var row: Array = []
		for c: int in range(n):
			var x: float = float((XS[n] as Array)[c]) + (0.0 if n == 1 else rng.randf_range(-0.03, 0.03))
			row.append({"id": "%d:%d" % [r, c], "row": r, "col": c, "x": x, "type": types[c], "links": []})
		rows.append(row)
	for r: int in range(rows.size() - 1): _link(rows[r] as Array, rows[r + 1] as Array, rng, reach, extra)
	return rows


## `n` types drawn by weight, at most `max_same` of one (one MERCHANT) unless the row has a single type.
static func _types(weights: Dictionary, n: int, rng: RandomNumberGenerator, max_same: int) -> Array[String]:
	var out: Array[String] = []
	var count: Dictionary = {}
	for i: int in range(n):
		var pool: Dictionary = {}
		for t: Variant in weights:
			var cap: int = 1 if str(t) == "MERCHANT" else max_same
			if int(count.get(str(t), 0)) < cap or weights.size() == 1: pool[str(t)] = float(weights[t])
		var t_pick: String = _weighted(pool if not pool.is_empty() else weights, rng)
		out.append(t_pick)
		count[t_pick] = int(count.get(t_pick, 0)) + 1
	return out


static func _weighted(w: Dictionary, rng: RandomNumberGenerator) -> String:
	var total: float = 0.0
	for k: Variant in w: total += maxf(0.0, float(w[k]))
	var roll: float = rng.randf() * total
	for k: Variant in w:
		roll -= maxf(0.0, float(w[k]))
		if roll <= 0.0: return str(k)
	return str(w.keys()[0])


## Each node of `a` to its nearest in `b`; a node of `b` left without a way in, from the nearest of `a` that crosses no trail; then
## extra trails within `reach` by chance, none crossing.
static func _link(a: Array, b: Array, rng: RandomNumberGenerator, reach: float, extra: float) -> void:
	var edges: Array[Vector2i] = []
	for i: int in range(a.size()): edges.append(Vector2i(i, _nearest(float((a[i] as Dictionary)["x"]), b)))
	for j: int in range(b.size()):
		if edges.any(func(e: Vector2i) -> bool: return e.y == j): continue
		var best: int = -1
		for i: int in range(a.size()):
			if _crosses(a, b, Vector2i(i, j), edges): continue
			if best < 0 or absf(float((a[i] as Dictionary)["x"]) - float((b[j] as Dictionary)["x"])) < absf(float((a[best] as Dictionary)["x"]) - float((b[j] as Dictionary)["x"])): best = i
		edges.append(Vector2i(maxi(0, best), j))
	for i: int in range(a.size()):
		for j: int in range(b.size()):
			var e := Vector2i(i, j)
			if edges.has(e) or absf(float((a[i] as Dictionary)["x"]) - float((b[j] as Dictionary)["x"])) > reach: continue
			if rng.randf() < extra and not _crosses(a, b, e, edges): edges.append(e)
	for e: Vector2i in edges:
		var links: Array = (a[e.x] as Dictionary)["links"] as Array
		var id: String = str((b[e.y] as Dictionary)["id"])
		if not links.has(id): links.append(id)


static func _nearest(x: float, row: Array) -> int:
	var best: int = 0
	for j: int in range(row.size()):
		if absf(float((row[j] as Dictionary)["x"]) - x) < absf(float((row[best] as Dictionary)["x"]) - x): best = j
	return best


static func _crosses(a: Array, b: Array, e: Vector2i, edges: Array[Vector2i]) -> bool:
	for o: Vector2i in edges:
		if o.x == e.x or o.y == e.y: continue
		var da: float = float((a[e.x] as Dictionary)["x"]) - float((a[o.x] as Dictionary)["x"])
		var db: float = float((b[e.y] as Dictionary)["x"]) - float((b[o.y] as Dictionary)["x"])
		if da * db < 0.0: return true
	return false


## Every id one can still reach from `id` (itself included): used to check the map and by the bot.
static func reachable_from(rows: Array, id: String) -> Array[String]:
	var out: Array[String] = [id]
	var i: int = 0
	while i < out.size():
		for row: Variant in rows:
			for nd: Variant in row as Array:
				if str((nd as Dictionary)["id"]) == out[i]:
					for l: Variant in (nd as Dictionary)["links"] as Array:
						if not out.has(str(l)): out.append(str(l))
		i += 1
	return out
