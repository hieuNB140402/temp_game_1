class_name HudLayout
extends RefCounted
## Symmetric battle HUD for every portrait-ish aspect ratio. Everything is laid out about the viewport's vertical centre line: the hero card and the enemy card are the same size
## on either side of the pause button, the banner is centred, and the bottom panel's content has equal margins. On a wide viewport (a tablet) the HUD keeps 1080 units of width instead of stretching.

const MAX_W: float = 1080.0
const MARGIN: float = 24.0
const PAUSE_SIZE: float = 96.0
const GAP: float = 120.0       # the pause button and 12 units either side
const CARD_H: float = 252.0
const STRIP_H: float = 40.0    # the expedition strip (node, role, blessings) between the cards and the banner


## The content column: symmetric about the centre line, clear of a side cutout on either side, at most MAX_W wide.
static func content_width(vp: Vector2, safe: Dictionary) -> float:
	return minf(vp.x - 2.0 * maxf(float(safe.get("left", 0.0)), float(safe.get("right", 0.0))), MAX_W)


static func apply(hud: CanvasLayer, vp: Vector2, safe: Dictionary) -> void:
	var cw: float = content_width(vp, safe)
	var cx: float = vp.x * 0.5
	var top: float = MARGIN + float(safe["top"])
	var card_w: float = (cw - 2.0 * MARGIN - GAP) * 0.5
	var bars: Control = hud.get_node_or_null("TopBars") as Control
	if bars != null:
		bars.offset_left = 0.0
		bars.offset_right = 0.0
		bars.offset_top = 0.0
		bars.offset_bottom = top + CARD_H + 8.0
		_card(bars.get_node_or_null("HeroCard") as Control, cx - GAP * 0.5 - card_w, card_w, top)
		_card(bars.get_node_or_null("EnemyCard") as Control, cx + GAP * 0.5, card_w, top)
	var pause: PauseMenu = hud.get_node_or_null("PauseMenu") as PauseMenu
	if pause != null:
		pause.place(vp, Vector2(cx - PAUSE_SIZE * 0.5, top + 14.0), PAUSE_SIZE)
	var below: float = top + CARD_H + 10.0
	var strip: Control = hud.find_child("ExpeditionStrip", true, false) as Control
	if strip != null:
		if not strip.has_meta(&"relayout"):   # the strip shows and hides with the run: move the banner with it
			strip.set_meta(&"relayout", true)
			strip.visibility_changed.connect(func() -> void: apply(hud, vp, safe))
		var sw: float = minf(cw * 0.78, 820.0)
		strip.anchor_left = 0.5
		strip.anchor_right = 0.5
		strip.offset_left = -sw * 0.5
		strip.offset_right = sw * 0.5
		strip.offset_top = below
		strip.offset_bottom = below + STRIP_H
		if strip.visible:
			below += STRIP_H + 6.0
	var banner: Control = hud.get_node_or_null("StateBannerBg") as Control
	if banner != null:
		var bw: float = minf(cw * 0.78, 820.0)
		banner.offset_left = -bw * 0.5
		banner.offset_right = bw * 0.5
		banner.offset_top = below + 4.0
		banner.offset_bottom = below + 66.0
		banner.pivot_offset = Vector2(bw * 0.5, 31.0)
	var pad: float = (vp.x - cw) * 0.5
	var bottom: float = float(safe["bottom"])
	_inset(hud.get_node_or_null("BottomPanel/StoneInnerFrame") as Control, 24.0, -24.0 - bottom)   # full bleed; content stays in the column
	_inset(hud.get_node_or_null("BottomPanel/PlayerDecisionBox") as Control, pad + 48.0, -44.0 - bottom)
	for path: String in ["BottomPanel/DefenseButtons", "BottomPanel/ActionHintLabel"]:
		var c: Control = hud.get_node_or_null(path) as Control
		if c != null:
			c.anchor_left = 0.0
			c.anchor_right = 1.0
			c.offset_left = pad + cw * 0.05
			c.offset_right = -(pad + cw * 0.05)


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


static func _inset(c: Control, side: float, bottom: float) -> void:
	if c == null:
		return
	c.offset_left = side
	c.offset_right = -side
	c.offset_bottom = bottom
