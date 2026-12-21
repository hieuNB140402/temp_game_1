class_name LocAudit
extends RefCounted
## Finds text that is still English on a screen built in Vietnamese: walks a node tree, reads every Label / Button / RichTextLabel / LinkButton text and reports the ones that look untranslated.
## A text passes when it has no letters (numbers, symbols), when it is in the table of `data/i18n/vi_*.json` or in `keep.json` ("keep" texts and "words": game terms that stay English: AP, HP, Break...),
## or when it carries a Vietnamese letter (it was built from a translated format). Everything else is a suspect: a plain English phrase on a Vietnamese screen.
## Use: `for s: String in LocAudit.scan(screen_root): print("LOCMISS ", name, " ", s)`; the capture scripts call it when BLADE_LANG=vi.

static var _allow: Dictionary = {}
static var _loaded: bool = false


static func scan(root: Node) -> Array[String]:
	_ensure()
	var out: Array[String] = []
	var seen: Dictionary = {}
	_walk(root, out, seen)
	return out


static func _walk(n: Node, out: Array[String], seen: Dictionary) -> void:
	var text: String = ""
	if n is Label:
		text = n.atr((n as Label).text)   # what the engine draws: a plain English key is translated here
	elif n is Button:
		text = n.atr((n as Button).text)
	elif n is RichTextLabel:
		text = _strip_bbcode(n.atr((n as RichTextLabel).text)) if (n as RichTextLabel).bbcode_enabled else n.atr((n as RichTextLabel).get_parsed_text())
	elif n is LinkButton:
		text = n.atr((n as LinkButton).text)
	if not text.is_empty():
		for line: String in text.split("\n"):
			var bad: String = suspect(line)
			if not bad.is_empty() and not seen.has(bad):
				seen[bad] = true
				out.append(bad)
	for c: Node in n.get_children():
		_walk(c, out, seen)


## "" when the line is fine, else the line itself.
static func suspect(line: String) -> String:
	var t: String = line.strip_edges()
	if t.is_empty():
		return ""
	var words: PackedStringArray = _words(t)
	if words.is_empty():
		return ""
	if _allow.has(t.to_lower()):
		return ""
	for i: int in t.length():
		var c: int = t.unicode_at(i)
		if (c >= 0xC0 and c <= 0x24F) or (c >= 0x1E00 and c <= 0x1EFF):   # a Latin letter with a mark: Vietnamese
			return ""
	for w: String in words:
		if not _allow.has(w.to_lower()):
			return t
	return ""


static func _strip_bbcode(t: String) -> String:
	var re: RegEx = RegEx.new()
	re.compile("\\[[^\\]]*\\]")
	return re.sub(t, "", true)


static func _words(t: String) -> PackedStringArray:
	var out: PackedStringArray = []
	var cur: String = ""
	for i: int in t.length():
		var ch: String = t[i]
		var code: int = ch.unicode_at(0)
		var letter: bool = (code >= 65 and code <= 90) or (code >= 97 and code <= 122)
		if letter:
			cur += ch
		elif not cur.is_empty():
			out.append(cur)
			cur = ""
	if not cur.is_empty():
		out.append(cur)
	return out


static func _ensure() -> void:
	if _loaded:
		return
	_loaded = true
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/i18n/keep.json"))
	if d is Dictionary:
		for k: Variant in (d as Dictionary).get("keep", []) as Array:
			_allow[str(k).to_lower()] = true
			for part: String in str(k).split(" "):
				_allow[part.to_lower()] = true   # a name made of known words
		for k: Variant in (d as Dictionary).get("words", []) as Array:
			_allow[str(k).to_lower()] = true
	for f: String in DirAccess.get_files_at("res://data/i18n/"):
		if f.begins_with("vi_") and f.ends_with(".json"):
			var t: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/i18n/" + f))
			if t is Dictionary:
				for k: Variant in t as Dictionary:
					if not str(k).begins_with("_"):
						_allow[str(t[k]).to_lower()] = true   # the Vietnamese outputs themselves pass
