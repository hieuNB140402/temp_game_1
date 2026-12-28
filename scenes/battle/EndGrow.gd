class_name EndGrow
extends HBoxContainer
## After a fall, the three ways to come back stronger: GEAR, SKILLS, STATS. A red dot where something can be bettered now. Each leaves the run and opens
## its screen from Home (MainHome.open_first).

const H: float = 176.0


static func make(hud: BattleHUD) -> EndGrow:
	var r := EndGrow.new()
	r.name = "Grow"
	r.add_theme_constant_override("separation", 20)
	var hero: String = str(hud.fsm.hero_data.get("id", ""))
	for d: Array in [["GEAR", "swords", _gear()], ["SKILLS", "skills_up", _skills(hero)], ["STATS", "stats_up", HeroWaits._owned(hero) and HeroLevels.free_points(hero) > 0]]:
		var b := HomeIconButton.new()
		b.name = "Grow_" + str(d[0])
		b.icon_name = str(d[1]); b.caption = str(d[0]); b.icon_px = 100; b.font_size = 24; b.frame_name = "slate"
		b.custom_minimum_size.y = H
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.disabled = str(d[0]) == "SKILLS" and not HeroWaits.has_skills(hero)   # a hero on trial
		r.add_child(b)
		b.ready.connect(func() -> void: b.dot.visible = bool(d[2]))
		b.pressed.connect(func() -> void:
			MainHome.open_first = str(d[0])
			hud._on_home_pressed())
	return r


## A free slot the bag has a piece for, three alike to merge, or the next level of a worn piece is paid for.
static func _gear() -> bool:
	if not HeroWaits.free_slots().is_empty() or not GearInfo.merge_groups().is_empty(): return true
	var sm: Node = GearInfo._n("SaveManager")
	for it: Dictionary in GearInfo._n("InventoryManager").call("get_equipped_items"):
		if int(it.get("level", 1)) >= GearInfo.max_level(it): continue
		var cost: Dictionary = Economy.upgrade_cost(int(it.get("level", 1)))
		if cost.keys().all(func(k: String) -> bool: return int(sm.call("get_currency", k)) >= int(cost[k])): return true
	return false


## A skill can be opened, or one that is open can go up a level.
static func _skills(hero: String) -> bool:
	var stm: Node = GearInfo._n("SkillTreeManager")
	if not HeroWaits.has_skills(hero): return false
	var gold: int = int(GearInfo._n("SaveManager").call("get_currency", "gold"))
	for n: Dictionary in (stm.call("get_tree_def", hero) as Dictionary).get("nodes", []) as Array:
		var id: String = str(n.get("id", ""))
		if not bool(stm.call("is_unlocked", hero, id)):
			if bool((stm.call("can_unlock", hero, id) as Dictionary).get("ok", false)): return true
		else:
			var sid: String = str(n.get("skillId", ""))
			var cost: int = int(stm.call("level_cost", hero, sid))
			if cost > 0 and cost <= gold: return true
	return false
