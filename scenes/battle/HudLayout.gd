class_name HudLayout
extends RefCounted
## The battle HUD as in the owner's mock-up (2026-12-21), for every portrait-ish aspect ratio: a dark band across the top with
## the run's chip on the left, the bag's chips on the right and the pause button in the corner; under it the two sides (name,
## HP bar, status row), the same size and mirrored about the vertical centre line; the turn banner under them. The bottom
## panel: the AP row at its top with SKIP TURN beside it, then the skills as cards and the basic attack (SkillDeck), or DODGE and PARRY. On a wide viewport (a tablet) the HUD keeps 1080 units of width instead of stretching.

const MAX_W: float = 1080.0
const MARGIN: float = 36.0
const TOP_H: float = 128.0     # the top band, under the safe-area inset
const CHIP_H: float = 64.0
const PAUSE_SIZE: float = 96.0
const GAP: float = 64.0        # between the hero's side and the enemy's
const CARD_H: float = 196.0
const BANNER_H: float = 62.0
const BANNER_GAP: float = 12.0   # from the last line of buffs to the banner
const SIDE: float = 18.0         # of everything in the bottom panel
const AP_TOP: float = 26.0       # the AP row, from the bottom panel's top
const AP_H: float = 96.0
const DECK_BOTTOM: float = 20.0


## The content column: symmetric about the centre line, clear of a side cutout on either side, at most MAX_W wide.
static func content_width(vp: Vector2, safe: Dictionary) -> float:
	return minf(vp.x - 2.0 * maxf(float(safe.get("left", 0.0)), float(safe.get("right", 0.0))), MAX_W)


static func apply(hud: CanvasLayer, vp: Vector2, safe: Dictionary) -> void:
	var cw: float = content_width(vp, safe)
	var cx: float = vp.x * 0.5
	var pad: float = (vp.x - cw) * 0.5
	var band_top: float = float(safe["top"])
	_band(hud, band_top + TOP_H)
	var pause: PauseMenu = hud.get_node_or_null("PauseMenu") as PauseMenu
	var pause_x: float = cx + cw * 0.5 - MARGIN - PAUSE_SIZE
	if pause != null:
		if not pause.button.has_meta(&"chamfer"):
			pause.button.set_meta(&"chamfer", true)
			HudChrome.states(pause.button, "btn")
		pause.place(vp, Vector2(pause_x, band_top + (TOP_H - PAUSE_SIZE) * 0.5), PAUSE_SIZE)
	var strip: Control = hud.find_child("ExpeditionStrip", true, false) as Control
	if strip != null:
		strip.anchor_left = 0.0
		strip.anchor_right = 0.0
		strip.offset_left = pad + MARGIN
		strip.offset_right = pause_x - 14.0
		strip.offset_top = band_top + (TOP_H - PAUSE_SIZE) * 0.5   # as tall as its scroll button; the chips keep their height in the middle
		strip.offset_bottom = strip.offset_top + PAUSE_SIZE
		for c: Node in strip.get_node("Row").get_children():
			if c is PanelContainer: (c as Control).custom_minimum_size.y = CHIP_H; (c as Control).size_flags_vertical = Control.SIZE_SHRINK_CENTER
		fit_run_chip(strip)
	var top: float = band_top + TOP_H + 20.0
	var card_w: float = (cw - 2.0 * MARGIN - GAP) * 0.5
	var bars: Control = hud.get_node_or_null("TopBars") as Control
	if bars != null:
		bars.offset_left = 0.0
		bars.offset_right = 0.0
		bars.offset_top = 0.0
		bars.offset_bottom = top + CARD_H + 8.0
		_card(bars.get_node_or_null("HeroCard") as Control, cx - GAP * 0.5 - card_w, card_w, top)
		_card(bars.get_node_or_null("EnemyCard") as Control, cx + GAP * 0.5, card_w, top)
	var banner: Control = hud.get_node_or_null("StateBannerBg") as Control
	if banner != null:
		var bw: float = minf(cw * 0.78, 820.0)
		banner.offset_left = -bw * 0.5
		banner.offset_right = bw * 0.5
		banner.pivot_offset = Vector2(bw * 0.5, BANNER_H * 0.5)
		place_banner(hud)
		place_banner.call_deferred(hud)   # the cards' rows get their place at the end of the frame
	_panel(hud, vp, pad, cw, float(safe["bottom"]))


## The banner (the enemy's move, a node cleared) sits right under the buffs: under the one line there is always room for, lower only
## while either side has a second line. StatusStrip calls this when its lines change.
static func place_banner(hud: CanvasLayer) -> void:
	if not is_instance_valid(hud): return
	var banner: Control = hud.get_node_or_null("StateBannerBg") as Control
	if banner == null: return
	var y: float = 0.0
	for side: String in ["HeroCard", "EnemyCard"]:
		var card: Control = hud.get_node_or_null("TopBars/" + side) as Control
		var row: Control = hud.get_node_or_null("TopBars/%s/VBox/StatusRow" % side) as Control
		if card == null: continue
		if row == null: y = maxf(y, card.offset_bottom); continue
		var strip: StatusStrip = row.get_node_or_null("Strip") as StatusStrip
		var more: int = maxi(0, strip.lines() - 1) if strip != null else 0
		y = maxf(y, card.offset_top + (row.get_parent() as Control).position.y + row.position.y + StatusStrip.CHIP + float(more) * (StatusStrip.CHIP + StatusStrip.GAP))
	banner.offset_top = y + BANNER_GAP
	banner.offset_bottom = banner.offset_top + BANNER_H


## The bottom panel, its content in the column.
static func _panel(hud: CanvasLayer, vp: Vector2, pad: float, cw: float, bottom: float) -> void:
	var ap: Control = hud.get_node_or_null("BottomPanel/ApRow") as Control
	if ap != null:
		_span(ap, pad + SIDE + 6.0, AP_TOP, AP_TOP + AP_H)
	var deck: Control = hud.get_node_or_null("BottomPanel/PlayerDecisionBox") as Control
	if deck != null:
		_span(deck, pad + SIDE, AP_TOP, 0.0)
		deck.anchor_bottom = 1.0
		deck.offset_bottom = -DECK_BOTTOM - bottom
		SkillDeck.fit(deck as VBoxContainer, vp.y * 0.45 - AP_TOP - DECK_BOTTOM - bottom)
	var hint: Control = hud.get_node_or_null("BottomPanel/ActionHintLabel") as Control
	if hint != null:
		hint.anchor_left = 0.0
		hint.anchor_right = 1.0
		hint.offset_left = pad + cw * 0.05
		hint.offset_right = -(pad + cw * 0.05)
	var dfn: Control = hud.get_node_or_null("BottomPanel/DefenseButtons") as Control
	if dfn != null:
		_span(dfn, pad + SIDE, AP_TOP + AP_H + SkillDeck.GAP, 0.0)
		dfn.anchor_bottom = 1.0
		dfn.offset_bottom = -DECK_BOTTOM - bottom


## A control spanning the column (left / right `side` in from the edges), from `top` to `bot` below the parent's top.
static func _span(c: Control, side: float, top: float, bot: float) -> void:
	c.anchor_left = 0.0
	c.anchor_right = 1.0
	c.anchor_top = 0.0
	c.anchor_bottom = 0.0
	c.offset_left = side
	c.offset_right = -side
	c.offset_top = top
	c.offset_bottom = bot


static func _band(hud: CanvasLayer, h: float) -> void:
	var band: Control = hud.get_node_or_null("TopBand") as Control
	if band == null:
		band = HudChrome.Band.new()
		band.name = "TopBand"
		hud.add_child(band)
		hud.move_child(band, 0)
	band.anchor_left = 0.0
	band.anchor_right = 1.0
	band.offset_left = 0.0
	band.offset_right = 0.0
	band.offset_top = 0.0
	band.offset_bottom = h


## The run chip as wide as its text, but never past the bag's chips (a long line, a mutator or a curse, ends in "...").
static func fit_run_chip(strip: Control) -> void:
	var lbl: Label = strip.find_child("RunText", true, false) as Label
	var row: HBoxContainer = strip.get_node_or_null("Row") as HBoxContainer
	if lbl == null or row == null:
		return
	var sep: float = float(row.get_theme_constant("separation"))
	var others: float = 0.0
	for c: Node in row.get_children():
		var cc: Control = c as Control
		if cc != null and cc.visible and not cc.name in [&"RunChip", &"RunRail"]:
			others += cc.get_combined_minimum_size().x + sep
	var rail: RunRail = row.get_node_or_null("RunRail") as RunRail
	var line: Control = (lbl.get_parent() as Node).get_child(0) as Control
	if rail != null and rail.visible:   # the mode's number (or its short text) in its own width, the road in what is left
		var chip: Control = row.get_node("RunChip") as Control
		if chip.visible:
			line.visible = false; lbl.custom_minimum_size.x = 0.0; lbl.autowrap_mode = TextServer.AUTOWRAP_OFF; lbl.text_overrun_behavior = TextServer.OVERRUN_NO_TRIMMING
			others += chip.get_combined_minimum_size().x + sep
		rail.custom_minimum_size = Vector2(minf((strip.offset_right - strip.offset_left) - others - 4.0, float(rail.kinds.size()) * 84.0), PAUSE_SIZE)
		rail.side = clampf(rail.custom_minimum_size.x / float(maxi(1, rail.kinds.size())) * 0.86, 40.0, 60.0)
		return
	var icon: Control = (lbl.get_parent() as Node).get_child(0) as Control
	var fl: Control = (lbl.get_parent() as Node).get_child(1) as Control
	var big: bool = fl != null and fl.visible
	var room: float = (strip.offset_right - strip.offset_left) - others - 36.0 - 4.0 - ((fl.get_combined_minimum_size().x + 10.0) if big else 0.0)
	icon.visible = room - 50.0 >= 170.0   # a full bag leaves little: the words come before the picture
	if icon.visible: room -= 50.0
	_fit_two(lbl, maxf(24.0, room), 26 if big else 28)


## The whole text, never cut: one line while it is 22 or bigger, else the biggest size at which it takes two lines.
static func _fit_two(lbl: Label, room: float, most: int) -> void:
	var f: Font = lbl.get_theme_font("font")
	var txt: String = lbl.atr(lbl.text)
	var w: float = 0.0
	var fs: int = UiKit.near_px(f, txt, room, most, 22)
	while fs > 22 and f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > room: fs -= 1
	w = f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var two: bool = w > room
	if two:
		fs = 20
		while fs > 15:
			var words: bool = Array(txt.split(" ")).all(func(x: String) -> bool: return f.get_string_size(x, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x <= room)
			var box: Vector2 = f.get_multiline_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, room, fs)
			w = room
			if words and box.y <= f.get_height(fs) * 2.0 + 1.0: break
			fs -= 1
	lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART if two else TextServer.AUTOWRAP_OFF
	lbl.text_overrun_behavior = TextServer.OVERRUN_NO_TRIMMING   # a wrapped label that trims asks for no height
	lbl.add_theme_constant_override("line_spacing", -3)
	lbl.add_theme_font_size_override("font_size", fs)
	lbl.custom_minimum_size.x = ceilf(w) + 4.0


static func _card(card: Control, left: float, width: float, top: float) -> void:
	if card == null:
		return
	card.remove_meta("shake_base")
	card.anchor_left = 0.0
	card.anchor_right = 0.0
	card.offset_left = left
	card.offset_right = left + width
	card.offset_top = top
	card.offset_bottom = top + CARD_H
	card.custom_minimum_size = Vector2(0.0, CARD_H)
