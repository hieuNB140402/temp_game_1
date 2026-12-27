extends SceneTree
## Loc (docs/ai_specs/13_language.md): the mechanism, then (later) the coverage of the real tables.
var ok: int = 0
var bad: int = 0

func chk(name: String, cond: bool) -> void:
	if cond:
		ok += 1
	else:
		bad += 1
		print("FAIL ", name)

func _initialize() -> void:
	test_mechanism()
	test_real()
	UiTokens.title_font(); UiTokens.number_font()   # hangs their fallbacks on
	test_languages()
	print("LOCTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)

func test_mechanism() -> void:
	Loc.reset_for_tests()
	Loc.set_language("vi")
	chk("the real tables load", Loc.table_size() > 1700)
	Loc.set_language("en")
	chk("English by default and unknown codes fall back", Loc.lang() == "en" and Loc.sanitize("fr") == "en" and Loc.sanitize("vi") == "vi")
	Loc.add_entries({"CLOSE": "ĐÓNG", "%d KEYS": "%d CHÌA", "%d KEY": "%d CHÌA", "1 { a }": "x", "Karma {kf}": "Nghiệp {kf}", "ctx|Counter": "Phản đòn (kỹ năng)", "Counter": "Phản đòn"})
	chk("English leaves a text alone even with a table", Loc.t("CLOSE") == "CLOSE")
	Loc.set_language("vi")
	chk("vi translates", Loc.t("CLOSE") == "ĐÓNG" and Loc.is_vi())
	chk("a format is translated before the arguments", Loc.t("%d KEYS") % 3 == "3 CHÌA")
	chk("plural: one form and many forms share a Vietnamese text", Loc.n("%d KEY", "%d KEYS", 1) == "1 CHÌA" and Loc.n("%d KEY", "%d KEYS", 5) == "5 CHÌA")
	chk("a missing text comes back as it is and is recorded", Loc.t("NOT IN THE TABLE") == "NOT IN THE TABLE" and Loc.missing.has("NOT IN THE TABLE"))
	chk("a number is never recorded", Loc.t("12.5") == "12.5" and not Loc.missing.has("12.5"))
	chk("context entry wins, else the plain one", Loc.tc("ctx", "Counter") == "Phản đòn (kỹ năng)" and Loc.tc("none", "Counter") == "Phản đòn")
	chk("fill puts the values in after translating", Loc.fill("Karma {kf}", {"kf": 3}) == "Nghiệp 3")
	chk("up keeps the diacritics", Loc.up("CLOSE") == "ĐÓNG" and Loc.t("CLOSE").to_upper() == "ĐÓNG")
	chk("the engine translates a plain Label text", _label_text("CLOSE") == "ĐÓNG")
	Loc.set_language("en")
	chk("back to English", Loc.t("CLOSE") == "CLOSE" and _label_text("CLOSE") == "CLOSE")
	Loc.reset_for_tests()

func _label_text(s: String) -> String:
	var l := Label.new()
	root.add_child(l)
	l.text = s
	var t: String = l.get_translated_text() if l.has_method("get_translated_text") else str(l.tr(s))
	l.queue_free()
	return t


## Every language of the list: its whole table, its numbers, and a letter in the game's own fonts for every character of its texts.
func test_languages() -> void:
	var sizes: Dictionary = {}
	for lang: String in Loc.LANGS:
		if lang == "en": continue
		Loc.set_language(lang)
		sizes[lang] = Loc.table_size()
		chk("%s: a text is translated by the engine too" % lang, _label_text("CLOSE") == Loc.t("CLOSE") and Loc.t("CLOSE") != "CLOSE")
		chk("%s: numbers" % lang, UiKit.fmt_int(12000) == ("12.000" if lang in ["vi", "de"] else "12,000"))
		var chars: Dictionary = {}
		for v: Variant in Loc._table.values():
			for ch: String in str(v) + str(Loc.NAMES[lang]): chars[ch] = true
		for font: Array in [[UiTokens.body_font(), "body"], [UiTokens.bold_font(), "bold"], [UiTokens.FONT_TITLE, "title"], [UiTokens.FONT_NUMBER, "number"]]:
			var f: FontFile = (font[0] if font[0] is FontFile else load(str(font[0]))) as FontFile
			var none: String = ""
			for ch: String in chars:
				if ch.unicode_at(0) > 32 and not f.has_char(ch.unicode_at(0)) and not (f.fallbacks[0] as Font).has_char(ch.unicode_at(0)): none += ch
			chk("%s: the %s font has every letter (none for %s)" % [lang, font[1], none], none.is_empty())
	chk("ja, ko and de hold the same number of texts: %s" % str(sizes), sizes["ja"] == sizes["ko"] and sizes["ko"] == sizes["de"] and sizes["ja"] >= sizes["vi"])
	Loc.set_language("de")
	chk("the German sharp s in capitals", Loc.up("ß") == "SS")
	Loc.set_language("ja")
	chk("a Japanese status word is coloured without spaces round it", SkillText.bbcode("敵に%sを与える" % Loc.t("Bleed")).contains("[b]"))
	Loc.reset_for_tests()


func test_real() -> void:
	Loc.reset_for_tests()
	Loc.set_language("vi")
	chk("a skill name is in the real table", Loc.t("Twin Slash") == "Song Viêm Trảm" and Loc.t("Iron Cut") == "Thiết Trảm")
	chk("a built template is in the real table", Loc.t("%d openings: 1 %s for sure") % [50, "SSS"] != "50 openings: 1 SSS for sure")
	chk("big numbers use a dot in Vietnamese", UiKit.fmt_int(12000) == "12.000" and UiKit.fmt_int(-1234567) == "-1.234.567" and UiKit.fmt_int(999) == "999")
	Loc.set_language("en")
	chk("... and a comma in English", UiKit.fmt_int(12000) == "12,000")
	var sm: Node = root.get_node("SaveManager")
	sm.set("save_path", "user://test_loc_tmp.dat")
	sm.call("reset_save")
	chk("a new save is English", Loc.saved(sm.get("data") as Dictionary) == "en")
	Loc.choose(sm, "vi")
	chk("choose saves and applies", Loc.saved(sm.get("data") as Dictionary) == "vi" and Loc.is_vi())
	Loc.choose(sm, "xx")
	chk("an unknown code falls back to English", Loc.saved(sm.get("data") as Dictionary) == "en" and not Loc.is_vi())
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_loc_tmp.dat"))
	Loc.reset_for_tests()
