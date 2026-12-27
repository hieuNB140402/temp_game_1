class_name FxWarm
extends RefCounted
## Loads the effect sheets a battle will need on a worker thread, so the first use of a skill does not stop the game to read its pictures.
## The hero's sheets come from his loadout (data/karma_fx.json layers), the enemy's from his folder of effects.

const VFX_DIR: String = "res://assets/sprites/vfx/"
static var _held: String = ""   # the enemy whose sheets are in memory
static var _job: AssetLoad
static var _uses: Dictionary = {}   # the sheets the hero's skills and states need: an entrance that shares one leaves it


## `entered`: he stands in the arena already, and what only his entrance shows is not read again.
static func hero(hero_data: Dictionary, entered: bool = false) -> void:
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
		if (skill.get("pierce", {}) as Dictionary).has("gate"): _sheets_in(StepFx.cfg("shadowStep"), ids)   # Hellrend goes home through Netherworld Step's gate
	if str(hero_data.get("mechanic", "")) == "crimson": keys.append("vfx_valeria_awaken")   # she may change by herself
	RigForm.hold("res://assets/sprites/units/%s/rig/rig.json" % id)
	for k: String in keys:
		for l: Variant in FxLayers.layers(k):
			if l is Dictionary: ids.append(str((l as Dictionary).get("fx", "")))
	_uses.clear()
	for i: String in ids: _uses[i] = true
	if not entered: ids.append_array(_entrance(id))
	FxFlip.warm(ids)


## The sheets of a fighter's entrance (UnitEntrance): its layers, and what stands in his place before it.
static func _entrance(id: String) -> Array[String]:
	var out: Array[String] = []
	for l: Variant in FxLayers.layers("state_%s_enter" % id):
		if l is Dictionary and not str((l as Dictionary).get("fx", "")).is_empty(): out.append(str((l as Dictionary)["fx"]))
	return out


## He has come in: what only his entrance showed goes (what still plays keeps its own). An enemy met again gets it back with enemy().
static func came_in(id: String, foe: bool) -> void:
	var used: Dictionary = _uses if not foe else _named(_enemy_data(id).get("attacks", []))
	FxFlip.forget(_entrance(id).filter(func(s: String) -> bool: return not used.has(s)))


## He has taken his second form (Syzareth): what only that scene threw into the arena goes. Fought again, it is read again with enemy().
static func changed(id: String, clip: String) -> void:
	var anims: Dictionary = RigFile.read("res://assets/sprites/units/%s/rig/rig.json" % id).get("anims", {}) as Dictionary
	var kept: Dictionary = _named(_enemy_data(id).get("attacks", []))
	for n: String in anims:
		if n != clip: kept.merge(_named((anims[n] as Dictionary).get("arena", [])))
	FxFlip.forget(_named((anims.get(clip, {}) as Dictionary).get("arena", [])).keys().filter(func(s: Variant) -> bool: return not kept.has(s)))


## The sheets a skill names itself (the gates of hell and their hands, the bursts of Karma Fire, the scar of the ultimate).
static func _sheets_in(v: Variant, ids: Array[String]) -> void:
	if v is String:
		if (v as String).begins_with(VFX_DIR): ids.append(v as String)
	elif v is Array:
		for x: Variant in v as Array: _sheets_in(x, ids)
	elif v is Dictionary:
		for x: Variant in (v as Dictionary).values(): _sheets_in(x, ids)


static func _enemy_data(id: String) -> Dictionary:
	var dm: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("DataManager")
	return dm.call("get_enemy", id) as Dictionary if dm != null else {}


## The effect folders named anywhere in `v`.
static func _named(v: Variant) -> Dictionary:
	var ids: Array[String] = []
	_sheets_in(v, ids)
	var out: Dictionary = {}
	for i: String in ids: out[i] = true
	return out


static func enemy(enemy_id: String) -> void:
	if _held != enemy_id: _forget(_held)   # one enemy at a time: together those of a run took 100 MB on the phone
	_held = enemy_id
	var ids: Array[String] = []
	var dir: String = VFX_DIR + enemy_id
	if DirAccess.dir_exists_absolute(dir):
		for d: String in DirAccess.get_directories_at(dir):
			if not d.ends_with("_wide") or RigForm.wide(): ids.append(dir + "/" + d)
	RigForm.hold("res://assets/sprites/units/%s/rig/rig.json" % enemy_id, true)   # Syzareth: his second state
	FxFlip.warm(ids)


## Someone waits inside the enemy at hand (King Auremont in Syzareth, SecondLife): he, his sounds and the sheets of his coming are read while the other still fights.
static func inside(id: String, sheets: Array[String]) -> void:
	if _job != null or _held == id: return
	_read(id)
	FxFlip.warm(sheets)


## Reads a fighter and his sounds from frame to frame.
static func _read(id: String) -> void:
	if _job == null: (Engine.get_main_loop() as SceneTree).process_frame.connect(_read_on)
	_job = AssetLoad.new(AssetLoad.run)
	_job.add(AssetLoad.unit(id) + AssetLoad.sounds(id))


static func _forget(id: String) -> void:
	if id.is_empty(): return
	FxFlip.drop(VFX_DIR + id + "/")
	for p: String in AssetLoad.sounds(id): AssetLoad.run.erase(p)
	for p: String in AssetLoad.run.keys():
		if p.begins_with("res://assets/sprites/units/%s/" % id): AssetLoad.run.erase(p)


## A fight is won: the next enemy of the run is read while the player looks at what he has won, the beaten one is let go.
static func ahead(em: Node) -> void:
	var nodes: Array = em.get("nodes") as Array
	for i: int in range(int(em.get("node_index")) + 1, nodes.size()):
		var id: String = str((nodes[i] as Dictionary).get("enemyId", ""))
		if id.is_empty(): continue
		if id == _held: enemy(id); return   # the same one again: only his entrance is read once more
		enemy(id)
		_read(id)
		return


static func _read_on() -> void:
	if not _job.step(): return
	(Engine.get_main_loop() as SceneTree).process_frame.disconnect(_read_on)
	_job = null
