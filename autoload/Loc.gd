class_name Loc
extends RefCounted
## Language support (redesign phase 4, docs/ai_specs/13_language.md). English is the source language: the English text IS the translation key.
## `data/i18n/<lang>_*.json` (vi, ja, ko, de) are flat tables {"English text": "translation"}; `keep.json` lists texts that Vietnamese leaves in English (proper nouns, rank letters).
## The table of the language in use goes into Godot's TranslationServer, so every Label / Button / RichTextLabel that shows a plain English literal (or a data text such as a skill name) is
## translated by the engine, with no code change. A text the CODE builds (a `%` format, a concatenation, `.to_upper()`) is translated with `Loc.t()` BEFORE the arguments go in:
##     label.text = Loc.t("%d KEYS   SAVE %d%%") % [count, pct]        # not: ("%d KEYS..." % [...]) and then translated
## `Loc.n(one, many, count)` picks the English form by `count`; a language without a plural gives both forms the same text.
## The choice lives in the save (`settings.language`, "en" default); `Loc.set_language` applies it, the Settings choice saves it and reloads Home.

const LANGS: Array[String] = ["en", "vi", "ja", "ko", "de"]
const DIR: String = "res://data/i18n/"
const NAMES: Dictionary = {"en": "English", "vi": "Tiếng Việt", "ja": "日本語", "ko": "한국어", "de": "Deutsch"}

static var _lang: String = "en"
static var _table: Dictionary = {}   # of the language in use only
static var _extra: Dictionary = {}   # entries of a test
static var _keep: Dictionary = {}
static var _loaded: String = ""   # whose table `_table` is
static var _tr: Translation = null
## Texts asked for that have no entry (a debug aid: tests/test_loc.gd and the capture scripts read it).
static var missing: Dictionary = {}


static func lang() -> String:
	return _lang


static func is_vi() -> bool:
	return _lang == "vi"


static func is_en() -> bool:
	return _lang == "en"


## 12.000 and 0,8 (Vietnamese, German) instead of 12,000 and 0.8.
static func comma_decimal() -> bool:
	return _lang in ["vi", "de"]


## Text without a space between its words, or with endings on them: a word is matched anywhere in it.
static func is_cjk() -> bool:
	return _lang in ["ja", "ko"]


## The phone's own language when the game speaks it, else English: what a new player's list is set to.
static func of_system() -> String:
	return sanitize(OS.get_locale_language())


## The saved code, or "en" for anything unknown.
static func sanitize(code: Variant) -> String:
	var c: String = str(code)
	return c if LANGS.has(c) else "en"


## Tools and tests: BLADE_LANG=<vi|ja|ko|de> in the environment switches a headless or capture run to that language.
static func apply_env() -> void:
	var e: String = OS.get_environment("BLADE_LANG")
	if not e.is_empty():
		set_language(e)


## The player's language in a save (settings.language).
static func saved(save_data: Dictionary) -> String:
	var st: Variant = save_data.get("settings", {})
	return sanitize((st as Dictionary).get("language", "en")) if st is Dictionary else "en"


## The Settings choice: store it in the save, write the save, apply it now (the caller reloads Home so every screen is built again).
static func choose(save_manager: Node, code: String) -> void:
	var data: Dictionary = save_manager.get("data") as Dictionary
	var st: Dictionary = data.get("settings", {}) as Dictionary if data.get("settings", {}) is Dictionary else {}
	st["language"] = sanitize(code)
	data["settings"] = st
	save_manager.call("save_game")
	set_language(code)


## Applies a language now: loads its table, installs it in the TranslationServer and sets its locale.
static func set_language(code: String) -> void:
	_lang = sanitize(code)
	_ensure_loaded()
	TranslationServer.set_locale(_lang)


## `text` in the current language (the English text itself in English, or when no entry exists).
static func t(text: String) -> String:
	if _lang == "en" or text.is_empty():
		return text
	_ensure_loaded()
	var v: Variant = _table.get(text)
	if v == null:
		if not _keep.has(text) and not text.is_valid_float():
			missing[text] = true
		return text
	return str(v)


## `t` with a context (the same English word with two meanings): the table key is "context|text"; falls back to `t(text)`.
static func tc(context: String, text: String) -> String:
	if _lang != "en":
		_ensure_loaded()
		var v: Variant = _table.get(context + "|" + text)
		if v != null:
			return str(v)
	return t(text)


## A count with its form: English "1 MAP" / "3 MAPS", a text each, or one for both. Returns the translated format with `count` filled in.
static func n(one: String, many: String, count: int) -> String:
	return t(one if count == 1 else many) % count


## Translated, then upper-cased (capitals keep their diacritics; the German ß becomes SS).
static func up(text: String) -> String:
	return t(text).replace("ß", "ss").to_upper()


## A caption in capitals as a noun inside a sentence: "waffe" is a fault in German, whose nouns keep a capital.
static func noun(text: String) -> String:
	var s: String = t(text).to_lower()
	return s.left(1).to_upper() + s.substr(1) if _lang == "de" else s


## A data text with {name} placeholders: translated first, then filled from `values` ({"atk": "12%"}).
static func fill(text: String, values: Dictionary) -> String:
	var s: String = t(text)
	for k: Variant in values:
		s = s.replace("{%s}" % str(k), str(values[k]))
	return s


## Test and tool hook: add entries without files.
static func add_entries(entries: Dictionary) -> void:
	for k: Variant in entries:
		_extra[str(k)] = str(entries[k])
	_loaded = ""
	_ensure_loaded()


static func reset_for_tests() -> void:
	_table = {}; _extra = {}; _keep = {}; _loaded = ""; missing = {}; _lang = "en"
	if _tr != null:
		TranslationServer.remove_translation(_tr)
		_tr = null
	TranslationServer.set_locale("en")


static func table_size() -> int:
	_ensure_loaded()
	return _table.size()


static func _ensure_loaded() -> void:
	if _loaded == _lang:
		return
	_loaded = _lang
	_table = {}
	if _tr != null:
		TranslationServer.remove_translation(_tr)
		_tr = null
	if _lang == "en":
		return
	var files: PackedStringArray = DirAccess.get_files_at(DIR)
	files.sort()
	for f: String in files:
		if not f.ends_with(".json") or not (f == "keep.json" or f.begins_with(_lang + "_")):
			continue
		var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(DIR + f))
		if not data is Dictionary:
			push_warning("Loc: %s is not a dictionary" % f)
			continue
		if f == "keep.json":
			for k: Variant in (data as Dictionary).get("keep", []) as Array:
				_keep[str(k)] = true
		else:
			for k: Variant in data as Dictionary:
				if not str(k).begins_with("_"):
					_table[str(k)] = str((data as Dictionary)[k])
	_table.merge(_extra, true)
	_tr = Translation.new()
	_tr.locale = _lang
	for k: Variant in _table:
		_tr.add_message(StringName(str(k)), StringName(str(_table[k])))
	TranslationServer.add_translation(_tr)
