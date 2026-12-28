class_name MechCfg
extends RefCounted
## data/mechanics.json, read once. A file of its own so that ExpeditionManager and the modes can read it without the code of the battle (see FightState).

const PATH: String = "res://data/mechanics.json"

static var _cfg: Dictionary = {}


static func cfg() -> Dictionary:
	if _cfg.is_empty():
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH)) if FileAccess.file_exists(PATH) else null
		_cfg = parsed as Dictionary if parsed is Dictionary else {"_": true}
	return _cfg
