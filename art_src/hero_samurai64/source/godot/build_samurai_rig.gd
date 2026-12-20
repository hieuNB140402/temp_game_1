@tool
extends EditorScript
## Godot 4 EditorScript: đọc skeleton.json + atlas.png -> dựng lại cây Skeleton2D / Bone2D / Sprite2D
## Cách chạy: Mở script trong Script Editor của Godot 4 -> File -> Run (hoặc Ctrl+Shift+X).

const SKELETON_PATH := "res://skeleton.json"
const ATLAS_PATH := "res://atlas.png"
const SAVE_SCENE_PATH := "res://samurai_rig_rebuilt.tscn"


func _run() -> void:
	if not FileAccess.file_exists(SKELETON_PATH):
		push_error("Không tìm thấy " + SKELETON_PATH)
		return
	if not ResourceLoader.exists(ATLAS_PATH):
		push_error("Không tìm thấy " + ATLAS_PATH)
		return

	var raw := FileAccess.get_file_as_string(SKELETON_PATH)
	var data: Dictionary = JSON.parse_string(raw)
	if data.is_empty():
		push_error("Lỗi đọc JSON: " + SKELETON_PATH)
		return

	var atlas_tex: Texture2D = load(ATLAS_PATH)

	var root_node := Node2D.new()
	root_node.name = "Samurai"
	root_node.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST

	var skel := Skeleton2D.new()
	skel.name = "Skeleton2D"
	root_node.add_child(skel)
	skel.owner = root_node

	var bone_nodes: Dictionary = {}
	for bone_data in data["bones"]:
		var bname: String = bone_data["name"]
		var parent_name = bone_data["parent"]

		var bone := Bone2D.new()
		bone.name = bname
		var lp: Dictionary = bone_data["local_position"]
		var pos := Vector2(float(lp["x"]), float(lp["y"]))
		bone.position = pos
		bone.rest = Transform2D(0.0, pos)
		bone.set_autocalculate_length_and_angle(false)
		bone.set_length(float(bone_data.get("length", 6.0)))
		bone.set_bone_angle(deg_to_rad(float(bone_data.get("bone_angle_deg", 0.0))))

		if parent_name == null:
			skel.add_child(bone)
		else:
			bone_nodes[parent_name].add_child(bone)
		bone.owner = root_node
		bone_nodes[bname] = bone

		if bone_data.has("attachment"):
			var att: Dictionary = bone_data["attachment"]
			var reg: Dictionary = att["atlas_region"]
			var at := AtlasTexture.new()
			at.atlas = atlas_tex
			at.region = Rect2(float(reg["x"]), float(reg["y"]), float(reg["w"]), float(reg["h"]))

			var sp := Sprite2D.new()
			sp.name = "Sprite_" + bname
			sp.texture = at
			sp.centered = false
			var off: Dictionary = att["godot_sprite_offset"]
			sp.offset = Vector2(float(off["x"]), float(off["y"]))
			sp.z_index = int(att["z_index"])
			sp.z_as_relative = false

			bone.add_child(sp)
			sp.owner = root_node

	var packed := PackedScene.new()
	var err := packed.pack(root_node)
	if err != OK:
		push_error("Pack scene thất bại: " + str(err))
		return
	err = ResourceSaver.save(packed, SAVE_SCENE_PATH)
	if err != OK:
		push_error("Lưu scene thất bại: " + str(err))
		return
	print("Đã tạo thành công scene: ", SAVE_SCENE_PATH)
