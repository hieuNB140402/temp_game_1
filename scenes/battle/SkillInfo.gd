class_name SkillInfo
extends RefCounted
## Small texts about a skill for the battle screen: its AP price and the skill tree's description of it.


static func cost_text(sk: Dictionary, cost: int) -> String:
	var gain: int = int(sk.get("apGain", 0))
	if cost == 0 and gain > 0:
		return "+%d AP" % gain
	return "%d AP" % cost


## The skill tree's description of this skill for the hero (empty when the hero has no tree).
static func tree_desc(hero_id: String, skill_id: String, tree: SceneTree) -> String:
	var stm: Node = tree.root.get_node_or_null("SkillTreeManager") if tree != null else null
	if stm == null or not bool(stm.call("has_tree", hero_id)):
		return ""
	for nd: Dictionary in ((stm.call("get_tree_def", hero_id) as Dictionary).get("nodes", []) as Array):
		if str(nd.get("skillId", "")) == skill_id:
			return str(nd.get("desc", ""))
	return ""
