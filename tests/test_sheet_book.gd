extends SceneTree
## The package of an exported game (addons/game_export): every effect sheet's description comes out of sheets.bin as it went in, and no data names a picture that is left out.

const FX: String = "res://assets/sprites/vfx/"
var _bad: int = 0


func chk(what: String, ok: bool) -> void:
	if not ok: _bad += 1
	print(("ok   " if ok else "FAIL ") + what)


func _init() -> void:
	var left: Array = ((load("res://addons/game_export/game_export.gd") as GDScript).get_script_constant_map() as Dictionary)["LEFT_OUT"] as Array
	var said: Dictionary = {}
	_walk(FX, said)
	var book: Dictionary = {}
	for d: String in said: book[d] = var_to_bytes(SheetBook.pack(said[d] as Dictionary))
	var back: Dictionary = SheetBook.from_bytes(SheetBook.to_bytes(book))
	chk("%d sheets in the book, all of them come back" % said.size(), said.size() > 1000 and back.size() == said.size())
	for d: String in said:
		var b: Dictionary = SheetBook.unpack(bytes_to_var(back[d] as PackedByteArray))
		if not _same(said[d] as Dictionary, b): chk("reads as written: " + d, false)
	for f: String in ["enemies", "skills", "karma_fx", "heroes"]:
		var text: String = FileAccess.get_file_as_string("res://data/%s.json" % f)
		for start: String in left:
			if text.contains(start): chk("%s.json names what the package leaves out: %s" % [f, start], false)
	print("RESULT failures: %d" % _bad)
	quit(1 if _bad > 0 else 0)


func _walk(dir: String, said: Dictionary) -> void:
	if FileAccess.file_exists(dir + "sheet.json"): said[dir] = JSON.parse_string(FileAccess.get_file_as_string(dir + "sheet.json"))
	for sub: String in DirAccess.get_directories_at(dir): _walk(dir + sub + "/", said)


func _same(a: Dictionary, b: Dictionary) -> bool:
	if JSON.stringify(a.get("meta", {})) != JSON.stringify(b.get("meta", {})): return false
	if not a["frames"] is Array: return JSON.stringify(a["frames"]) == JSON.stringify(b["frames"])
	var fa: Array = a["frames"] as Array
	var fb: Array = b["frames"] as Array
	if fa.size() != fb.size(): return false
	for i: int in fa.size():
		var x: Dictionary = fa[i] as Dictionary
		var y: Dictionary = fb[i] as Dictionary
		if float(x.get("duration", -1)) != float(y.get("duration", -1)): return false
		for k: String in ["frame", "spriteSourceSize", "sourceSize"]:
			for c: String in (x.get(k, {}) as Dictionary):
				if float((x[k] as Dictionary)[c]) != float((y[k] as Dictionary)[c]): return false
	return true
