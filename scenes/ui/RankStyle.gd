class_name RankStyle
extends RefCounted
## Rank colours, frames and letter badges (the redesign of 2026-12-21, docs/ai_specs/10_redesign.md section 2 and 3).
## Heroes and enemies have a rank B, A or S (blue, orange, gold), the last boss alone SS (red); gear has R, SR, S, SS or SSS (white, blue, orange, gold, red).
## A rank is shown as a frame in its colour plus a letter badge: the avatar cards of the Hero tab, the enemy's name plate in battle,
## the gear cells and dialogs.

const UNIT: Dictionary = {"B": Color("4a9bff"), "A": Color("ff8a2a"), "S": Color("f2c44a"), "SS": Color("ff3b30")}
const GEAR: Dictionary = {"R": Color("d7dbe6"), "SR": Color("4a9bff"), "S": Color("ff8a2a"), "SS": Color("f2c44a"), "SSS": Color("ff3b30")}
const GEAR_ORDER: Array[String] = ["R", "SR", "S", "SS", "SSS"]
const NONE: Color = Color("596073")


static func unit_color(rank: String) -> Color:
	return UNIT.get(rank, NONE) as Color


static func gear_color(rank: String) -> Color:
	return GEAR.get(rank, NONE) as Color


## 0 for R up to 4 for SSS (-1 for anything else).
static func gear_index(rank: String) -> int:
	return GEAR_ORDER.find(rank)


## The frame of a portrait or a cell: a dark face and a bevelled rim in `col`.
static func frame(col: Color, cut: float = 10.0, rim_w: float = 3.0) -> ChamferBox:
	var b := ChamferBox.new()
	b.cut = cut
	b.fill_top = col.darkened(0.78)
	b.fill_bottom = col.darkened(0.9)
	b.rim = col
	b.rim_light = col.lightened(0.45)
	b.rim_dark = col.darkened(0.62)
	b.rim_w = rim_w
	b.grain = 0.2
	b.glow = Color(col, 0.28)
	b.glow_px = 5.0
	return b


## The letter badge: the rank's letters on a small plate with a rim in the rank's colour. `gear` picks the gear palette (R to SSS),
## otherwise the hero / enemy one (B, A, S, SS). `side` is the height; a long rank (SSS) is wider.
static func badge(rank: String, gear: bool, side: float = 34.0) -> PanelContainer:
	var col: Color = gear_color(rank) if gear else unit_color(rank)
	var p := PanelContainer.new()
	p.name = "RankBadge"
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.custom_minimum_size = Vector2(side * (1.0 + 0.42 * float(maxi(0, rank.length() - 1))), side)
	p.add_theme_stylebox_override("panel", frame(col, 5.0, 2.0))
	var l := Label.new()
	l.text = rank
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(l, int(side * 0.62), col.lightened(0.55), 4)
	p.add_child(l)
	return p
