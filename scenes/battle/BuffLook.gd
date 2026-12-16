class_name BuffLook
extends Node
## Shows an active self-buff on the hero: while it lasts the rig keeps the katana's buff look (crimson for Blood Oath, flame walls for Burning Ward).
## A skill opts in with "buffLook" in skills.json; the look comes from RigFx.LOOKS.

@export var fsm: BattleFSM
@export var hero_actor: UnitActor

var _look: String = "?"
var _t: float = 0.0


func _process(delta: float) -> void:
	_t += delta
	if _t < 0.15 or fsm == null or hero_actor == null:
		return
	_t = 0.0
	var look: String = ""
	var data: Node = get_node_or_null("/root/DataManager")
	for b: Variant in fsm.get("_buffs") as Array:
		if data != null:
			look = str((data.call("get_skill", str((b as Dictionary).get("id", ""))) as Dictionary).get("buffLook", look))
	if look != _look:
		_look = look
		hero_actor.set_buff_look(look)
