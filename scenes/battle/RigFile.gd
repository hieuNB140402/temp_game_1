class_name RigFile
extends RefCounted
## rig.json files as data, read once and shared by every actor of that unit (nobody changes them).

const KEEP: int = 6
static var _read: Dictionary = {}   # json path -> the parsed rig, the last one used at the end


## The rig file as data: parsing a megabyte of keyframes costs a visible hitch, so the last few stay in memory.
static func read(json_path: String) -> Dictionary:
	var d: Dictionary = _read.get(json_path, {}) as Dictionary
	if d.is_empty():
		var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string(json_path)) if FileAccess.file_exists(json_path) else null
		if typeof(raw) != TYPE_DICTIONARY:
			return {}
		d = raw as Dictionary
	_read.erase(json_path)   # the last one used goes to the end, the oldest leaves
	_read[json_path] = d
	if _read.size() > KEEP: _read.erase(_read.keys()[0])
	return d


## Reads a rig on a worker thread; keep() then gives it to read() (AssetLoad, behind the splash and the Loading screen).
static func fetch(json_path: String, got: Array) -> void:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string(json_path))
	if raw is Dictionary: got[1] = raw


static func has(json_path: String) -> bool: return _read.has(json_path)


static func keep(json_path: String, rig: Dictionary) -> void:
	if not rig.is_empty() and not _read.has(json_path): _read[json_path] = rig
	if _read.size() > KEEP: _read.erase(_read.keys()[0])
