class_name LevelBar
extends HBoxContainer
## "LEVEL 12 [=====---] 640 / 1,100": a hero's level and his way to the next one (HeroLevels.progress). On the Hero tab's name plate, the level
## screen and the card after a won fight.

const TOP: Color = Color("ffd35a")
const BOTTOM: Color = Color("d9741c")

var level_lbl: Label
var count_lbl: Label
var bar: ProgressBar


static func make(font_px: int, bar_h: float, with_count: bool = false) -> LevelBar:
	var b := LevelBar.new()
	b.name = "LevelBar"
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_theme_constant_override("separation", 16)
	b.level_lbl = b._text(font_px, UiKit.CREAM)
	b.level_lbl.name = "LevelLbl"
	b.add_child(b.level_lbl)
	b.bar = ProgressBar.new()
	b.bar.show_percentage = false
	b.bar.custom_minimum_size = Vector2(0.0, bar_h)
	b.bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	StoneBar.dress(b.bar, TOP, BOTTOM, 3.0)
	b.add_child(b.bar)
	b.count_lbl = b._text(font_px, UiKit.GOLD)
	b.count_lbl.visible = with_count
	b.add_child(b.count_lbl)
	return b


func _text(px: int, col: Color) -> Label:
	var l := Label.new()
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(l, px, col, 5)
	return l


## `p`: {"level", "have", "need"}; need 0 is the last level.
func show_xp(p: Dictionary) -> void:
	var top: bool = int(p["need"]) == 0
	level_lbl.text = Loc.t("LEVEL %d") % int(p["level"])
	bar.max_value = maxf(1.0, float(p["need"]))
	bar.value = 1.0 if top else float(p["have"])
	count_lbl.text = Loc.t("MAX") if top else "%s / %s" % [UiKit.fmt_int(int(p["have"])), UiKit.fmt_int(int(p["need"]))]
