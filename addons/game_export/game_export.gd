@tool
extends EditorExportPlugin
## What the exported game holds that differs from the project (all presets):
##   every assets/sprites/units/*/rig/rig.json is stored packed, under the same name (RigPack.from_bytes tells the two forms apart), so the phone parses no megabytes of text;
##   the sheet.json of every effect goes into one packed file (SheetBook);
##   LEFT_OUT stays out: pictures nothing names any more. They are gone from the project too (Task 20.209, git has them); the list keeps out what an old script draws again. A path is the start of a file's name. (Scripts cannot be left out here, the engine's own plugin has already taken them:
##   the tools and test suites are in the presets' exclude_filter; the autoplay bot stays, it is an autoload.)

const Pack: GDScript = preload("res://scenes/battle/RigPack.gd")   # by its path: on a first import the class names are not known yet
const Book: GDScript = preload("res://scenes/battle/SheetBook.gd")
const UNITS: String = "res://assets/sprites/units/"
const FX: String = "res://assets/sprites/vfx/"
const LEFT_OUT: Array[String] = [
	UNITS + "hero_hellfire_samurai/hero_hellfire_samurai", UNITS + "hero_hellfire_samurai/skill_", UNITS + "hero_hellfire_samurai/engine-export.json",   # his first drawn sheets: the rig took their place
	UNITS + "hero_hellfire_samurai/idle.", UNITS + "hero_hellfire_samurai/hurt.", UNITS + "hero_hellfire_samurai/strike.", UNITS + "hero_hellfire_samurai/telegraph.",
	UNITS + "hero_hellfire_samurai/parry_dodge.", UNITS + "hero_hellfire_samurai/defeated.",
	FX + "karma/realm_pillar/", FX + "karma/realm_quake/", FX + "karma/pyre_pillar/", FX + "karma/body_aura/", FX + "karma/mark_flare/", FX + "karma/sever_cleave/",   # effects redrawn since
	FX + "karma/absorb_charge/", FX + "karma/riposte_upper/", FX + "karma/wave_cross/", FX + "karma/wave_crescent/", FX + "karma/body64_flare_", FX + "karma/body64_burn_",
	FX + "enemy_veyrath/pit_", FX + "hero_althea/aegis/", FX + "hero_althea/eclipse/", FX + "hero_althea/mirror/", FX + "hero_althea/moonmark/", FX + "hero_althea/pillar/", FX + "hero_althea/rift/",
	FX + "hero_valeria/iron_cut/", FX + "hero_valeria/rain_fall/", FX + "hero_valeria/riposte_cut/", FX + "hero_valeria/scarlet_wave/", FX + "hero_valeria/wave_charge/",
	FX + "hero_samurai/blink_", FX + "hero_valeria/awake_pillar/", FX + "hero_valeria/awake_veins/", FX + "hero_valeria/rush_shades/", FX + "hero_valeria/steel_hit/",
]


func _get_name() -> String:
	return "GameExport"


func _export_begin(_features: PackedStringArray, _is_debug: bool, _path: String, _flags: int) -> void:
	var book: Dictionary = {}
	_collect(FX, book)
	add_file(Book.FILE, Book.to_bytes(book) as PackedByteArray, false)


func _collect(dir: String, book: Dictionary) -> void:
	for start: String in LEFT_OUT:
		if (dir + "sheet").begins_with(start): return
	if FileAccess.file_exists(dir + "sheet.json"):
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(dir + "sheet.json"))
		if d is Dictionary: book[dir] = var_to_bytes(Book.pack(d as Dictionary))
		else: push_error("GameExport: cannot read %ssheet.json" % dir)
	for sub: String in DirAccess.get_directories_at(dir): _collect(dir + sub + "/", book)


func _export_file(path: String, _type: String, _features: PackedStringArray) -> void:
	for start: String in LEFT_OUT:
		if path.begins_with(start):
			skip()
			return
	if path.begins_with(FX) and path.ends_with("/sheet.json"):
		skip()
		return
	if not path.ends_with("/rig/rig.json"): return
	var rig: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not rig is Dictionary:
		push_error("GameExport: cannot read " + path)
		return
	skip()
	add_file(path, Pack.to_bytes(rig as Dictionary) as PackedByteArray, false)
