class_name GearStats
extends RefCounted
## The numbers of one piece of gear at its level. A file of its own so that InventoryManager reads it without the code of the battle (see FightState).


static func of(item_instance: Dictionary, template: Dictionary) -> Dictionary:
	if template.is_empty():
		return {"stats": {}, "passives": {}}
	var level: int = maxi(1, int(item_instance.get("level", 1)))
	var base_stats: Dictionary = template.get("baseStats", {})
	var growth: Dictionary = template.get("statGrowthPerLevel", {})
	var stats: Dictionary = {}
	for key: Variant in base_stats.keys():
		stats[key] = float(base_stats[key]) + float(growth.get(key, 0.0)) * float(level - 1)
	return {"stats": stats, "passives": template.get("passives", {})}
