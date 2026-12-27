class_name SkillText
extends RefCounted
## A skill's text with the parts that matter in bold and in colour (data/skill_terms.json): damage, heals, AP, Break, the statuses and
## the stances, each in its own colour, with the number that belongs to them; any other number in pale gold.

const DATA: String = "res://data/skill_terms.json"
const NUM: String = "[+x]?\\d++(?:[.,]\\d++)?+%?+"

static var _re: RegEx = null
static var _lang: String = ""   # whose words `_re` knows
static var _color: Dictionary = {}            # word -> colour
static var _number: String = "ffffff"


## `icons`: the energy icon after every "AP" (not in a row that already wears it).
static func bbcode(txt: String, icons: bool = true) -> String:
	if _re == null or _lang != Loc.lang(): _load()
	var out: String = ""
	var at: int = 0
	for m: RegExMatch in _re.search_all(txt):
		out += txt.substr(at, m.get_start() - at).replace("[", "[lb]")
		out += "[b][color=#%s]%s[/color][/b]" % [_color.get(m.get_string("word"), _number), m.get_string()]
		if icons and m.get_string("word") == "AP": out += EnergyIcon.inline()
		at = m.get_end()
	return out + txt.substr(at).replace("[", "[lb]")


static func label(txt: String, fs: int, icons: bool = true) -> RichTextLabel:
	var l := RichTextLabel.new()
	l.bbcode_enabled = true
	l.fit_content = true
	l.scroll_active = false
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_font_override("normal_font", UiTokens.body_font())
	l.add_theme_font_override("bold_font", UiTokens.bold_font())
	l.add_theme_font_size_override("normal_font_size", fs)
	l.add_theme_font_size_override("bold_font_size", fs + 1)
	l.add_theme_color_override("default_color", Color("b9b0b4"))
	l.add_theme_constant_override("line_separation", 2)
	l.text = bbcode(txt, icons)
	return l


static func _load() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATA)) as Dictionary
	_number = str(d["number"])
	_lang = Loc.lang()
	_color = {}
	var words: Array = []
	for g: Dictionary in d["groups"]:
		for w: String in (g["words"] as Array) + ((g.get(_lang, []) as Array)):
			_color[w] = str(g["color"])
			words.append(w)
	words.sort_custom(func(a: String, b: String) -> bool: return a.length() > b.length())   # "Armor Break" before "Break"
	var free: String = "(?<![\\p{L}\\d])"        # not inside a word (\\b does not know the accented letters)
	var own: String = "(?: (?:tính )?%s(?! (?:AP|Break|damage|turn|lượt|stack|tầng|hit|đòn|Schaden|Runde|Stapel|Treffer)))?" % NUM   # "Shield 15%", not "Weak +20 Break"
	if Loc.is_cjk():   # no spaces round a word: "シールド15%", "출혈을"
		_re = RegEx.create_from_string("(?<word>%s)(?: ?%s)?|%s%s" % ["|".join(PackedStringArray(words)), NUM, "(?<![\\d.,])", NUM])
		return
	_re = RegEx.create_from_string("(?:%s(?<!nhát )%s (?:more |less |max )?)?%s(?<word>%s)(?!\\p{L})%s|%s%s" % [free, NUM, free, "|".join(PackedStringArray(words)), own, free, NUM])
