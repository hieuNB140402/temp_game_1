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


## The skills of the hero (by node) that can be opened with what is in the wallet. The skill screen marks these same ones, so its dot on Home never leads to nothing.
## None for a hero who is only on trial: his skills and level wait until he is bought.
static func skills(hero_id: String) -> Array[String]:
	var out: Array[String] = []
	var stm: Node = GearInfo._n("SkillTreeManager")
	if not has_skills(hero_id): return out
	for n: Dictionary in (stm.call("get_tree_def", hero_id) as Dictionary).get("nodes", []) as Array:
		if bool((stm.call("can_unlock", hero_id, str(n.get("id", ""))) as Dictionary)["ok"]): out.append(str(n["id"]))
	return out


static func skill(hero_id: String) -> bool: return not skills(hero_id).is_empty()


## His skill screen may be opened: he has a tree and is the player's own, not on trial.
static func has_skills(hero_id: String) -> bool: return _owned(hero_id) and bool(GearInfo._n("SkillTreeManager").call("has_tree", hero_id))


static func _owned(hero_id: String) -> bool: return HeroUnlock.is_open(GearInfo._n("DataManager").call("get_hero", hero_id) as Dictionary)


static func any(hero_id: String) -> bool:
	return (_owned(hero_id) and HeroLevels.free_points(hero_id) > 0) or not free_slots().is_empty() or relic() or skill(hero_id)
