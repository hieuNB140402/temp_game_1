class_name FxWarm
extends RefCounted
## Loads the effect sheets a battle will need on a worker thread, so the first use of a skill does not stop the game to read its pictures.
## The hero's sheets come from his loadout (data/karma_fx.json layers), the enemy's from his folder of effects.

const VFX_DIR: String = "res://assets/sprites/vfx/"


static func hero(hero_data: Dictionary) -> void:
	var id: String = str(hero_data.get("id", ""))
	var ids: Array[String] = []
	var keys: Array[String] = ["counter_" + id, "enemy_break"]
	for s: String in ["hurt", "parry", "parry_dodge"]: keys.append("state_%s_%s" % [id, s])
	var dm: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("DataManager")
	if dm == null: return
	for sid: Variant in [hero_data.get("basicAttackId", ""), hero_data.get("executionId", "")] + (hero_data.get("skillIds", []) as Array):
		if str(sid).is_empty(): continue
		var skill: Dictionary = dm.call("get_skill", str(sid)) as Dictionary
		keys.append(str(skill.get("vfxId", "")))
		_sheets_in(skill, ids)
		if (skill.get("pierce", {}) as Dictionary).has("gate"): _sheets_in(StepFx.cfg("shadowStep"), ids)   # Hell Rush goes home through Netherworld Step's gate
	if str(hero_data.get("mechanic", "")) == "crimson": keys.append("vfx_valeria_awaken")   # she may change by herself
	RigForm.hold("res://assets/sprites/units/%s/rig/rig.json" % id)
	for k: String in keys:
		for l: Variant in FxLayers.layers(k):
			if l is Dictionary: ids.append(str((l as Dictionary).get("fx", "")))
	FxFlip.warm(ids)


## The sheets a skill names itself (the gates of hell and their hands, the bursts of Karma Fire, the scar of the ultimate).
static func _sheets_in(v: Variant, ids: Array[String]) -> void:
	if v is String:
		if (v as String).begins_with(VFX_DIR): ids.append(v as String)
	elif v is Array:
		for x: Variant in v as Array: _sheets_in(x, ids)
	elif v is Dictionary:
		for x: Variant in (v as Dictionary).values(): _sheets_in(x, ids)


static func enemy(enemy_id: String) -> void:
	var ids: Array[String] = []
	var dir: String = VFX_DIR + enemy_id
	if DirAccess.dir_exists_absolute(dir):
		for d: String in DirAccess.get_directories_at(dir): ids.append(dir + "/" + d)
	RigForm.hold("res://assets/sprites/units/%s/rig/rig.json" % enemy_id, true)   # Syzareth: his second state
	FxFlip.warm(ids)
