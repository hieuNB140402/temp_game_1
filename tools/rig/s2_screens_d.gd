extends "res://tools/rig/buttons_screens_d.gd"
## Phase 4B, worker S2: the battle dialog captures (buttons_screens_d.gd) with a LOCMISS that looks at the TRANSLATED text (LocAudit.scan reads the raw English key of a plain label).
##   BLADE_LANG=vi godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/s2_screens_d.gd -- <out dir> [battle expedition end]

func _tag() -> String: return "s2d"


func snap(num: int, shot_name: String) -> void:
	var img: Image = root.get_viewport().get_texture().get_image()
	if img.get_width() != OUT_W or img.get_height() != OUT_H: img.resize(OUT_W, OUT_H, Image.INTERPOLATE_NEAREST)
	var path: String = "%s/%02d_%s.png" % [out, num, shot_name]
	img.save_png(path)
	written.append(path)
	print("  shot ", path.get_file())
	if Loc.is_vi():
		LocAudit.scan(Node.new())   # loads the allow list (suspect() alone does not)
		_audit(root, shot_name, {})


func _audit(n: Node, shot_name: String, seen: Dictionary) -> void:
	var text: String = ""
	if n is Label: text = (n as Label).atr((n as Label).text)
	elif n is Button: text = (n as Button).atr((n as Button).text)
	elif n is RichTextLabel: text = (n as RichTextLabel).get_parsed_text()
	if not text.is_empty() and n is CanvasItem and (n as CanvasItem).is_visible_in_tree():
		for line: String in text.split("\n"):
			var bad: String = LocAudit.suspect(line)
			if not bad.is_empty() and not seen.has(bad) and not _has_vi_letter(bad):
				seen[bad] = true
				print("LOCMISS ", shot_name, " | ", bad)
	for c: Node in n.get_children(): _audit(c, shot_name, seen)


const VI_ALL: String = "àáâãèéêìíòóôõùúýăđĩũơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚÝĂĐĨŨƠƯẠẢẤẦẨẪẬẮẰẲẴẶẸẺẼẾỀỂỄỆỈỊỌỎỐỒỔỖỘỚỜỞỠỢỤỦỨỪỬỮỰỲỴỶỸ"


## LocAudit.VI_LETTERS lacks many Vietnamese letters (à, á, ú ... and the upper-case tone marks): a text with one of those is Vietnamese.
func _has_vi_letter(s: String) -> bool:
	for i: int in s.length():
		if VI_ALL.contains(s[i]): return true
	return false
