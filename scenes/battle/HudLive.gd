class_name HudLive
extends RefCounted
## Living parts of the battle cards: a framed portrait that follows its unit (head crop of the unit's idle art) with a
## BOSS / ELITE badge for the enemy, a low-HP alarm on a card, and a shimmer running over the lit AP crystals.


## A portrait in a gold (hero) or blood (enemy) frame; it re-crops when the unit changes (next expedition node).
class Portrait extends PanelContainer:
	var actor: UnitActor
	var fsm: BattleFSM
	var hero: bool = true
	var badge: Label
	var _pic: TextureRect
	var _shown: String = ""

	func _ready() -> void:
		custom_minimum_size = Vector2(78.0, 78.0)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		var box: PixelBox = PixelKinds.tinted(UiTokens.STONE_950, UiTokens.GOLD if hero else UiTokens.BLOOD, 3)
		PixelKinds.margins(box, 9, 9)
		add_theme_stylebox_override("panel", box)
		_pic = TextureRect.new()
		_pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		_pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		_pic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		_pic.flip_h = not hero
		_pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(_pic)

	func _process(_delta: float) -> void:
		if actor == null or not is_instance_valid(actor) or actor.unit_id == _shown or actor.unit_id.is_empty():
			return
		_shown = actor.unit_id
		_pic.texture = HudLive.head_crop(actor)
		if badge != null and fsm != null:
			var tier: String = str(fsm.enemy_data.get("tier", "NORMAL"))
			var em: Node = get_tree().root.get_node_or_null("ExpeditionManager")
			var role: String = str((em.call("get_current_node") as Dictionary).get("role", "")) if em != null and bool(em.get("active_run")) else ""
			badge.text = "BOSS" if tier == "BOSS" or role == "BOSS" else ("ELITE" if role == "ELITE" else "")
			badge.visible = not badge.text.is_empty()
			UiTokens.style(badge, "caption", UiTokens.BLOOD_LIGHT if badge.text == "BOSS" else UiTokens.GOLD_LIGHT)
			UiMotion.pulse(self, 0.12)


## The head and shoulders of a unit, cut from the first idle frame (SpriteFrames) or its idle texture.
static func head_crop(actor: UnitActor) -> Texture2D:
	var tex: Texture2D = null
	var sf: SpriteFrames = actor.anim_sprite.sprite_frames if actor.anim_sprite != null else null
	if sf != null and sf.has_animation(&"idle") and sf.get_frame_count(&"idle") > 0:
		tex = sf.get_frame_texture(&"idle", 0)
	elif actor.sprite != null:
		tex = actor.sprite.texture
	if tex == null:   # a rig-only unit ships its own head-and-shoulders picture
		var pp: String = "res://assets/sprites/units/%s/rig/portrait.png" % actor.unit_id
		return load(pp) as Texture2D if ResourceLoader.exists(pp) else null
	var at := AtlasTexture.new()
	var base := Rect2(Vector2.ZERO, tex.get_size())
	if tex is AtlasTexture:
		at.atlas = (tex as AtlasTexture).atlas
		base = (tex as AtlasTexture).region
	else:
		at.atlas = tex
	# frame the head and shoulders from the art's own visible area (cells are mostly empty around the figure)
	var used := Rect2(Vector2.ZERO, base.size)
	var img: Image = at.atlas.get_image()
	if img != null and not img.is_empty():
		var cell: Image = img.get_region(Rect2i(base))
		var ur: Rect2i = cell.get_used_rect()
		if ur.size.x > 0 and ur.size.y > 0:
			used = Rect2(ur)
	var side: float = minf(used.size.x, used.size.y) * 0.62
	var cx: float = used.position.x + used.size.x * 0.5
	at.region = Rect2(base.position + Vector2(cx - side * 0.5, used.position.y - side * 0.04), Vector2(side, side))
	return at


## HP reads at a glance: the hero's bar turns from jade to gold under 60 % and to blood under a third, and while it is
## that low the card's band, the heart icon and the number beat red like a pulse.
class LowHp extends Node:
	var bar: ProgressBar
	var card: Control
	var hero: bool = true
	var t: float = 0.0
	var _tone: int = -1
	var _fills: Array[PixelBarBox] = [PixelBarBox.make("fill", UiTokens.JADE_LIGHT, UiTokens.JADE), PixelBarBox.make("fill", UiTokens.GOLD_LIGHT, UiTokens.GOLD_DARK), PixelBarBox.make("fill", UiTokens.BLOOD_LIGHT, UiTokens.BLOOD)]

	func _process(delta: float) -> void:
		if bar == null or card == null or bar.max_value <= 0.0:
			return
		var ratio: float = bar.value / bar.max_value
		if hero:
			var tone: int = 0 if ratio >= 0.6 else (1 if ratio >= 0.34 else 2)
			if tone != _tone:
				_tone = tone
				bar.add_theme_stylebox_override("fill", _fills[tone])
		var low: bool = bar.value > 0.0 and ratio < 0.34
		t = t + delta if low else 0.0
		var beat: float = pow(maxf(0.0, sin(t * 5.2)), 6.0) if low else 0.0
		card.self_modulate = Color.WHITE.lerp(Color(1.7, 0.5, 0.45), beat * 0.8)
		var icon: Control = null
		for c: Node in bar.get_parent().get_children():
			if c is TextureRect:
				icon = c as Control
		if icon != null:
			icon.pivot_offset = icon.size * 0.5
			icon.scale = Vector2.ONE * (1.0 + 0.28 * beat)
		var num: Label = null
		for c: Node in bar.get_children():
			if c is Label:
				num = c as Label
		if num != null:
			num.self_modulate = Color.WHITE.lerp(Color(1.0, 0.45, 0.42), beat)


## Every few seconds a glint runs across the lit AP crystals; at full AP they glow and the count pulses.
class GemShimmer extends Node:
	var row: Control
	var label: Label
	var t: float = 0.0
	var _was_full: bool = false

	func _ready() -> void:
		row = get_parent() as Control
		row.draw.connect(_paint)

	func _process(delta: float) -> void:
		t += delta
		row.queue_redraw()
		var lit: Array[Panel] = _lit()
		var full: bool = lit.size() > 0 and lit.size() == _count()
		if full and not _was_full and label != null:
			UiMotion.pulse(label, 0.2)
		_was_full = full

	func _count() -> int:
		var n: int = 0
		for c: Node in row.get_children():
			if c is Panel:
				n += 1
		return n

	func _lit() -> Array[Panel]:
		var out: Array[Panel] = []
		for c: Node in row.get_children():
			var p: Panel = c as Panel
			if p != null and p.get_theme_stylebox("panel") is PixelBarBox and (p.get_theme_stylebox("panel") as PixelBarBox).top == UiTokens.GOLD_LIGHT:
				out.append(p)
		return out

	func _paint() -> void:
		var lit: Array[Panel] = _lit()
		var ph: float = fmod(t, 3.2)
		for i: int in range(lit.size()):
			var k: float = clampf(1.0 - absf(ph - 0.2 - float(i) * 0.07) / 0.12, 0.0, 1.0)
			var p: Panel = lit[i]
			var c: Vector2 = p.position + p.size * Vector2(0.38, 0.32)
			if k > 0.0:
				UiLive.star(row, c, k)
			if lit.size() == _count():   # full: a soft ember rim on each crystal
				var a: float = 0.25 + 0.15 * sin(t * 4.0 + float(i))
				row.draw_rect(Rect2(p.position + Vector2(-3, -3), p.size + Vector2(6, 6)), Color(UiTokens.EMBER_LIGHT, a * 0.45), false, 3.0)
