class_name GearSignature
extends RefCounted
## The passive of a piece of gear as the gear screens show it: its name, and its text with the numbers in colour. An item under rank S shows, dimmed,
## the one its kind gets at rank S.


static func box(item: Dictionary) -> VBoxContainer:
	var t: Dictionary = GearInfo.template(item)
	var open: bool = t.has("signature")
	if not open: t = GearInfo.template({"templateId": "eq_%s_s" % str(t.get("kind", ""))})
	var sig: Dictionary = t.get("signature", {}) as Dictionary
	if sig.is_empty(): return null
	var vb := VBoxContainer.new()
	vb.name = "Signature"
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_theme_constant_override("separation", 0)
	var head := Label.new()
	head.name = "Name"
	head.text = Loc.t(str(sig["name"])) if open else Loc.t("From rank S: %s") % Loc.t(str(sig["name"]))
	head.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiKit.style_label(head, 30, GearInfo.RANK_COL.get(str(t["rank"]), UiKit.GOLD) as Color if open else UiTokens.TEXT_MUTED, 5)
	vb.add_child(head)
	var txt: RichTextLabel = SkillText.label(GearPassives.describe(sig), 27)
	txt.name = "Text"
	if not open: txt.modulate = Color(1.0, 1.0, 1.0, 0.55)
	vb.add_child(txt)
	return vb


## One row a kind for the EFFECT DICTIONARY: {name, text with the numbers of S / SS / SSS, item (the picture)}.
static func entries() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var dm: Node = (Engine.get_main_loop() as SceneTree).root.get_node("DataManager")
	for id: String in (dm.get("_equipment") as Dictionary):
		var t: Dictionary = dm.call("get_equipment", id) as Dictionary
		if str(t.get("rank", "")) != "S" or not t.has("signature"): continue
		var nums := PackedStringArray()
		for r: String in ["s", "ss", "sss"]: nums.append(GearPassives.number(float(((dm.call("get_equipment", "eq_%s_%s" % [t["kind"], r]) as Dictionary)["signature"] as Dictionary)["value"])))
		var sig: Dictionary = t["signature"] as Dictionary
		out.append({"name": Loc.t(str(sig["name"])), "text": Loc.t(str(sig["desc"])).replace("{v}", " / ".join(nums)), "item": str(t["kind"])})
	return out
