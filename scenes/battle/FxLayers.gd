class_name FxLayers
extends RefCounted
## Data-driven pixelfx layers of a skill (data/karma_fx.json): {"layers": {"vfx_karma_wave": [{"fx": "wave_fire", "anchor": "enemy_chest", "t": 0.2, "px": 5.0, ...}]}}.
## A layer is played through FxFlip when its effect has been rendered (tools/fx/render_karma_fx.py); otherwise it is skipped and the procedural effect of the skill stands alone.
## anchor: enemy_chest | enemy_ground | hero_chest | hero_ground | blade_hand | blade_tip; dx / dy offset it; t = seconds from the start of the action; px, rot, flip, additive, z, speed as FxFlip.play;
## a layer with "flash" / "shake" / "hitStop" instead of "fx" is a screen beat at its t (see _beat).
## "needs": "hexburn" / "moonmark" / "bleed" / "armorBreak" / "weak" / "shield" / "atkUp" / "parried" / "unparried" (his own): played only when the enemy carries it as the action starts (FxCtx.now); for Althea "stacks" are her Moonwick.
## "span": art px from a beam sheet's pivot to its far end: the game stretches it from its anchor to "to".
## anchor "point:<name>" is a named point of the hero's rig (rig.json "fx_points": the hand, the staff's orb), found at the layer's own t.
## to / to_dx / to_dy / travel carry the effect along a path. "drop": {vfx_id: [parts]} names the procedural parts of that skill (see KarmaVfxEx / KarmaVfxB) that the layers replace.
## minStacks / maxStacks: the layer plays only when ctx "stacks" (the enemy's Nghiệp Hỏa at the start of the action) is in that range; behind "hero" / "enemy": drawn just behind
## ctx "hero_node" / "enemy_node" (z 0, in the arena; "behindZ" sets another z, 1 = over the enemy but under a hero that stands in front of it) instead of over everything.
## "between": true: in the arena after the fighters (z 0), so over the enemy but under the hero while he is drawn in front of it (Khai Mở: A Tu La Giới, the cleft down the enemy's front).
## minShield: played only when the action gives at least that many fire-shield layers (ctx "shield", Thế Thủ's second seal).
## big: true / false = the layer plays only when ctx "big" is / is not set (Đoạn Hồn Trảm on a hurt enemy or with its Hỏa Ngục bonus).

const PATH: String = "res://data/karma_fx.json"
static var _data: Dictionary = {}
static var _drop: Dictionary = {}
static var _tones: Dictionary = {}


static func _load() -> void:
	if _data.is_empty():
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH)) if FileAccess.file_exists(PATH) else null
		_data = (parsed as Dictionary).get("layers", {}) as Dictionary if parsed is Dictionary else {"_": []}
		_tones = (parsed as Dictionary).get("tones", {}) as Dictionary if parsed is Dictionary else {}
		_drop = (parsed as Dictionary).get("drop", {}) as Dictionary if parsed is Dictionary else {}


static func layers(vfx_id: String) -> Array:
	_load()
	return _data.get(vfx_id, []) as Array


static func tone(name: String) -> Dictionary:
	_load()
	return _tones.get(name, {}) as Dictionary


## The tone a layer is drawn in: its own ("tone", the change itself), else the one of the form the hero wears ("<hero id>:<form>", Valeria's corrupted form).
static func _tone_of(d: Dictionary, ctx: Dictionary) -> String:
	if d.has("tone"): return str(d["tone"])
	var hn: Variant = ctx.get("hero_node", null)
	if not hn is UnitActor or not is_instance_valid(hn) or (hn as UnitActor).rig_view() == null: return ""
	var form: String = RigForm.worn((hn as UnitActor).rig_view().rig)
	return "" if form.is_empty() else "%s:%s" % [(hn as UnitActor).unit_id, form]


## True when a skill's own procedural `part` is replaced by its pixelfx layers: the part is listed under "drop" AND the skill's effects have been rendered (otherwise the procedural part stays).
static func dropped(vfx_id: String, part: String) -> bool:
	_load()
	if not (_drop.get(vfx_id, []) as Array).has(part):
		return false
	for l: Variant in layers(vfx_id):
		if FxFlip.available(str((l as Dictionary).get("fx", ""))):
			return true
	return false


## True when layer d plays for this many stacks (minStacks / maxStacks; layers without them always play).
static func wanted(d: Dictionary, stacks: int) -> bool:
	return stacks >= int(d.get("minStacks", 0)) and stacks <= int(d.get("maxStacks", 999))


## ctx: {"hero": Vector2 (ground), "enemy": Vector2 (ground), "tip": Vector2 (katana tip, or ZERO), "stacks": int, "hero_node": Node2D, "shield": int}
static func play(host: Node, vfx_id: String, ctx: Dictionary) -> void:
	for l: Variant in layers(vfx_id):
		var d: Dictionary = l as Dictionary
		if _beat(host, d, ctx): continue   # a screen beat, not a sheet
		if bool(d.get("persistent", false)) or not FxFlip.available(str(d.get("fx", ""))):   # persistent layers are kept by KarmaAura (the body fire)
			continue
		if not wanted(d, int(ctx.get("stacks", 0))) or (d.has("big") and bool(d["big"]) != bool(ctx.get("big", false))):
			continue
		if d.has("not") and _tone_of({}, ctx).ends_with(":" + str(d["not"])): continue
		if d.has("only") and not _tone_of({}, ctx).ends_with(":" + str(d["only"])): continue   # "only": the form the hero must wear
		if d.has("needs") and not bool(ctx.get(str(d["needs"]), false)): continue
		if int(ctx.get("shield", 0)) < int(d.get("minShield", 0)):
			continue
		if d.has("part"):   # drawn on a picture of the hero's rig (his blade, his shield)
			HeroStateFx.on_part(ctx.get("hero_node") as UnitActor, str(d["part"]), str(d["fx"]), float(d.get("t", 0.0)))
			continue
		if str(d.get("anchor", "")).begins_with("point:") and not ctx.has("now"):   # a point of the hero's rig: found when the layer starts, not when the action does
			VfxKit.later(host, float(d.get("t", 0.0)), _late.bind(host, d, ctx))
			continue
		_layer(host, d, ctx)


static func _late(host: Node, d: Dictionary, ctx: Dictionary) -> void:
	for k: String in ["hero_node", "enemy_node"]:
		if ctx.has(k) and not is_instance_valid(ctx[k]): return
	var c: Dictionary = ctx.duplicate()
	c["now"] = true
	_layer(host, d, c)


static func _layer(host: Node, d: Dictionary, ctx: Dictionary) -> void:
	var at: Vector2 = _anchor(str(d.get("anchor", "enemy_chest")), ctx) + Vector2(float(d.get("dx", 0.0)), float(d.get("dy", 0.0)))
	var opts: Dictionary = {"px": d.get("px", 4.0), "rot": d.get("rot", 0.0), "flip_x": d.get("flip", false), "additive": d.get("additive", false), "z": d.get("z", 34), "delay": 0.0 if ctx.has("now") else d.get("t", 0.0), "speed": d.get("speed", 1.0), "loop": d.get("loop", false)}
	if d.has("life"):
		opts["life"] = d["life"]
	if d.has("to"):   # carried along a path: to = anchor (dx / dy as for the start), travel = seconds
		opts["to"] = _anchor(str(d["to"]), ctx) + Vector2(float(d.get("to_dx", 0.0)), float(d.get("to_dy", 0.0)))
		opts["travel"] = d.get("travel", 0.2)
		opts["arc"] = d.get("arc", 0.0)
	if d.has("span"):   # a beam: its sheet is `span` art px long from its pivot, stretched and turned to end at "to"
		var way: Vector2 = (opts["to"] as Vector2) - at
		opts["stretch"] = way.length() / (float(d["span"]) * float(d.get("px", 4.0)))
		opts["rot"] = rad_to_deg(way.angle())
		opts.erase("to")
	opts["tone"] = _tone_of(d, ctx)
	var into: Node = host
	var hero_node: Variant = ctx.get("hero_node", null)
	var behind: String = str(d.get("behind", ""))
	var fighter: Variant = ctx.get(behind + "_node", null) if behind in ["hero", "enemy"] else null
	if fighter is Node2D and is_instance_valid(fighter):   # in the arena, just behind that fighter
		into = (fighter as Node2D).get_parent()
		opts["behind"] = fighter
		opts["z"] = int(d.get("behindZ", 0))
	elif bool(d.get("between", false)) and hero_node is Node2D and is_instance_valid(hero_node):   # in the arena after the fighters: over the enemy, under the hero while he is in front of it (z_index 1)
		into = (hero_node as Node2D).get_parent()
		opts["z"] = 0
	FxFlip.play(into, OniHead.sheet(hero_node, str(d["fx"])), at, opts)


static func _anchor(name: String, ctx: Dictionary) -> Vector2:
	var h: Vector2 = ctx.get("hero", Vector2.ZERO) as Vector2
	var e: Vector2 = ctx.get("enemy", Vector2.ZERO) as Vector2
	if name.begins_with("point:"):   # a named point of the hero's rig (rig.json "fx_points"), where it is now
		return (ctx["hero_node"] as UnitActor).rig_view().point_world(name.trim_prefix("point:"))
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


## A layer may be a screen beat instead of a sheet, at its "t": "flash" [r, g, b, a, secs] (an impact frame: a full-screen flash),
## "shake" [intensity, secs], "hitStop" [secs, time scale], "dim" [alpha, in, hold, out, colour (black)] (the background darkens behind the fighters:
## a black sheet in the arena under them, faded in, held, faded out). Returns true when the layer was one.
static func _beat(host: Node, d: Dictionary, ctx: Dictionary = {}) -> bool:
	if d.has("fx"): return false   # a sheet (the samurai's sheets carry their own "shake" / "hitStop" numbers, read elsewhere)
	var t: float = float(d.get("t", 0.0))
	if d.has("dim"):
		var hn: Variant = ctx.get("hero_node", null)
		if hn is Node2D and is_instance_valid(hn): VfxKit.later(host, t, _dim.bind((hn as Node2D).get_parent(), d["dim"] as Array))
		return true
	if d.has("worldCut"):   # the picture of the arena slips along a line through the enemy (WorldCut), dx / dy off his ground
		var who: Variant = ctx.get("hero_node", null)
		if who is Node2D and is_instance_valid(who):
			VfxKit.later(host, t, WorldCut.open.bind((who as Node2D).get_parent(), (ctx.get("enemy", Vector2.ZERO) as Vector2) + Vector2(float(d.get("dx", 0.0)), float(d.get("dy", 0.0))), d["worldCut"] as Dictionary))
		return true
	if d.has("stark"):   # an impact frame: two colours, the fighters black (StarkFx)
		var her: Variant = ctx.get("hero_node", null)
		if her is Node2D and is_instance_valid(her):
			VfxKit.later(host, t, StarkFx.open.bind((her as Node2D).get_parent(), (ctx.get("enemy", Vector2.ZERO) as Vector2) + Vector2(float(d.get("dx", 0.0)), float(d.get("dy", 0.0))), d["stark"] as Dictionary, not _tone_of({}, ctx).is_empty()))
		return true
	if d.has("form"):   # the samurai's oni head (OniHead), at the roar of its cast
		var aura: Node = host.get_parent().get_node_or_null("KarmaAura")
		if aura != null: VfxKit.later(host, t, aura.form_now)
		return true
	if d.has("flash"):
		var f: Array = (d["flash"] as Array).duplicate()
		var other: Array = tone(_tone_of(d, ctx)).get("flash", []) as Array
		for i: int in range(other.size()): f[i] = other[i]
		VfxKit.later(host, t, VfxKit.flash.bind(host, Color(float(f[0]), float(f[1]), float(f[2]), float(f[3])), float(f[4])))
		return true
	if d.has("shake"):
		VfxKit.later(host, t, VfxKit.shake.bind(host, float((d["shake"] as Array)[0]), float((d["shake"] as Array)[1])))
		return true
	if d.has("hitStop"):
		VfxKit.later(host, t, VfxKit.hit_stop.bind(host, float((d["hitStop"] as Array)[0]), float((d["hitStop"] as Array)[1])))
		return true
	return false


## Returns the sheet of darkness, for one who may have to end it early (UnitEntrance).
static func _dim(arena: Node, a: Array) -> Polygon2D:
	if arena == null or not is_instance_valid(arena): return null
	var sheet := Polygon2D.new()
	sheet.polygon = PackedVector2Array([Vector2(-800, -800), Vector2(2700, -800), Vector2(2700, 2800), Vector2(-800, 2800)])
	sheet.color = Color(Color(str(a[4])) if a.size() > 4 else Color.BLACK, 0.0)
	sheet.name = "Dim"
	arena.add_child(sheet, true)
	var after: Node = arena.get_node_or_null("BattleAtmosphere")   # as ExecutionVfx's dim: just after the stage's atmosphere, under the units
	if after != null: arena.move_child(sheet, after.get_index() + 1)
	var tw: Tween = sheet.create_tween()
	tw.tween_property(sheet, "color:a", float(a[0]), float(a[1]))
	tw.tween_interval(float(a[2]))
	tw.tween_property(sheet, "color:a", 0.0, float(a[3]))
	tw.tween_callback(sheet.queue_free)
	return sheet
