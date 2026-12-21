class_name AffixHud
extends Node
## The battle screen's side of a Survival enemy's affixes (EnemyAffixes, EventBus.enemy_affix): their icons in the free space on the
## left of the enemy card's second line (beside the badge and the wave), dimmed once spent (a Regenerating that has mended, a broken
## Guard); holding the enemy card opens a card saying what each one does and how it stands; the auras on the enemy (AffixFx); and a word
## when one acts: REGENERATES, GUARDED -60%, GUARD BROKEN, HEXED -1 AP. BattleHUD attaches it once per fight; a second attach only
## rebinds the FSM. Nothing shows for an enemy without affixes.

const ICON_PX: int = 28
const DIM: Color = Color(0.45, 0.45, 0.5, 0.7)

var hud: BattleHUD
var fsm: BattleFSM
var fx := AffixFx.new()
var row: HBoxContainer
var icons: Dictionary = {}   # id -> TextureRect
var hold: Control            # over the whole enemy card: a hold opens the card
var card: PanelContainer
var shown: bool = false      # the card is open (tests)
var _held: bool = false
var _fx_ready: bool = false
var _poll: float = 0.0


static func attach(h: BattleHUD, f: BattleFSM) -> AffixHud:
	var node: AffixHud = h.get_node_or_null("AffixHud") as AffixHud
	if node == null:
		node = AffixHud.new()
		node.name = "AffixHud"
		node.hud = h
		h.add_child(node)
		h.get_tree().root.get_node("EventBus").connect("enemy_affix", node._on_affix)
		node._build_fx.call_deferred()   # the battle world may still be adding its children
	node.fsm = f
	node._sync()
	return node


func _build_fx() -> void:
	fx.build(hud.hero_actor.get_parent())
	_fx_ready = true
	_sync()


## A fight (a wave) starts: the icons of this enemy's affixes, the hold over its card, the auras.
func _sync() -> void:
	if row == null or not is_instance_valid(row):
		var sub: HBoxContainer = hud.wave_lbl.get_parent() as HBoxContainer
		row = HBoxContainer.new()
		row.name = "AffixIcons"
		row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_theme_constant_override("separation", 6)
		sub.add_child(row)
		sub.move_child(row, 0)
		hold = Control.new()
		hold.name = "AffixHold"
		hud.enemy_card.add_child(hold)
		hold.gui_input.connect(_on_hold_input)
	for c: Node in row.get_children(): c.queue_free()
	icons.clear()
	for id: String in fsm.affixes.ids:
		var d: Dictionary = fsm.affixes.defs[id] as Dictionary
		var ic: TextureRect = UiKit.icon_rect(str(d.get("icon", "star")), ICON_PX)
		ic.self_modulate = Color.WHITE.lerp(Color(str(d.get("color", "#ffffff"))), 0.45)
		ic.pivot_offset = Vector2(ICON_PX, ICON_PX) * 0.5
		row.add_child(ic)
		icons[id] = ic
	row.visible = not icons.is_empty()
	hold.mouse_filter = Control.MOUSE_FILTER_STOP if not icons.is_empty() else Control.MOUSE_FILTER_IGNORE
	fx.body_h = float(AffixFx.BODY_H.get(str(fsm.enemy_data.get("id", "")), 360.0))
	_close()
	_poll = 0.0
	_state()


## Spent affixes dim; the auras follow what is left.
func _state() -> void:
	var a: EnemyAffixes = fsm.affixes
	for id: String in icons:
		var spent: bool = (id == "REGEN" and a.regen_used) or (id == "GUARD" and not a.guard_up)
		(icons[id] as TextureRect).modulate = DIM if spent else Color.WHITE
	if _fx_ready: fx.show(a.ids, a.regen_used, a.guard_up, fsm.enemy_hp > 0)


func _process(delta: float) -> void:
	if fsm == null or not _fx_ready or hud.enemy_actor == null: return
	fx.place(hud.enemy_actor, delta)
	_poll -= delta
	if _poll <= 0.0:
		_poll = 0.15
		_state()


func _on_affix(kind: String, value: int) -> void:
	if fsm == null or hud == null: return
	var e: UnitActor = hud.enemy_actor
	var h: float = fx.body_h * absf(e.scale.y)
	var mid: Vector2 = e.global_position + Vector2(-20.0, -0.45 * h)
	var host: Node = hud.get_parent().get_node_or_null("BattleJuiceController")
	match kind:
		"REGEN":
			_pop("REGEN")
			fx.fire("REGEN", mid, Vector2(80.0, 0.38 * h))
			if host != null: VfxKit.flare(host, mid, AffixFx.COL["REGEN"] as Color, 160.0, 0.5, 0.35)
			var tw: Tween = e.visual_root.create_tween()   # the glow of a heal, as for the hero's
			tw.tween_property(e.visual_root, "modulate", Color(0.70, 1.35, 1.15), 0.10)
			tw.tween_property(e.visual_root, "modulate", Color.WHITE, 0.22)
			hud._spawn_floating_text(Loc.t("REGENERATES +%d HP") % value, e.position + Vector2(0.0, -400.0), AffixFx.COL["REGEN"] as Color, 36)   # one line, clear of a damage tick under it
		"GUARD":
			_pop("GUARD")
			fx.fire("GLINT", mid, Vector2(90.0, 0.4 * h))
			hud._spawn_floating_text(Loc.t("GUARDED -%d%%") % value, e.position + Vector2(60.0, -130.0), (AffixFx.COL["GUARD"] as Color).lightened(0.2), 30)   # low on its body: under the damage number
		"GUARD_BROKEN":
			_pop("GUARD")
			fx.fire("GUARD", mid, Vector2(90.0, 0.4 * h))
			if host != null: VfxKit.flare(host, mid, AffixFx.COL["GUARD"] as Color, 190.0, 0.55, 0.2)   # no word: the Break's own GUARD BREAK! says it
		"HEX":
			_pop("HEX")
			fx.fire("HEX", hud.hero_actor.global_position + Vector2(0.0, -190.0), Vector2(30.0, 50.0))
			hud._spawn_floating_text(Loc.t("HEXED") + (" -%d AP" % value if value > 0 else ""), hud.hero_actor.position + Vector2(-30.0, -410.0), AffixFx.COL["HEX"] as Color, 34)   # over the Bleed count
	_state()


func _pop(id: String) -> void:
	var ic: TextureRect = icons.get(id) as TextureRect
	if ic == null or not is_instance_valid(ic): return
	ic.scale = Vector2(1.7, 1.7)
	var tw: Tween = ic.create_tween()
	tw.tween_property(ic, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


# ------------------------------------------------------------------ The hold card

func _on_hold_input(ev: InputEvent) -> void:
	var mb: InputEventMouseButton = ev as InputEventMouseButton
	if mb == null or mb.button_index != MOUSE_BUTTON_LEFT: return
	if mb.pressed:
		_held = true
		VfxKit.later(hud, SkillDeck.HOLD_SEC, func() -> void: if _held: open())
	else:
		_held = false
		_close()


## The card under the enemy card: each affix with its icon, name, what it does and how it stands.
func open() -> void:
	if icons.is_empty(): return
	if card == null or not is_instance_valid(card):
		card = PanelContainer.new()
		card.name = "AffixCard"
		card.mouse_filter = Control.MOUSE_FILTER_IGNORE
		card.z_index = 40
		var frame: PixelBox = PixelBox.make("panel"); frame.trim = Color("3c3552"); frame.corner_col = AffixFx.COL["HEX"] as Color
		card.add_theme_stylebox_override("panel", frame)
		hud.add_child(card)
	for c: Node in card.get_children(): card.remove_child(c); c.queue_free()
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 10)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card.add_child(vb)
	vb.add_child(_line(Loc.t("%s: AFFIXES") % Loc.up(str(fsm.enemy_data.get("name", ""))), "heading", UiTokens.TEXT))
	for id: String in fsm.affixes.ids:
		var d: Dictionary = fsm.affixes.defs[id] as Dictionary
		var col: Color = Color(str(d.get("color", "#ffffff")))
		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 14)
		hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var ic: TextureRect = UiKit.icon_rect(str(d.get("icon", "star")), 44)
		ic.self_modulate = Color.WHITE.lerp(col, 0.45)
		ic.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		hb.add_child(ic)
		var tx := VBoxContainer.new()
		tx.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tx.mouse_filter = Control.MOUSE_FILTER_IGNORE
		tx.add_theme_constant_override("separation", 2)
		tx.add_child(_line(Loc.up(str(d.get("name", ""))) + _status(id), "body", col.lightened(0.2)))
		tx.add_child(_line(str(d.get("desc", "")), "small", UiTokens.TEXT))
		hb.add_child(tx)
		vb.add_child(hb)
	var hint: Label = _line("Release to close", "caption", UiTokens.TEXT_DIM)
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	vb.add_child(hint)
	var vp: Vector2 = hud.enemy_card.get_viewport_rect().size
	var cr: Rect2 = hud.enemy_card.get_global_rect()
	var w: float = minf(vp.x - 48.0, 760.0)
	card.custom_minimum_size = Vector2(w, 0.0)
	card.size = Vector2(w, 0.0)
	card.visible = true
	shown = true
	card.modulate.a = 0.0
	await get_tree().process_frame   # the wrapped text takes the card's width, then the card shrinks to fit it
	if not shown or card == null or not is_instance_valid(card): return
	card.reset_size()
	card.global_position = Vector2(clampf(cr.end.x - w, 24.0, vp.x - w - 24.0), minf(cr.end.y + 12.0, vp.y - card.size.y - 24.0))
	card.modulate.a = 1.0
	UiMotion.pop_in(card)


func _status(id: String) -> String:
	if id == "REGEN" and fsm.affixes.regen_used: return "  " + Loc.t("(SPENT)")
	if id == "GUARD" and not fsm.affixes.guard_up: return "  " + Loc.t("(BROKEN)")
	return ""


func _close() -> void:
	if not shown: return
	shown = false
	if card != null and is_instance_valid(card) and card.visible: UiMotion.pop_out(card)


func _line(text: String, role: String, col: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(l, role, col)
	return l
