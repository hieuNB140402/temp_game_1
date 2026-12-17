class_name FxLayers
extends RefCounted
## Data-driven pixelfx layers of a skill (data/karma_fx.json): {"layers": {"vfx_karma_wave": [{"fx": "wave_fire", "anchor": "enemy_chest", "t": 0.2, "px": 5.0, ...}]}}.
## A layer is played through FxFlip when its effect has been rendered (tools/fx/render_karma_fx.py); otherwise it is skipped and the procedural effect of the skill stands alone.
## anchor: enemy_chest | enemy_ground | hero_chest | hero_ground | blade_hand | blade_tip; dx / dy offset it; t = seconds from the start of the action; px, rot, flip, additive, z, speed as FxFlip.play;
## to / to_dx / to_dy / travel carry the effect along a path. "drop": {vfx_id: [parts]} names the procedural parts of that skill (see KarmaVfxEx / KarmaVfxB) that the layers replace.

const PATH: String = "res://data/karma_fx.json"
static var _data: Dictionary = {}
static var _drop: Dictionary = {}


static func _load() -> void:
	if _data.is_empty():
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH)) if FileAccess.file_exists(PATH) else null
		_data = (parsed as Dictionary).get("layers", {}) as Dictionary if parsed is Dictionary else {"_": []}
		_drop = (parsed as Dictionary).get("drop", {}) as Dictionary if parsed is Dictionary else {}


static func layers(vfx_id: String) -> Array:
	_load()
	return _data.get(vfx_id, []) as Array


## True when a skill's own procedural `part` is replaced by its pixelfx layers: the part is listed under "drop" AND the skill's effects have been rendered (otherwise the procedural part stays).
static func dropped(vfx_id: String, part: String) -> bool:
	_load()
	if not (_drop.get(vfx_id, []) as Array).has(part):
		return false
	for l: Variant in layers(vfx_id):
		if FxFlip.available(str((l as Dictionary).get("fx", ""))):
			return true
	return false


## ctx: {"hero": Vector2 (ground), "enemy": Vector2 (ground), "tip": Vector2 (katana tip, or ZERO)}
static func play(host: Node, vfx_id: String, ctx: Dictionary) -> void:
	for l: Variant in layers(vfx_id):
		var d: Dictionary = l as Dictionary
		if bool(d.get("persistent", false)) or not FxFlip.available(str(d.get("fx", ""))):   # persistent layers are kept by KarmaAura (the body fire)
			continue
		var at: Vector2 = _anchor(str(d.get("anchor", "enemy_chest")), ctx) + Vector2(float(d.get("dx", 0.0)), float(d.get("dy", 0.0)))
		var opts: Dictionary = {"px": d.get("px", 4.0), "rot": d.get("rot", 0.0), "flip_x": d.get("flip", false), "additive": d.get("additive", false), "z": d.get("z", 34), "delay": d.get("t", 0.0), "speed": d.get("speed", 1.0), "loop": d.get("loop", false)}
		if d.has("life"):
			opts["life"] = d["life"]
		if d.has("to"):   # carried along a path: to = anchor (dx / dy as for the start), travel = seconds
			opts["to"] = _anchor(str(d["to"]), ctx) + Vector2(float(d.get("to_dx", 0.0)), float(d.get("to_dy", 0.0)))
			opts["travel"] = d.get("travel", 0.2)
		FxFlip.play(host, str(d["fx"]), at, opts)


static func _anchor(name: String, ctx: Dictionary) -> Vector2:
	var h: Vector2 = ctx.get("hero", Vector2.ZERO) as Vector2
	var e: Vector2 = ctx.get("enemy", Vector2.ZERO) as Vector2
	match name:
		"enemy_ground": return e
		"hero_chest": return h + Vector2(60.0, -125.0)
		"hero_ground": return h
		"blade_hand":
			var b: Vector2 = ctx.get("hand", Vector2.ZERO) as Vector2
			return b if b != Vector2.ZERO else h + Vector2(80.0, -115.0)
		"blade_tip":
			var t: Vector2 = ctx.get("tip", Vector2.ZERO) as Vector2
			return t if t != Vector2.ZERO else h + Vector2(190.0, -115.0)
	return e + Vector2(-20.0, -140.0)
