class_name RigFile
extends RefCounted
## rig.json files as data, read once and shared by every actor of that unit (nobody changes them). See RigPack for the form their keyframes have in memory.

const KEEP: int = 4   # the hero, this enemy, the next one, and a second state
static var room: int = KEEP   # as many as a run needs (FxWarm.run); Home is content with KEEP
static var _read: Dictionary = {}   # json path -> the rig, the last one used at the end


## The rig file as data: the last few stay in memory.
static func read(json_path: String) -> Dictionary:
	var d: Dictionary = _read.get(json_path, {}) as Dictionary
	if d.is_empty():
		if FileAccess.file_exists(json_path): d = RigPack.from_bytes(FileAccess.get_file_as_bytes(json_path))
		if d.is_empty(): return {}
	_read.erase(json_path)   # the last one used goes to the end, the oldest leaves
	_read[json_path] = d
	if _read.size() > room: _read.erase(_read.keys()[0])
	return d


## Reads a rig on a worker thread; keep() then gives it to read() (AssetLoad, behind the splash and the Loading screen).
static func fetch(json_path: String, got: Array) -> void: got[1] = RigPack.from_bytes(FileAccess.get_file_as_bytes(json_path))


## Home needs only the hero's: the last run's go.
static func trim() -> void:
	room = KEEP
	while _read.size() > 1: _read.erase(_read.keys()[0])


static func has(json_path: String) -> bool: return _read.has(json_path)


static func keep(json_path: String, rig: Dictionary) -> void:
	if not rig.is_empty() and not _read.has(json_path): _read[json_path] = rig
	if _read.size() > room: _read.erase(_read.keys()[0])
