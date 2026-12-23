class_name GearInfo
extends RefCounted
## What the Hero tab's gear screens share (the bag, the item dialog, the upgrade and merge screens): sorting, stat and passive
## text, who wears what, the groups that can be merged, and where a dialog goes (MainHome's popup host).

const SLOTS: Array[String] = ["WEAPON", "ARMOR", "RING", "TALISMAN"]
const SLOT_ICONS: Dictionary = {"WEAPON": "sword", "ARMOR": "armor", "RING": "ring", "TALISMAN": "talisman"}
## A slot's name on screen: the RING slot holds rings, necklaces and bracelets.
const SLOT_LABELS: Dictionary = {"RING": "ACCESSORY"}
## The gear ranks R, SR, S, SS, SSS (white, blue, orange, gold, red): the rank belongs to the item (RankStyle holds the colours).
const RANK_COL: Dictionary = RankStyle.GEAR
const STAT_ORDER: Array[String] = ["attack", "maxHp", "defense", "critRate", "critDamage"]
const STAT_NAMES: Dictionary = {"attack": "ATK", "maxHp": "HP", "defense": "DEF", "critRate": "CRIT", "critDamage": "CRIT DMG"}
## Passive id -> [label, kind]: a fraction ("pct"), milliseconds ("ms") or a plain count ("n").
const PASSIVES: Dictionary = {
	"ATK_PERCENT": ["ATK", "pct"], "HP_PERCENT": ["HP", "pct"], "DEF_PERCENT": ["DEF", "pct"], "CRIT_RATE_BONUS": ["CRIT", "pct"],
	"CRIT_DAMAGE_BONUS": ["CRIT DMG", "pct"], "BREAK_DAMAGE_BONUS": ["BREAK DMG", "pct"], "PARRY_WINDOW_BONUS_MS": ["PARRY", "ms"],
	"DODGE_WINDOW_BONUS_MS": ["DODGE", "ms"], "START_AP_BONUS": ["START AP", "n"],
}


static func _n(node_name: String) -> Node:
	return (Engine.get_main_loop() as SceneTree).root.get_node(node_name)


static func template(item: Dictionary) -> Dictionary:
	return _n("DataManager").call("get_equipment", str(item.get("templateId", ""))) as Dictionary


static func item_name(item: Dictionary) -> String:
	return Loc.t(str(template(item).get("name", str(item.get("templateId", "")))))


static func slot_of(item: Dictionary) -> String:
	return str(template(item).get("slot", ""))


static func slot_label(slot: String) -> String:
	return str(SLOT_LABELS.get(slot, slot))


## An item's picture (one per kind, the same in every rank).
static func icon_path(item: Dictionary) -> String:
	return "res://assets/sprites/items/eq_%s.png" % str(template(item).get("kind", ""))


static func hero_name(hero_id: String) -> String:
	return Loc.t(str((_n("DataManager").call("get_hero", hero_id) as Dictionary).get("name", hero_id)))


## The level cap of an item (data/economy.json upgrade: one cap, or one per rank); with no item, the general cap.
static func max_level(item: Dictionary = {}) -> int:
	return int(_n("InventoryManager").call("max_item_level", item if not item.is_empty() else null))


## "R" to "SSS": the rank of an item instance (it comes from the item's template).
static func rank(item: Dictionary) -> String:
	return str(template(item).get("rank", "R"))


## 0 for R up to 4 for SSS.
static func rank_index(item: Dictionary) -> int:
	return RankStyle.gear_index(rank(item))


## The same kind of item one rank up ("" for an SSS item).
static func merges_into(template_id: String) -> String:
	return str(_n("InventoryManager").call("merge_target", template_id))


## instance id -> the hero who wears it.
static func worn_by() -> Dictionary:
	var out: Dictionary = {}
	var im: Node = _n("InventoryManager")
	for h: Dictionary in _n("DataManager").call("get_all_heroes"):
		var hid: String = str(h["id"])
		for iid: Variant in (im.call("get_equipped_map", hid) as Dictionary).values():
			if not str(iid).is_empty():
				out[str(iid)] = hid
	return out


## The bag in display order: what `hero_id` wears first, then rank down, then level down.
static func sorted(items: Array, worn: Dictionary, hero_id: String) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for it: Variant in items:
		out.append(it as Dictionary)
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var wa: int = 1 if str(worn.get(str(a["instanceId"]), "")) == hero_id else 0
		var wb: int = 1 if str(worn.get(str(b["instanceId"]), "")) == hero_id else 0
		if wa != wb:
			return wa > wb
		var ra: int = rank_index(a)
		var rb: int = rank_index(b)
		if ra != rb:
			return ra > rb
		if int(a["level"]) != int(b["level"]):
			return int(a["level"]) > int(b["level"])
		return str(a["templateId"]) + str(a["instanceId"]) < str(b["templateId"]) + str(b["instanceId"]))
	return out


## One number as text: a fraction as "6%", milliseconds as "20ms", the rest as a whole number.
static func fmt(kind: String, v: float) -> String:
	match kind:
		"pct": return "%d%%" % roundi(v * 100.0)
		"ms": return "%dms" % roundi(v)
	return str(roundi(v))


## "+6%" / "-4" for a difference; "" when it rounds to nothing.
static func delta_text(kind: String, d: float) -> String:
	var shown: float = absf(d) * (100.0 if kind == "pct" else 1.0)
	if roundi(shown) == 0:
		return ""
	return ("+" if d > 0.0 else "-") + fmt(kind, absf(d))


## The item's stats and passives as rows {id, label, value, kind, passive}, stats in a fixed order. `level` overrides the item's own.
static func rows(item: Dictionary, level: int = 0) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var probe: Dictionary = item.duplicate()
	if level > 0:
		probe["level"] = level
	var info: Dictionary = _n("InventoryManager").call("compute_item_stats", probe)
	var stats: Dictionary = info.get("stats", {})
	for k: String in STAT_ORDER:
		if stats.has(k):
			out.append({"id": k, "label": str(STAT_NAMES[k]), "value": float(stats[k]), "kind": "pct" if k.begins_with("crit") else "n", "passive": false})
	var passives: Dictionary = info.get("passives", {})
	for p: String in passives:
		var spec: Array = PASSIVES.get(p, [p.capitalize(), "n"])
		out.append({"id": p, "label": str(spec[0]), "value": float(passives[p]), "kind": str(spec[1]), "passive": true})
	return out


## Where a dialog or screen goes: MainHome's popup host (it covers the top bar and the nav), else the running scene.
static func popup_host(from: Node) -> Node:
	var p: Node = from
	while p != null:
		if p is MainHome:
			return (p as MainHome).popup_host
		p = p.get_parent()
	var scene: Node = from.get_tree().current_scene
	return scene if scene != null else from.get_tree().root


## Groups of 3 or more items of one slot and rank that can still be merged up: {key "SLOT|RANK", slot, rank, items}, the items of a group
## ordered as they are offered (not worn first, then the lowest level), the groups by rank down, then by slot.
static func merge_groups() -> Array[Dictionary]:
	var worn: Dictionary = worn_by()
	var by_key: Dictionary = {}
	for item: Dictionary in _n("InventoryManager").call("get_inventory"):
		var t: Dictionary = template(item)
		if str(t.get("mergesInto", "")).is_empty():
			continue
		var key: String = "%s|%s" % [t["slot"], t["rank"]]
		if not by_key.has(key):
			by_key[key] = []
		(by_key[key] as Array).append(item)
	var out: Array[Dictionary] = []
	for key: String in by_key:
		var list: Array = by_key[key]
		if list.size() < 3:
			continue
		list.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
			var wa: int = 1 if worn.has(str(a["instanceId"])) else 0
			var wb: int = 1 if worn.has(str(b["instanceId"])) else 0
			if wa != wb:
				return wa < wb
			if int(a["level"]) != int(b["level"]):
				return int(a["level"]) < int(b["level"])
			return str(a["instanceId"]) < str(b["instanceId"]))
		out.append({"key": key, "slot": key.get_slice("|", 0), "rank": key.get_slice("|", 1), "items": list})
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var ra: int = RankStyle.gear_index(str(a["rank"]))
		var rb: int = RankStyle.gear_index(str(b["rank"]))
		if ra != rb:
			return ra > rb
		return SLOTS.find(str(a["slot"])) < SLOTS.find(str(b["slot"])))
	return out
