class_name StatsDialog
extends GearSheet
## The STATS button's dialog: the six stats of the hero on show (gear and Relics included), each with its icon.

const STATS: Array[Dictionary] = [
	{"key": "maxHp", "icon": "heart", "label": "HP"},
	{"key": "attack", "icon": "sword", "label": "ATK"},
	{"key": "defense", "icon": "shield", "label": "DEF"},
	{"key": "critRate", "icon": "star", "label": "CRIT"},
	{"key": "parryWindowMs", "icon": "swords", "label": "PARRY"},
	{"key": "dodgeWindowMs", "icon": "bolt", "label": "DODGE"},
]


func open_for(hero: Dictionary, stats: Dictionary) -> void:
	_build_dialog(Loc.t("%s  STATS") % Loc.up(str(hero.get("name", ""))), 760.0)
	for s: Dictionary in STATS:
		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 18)
		hb.add_child(UiKit.icon_rect(str(s["icon"]), 64))
		var name_lbl: Label = _label(str(s["label"]), 38, UiKit.CREAM)
		name_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		hb.add_child(name_lbl)
		var key: String = str(s["key"])
		var raw: float = float(stats.get(key, 0))
		var val: Label = _label(GearInfo.fmt("pct" if key == "critRate" else ("ms" if key.ends_with("Ms") else "n"), raw), 40, UiKit.GOLD)
		val.name = "Val_%s" % key
		val.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		hb.add_child(val)
		body.add_child(hb)
	var close_btn: SlateButton = _button("CLOSE", "slate", 96)
	close_btn.name = "CloseBtn"
	close_btn.pressed.connect(close)
	body.add_child(close_btn)
