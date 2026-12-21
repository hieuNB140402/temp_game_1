class_name PixelKinds
extends RefCounted
## The PixelBox variants every screen uses: panel, card, slot, chip, plaque, tab, tab_active and the four button
## families (btn, primary, gold, danger), each with _hover, _press and _disabled states.

static func make(kind: String) -> PixelBox:
	var b := PixelBox.new()
	match kind:
		"panel":
			b.fill_top = UiTokens.STONE_700; b.fill_bottom = UiTokens.STONE_950; b.band_px = 3
			b.trim = UiTokens.GOLD_DARK; b.corners = "bracket"; b.corner_col = UiTokens.GOLD
			b.masonry = 0.55; b.stone = 0.6; b.cracks = 3; b.nicks = 6; b.chip = 2
			margins(b, 36, 32)
		"card":
			b.fill_top = UiTokens.STONE_800; b.fill_bottom = UiTokens.STONE_900; b.band = UiTokens.STONE_600
			b.band_light = UiTokens.STONE_500; b.band_dark = UiTokens.INK; b.band_px = 1; b.corners = "none"
			b.inner_light = Color(1, 1, 1, 0.06); b.stone = 0.9; b.cracks = 1; b.nicks = 3; b.chip = 2
			margins(b, 24, 20)
		"slot":
			b.fill_top = UiTokens.STONE_950; b.fill_bottom = UiTokens.STONE_900; b.band = UiTokens.STONE_700
			b.band_light = UiTokens.STONE_600; b.band_dark = UiTokens.INK; b.band_px = 1; b.corners = "none"; b.inset = true
			b.stone = 0.6
			margins(b, 16, 14)
		"chip":
			b.fill_top = UiTokens.STONE_800; b.fill_bottom = UiTokens.STONE_950; b.band = UiTokens.IRON_DARK
			b.band_light = UiTokens.IRON; b.band_dark = UiTokens.INK; b.band_px = 1; b.corners = "none"; b.inset = true
			b.stone = 0.5
			margins(b, 18, 8)
		"plaque":
			b.shape = "plaque"; b.fill_top = UiTokens.BLOOD; b.fill_bottom = UiTokens.BLOOD_DARK; b.trim = UiTokens.GOLD
			b.stone = 0.5
			margins(b, 66, 10)
		"tab", "tab_press":
			b.fill_top = UiTokens.STONE_800; b.fill_bottom = UiTokens.STONE_950; b.band = UiTokens.IRON_DARK
			b.band_light = UiTokens.IRON; b.band_dark = UiTokens.INK; b.band_px = 1; b.corners = "none"; b.stone = 0.5
			margins(b, 12, 10)
		"tab_active":
			b.fill_top = UiTokens.EMBER; b.fill_bottom = UiTokens.EMBER_DARK; b.band = UiTokens.GOLD_DARK
			b.band_light = UiTokens.GOLD_LIGHT; b.band_dark = UiTokens.INK; b.band_px = 1; b.corners = "none"
			b.inner_light = Color(1.0, 0.85, 0.55, 0.4); b.flecks = 0.6
			margins(b, 12, 10)
		_:
			var fam: String = kind.split("_")[0]
			match fam:
				"primary":
					button(b, Color("ff8a3d"), Color("c2401a"), UiTokens.EMBER_DARK, kind)
					b.inner_light = Color(1.0, 0.88, 0.6, 0.5); b.flecks = 0.85; b.engrave = Color(UiTokens.EMBER_DARK, 0.55)
				"gold":
					button(b, Color("f0c76a"), Color("a8772a"), UiTokens.GOLD_DARK, kind)
					b.inner_light = Color(1.0, 0.97, 0.80, 0.55); b.engrave = Color(UiTokens.GOLD_DARK, 0.6)
				"danger":
					button(b, UiTokens.BLOOD_LIGHT.darkened(0.2), UiTokens.BLOOD, UiTokens.BLOOD_DARK, kind)
					b.engrave = Color(UiTokens.BLOOD_DARK, 0.6)
				"cursed":   # the Cursed Expedition button: deep violet, faint flecks
					button(b, Color("9a5ad6"), Color("4a2275"), Color("1e0b33"), kind)
					b.inner_light = Color(0.92, 0.78, 1.0, 0.42); b.flecks = 0.5; b.engrave = Color(Color("1e0b33"), 0.6)
				_:
					button(b, Color("5a5164"), Color("2f2a36"), UiTokens.STONE_950, kind)
					b.stone = 0.55; b.engrave = Color(UiTokens.INK, 0.45)
			if kind.ends_with("_press"):
				b.inner_light = Color(0, 0, 0, 0.25)
			elif kind.ends_with("_disabled"):
				b.flecks = 0.0; b.engrave = Color(0, 0, 0, 0.2); b.inner_light = Color(1, 1, 1, 0.05)
	return b


## A stone card tinted with the given fill and band colours, for places where the colour carries meaning
## (skill nodes by branch, HUD cards, the dodge / parry buttons). Content margins are left at 0 for the caller.
static func tinted(bg: Color, border: Color, bw: int = 2, pad_x: float = 0.0) -> PixelBox:
	var b: PixelBox = make("card")
	b.fill_top = bg.lightened(0.14); b.fill_bottom = bg.darkened(0.2)
	b.band = border; b.band_light = border.lightened(0.3); b.band_dark = border.darkened(0.5)
	b.band_px = clampi(bw - 1, 1, 3); b.cracks = 0; b.nicks = 2
	margins(b, pad_x, 0)   # `pad_x`: room for text that runs to the edge (Vietnamese names)
	return b


static func button(b: PixelBox, top: Color, bottom: Color, deep: Color, kind: String) -> void:
	b.fill_top = top; b.fill_bottom = bottom; b.band = bottom.darkened(0.25); b.band_light = top.lightened(0.25)
	b.band_dark = deep; b.band_px = 1; b.corners = "none"; b.lip = deep; b.lip_px = 3; b.caps = true
	b.inner_light = Color(1, 1, 1, 0.22)
	margins(b, 34, 14)
	b.content_margin_bottom += 9.0
	if kind.ends_with("_hover"):
		b.fill_top = top.lightened(0.12); b.fill_bottom = bottom.lightened(0.10)
	elif kind.ends_with("_press"):
		b.fill_top = bottom; b.fill_bottom = top.darkened(0.05); b.lip_px = 0; b.inner_light = Color(0, 0, 0, 0.25)
		b.content_margin_top += 9.0; b.content_margin_bottom -= 9.0
	elif kind.ends_with("_disabled"):
		var g := func(c: Color) -> Color: return Color.from_hsv(c.h, c.s * 0.15, c.v * 0.55)
		b.fill_top = g.call(top); b.fill_bottom = g.call(bottom); b.band = g.call(b.band); b.band_light = g.call(b.band_light)
		b.lip = g.call(deep); b.inner_light = Color(1, 1, 1, 0.05)


static func margins(b: PixelBox, h: float, v: float) -> void:
	b.content_margin_left = h
	b.content_margin_right = h
	b.content_margin_top = v
	b.content_margin_bottom = v
