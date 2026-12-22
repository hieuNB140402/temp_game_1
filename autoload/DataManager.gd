extends Node
## Static JSON config loader and read-only lookup index for Blade Pulse.

const DATA_DIR: String = "res://data/"

var _heroes: Dictionary = {}
var _skills: Dictionary = {}
var _skill_tree_raw: Dictionary = {}
var _enemies: Dictionary = {}
var _equipment: Dictionary = {}
var _lootboxes: Dictionary = {}
var _stages: Dictionary = {}
var _blessings: Dictionary = {}
var _expedition_raw: Dictionary = {}
var _audio_raw: Dictionary = {}
var _relics_raw: Dictionary = {}
var _relics: Dictionary = {}
var _relic_order: Array[String] = []
var _modes_raw: Dictionary = {}
var _economy_raw: Dictionary = {}
var _skill_id_by_name: Dictionary = {}

var _hero_order: Array[String] = []
var _equipment_order: Array[String] = []
var _lootbox_order: Array[String] = []
var _blessing_order: Array[String] = []
var _stage_list: Array[Dictionary] = []
var _is_loaded: bool = false


func _ready() -> void:
	_ensure_loaded()


func _ensure_loaded() -> void:
	if not _is_loaded:
		reload_all()


func reload_all() -> void:
	_load_indexed("heroes.json", "heroes", _heroes, _hero_order)
	_load_indexed("skills.json", "skills", _skills)
	_load_indexed("enemies.json", "enemies", _enemies)
	_load_indexed("equipment.json", "equipmentTemplates", _equipment, _equipment_order)
	_load_indexed("lootboxes.json", "lootboxes", _lootboxes, _lootbox_order)
	_load_indexed("expedition.json", "blessings", _blessings, _blessing_order)
	_expedition_raw = _read_json_dict(DATA_DIR + "expedition.json")
	_skill_tree_raw = _read_json_dict(DATA_DIR + "skill_tree.json")
	_audio_raw = _read_json_dict(DATA_DIR + "audio.json")
	_relics_raw = _read_json_dict(DATA_DIR + "relics.json")
	_load_indexed("relics.json", "relics", _relics, _relic_order)
	_modes_raw = _read_json_dict(DATA_DIR + "modes.json")
	_economy_raw = _read_json_dict(DATA_DIR + "economy.json")
	_skill_id_by_name.clear()
	for sid: String in _skills:
		_skill_id_by_name[str((_skills[sid] as Dictionary).get("name", ""))] = sid
	_load_stages("stages.json")
	_is_loaded = true


func get_hero(id: String) -> Dictionary:
	_ensure_loaded()
	return _heroes.get(id, {})


func get_skill(id: String) -> Dictionary:
	_ensure_loaded()
	return _skills.get(id, {})


func get_enemy(id: String) -> Dictionary:
	_ensure_loaded()
	return _enemies.get(id, {})


## A stand-in enemy made at run time (Treasure Hunt's trap gauntlet), not in enemies.json.
func put_enemy(id: String, def: Dictionary) -> void:
	_ensure_loaded()
	_enemies[id] = def


func get_equipment(id: String) -> Dictionary:
	_ensure_loaded()
	return _equipment.get(id, {})


func get_lootbox(id: String) -> Dictionary:
	_ensure_loaded()
	return _lootboxes.get(id, {})


func get_stage(ch: int, st: int) -> Dictionary:
	_ensure_loaded()
	var key: String = _stage_key(ch, st)
	return _stages.get(key, {})


func get_all_heroes() -> Array[Dictionary]:
	_ensure_loaded()
	var result: Array[Dictionary] = []
	for id: String in _hero_order:
		result.append(_heroes[id])
	return result


func get_all_equipment() -> Array[Dictionary]:
	_ensure_loaded()
	var result: Array[Dictionary] = []
	for id: String in _equipment_order:
		result.append(_equipment[id])
	return result


func get_all_lootboxes() -> Array[Dictionary]:
	_ensure_loaded()
	var result: Array[Dictionary] = []
	for id: String in _lootbox_order:
		result.append(_lootboxes[id])
	return result


func get_chapter_stages(ch: int) -> Array[Dictionary]:
	_ensure_loaded()
	var result: Array[Dictionary] = []
	for st_dict: Dictionary in _stage_list:
		if int(st_dict.get("chapter", 0)) == ch:
			result.append(st_dict)
	return result


func get_all_stages() -> Array[Dictionary]:
	_ensure_loaded()
	return _stage_list


func get_blessing(id: String) -> Dictionary:
	_ensure_loaded()
	return _blessings.get(id, {})


func get_all_blessings() -> Array[Dictionary]:
	_ensure_loaded()
	var res: Array[Dictionary] = []
	for id: String in _blessing_order:
		res.append(_blessings[id])
	return res


## The per-hero / per-skill sound map (data/audio.json); see SfxBank.
func get_audio_map() -> Dictionary:
	_ensure_loaded()
	return _audio_raw


## Battle signals carry a skill's display name; sounds are keyed by id. Names are unique in skills.json.
func get_skill_id_by_name(skill_name: String) -> String:
	_ensure_loaded()
	return str(_skill_id_by_name.get(skill_name, ""))


func get_skill_tree_hero_ids() -> Array:
	_ensure_loaded()
	return (_skill_tree_raw.get("trees", {}) as Dictionary).keys()


func get_skill_levels() -> Dictionary: return _skill_tree_raw.get("levels", {}) as Dictionary   # see SkillLevels
func get_skill_tree(hero_id: String) -> Dictionary:
	_ensure_loaded()
	return _skill_tree_raw.get("trees", {}).get(hero_id, {})


func get_ember_drops() -> Dictionary:
	_ensure_loaded()
	return _skill_tree_raw.get("emberDrops", {})


func get_expedition_events() -> Array:
	_ensure_loaded()
	return _expedition_raw.get("events", [])


func get_expedition_contracts() -> Array:
	_ensure_loaded()
	return _expedition_raw.get("contracts", [])


## The numbers of the Ashen Crossroads and the pre-boss sanctuary (expedition.json `crossroads`): heals, AP, the altar's cost, the merchant's price.
func get_expedition_crossroads() -> Dictionary:
	_ensure_loaded()
	return _expedition_raw.get("crossroads", {})


## Heroes taken out of the game (heroes.json `retiredHeroes`): `id`, optional `refund` {currency: amount}.
func get_retired_heroes() -> Array:
	_ensure_loaded()
	return (_read_json_dict(DATA_DIR + "heroes.json").get("retiredHeroes", []) as Array)


## Heroes shown as locked placeholders in the hero lists (heroes.json `comingSoon`: id, rank, name); they are not playable.
func get_coming_soon_heroes() -> Array:
	_ensure_loaded()
	return (_read_json_dict(DATA_DIR + "heroes.json").get("comingSoon", []) as Array)


## Relics (data/relics.json): the whole file (slots, costs, drops) and one Relic by id, or all of them in file order.
func get_relic_config() -> Dictionary:
	_ensure_loaded()
	return _relics_raw


func get_relic(id: String) -> Dictionary:
	_ensure_loaded()
	return _relics.get(id, {})


func get_all_relics() -> Array[Dictionary]:
	_ensure_loaded()
	var res: Array[Dictionary] = []
	for id: String in _relic_order:
		res.append(_relics[id])
	return res


## Game modes (data/modes.json): unlocks, the Curse library, and each mode's own block (abyss...).
func get_modes_config() -> Dictionary:
	_ensure_loaded()
	return _modes_raw


## The economy numbers (data/economy.json): start wallet, AFK, Daily Login, ad offers, upgrade cost, stage-run constants; read them through `Economy`.
func get_economy() -> Dictionary: _ensure_loaded(); return _economy_raw


## A stage mutator's run effect (bonuses and triggers, see RunEffects), or {} for NONE or an unknown id.
func get_mutator(id: String) -> Dictionary:
	_ensure_loaded()
	for m: Variant in _expedition_raw.get("mutators", []):
		if typeof(m) == TYPE_DICTIONARY and str((m as Dictionary).get("id", "")) == id:
			return m as Dictionary
	return {}


func _load_indexed(
	file_name: String,
	root_key: String,
	target: Dictionary,
	order_out: Array[String] = []
) -> void:
	target.clear()
	order_out.clear()
	var parsed: Dictionary = _read_json_dict(DATA_DIR + file_name)
	var items: Array = parsed.get(root_key, [])
	for raw_item: Variant in items:
		if typeof(raw_item) != TYPE_DICTIONARY:
			continue
		var item: Dictionary = raw_item
		var id: String = str(item.get("id", ""))
		if id.is_empty():
			push_warning("DataManager: item without 'id' in %s" % file_name)
			continue
		target[id] = item
		order_out.append(id)


func _load_stages(file_name: String) -> void:
	_stages.clear()
	_stage_list.clear()
	var parsed: Dictionary = _read_json_dict(DATA_DIR + file_name)
	var items: Array = parsed.get("stages", [])
	for raw_item: Variant in items:
		if typeof(raw_item) != TYPE_DICTIONARY:
			continue
		var item: Dictionary = raw_item
		var ch: int = int(item.get("chapter", 0))
		var st: int = int(item.get("stage", 0))
		if ch <= 0 or st <= 0:
			push_warning("DataManager: invalid chapter/stage in %s" % file_name)
			continue
		_stages[_stage_key(ch, st)] = item
		_stage_list.append(item)


func _stage_key(ch: int, st: int) -> String:
	return "%d:%d" % [ch, st]


func _read_json_dict(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		push_error("DataManager: missing JSON file %s" % path)
		return {}
	var text: String = FileAccess.get_file_as_string(path)
	var json: JSON = JSON.new()
	var err: Error = json.parse(text)
	if err != OK:
		push_error("DataManager: JSON parse error in %s line %d: %s" % [path, json.get_error_line(), json.get_error_message()])
		return {}
	if typeof(json.data) != TYPE_DICTIONARY:
		push_error("DataManager: root of %s must be a JSON object" % path)
		return {}
	return json.data
