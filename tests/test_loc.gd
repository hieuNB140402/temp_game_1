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
	print("LOCTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)

func test_mechanism() -> void:
	Loc.reset_for_tests()
	chk("the real tables load", Loc.table_size() > 300)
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


func test_real() -> void:
	Loc.reset_for_tests()
	Loc.set_language("vi")
	chk("a skill name is in the real table", Loc.t("Twin Slash") == "Song Trảm Vô Vỏ" and Loc.t("Iron Cut") == "Trảm Thiết Căn Bản")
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
