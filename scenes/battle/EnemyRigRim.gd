class_name EnemyRigRim
extends Node2D
## Hard pixel rims round some parts of an enemy rig while a clip's fx param is up (rig.json meta "rims", or a clip's own "rims":
## [{"param", "parts", "inner", "outer", "lift"}]): Veyrath's dark, thin tail on Tử Trảo & Vĩ Gai, so the lash and the slam read at
## game size. A rim is flat-colour copies of the parts' sprites one art pixel out (inner colour) and two out (outer colour), drawn just
## under the parts, and the parts themselves brightened by `lift`. The param's value (0..1) is the rim's opacity. A child of EnemyRigFx; the copies sit in a holder
## placed first among the rig's children, so at the parts' own z they are drawn before (under) them.

const FLAT: String = "shader_type canvas_item;\nuniform vec4 col : source_color;\nvoid fragment() {\n\tCOLOR = vec4(col.rgb, col.a * step(0.5, texture(TEXTURE, UV).a));\n}"
const RING_1: Array[Vector2] = [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]
const RING_2: Array[Vector2] = [Vector2(2, 0), Vector2(-2, 0), Vector2(0, 2), Vector2(0, -2), Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]


class _Rim:
	var param: String = ""
	var holder: Node2D
	var parts: Array[Sprite2D] = []
	var copies: Array = []   # [copy, source, offset in rig px]
	var mats: Array[ShaderMaterial] = []   # outer ring, inner ring
	var cols: Array[Color] = []
	var lift: float = 0.0
	var amount: float = 0.0


var rig: CutoutRig
var _rims: Array[_Rim] = []


## Every rim a rig names (meta "rims" and its clips' "rims"), one per param.
static func specs(meta: Dictionary) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var seen: Dictionary = {}
	var lists: Array = [meta.get("rims", [])]
	for a: Variant in (meta.get("anims", {}) as Dictionary).values():
		if typeof(a) == TYPE_DICTIONARY and (a as Dictionary).has("rims"): lists.append((a as Dictionary)["rims"])
	for l: Variant in lists:
		for r: Variant in l as Array:
			var d: Dictionary = r as Dictionary
			if seen.has(str(d.get("param", ""))): continue
			seen[str(d.get("param", ""))] = true
			out.append(d)
	return out


func setup(owner_rig: CutoutRig) -> void:
	rig = owner_rig
	var cell: float = float(rig.meta.get("grid", 4))
	var shader := Shader.new()
	shader.code = FLAT
	for d: Dictionary in specs(rig.meta):
		var rim := _Rim.new()
		rim.param = str(d.get("param", ""))
		rim.lift = float(d.get("lift", 0.0))
		rim.cols = [Color(str(d.get("outer", "ffffff"))), Color(str(d.get("inner", "ffffff")))]
		for pn: Variant in d.get("parts", []):
			var src: Sprite2D = rig.sprite(str(pn))
			if src != null: rim.parts.append(src)
		if rim.parts.is_empty(): continue
		rim.holder = Node2D.new()
		rim.holder.z_as_relative = false
		rim.holder.visible = false
		rig.add_child(rim.holder)
		rig.move_child(rim.holder, 0)
		for ring: int in range(2):   # the outer ring first (under), then the inner one
			var m := ShaderMaterial.new()
			m.shader = shader
			m.set_shader_parameter("col", Color(rim.cols[ring], 0.0))
			rim.mats.append(m)
			for src: Sprite2D in rim.parts:
				for o: Vector2 in (RING_2 if ring == 0 else RING_1):
					var cp := Sprite2D.new()
					cp.texture = src.texture
					cp.centered = false
					cp.offset = src.offset
					cp.material = m
					rim.holder.add_child(cp)
					rim.copies.append([cp, src, o * cell])
		_rims.append(rim)


func apply(p: Dictionary) -> void:
	for rim: _Rim in _rims:
		var a: float = clampf(float(p.get(rim.param, 0.0)), 0.0, 1.0)
		if a <= 0.01:
			if rim.amount > 0.01: _off(rim)
			rim.amount = 0.0
			continue
		rim.amount = a
		rim.holder.visible = true
		rim.holder.z_index = rim.parts[0].z_index   # a clip's "z" may lift the parts (Veyrath's tail over his body)
		for i: int in range(2):
			rim.mats[i].set_shader_parameter("col", Color(rim.cols[i], a))
		for c: Variant in rim.copies:
			var e: Array = c as Array
			(e[0] as Sprite2D).global_transform = (e[1] as Sprite2D).global_transform.translated(e[2] as Vector2)
		var k: float = 1.0 + rim.lift * a
		for s: Sprite2D in rim.parts:
			s.modulate = Color(k, k * 0.9, k, s.modulate.a)


func _off(rim: _Rim) -> void:
	rim.holder.visible = false
	for s: Sprite2D in rim.parts:
		s.modulate = Color(1, 1, 1, s.modulate.a)
