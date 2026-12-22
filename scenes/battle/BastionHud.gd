class_name BastionHud
extends Node
## The battle screen's side of BastionCombat (Aldric Veyr's statuses), polled every frame from fsm.mech.hero:
##   under the enemy's feet: ARMOR BREAK n | BLEED xn | WEAK n (enemy turns left, stacks)
##   under Aldric's feet (HeroRows "bastion"): SHIELD hp | ATK +p% n | COUNTER n
##   calls as a status goes on ("ARMOR BROKEN +20%", "SHIELD +156" ...), "COUNTER -n" and a cold blade of air from his shield when Counter
##   slashes back, "BLOCKED -n" when the Shield eats a hit.
## Attached by PassiveHud; shows nothing for a hero without the mechanic. A second attach only rebinds the FSM.

const STEEL: Color = Color("d8e2ea")
const GOLD: Color = Color("fad876")
const BLOOD: Color = Color("d8323c")
const DIM: Color = Color("b6a4d8")
const RUN_EVERY: float = 2.4
const DIR: String = "res://assets/sprites/vfx/hero_aldric/"
const COLS: Dictionary = {"ARMOR_BREAK": Color("fa9a4a"), "BLEED": Color("e0444c"), "WEAK": Color("b6a4d8"), "SHIELD": Color("a8d4ff"),
	"ATK_UP": Color("ffd36b"), "COUNTER": Color("e8eeff")}

var hud: BattleHUD
var fsm: BattleFSM
var _enemy_row: VeyrathRendHud._Row
var _hero_row: VeyrathRendHud._Row
var _counters: int = 0
var _shield: int = 0
var _run_in: float = 0.0    # seconds to the next light round his shield
var _fire_in: float = 0.0   # seconds to the next lick of fire on his blade


static func attach(h: BattleHUD, f: BattleFSM) -> BastionHud:
	var old: BastionHud = h.get_node_or_null("BastionHud") as BastionHud
	if old != null:
		old.fsm = f
		return old
	var v := BastionHud.new()
	v.name = "BastionHud"
	v.hud = h
	v.fsm = f
	h.add_child(v)
	v._build()
	return v


func _exit_tree() -> void:
	WardenHud.fx_ctx = {}


func _build() -> void:
	for i: int in range(2):
		var r := VeyrathRendHud._Row.new()
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		hud.floating_layer.add_child(r)
		if i == 0: _enemy_row = r
		else: _hero_row = r


func _process(delta: float) -> void:
	var b: BastionCombat = fsm.mech.hero if fsm != null and fsm.mech != null else null
	if b == null:
		_enemy_row.items = []; _hero_row.items = []; _enemy_row.queue_redraw(); _hero_row.queue_redraw()
		HeroRows.y(hud, "bastion", false)
		return
	_enemy_row.items = b.enemy_chips(fsm).map(func(c: Variant) -> Array: return _chip(c as Array))
	_hero_row.items = b.hero_chips().map(func(c: Variant) -> Array: return _chip(c as Array))
	_enemy_row.position = hud.enemy_actor.position + Vector2(0.0, 52.0)
	_enemy_row.position.x = _on_screen(_enemy_row)
	_hero_row.position = hud.hero_actor.position + Vector2(0.0, 40.0 + HeroRows.y(hud, "bastion", not _hero_row.items.is_empty()))   # a line below the enemy's row: they meet when he dashes in
	_hero_row.position.x = _on_screen(_hero_row)   # three long chips (Vietnamese) stay on the screen too
	_enemy_row.queue_redraw(); _hero_row.queue_redraw()
	for kind: String in b.applied: _call(kind, b)
	if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and b.weak_cut > 0:
		hud._spawn_floating_text(Loc.t("WEAK -%d") % b.weak_cut, hud.hero_actor.position + Vector2(60.0, -300.0), COLS["WEAK"], 28)
	b.weak_cut = 0
	b.applied.clear()
	if not (b is WardenCombat): WardenHud.fx_ctx = {"bleed": b.bleed_stacks(fsm) > 0, "shield": b.shield, "armorBreak": b.has("ARMOR_BREAK"), "weak": b.has("WEAK"), "atkUp": b.atk_up > 0.0}   # what his layers ask about (FxLayers "needs")
	if b.counters != _counters:
		_counters = b.counters
		var p: Vector2 = hud.enemy_actor.position + Vector2(0.0, -200.0)
		hud._spawn_floating_text(Loc.t("COUNTER -%d") % b.last_counter, p + Vector2(150.0, 40.0), STEEL, 36)   # off to the side: the parry's call sits above
		if b is WardenCombat: WardenHud.answer(hud)   # the mirror's beam
		else:   # a blade of air off his shield, at once and to where the hit throws the enemy back
			FxLayers.play(hud.hero_actor.get_parent().get_node("BattleJuiceController"), "vfx_aldric_counter_hit", {"hero": hud.hero_actor.global_position,
				"enemy": hud.enemy_actor.global_position - hud.enemy_actor.position + hud.enemy_actor.get("_home_pos"), "hero_node": hud.hero_actor, "enemy_node": hud.enemy_actor})
	if b.shield < _shield and b.shield >= 0 and fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE:
		hud._spawn_floating_text(Loc.t("BLOCKED -%d") % (_shield - b.shield), hud.hero_actor.position + Vector2(0.0, -330.0), COLS["SHIELD"], 32)
	_own_lights(b, delta)
	_shield = b.shield


## While Aldric has a Shield a light runs once round the rim of his shield every RUN_EVERY s, while he has Atk Up a lick of fire down his blade:
## sheets on the rig's own pictures; with both they take turns.
func _own_lights(b: BastionCombat, delta: float) -> void:
	if b is WardenCombat: return
	_run_in = maxf(0.0, _run_in - delta) if b.shield > 0 else 0.75   # the first comes when the wall has gone into the shield
	_fire_in = maxf(0.0, _fire_in - delta) if b.atk_up > 0.0 else 1.7
	var hero: UnitActor = hud.hero_actor
	if b.shield > 0 and _run_in <= 0.0:
		_run_in = RUN_EVERY
		for side: String in ["front", "back"]: HeroStateFx.on_part(hero, "shield_" + side, DIR + "shield_run_" + side)
	if b.atk_up > 0.0 and _fire_in <= 0.0:
		_fire_in = RUN_EVERY
		HeroStateFx.on_part(hero, "blade", DIR + "blade_run")


## [text, colour, icon]: Althea's statuses carry the kit's icons.
func _chip(c: Array) -> Array:
	var kind: String = str(c[1])
	return [c[0], WardenHud.COLS[kind], WardenHud.icon(kind)] if fsm.mech.hero is WardenCombat else [c[0], COLS[kind]]


func _call(kind: String, b: BastionCombat) -> void:
	if b is WardenCombat:
		WardenHud.call_out(hud, kind, b as WardenCombat)
		return
	var e: Vector2 = hud.enemy_actor.position + Vector2(0.0, -300.0)
	var h: Vector2 = hud.hero_actor.position + Vector2(0.0, -360.0)
	match kind:
		"ARMOR_BREAK": hud._spawn_floating_text(Loc.t("ARMOR BROKEN +%d%%") % roundi(100.0 * float(b.cfg.get("armorBreakTaken", 0.2))), e + Vector2(-60.0, 0.0), COLS[kind], 30)
		"WEAK": hud._spawn_floating_text(Loc.t("WEAKENED -%d%%") % roundi(100.0 * float(b.cfg.get("weakDealt", 0.25))), e + Vector2(-60.0, -40.0), COLS[kind], 30)
		"BLEED": hud._spawn_floating_text("BLEEDING", e + Vector2(-60.0, -80.0), COLS[kind], 30)
		"BLEED_REFRESH": hud._spawn_floating_text("BLEED RENEWED", e + Vector2(-60.0, -120.0), COLS["BLEED"], 28)
		"SHIELD": hud._spawn_floating_text(Loc.t("SHIELD +%d") % b.shield, h, COLS[kind], 32)
		"ATK_UP": hud._spawn_floating_text("ATK +%d%%" % roundi(b.atk_up * 100.0), h + Vector2(0.0, -40.0), COLS[kind], 32)
		"COUNTER": hud._spawn_floating_text("COUNTER READY", h + Vector2(0.0, -80.0), COLS[kind], 32)
		"AP": hud._spawn_floating_text("+%d AP" % b.ap_back, h + Vector2(0.0, -120.0), COLS["ATK_UP"], 34)
		"BREAK_UP": hud._spawn_floating_text("BREAK +25%", e + Vector2(-60.0, -160.0), Color("8ee6ff"), 30)
		"BLEED_BURST": hud._spawn_floating_text(Loc.t("BLEED BURST -%d") % b.last_burst, e + Vector2(-60.0, -200.0), COLS["BLEED"], 34)
		"SHIELD_SPENT": hud._spawn_floating_text(Loc.t("SHIELD SPENT -%d") % b.last_burst, e + Vector2(-60.0, -200.0), COLS["SHIELD"], 34)


## The row's x kept so that its whole width stays on the screen (three chips under an enemy by the right edge would run off it).
func _on_screen(row: VeyrathRendHud._Row) -> float:
	var f: Font = UiTokens.bold_font()
	var w: float = -26.0
	for it: Variant in row.items: w += f.get_string_size(str((it as Array)[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, VeyrathRendHud._Row.FS).x + 26.0
	var view_w: float = hud.floating_layer.size.x if hud.floating_layer.size.x > 0.0 else 1080.0
	return clampf(row.position.x, w * 0.5 + 16.0, maxf(w * 0.5 + 16.0, view_w - w * 0.5 - 16.0))
