class_name RigCloth
extends RefCounted
## The cloth of an enemy rig: rig.json "cloth": {part: {"top", "rows", "sway", "lift", "speed", "phase"}} (art px, see rig_cloth.gdshader). Waves run down those parts all the
## time without extra pictures or draw calls. A clip's fx "gust" (0..1) makes them bigger, "pull_x" / "pull_y" (art px) let the hems stream away.

const SHADER: Shader = preload("res://assets/shaders/rig_cloth.gdshader")

var _mats: Array[ShaderMaterial] = []


## `body` is the rig's dissolve material: the cloth takes its colours and its bounds.
static func attach(rig: CutoutRig, body: ShaderMaterial) -> RigCloth:
	var cloth: Dictionary = rig.meta.get("cloth", {}) as Dictionary
	if cloth.is_empty(): return null
	var out := RigCloth.new()
	for part: String in cloth:
		var spr: Sprite2D = rig.sprite(part)
		if spr == null: continue
		var m := ShaderMaterial.new()
		m.shader = SHADER
		m.set_shader_parameter("cell", float(rig.meta.get("grid", 4)))
		for k: String in cloth[part]: m.set_shader_parameter(k, float(cloth[part][k]))
		for pair: Array in [["top", "dtop"], ["bottom", "dbottom"], ["ash", "ash"], ["ember", "ember"]]:
			var v: Variant = body.get_shader_parameter(str(pair[0]))
			if v != null: m.set_shader_parameter(str(pair[1]), v)
		spr.use_parent_material = false
		spr.material = m
		out._mats.append(m)
	return out


func apply(p: Dictionary) -> void:
	var pull := Vector2(float(p.get("pull_x", 0.0)), float(p.get("pull_y", 0.0)))
	for m: ShaderMaterial in _mats:
		m.set_shader_parameter("gust", float(p.get("gust", 0.0)))
		m.set_shader_parameter("pull", pull)
		m.set_shader_parameter("fade", float(p.get("fade", 0.0)))
