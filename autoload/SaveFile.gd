class_name SaveFile
extends RefCounted
## The save on the disk, written so that the game may be killed at any moment (the owner lost nothing, a playtest of 2026-12-26 did): the new save goes
## whole into <path>.tmp, the one it replaces becomes <path>.bak, then the new one takes its name. Reading takes the first of the three that is whole.
## A save that cannot be read is never written over without a copy: it is kept as <path>.bad.

const TMP: String = ".tmp"
const BAK: String = ".bak"
const BAD: String = ".bad"


## {"payload": Dictionary, "from": the suffix it came from} or {"error": why} when no whole save is there.
static func read(path: String, key: String) -> Dictionary:
	var main: Dictionary = _open(path, key)
	if main.has("payload"): return main
	if not FileAccess.file_exists(path):   # killed between the two renames: the new save is whole, only its name is missing
		return _open(path + TMP, key).merged({"from": TMP}, true)
	for side: String in [TMP, BAK]:
		var other: Dictionary = _open(path + side, key)
		if other.has("payload"): return other.merged({"from": side, "error": main["error"]}, true)
	return main


static func _open(path: String, key: String) -> Dictionary:
	if not FileAccess.file_exists(path): return {"error": "no save"}
	var file: FileAccess = FileAccess.open_encrypted_with_pass(path, FileAccess.READ, key)
	if file == null: return {"error": "cannot open the encrypted save (%s)" % error_string(FileAccess.get_open_error())}
	var raw: String = file.get_as_text()
	file.close()
	var outer := JSON.new()
	if outer.parse(raw) != OK or typeof(outer.data) != TYPE_DICTIONARY: return {"error": "corrupted envelope JSON"}
	var text: String = str((outer.data as Dictionary).get("payload_json", ""))
	if text.is_empty() or text.sha256_text() != str((outer.data as Dictionary).get("sha256", "")): return {"error": "SHA-256 checksum mismatch"}
	var inner := JSON.new()
	if inner.parse(text) != OK or typeof(inner.data) != TYPE_DICTIONARY: return {"error": "inner payload invalid"}
	return {"payload": whole(inner.data), "from": ""}


## `keep_old`: the save that is replaced was whole, so it becomes the .bak.
static func write(path: String, key: String, data: Dictionary, keep_old: bool = true) -> bool:
	var text: String = JSON.stringify(data, "", true)
	var file: FileAccess = FileAccess.open_encrypted_with_pass(path + TMP, FileAccess.WRITE, key)
	if file == null:
		push_error("SaveManager: unable to write encrypted save (%s)" % error_string(FileAccess.get_open_error()))
		return false
	file.store_string(JSON.stringify({"payload_json": text, "sha256": text.sha256_text()}))
	var err: Error = file.get_error()
	file.close()
	if err != OK:   # a full disk: the old save stays
		push_error("SaveManager: the save was not written whole (%s)" % error_string(err))
		return false
	if keep_old and FileAccess.file_exists(path): DirAccess.rename_absolute(path, path + BAK)
	err = DirAccess.rename_absolute(path + TMP, path)
	if err != OK: push_error("SaveManager: the new save did not take its place (%s)" % error_string(err))
	return err == OK


## A copy of a save that cannot be read, before a fresh one takes its place.
static func set_aside(path: String) -> void:
	if FileAccess.file_exists(path): DirAccess.copy_absolute(path, path + BAD)


## JSON gives every number back as a float, and [5.0].has(5) is false: a claimed reward could be claimed again after a restart. A list of whole
## numbers is a list of ints again.
static func whole(v: Variant) -> Variant:
	if v is Dictionary:
		for k: Variant in (v as Dictionary).keys(): v[k] = whole(v[k])
	elif v is Array:
		var a: Array = v as Array
		if not a.is_empty() and a.all(func(x: Variant) -> bool: return x is float and is_equal_approx(x, roundf(x)) and absf(x) < 9.0e15): return a.map(func(x: Variant) -> int: return int(x))
		for i: int in a.size(): a[i] = whole(a[i])
	return v
