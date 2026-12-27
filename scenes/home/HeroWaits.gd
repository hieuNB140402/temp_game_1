class_name HeroWaits
extends RefCounted
## What makes the hero stronger at once and costs nothing more than a visit: the red dots of HERO and SKILLS on Home and on the HERO screen. An upgrade that Gold would pay
## for is left out: there is nearly always one, and a dot that never goes out says nothing.


## The slots that are free while the bag holds a piece for them.
static func free_slots() -> Array[String]:
	var worn: Dictionary = GearInfo._n("InventoryManager").call("get_equipped_map") as Dictionary
	var out: Array[String] = []
	for it: Dictionary in GearInfo._n("InventoryManager").call("get_inventory"):
		var slot: String = GearInfo.slot_of(it)
		if str(worn.get(slot, "")).is_empty() and not out.has(slot): out.append(slot)
	return out


## A Relic slot is open and free, and a Relic is owned that is in none.
static func relic() -> bool:
	var on: Array[String] = RelicVault.equipped()
	var worn: int = on.filter(func(id: String) -> bool: return not id.is_empty()).size()
	return worn < RelicVault.slots_open() and RelicVault.owned_ids().size() > worn


## A skill of the hero can be opened with what is in the wallet.
static func skill(hero_id: String) -> bool:
	var stm: Node = GearInfo._n("SkillTreeManager")
	if not bool(stm.call("has_tree", hero_id)): return false
	for n: Dictionary in (stm.call("get_tree_def", hero_id) as Dictionary).get("nodes", []) as Array:
		if bool((stm.call("can_unlock", hero_id, str(n.get("id", ""))) as Dictionary)["ok"]): return true
	return false


static func any(hero_id: String) -> bool:
	return HeroLevels.free_points(hero_id) > 0 or not free_slots().is_empty() or relic() or skill(hero_id)
